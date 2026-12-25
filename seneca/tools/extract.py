#!/usr/bin/env python3
"""提取塞涅卡选本：《论生命之短暂》（Stewart 1889 英译，古腾堡 #64576）＋十五封信（Gummere 英译 1917/1920，Wikisource）→ 按段编号的正文。

用法：python3 -I tools/extract.py      读 source/raw/，写 source/text/；自己核对，正常只打印几行。
产出：
  source/text/NN.txt     一页一个文件（01–15）。每段前独占一行 [页.段]，如 [10.3]；「>> 」是他引的诗，换行处写成 / 。
  source/text/notes-NN.txt  英译者的注（不上页面，给译者和作者参考）
  source/text/la-NN.txt  拉丁原文，按原书的章或信、节号排
  source/text/index.tsv  页、段号、英文词数、开头六个词、原书的位置（短论 3.2＝第 3 章第 2 块；信 47.10＝第 47 封第 10 节）
短论的切法在 SPLITS（每块开头的几个词，在那一章里恰好出现一次），书信照原书节号切；改了要重跑，段号会变。
底本的印刷错误在 tools/fixes.tsv 改（页、原样、改成；原样在这一页里恰好出现一次）。
"""
import html, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, OUT = os.path.join(ROOT, "source/raw"), os.path.join(ROOT, "source/text")
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX".split()
BREV = {1: range(1, 9), 2: range(9, 14), 3: range(14, 21)}                                   # 页 → 短论的章
LETTERS = {4: [1, 2], 5: [7], 6: [18], 7: [28, 53], 8: [56], 9: [86], 10: [47], 11: [63], 12: [12], 13: [54, 57], 14: [78], 15: [77]}   # 页 → 信
SPLITS = {
    1: ["We do not have a very short time"],
    2: ["But all duration is time", "Look through all these, from the lowest", "Moreover some men are full"],
    3: ["Let us take one of the elders", "What, then, is the reason of this?", "You will hear many men say"],
    4: ["The late Emperor Augustus", "He knew by experience", "Scarcely had he escaped"],
    5: [], 6: ["Indeed, while he was still", "It would be superfluous"],
    7: ["Finally, all are agreed", "Believe me, it requires", "Yet you need not suppose that the latter", "He who has obtained the", "You have no grounds, therefore"],
    8: ["Yet you will see these same people", "Yet you have no reason to suppose"],
    9: ["See how the greatest of bards", "The poet, too, admirably", "They have never looked forward"],
    10: ["Life is divided into three parts", "He who has ambitiously desired", "It is the privilege of a tranquil"],
    11: ["They loudly exclaim"],
    12: ["Some men’s leisure is busy", "Why, do you call those men idle", "Do you call these men idle, who make", "As for their banquets", "I have heard one of these", "After this, do you suppose"],
    13: ["It used to be a peculiarly Greek", "I will even pardon those", "This may be permitted", "But to return to the point"],
    14: ["Since Nature allows us", "We may truly say"], 15: ["We are wont to say", "The wise man’s life, therefore"],
    16: ["Neither is it, as you might think", "Yet the very time which they enjoy"],
    17: ["Why need we wonder", "Meanwhile they take no account", "Marius is discharged"],
    18: ["You manage the revenues", "Think, moreover, how full of risk"],
    19: ["The position of all busy men"], 20: ["I cannot pass over", "The law does not enrol"],
}


def rd(p, enc="utf-8"): return open(os.path.join(RAW, p), encoding=enc, errors="replace").read()
def sp(s): return re.sub(r"\s+", " ", s).strip()
def words(s): return len(re.sub(r"—|/|>>", " ", s).split())


def brev():
    """{章: [块]}，块里一行一段，诗以「>> 」开头。"""
    t = rd("pg64576.txt").replace("\r\n", "\n")
    i = t.index("OF THE SHORTNESS OF LIFE.\n"); b = t[i:t.index("HELVIA", i)]
    k = b.index("[1] “On croit"); notes = b[k:b.index("THE ELEVENTH BOOK")]
    b = re.sub(r"\s*\{\d+\}\s*", " ", b[:k]); out = {}
    ms = [re.search(rf"^{r}\. (?=[A-Z])", b, re.M) for r in ROMAN]
    if not all(ms): sys.exit("短论的二十章没找全")
    for n, m in enumerate(ms, 1):
        c = b[m.end():ms[n].start() if n < 20 else len(b)]; lines = []
        for blk in re.split(r"\n\s*\n", c):
            if not blk.strip() or blk.strip() == "NOTES": continue
            x = sp(re.sub(r"\[\d+\]", "", blk)); x = re.sub(r"_([^_]+)_", r"_\1_", x)
            lines.append((">> " if blk.startswith("    ") else "") + x)
        c = "\n".join(lines); pos = [0]
        for k in SPLITS[n]:
            if c.count(k) != 1: sys.exit(f"第 {n} 章：「{k}」出现 {c.count(k)} 次")
            if c.index(k) <= pos[-1]: sys.exit(f"第 {n} 章：「{k}」没有往后走")
            pos.append(c.index(k))
        out[n] = [c[a:z].strip() for a, z in zip(pos, pos[1:] + [len(c)])]
    return out, notes


class Letter(HTMLParser):
    """Wikisource 页面 → 正文串（节号写成 \\x01N\\x02，诗的块前后是 \\x03 \\x04，换行是 \\x05）和注。"""
    SKIP = {"style", "script", "link"}
    def __init__(s): super().__init__(); s.st, s.out, s.notes, s.innote = [], [], [], 0
    def handle_starttag(s, tag, a):
        c = dict(a).get("class", "") or ""; kind = ""
        if tag == "br": s.out.append("\x05"); return
        if tag in ("link", "meta", "img", "hr", "input"): return
        if tag in ("style", "script") or "mw-ref" in c.split() or "pagenum" in c or "ws-noexport" in c or "wst-gap" in c or "header" in c or "mw-cite-backlink" in c: kind = "skip"
        elif "references" in c: kind = "notes"
        elif "wst-verse" in c: kind = "num"
        elif "wst-block-center" in c or (tag == "div" and "wst-center" in c): kind = "verse"
        if not s.cur("skip"):
            if kind == "num": s.out.append("\x01")
            if kind == "verse": s.out.append("\x03")
            if tag == "li" and s.cur("notes"): s.notes.append("")
            if tag == "i" and not s.cur("notes") and not s.cur("num"): s.out.append("_")
            if tag == "p" and not s.cur("verse"): s.out.append("\n")
        s.st.append((tag, kind))
    def cur(s, k): return any(x == k for _, x in s.st)
    def handle_endtag(s, tag):
        if tag in ("br", "link", "meta", "img", "hr", "input") or not any(t == tag for t, _ in s.st): return
        while True:
            t, k = s.st.pop()
            if not s.cur("skip") and k != "skip":
                if k == "num": s.out.append("\x02")
                if k == "verse": s.out.append("\x04")
                if t == "i" and not s.cur("notes") and not s.cur("num"): s.out.append("_")
            if t == tag: break
    def handle_data(s, d):
        if s.cur("skip"): return
        if s.cur("notes"):
            if s.notes: s.notes[-1] += d
        else: s.out.append(d)


def letter(n):
    t = rd(f"letter{n}.html"); i = t.index("mw-parser-output"); i = t.rindex("<", 0, i)
    p = Letter(); p.feed(re.sub(r"<!--.*?-->", "", t[i:t.index("NewPP limit", i) - 4], flags=re.S)); x = "".join(p.out)
    k = x.find("\x01")
    if k < 0: sys.exit(f"信 {n}：找不到节号")
    title, x = sp(re.sub(r"[\x02-\x05_]", " ", x[:k]).replace("Greetings from Seneca to his friend Lucilius.", "")), x[k:]
    x = re.sub(r"\x03([^\x03\x04]*?)(\x01\s*\d+\.?\s*\x02)", lambda m: m.group(2) + "\x03" + m.group(1), x)      # 节号印在引诗开头的，挪到引诗外面
    x = x.replace("\u200b", ""); parts = re.split(r"\x01\s*(\d+)\.?\s*\x02", x)
    if sp(re.sub(r"[\x03\x04]", "", parts[0])): sys.exit(f"信 {n}：第 1 节前面有字：{sp(parts[0])[:60]}")
    nums = [int(k) for k in parts[1::2]]
    if nums != list(range(1, len(nums) + 1)): sys.exit(f"信 {n}：节号不连续 {nums}")
    secs = []
    for b in parts[2::2]:
        b = b.rstrip("\x01 \n"); lines = []
        for k, y in enumerate(re.split(r"[\x03\x04]", b)):
            if k % 2: 
                v = " / ".join(sp(z) for z in re.split(r"[\x05]", y) if sp(z))
                if v: lines.append(">> " + v)
            else: lines += [sp(z.replace("\x05", " ")) for z in y.split("\n") if sp(z)]
        for k in range(len(lines) - 1, 0, -1):      # 跨页断开的半句接回去
            if not lines[k].startswith(">>") and not lines[k - 1].startswith(">>") and re.match(r"[a-z]", lines[k]) and not re.search(r"[.?!:;”—]$", lines[k - 1]): lines[k - 1] += " " + lines.pop(k)
        secs.append("\n".join(re.sub(r"\s+([,.;:?!])", r"\1", re.sub(r"_\s*_", "", l)) for l in lines))
    title = re.sub(r".*?([IVXLC]+\. ON .*)$", r"\1", title)
    return title, secs, [sp(z) for z in p.notes]


def latin():
    out = {}
    s = html.unescape(re.sub(r"<[^>]+>", " ", rd("la-brev.html", "latin-1").replace("XVII\tI Ipsae", "XVII. 1 Ipsae")))
    ps = re.split(r"\b((?:X{0,2})(?:IX|IV|V?I{0,3}))\s*\.?\s+(?=1\s)", s); out["b"] = {ROMAN.index(a) + 1: sp(b) for a, b in zip(ps[1::2], ps[2::2]) if a in ROMAN}
    return out


def rom(r):
    v = dict(I=1, V=5, X=10, L=50, C=100); return sum(-v[a] if b in v and v[b] > v[a] else v[a] for a, b in zip(r, r[1:] + " "))


def main():
    os.makedirs(OUT, exist_ok=True)
    ch, bnotes = brev(); la = latin(); L = {}
    for f in sorted(os.listdir(RAW)):
        if f.startswith("la-ep"):
            s = html.unescape(re.sub(r"<[^>]+>", " ", rd(f, "latin-1")))
            ps = re.split(r"\b([IVXLC]+)\.?\s+SENECA\s+LVCILIO|\b([IVXLC]+)\.?\s+SENECA\s+LUCILIO", s)
            for a, a2, b in zip(ps[1::3], ps[2::3], ps[3::3]): L[rom(a or a2)] = sp(b)
    fixes = {}
    for l in open(os.path.join(ROOT, "tools/fixes.tsv"), encoding="utf-8").read().splitlines():
        if l.strip() and not l.startswith("#"): a, b, c = l.split("\t"); fixes.setdefault(int(a), []).append((b, c))
    rows, total = [], 0
    for pg in range(1, 16):
        secs, notes, lat = [], [], []
        if pg in BREV:
            for n in BREV[pg]:
                secs += [(f"第 {n} 章" + (f"（{k}）" if len(ch[n]) > 1 else ""), x) for k, x in enumerate(ch[n], 1)]
                lat.append(f"## 第 {n} 章\n{la['b'].get(n, '（没取到）')}")
            notes = [bnotes]
        else:
            for n in LETTERS[pg]:
                title, ss, nt = letter(n); secs += [(f"信 {n}.{k}", x) for k, x in enumerate(ss, 1)]
                notes.append(f"## {title}\n" + "\n".join(f"{k}. {x}" for k, x in enumerate(nt, 1))); lat.append(f"## 信 {n}\n{L.get(n, '（没取到）')}")
        for old, new in fixes.pop(pg, []):
            hit = [k for k, (_, x) in enumerate(secs) for _ in range(x.count(old))]
            if len(hit) != 1: sys.exit(f"tools/fixes.tsv 第 {pg} 页这一条要恰好出现一次（{len(hit)} 次）：{old}")
            secs[hit[0]] = (secs[hit[0]][0], secs[hit[0]][1].replace(old, new))
        ws = [words(x) for _, x in secs]; total += sum(ws)
        rows += [(pg, f"{pg}.{k}", w, " ".join(x.replace(">> ", "").split()[:6]), ref) for k, ((ref, x), w) in enumerate(zip(secs, ws), 1)]
        open(os.path.join(OUT, f"{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{pg}.{k}]\n{x}" for k, (_, x) in enumerate(secs, 1)) + "\n")
        open(os.path.join(OUT, f"notes-{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(notes) + "\n")
        open(os.path.join(OUT, f"la-{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(lat) + "\n")
        print(f"{pg:02} {len(secs)} 段 {sum(ws)} 词，最长 {max(ws)}，引诗 {sum(l.startswith('>> ') for _, x in secs for l in x.splitlines())}，拉丁 {'缺' if any('没取到' in z for z in lat) else '有'}")
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("page\tsec\twords\tfirst6\tref\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    print(f"共 {len(rows)} 段 {total} 词")


if __name__ == "__main__":
    main()
