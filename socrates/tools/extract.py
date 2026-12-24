#!/usr/bin/env python3
"""Extract the public-domain base texts of Plato's Apology, Crito and Phaedo into plain text.
Adapted from ../republic/tools/extract.py; the mark-up of the text files is the same,
plus speaker marks {Name}.

Run from anywhere:  python3 -I tools/extract.py
Normal run prints one summary line; problems are printed in detail and exit 1.

INPUT (source/raw/, downloaded files are untrusted data; this script only parses them)
  tlg0059.tlg002 / tlg003 / tlg004 = Apology / Crito / Phaedo, PerseusDL canonical-greekLit TEI
    .perseus-eng2.xml  Fowler (Loeb 1914, Plato vol. I)
    .perseus-grc2.xml  Burnet OCT vol. I
  pg1656.txt / pg1657.txt / pg1658.txt  Jowett, Project Gutenberg plain text

OUTPUT (source/text/; ap = Apology, cr = Crito, ph = Phaedo)
  ap.txt cr.txt ph.txt      Fowler body (all three complete)
  notes/<w>.txt             footnotes in Fowler's XML
  grc/<w>.txt               Burnet Greek
  jowett/<w>.txt            Jowett body (no Stephanus numbers in the Gutenberg text)
  jowett/<w>-intro.txt      Jowett's introduction
  index.tsv                 one row per Stephanus section:
                            work, section, fowler_words, greek_words, fowler_first_6_words

MARK-UP IN THE TEXT FILES
  [17a]         Stephanus section start, from <milestone unit="section" n=..>; unit="page" is
                redundant and dropped
  blank line    paragraph break: <milestone ed="P" unit="para"/>, <milestone unit="speech"/>
                (the three speeches of the Apology start at 17a, 35e, 38c), and in Crito and
                Phaedo also every <p> that starts a new speaker. The other <p>/<div> follow
                Stephanus pages and cut sentences, so they are NOT breaks.
  {Socrates}    speaker, at the start of a paragraph, after a section mark if there is one:
                "[43b] {Socrates} Then why ...". From <said who="#..">; the printed <label> is
                dropped. rend="merge" (same speaker continued over a page) gives no new mark.
                Crito: {Socrates} {Crito}; Greek {Σωκράτης} {Κρίτων}.
                Phaedo: only the frame dialogue is marked, {Echecrates} {Phaedo} (Greek
                {Ἐχεκράτης} {Φαίδων}); inside Phaedo's narrative the XML has no speakers,
                only quotes and "said he". Apology: one speaker, no marks.
  [^n]          footnote anchor (Fowler); n restarts at 1 in every work
  > line        verse line of a quoted poem (<quote>/<cit> containing <l>), one per line
  “ ” / ‘ ’     added by this script from Fowler's <q> (the XML has no quote characters),
                alternating by nesting depth; <said direct="false"> in the Apology counts as
                a quote too. <q rend="merge"> continues a quote cut by a page <div>, so the
                halves are re-joined. A quote running over several paragraphs has one opening
                and one closing mark. The Greek <q> gets no marks (as in republic).
  [cit. X]      Perseus-added source reference <bibl> in the body
  [x]           <del>: Burnet's bracketed deletion
  ⟨x⟩           <add> in the Greek: Burnet's supplement
  notes/<w>.txt: "[^n] (28c) text" -- section = the last section milestone before the anchor;
                notes that are not Loeb's are prefixed "(non-Loeb note)".
  Everything else (title, placeName, persName, name, rs, sic) keeps its text, no italics.
  FIXES / GRC_FIXES (below) hold the hand corrections; each says why.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'source', 'raw')
OUT = os.path.join(ROOT, 'source', 'text')
NS = '{http://www.tei-c.org/ns/1.0}'
WORKS = [  # key, TLG work, Gutenberg file, first and last Stephanus section
    ('ap', 'tlg002', 'pg1656.txt', '17a', '42a'),
    ('cr', 'tlg003', 'pg1657.txt', '43a', '54e'),
    ('ph', 'tlg004', 'pg1658.txt', '57a', '118a'),
]
SEC_RE = re.compile(r'\[(\d{2,3}[a-e])\]')
problems = []


def tag(e):
    return e.tag[len(NS):] if e.tag.startswith(NS) else e.tag


def ws(s):
    return re.sub(r'\s+', ' ', s or '')


LB = '\x00'  # line break inside a paragraph (verse); '\n\n' is a paragraph break


class Close:
    """Placeholder for a closing quote mark, so a rend=merge <q> can remove it."""
    def __init__(self, ch, depth):
        self.ch, self.depth = ch, depth


QUOTES = {1: ('“', '”'), 0: ('‘', '’')}  # depth odd -> double, even -> single


class Book:
    def __init__(self, lang, n):
        self.lang, self.n = lang, n
        self.out = []          # str or Close
        self.notes = []        # (num, section, text)
        self.section = None
        self.sections = []
        self.unmerged = 0


def render_note(e, lang, depth=0):
    """Plain-text rendering of a footnote (or any inline element in a note)."""
    t = tag(e)
    inner = ws(e.text)
    for ch in e:
        inner += render_note(ch, lang, max(depth, 0) + (1 if tag(ch) in ('q', 'gloss') else 0))
        inner += ws(ch.tail)
    if t == 'l':
        return inner.strip() + ' / '
    if t == 'quote':
        inner = inner.strip()
        if inner.endswith(' /'):
            inner = inner[:-2]
        if inner.endswith('/'):
            inner = inner[:-1].rstrip()
        if e.get('{http://www.w3.org/XML/1998/namespace}lang') in ('grc', 'lat', 'deu', 'fre', 'ita'):
            return inner
        o, c = QUOTES[(depth + 1) % 2]
        return o + inner + c
    if t in ('q', 'gloss'):
        if e.get('type') == 'foreign':
            return inner
        o, c = QUOTES[depth % 2]
        return o + inner + c
    if t == 'del':
        return '[' + inner + ']'
    if t == 'gap':
        return '…'
    if t == 'hi' and e.get('rend') == 'superscript':
        return '^' + inner
    if t in ('milestone', 'note') and depth >= 0:
        problems.append(f'unexpected <{t}> inside a note: {ET.tostring(e, encoding="unicode")[:120]}')
    return inner


def body_walk(e, bk, qdepth):
    """Walk body mark-up, appending to bk.out."""
    t = tag(e)
    if t == 'milestone':
        u = e.get('unit')
        if u == 'section':
            s = e.get('n')
            bk.section = s
            bk.sections.append(s)
            bk.out.append(f' [{s}] ')
        elif u in ('para', 'speech'):
            bk.out.append('\n\n')
        elif u != 'page':
            problems.append(f'{bk.lang} {bk.n}: unknown milestone {e.attrib}')
        bk.out.append(ws(e.tail))
        return
    if t == 'note':
        num = len(bk.notes) + 1
        txt = render_note(e, bk.lang, -1).strip()
        txt = re.sub(r'\s+([,.;:])', r'\1', txt)
        if 'Loeb' not in (e.get('resp'), e.get('n')):  # one Apology note has n="Loeb"
            txt = '(non-Loeb note) ' + txt
        bk.notes.append((num, bk.section, txt))
        bk.out.append(f'[^{num}]')
        bk.out.append(ws(e.tail))
        return
    if t == 'bibl':
        bk.out.append(' [cit. ' + ws(''.join(e.itertext())).strip() + '] ')
        bk.out.append(ws(e.tail))
        return
    if t == 'gap':
        bk.out.append('…' + ws(e.tail))
        return
    if t in ('head', 'label'):
        bk.out.append(ws(e.tail))
        return
    pre, post = '', ''
    if t == 'said' and e.get('who') and e.get('rend') != 'merge':
        pre = '\n\n{' + e.get('who').lstrip('#') + '} '
    q_eng = bk.lang == 'eng' and ((t == 'q' and e.get('type') != 'foreign')
                                  or (t == 'said' and e.get('direct') == 'false'))
    verse = t == 'quote' and e.find(NS + 'l') is not None
    child_depth = qdepth
    if q_eng or (bk.lang == 'eng' and t == 'quote' and not verse):
        child_depth = qdepth + 1
        o, c = QUOTES[child_depth % 2]
        if not (e.get('rend') == 'merge' and merge_quote(bk, child_depth)):
            pre = o
        post = Close(c, child_depth)
    elif verse:
        pre, post = LB, LB
    elif t == 'l':
        pre, post = LB + '> ', LB
    elif t == 'del':
        pre, post = '[', ']'
    elif t == 'add' and bk.lang == 'grc':
        pre, post = '⟨', '⟩'
    elif t == 'hi' and e.get('rend') == 'superscript':
        pre = '^'
    elif t not in ('div', 'p', 'said', 'q', 'quote', 'cit', 'title', 'foreign', 'placeName',
                   'emph', 'corr', 'add', 'sic', 'supplied', 'hi', 'persName', 'name', 'rs'):
        problems.append(f'{bk.lang} {bk.n}: unhandled body element <{t}>')
    bk.out.append(pre)
    bk.out.append(ws(e.text).lstrip() if t == 'l' else ws(e.text))
    for ch in e:
        body_walk(ch, bk, child_depth)
    bk.out.append(post)
    bk.out.append(ws(e.tail))


def merge_quote(bk, depth):
    """Drop the closing mark of the quote that a page <div> cut off."""
    for i in range(len(bk.out) - 1, -1, -1):
        x = bk.out[i]
        if isinstance(x, Close):
            if x.depth == depth:
                del bk.out[i]
                return True
            continue
        if isinstance(x, str) and (x.strip() == '' or SEC_RE.fullmatch(x.strip())):
            continue
        break
    bk.unmerged += 1  # text came between (e.g. 'he said;'): open a new quote
    return False


def finish(bk):
    s = ''.join(x.ch if isinstance(x, Close) else x for x in bk.out)
    # a section milestone just before a para milestone belongs to the next paragraph
    s = re.sub(r'(\{\w+\})\s*\n\n', r'\1 ', s)  # para milestone right after a speaker label
    s = re.sub(r'\s*(\[\d{2,3}[a-e]\])\s*\n\s*\n', r'\n\n\1 ', s)
    s = re.sub(r'(\{\w+\})\s*(\[\d{2,3}[a-e]\])', r'\2 \1', s)  # section mark goes before the speaker
    paras = []
    for p in s.split('\n\n'):
        lines = [re.sub(r' {2,}', ' ', ln).strip() for ln in p.split(LB)]
        lines = [ln for ln in lines if ln]
        if lines:
            paras.append('\n'.join(lines))
    text = '\n\n'.join(paras)
    # space before punctuation left by tag tails; a ’ followed by a letter is an elision (’tis)
    text = re.sub(r' +([,.;:?!·”])', r'\1', text)
    text = re.sub(r' +’(?=[\s,.;:?!”’—)\]]|$)', '’', text)
    text = re.sub(r'([“‘]) +', r'\1', text)
    # a closing quote or note anchor right after a verse line belongs to that line
    text = re.sub(r'(\n> [^\n]*?) *\n([”’]*(?:\[\^\d+\])?)(?<!\n) *', r'\1\2\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text + '\n'


def parse_tei(fname, lang, key):
    path = os.path.join(RAW, fname)
    with open(path, 'rb') as f:
        data = f.read()
    if b'<!ENTITY' in data or b'<!DOCTYPE' in data:
        problems.append(f'{fname}: DOCTYPE/ENTITY present, refusing to parse')
        return None
    root = ET.fromstring(data)
    bk = Book(lang, key)
    top = [d for d in root.iter(NS + 'div') if d.get('type') in ('translation', 'edition')]
    if len(top) != 1:
        problems.append(f'{fname}: {len(top)} top-level divs')
        return None
    if 'by-sa/4.0' not in ET.tostring(root.find(f'.//{NS}availability'), encoding='unicode'):
        problems.append(f'{fname}: licence in the header is no longer CC BY-SA 4.0, check it')
    for ch in top[0]:
        body_walk(ch, bk, 0)
    return bk


def split_sections(text):
    """{section: text} for a book text with [327a] markers."""
    parts = SEC_RE.split(text)
    if parts[0].strip():
        problems.append(f'text before first section marker: {parts[0][:80]!r}')
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


def words(s):
    s = re.sub(r'\[\^\d+\]|\[cit\. [^\]]*\]|\{\w+\}', ' ', s)
    return [w for w in s.split() if re.search(r'\w', w)]


def jowett(fname, title):
    """(introduction, body) of a Gutenberg file, one paragraph per line."""
    with open(os.path.join(RAW, fname), encoding='utf-8') as f:
        lines = f.read().replace('\r\n', '\n').split('\n')
    ends = [i for i, ln in enumerate(lines) if ln.startswith('*** END OF THE PROJECT GUTENBERG')]
    intro = [i for i, ln in enumerate(lines) if ln == 'INTRODUCTION.']
    body = [i for i, ln in enumerate(lines) if ln == title]
    if len(ends) != 1 or len(intro) != 1 or not body or not intro[0] < body[-1] < ends[0]:
        problems.append(f'{fname}: headings not found (intro {intro}, body {body}, end {ends})')
        return '', ''

    def reflow(a, b):
        paras, cur = [], []
        for ln in lines[a + 1:b] + ['']:
            if ln.strip():
                cur.append(ln)
            elif cur:
                if cur[0].startswith((' ', '\t')):  # indented block (verse): keep lines
                    paras.append('\n'.join('> ' + c.strip() for c in cur))
                else:
                    paras.append(re.sub(r' {2,}', ' ', ' '.join(c.strip() for c in cur)))
                cur = []
        return '\n\n'.join(paras) + '\n'
    return reflow(intro[0], body[-1]), reflow(body[-1], ends[0])


def write(rel, s):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


# Hand fixes, (old, new); each old string must occur exactly once in the finished text.
# FIXES: Perseus typos in Fowler. Every one was checked against OCR of the Loeb print (1917
# reprint, archive.org in.ernet.dli.2015.102296) and against the Greek; "print" = that OCR.
# Not touched: Perseus's American spellings (honor, center, today) and its wording at 28d.
FIXES = {'ap': [
    ('for straightway, after Hector,', 'for straightway, she says, after Hector,'),  # 28c print; φησί
    ('a burden of the earth.’. Do you', 'a burden of the earth.’ Do you'),  # 28d stray full stop
    ('A convincing proof of this been given me', 'A convincing proof of this has been given me'),  # 40c print
], 'cr': [
    ('sad and grievous me and all', 'sad and grievous to me and all'),  # 43c print; καὶ ἐμοὶ
    ('So I am shamed both for you', 'So I am ashamed both for you'),  # 45d print; αἰσχύνομαι
    ('Aud I cannot, now', 'And I cannot, now'),  # 46b print
    ('whereas it has how been made clear', 'whereas it has now been made clear'),  # 46d print; νῦν δὲ
    ('but regards words of the many', 'but regards the words of the many'),  # 47c print
    ('take as the the starting point', 'take as the starting point'),  # 49d print
], 'ph': [
    ('God knows it does', 'Gawd knows it doos'),  # 62a print (Cebes's dialect); Perseus normalised it
    ('the day before yesterday why you never wrote', 'the day before yesterday why you who never wrote'),  # 60d print; πρότερον οὐδὲν πώποτε ποιήσας
    ('Or if all thing were mixed', 'Or if all things were mixed'),  # 72c print; πάντα
    ('the saying of Anaxagoras, all things are chaos, would', 'the saying of Anaxagoras, ‘all things are chaos,’ would'),  # 72c print
    ('with its strings.One might', 'with its strings. One might'),  # 85e
    ('“What you think,” he asked', '“What do you think,” he asked'),  # 91e print; τί οὖν λέγετε
    ('Endure it, heart, you have born worse than this.', 'Endure it, heart, thou didst bear worse than this.'),  # 94d print
    ('things than that it it is best', 'things than that it is best'),  # 98a print
    ('opposite of what was fitted in', 'opposite of what was admitted in'),  # 103a print; ὡμολογεῖτο
    ('the world he lived in. I believe this', 'the world he lived in. Now I believe this'),  # 109d print; δή
    ('is adorned with all the jewels', 'is adorned with all these jewels'),  # 110e print; τούτοις ἅπασι
    ('the slope rises forward in front', 'the slope rises upward in front'),  # 112e print; ἄναντες
    ('for you know who are blame.', 'for you know who are to blame.'),  # 116c print; τοὺς αἰτίους
]}
GRC_FIXES = {'cr': [
    ('[cit. ηομ. ιλ. 9.363]', '[cit. Hom. Il. 9.363]'),  # Perseus ran the reference through a Greek converter
]}


def apply_fixes(key, table, te):
    for old, new in table.get(key, []):
        if te.count(old) != 1:
            problems.append(f'{key}: fix target found {te.count(old)} times: {old[:50]}')
        else:
            te = te.replace(old, new)
    return te


def check_sections(key, secs, first, last):
    """Section numbers must run a-e without gaps (a page may stop before e)."""
    if secs[0] != first or secs[-1] != last:
        problems.append(f'{key}: runs {secs[0]}-{secs[-1]}, expected {first}-{last}')
    for a, b in zip(secs, secs[1:]):
        pa, pb = int(a[:-1]), int(b[:-1])
        if not ((pa == pb and ord(b[-1]) == ord(a[-1]) + 1) or (pb == pa + 1 and b[-1] == 'a')):
            problems.append(f'{key}: section {a} is followed by {b}')


def check_quotes(key, te):
    """Quote marks must open and close in order (’ after a letter may be an apostrophe)."""
    stack, sec = [], '?'
    for m in re.finditer(r'\[(\d{2,3}[a-e])\]|[“”‘’]', te):
        c = m.group()
        if m.group(1):
            sec = m.group(1)
        elif c in '“‘':
            if (stack[-1] if stack else '‘') == c:
                problems.append(f'{key} {sec}: {c} opened inside {c or "nothing"}: {te[m.start()-30:m.end()+30]!r}')
            stack.append(c)
        elif c == '”':
            if not stack or stack.pop() != '“':
                problems.append(f'{key} {sec}: unmatched ”: {te[m.start()-40:m.end()+20]!r}')
        elif stack and stack[-1] == '‘' and not re.match(r'\w', te[m.end():m.end() + 1]):
            stack.pop()
    if stack:
        problems.append(f'{key}: {len(stack)} quotes left open')


def main():
    rows = ['work\tsection\tfowler_words\tgreek_words\tfowler_first6']
    summary = []
    for key, tlg, pg, first, last in WORKS:
        be = parse_tei(f'tlg0059.{tlg}.perseus-eng2.xml', 'eng', key)
        bg = parse_tei(f'tlg0059.{tlg}.perseus-grc2.xml', 'grc', key)
        if not be or not bg:
            continue
        te = apply_fixes(key, FIXES, finish(be))
        tg = apply_fixes(key, GRC_FIXES, finish(bg))
        check_sections(key, SEC_RE.findall(te), first, last)
        if SEC_RE.findall(te) != SEC_RE.findall(tg):
            se, sg = set(SEC_RE.findall(te)), set(SEC_RE.findall(tg))
            problems.append(f'{key}: section mismatch, only eng {sorted(se - sg)}, only grc {sorted(sg - se)}')
        if re.search(r'<|>(?!\s)|&\w+;', te):
            problems.append(f'{key}: stray markup in Fowler text')
        if len(re.findall(r'\[\^\d+\]', te)) != len(be.notes):
            problems.append(f'{key}: note anchors != notes')
        if len(re.findall(r'\{\w+\}', te)) != len(re.findall(r'\{\w+\}', tg)):
            problems.append(f'{key}: number of speaker marks differs between English and Greek')
        check_quotes(key, te)
        intro, jw = jowett(pg, {'ap': 'APOLOGY', 'cr': 'CRITO', 'ph': 'PHAEDO'}[key])
        write(f'{key}.txt', te)
        write(f'grc/{key}.txt', tg)
        write(f'notes/{key}.txt', ''.join(f'[^{n}] ({s}) {t}\n' for n, s, t in be.notes))
        write(f'jowett/{key}.txt', jw)
        write(f'jowett/{key}-intro.txt', intro)
        de, dg = split_sections(te), split_sections(tg)
        ew = gw = 0
        for s in de:
            we, wg = words(de[s]), words(dg.get(s, ''))
            if not we or not wg:
                problems.append(f'{key} {s}: empty section (eng {len(we)}, grc {len(wg)} words)')
            rows.append(f'{key}\t{s}\t{len(we)}\t{len(wg)}\t{" ".join(we[:6])}')
            ew, gw = ew + len(we), gw + len(wg)
        summary.append(f'{key} {len(de)} sections, Fowler {ew} words + {len(be.notes)} notes, '
                       f'Greek {gw}, Jowett {len(jw.split())}')
    write('index.tsv', '\n'.join(rows) + '\n')
    if problems:
        print('\n'.join(problems[:40]) + (f'\n... {len(problems)} problems in all' if len(problems) > 40 else ''))
        sys.exit(1)
    print('ok: ' + '; '.join(summary) + f' -> {os.path.relpath(OUT, ROOT)}/')


if __name__ == '__main__':
    main()
