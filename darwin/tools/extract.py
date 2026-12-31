#!/usr/bin/env python3
"""提取达尔文《自传》和七篇附录 → 按段编号的正文。

用法：python3 -I tools/extract.py [-v]     读 source/raw/，写 source/text/；正常只打印一行，-v 打印每页的段数词数。
底本：
  01–11  f1497.html，Barlow 1958 年版里达尔文自己的字（原书 21–145 页）；她的注、方括号里的编者话、图注都去掉
  12     f1497.html 注三（第一张笔记）＋ dar210.html（第二张，照剑桥手稿的转写，划掉的字去掉）
  13–16  pg2087.txt 第 1 卷第 III 章；17  第 XIII 章开头；18  f1497.html 注四里艾玛的两封信
产出：
  source/text/para.txt   底本的自然段，编号 C2.7＝第 2 页第 7 段；脚注号 {^…} 还留在里面
  source/text/NN.txt     一页一份。每段前独占一行 [页.段]；「>> 」是信的抬头、落款、清单，换行处写成 / ；_斜体_
  source/text/notes-NN.txt  弗朗西斯 1887 年的脚注、达尔文和艾玛的手稿批注，[页.段] 开头
  source/text/heads.tsv  页里的小标题：在哪一段前面、标题、谁起的
  source/text/cols.tsv   12 页哪几段是左右两栏
  source/text/omit.tsv   1887 年删掉（删）、挪走（挪）、同一章里调了先后（序）的地方
  source/text/index.tsv  页、段号、英文词数、开头六个词、底本的位置
长段的切点在 tools/splits.tsv（段的编号 <Tab> 新一段开头的几个词，在那一段里恰好出现一次，按先后排）；改了要重跑，段号会变。
底本的转写错、印刷错在 tools/fixes.tsv 改（段的编号、原样、改成；原样在那一段里恰好出现一次）。
"""
import bisect, difflib, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, OUT = os.path.join(ROOT, "source/raw"), os.path.join(ROOT, "source/text")
VERBOSE = "-v" in sys.argv
MARK = re.compile(r"\{\^[^}]*\}")
rd = lambda f: open(os.path.join(RAW, f), encoding="utf-8-sig").read().replace("\r\n", "\n")
flat = lambda s: re.sub(r"\s+", " ", s).strip()

TITLE = {1: "童年和什鲁斯伯里学校", 2: "父亲", 3: "学校余下的几年；爱丁堡", 4: "剑桥", 5: "小猎犬号", 6: "回国到结婚；宗教信仰",
         7: "结婚和伦敦；地质学家们", 8: "我见过的人", 9: "定居唐恩；到《物种起源》", 10: "《物种起源》以后的书", 11: "我的头脑",
         12: "结婚还是不结婚", 13: "回忆父亲的日常 1", 14: "回忆父亲的日常 2", 15: "回忆父亲的日常 3", 16: "回忆父亲的日常 4",
         17: "华莱士来信前后", 18: "艾玛的两封信"}
# 每页从哪一段开始（那一段开头的几个词）
START = {2: "I may here add a few pages about my Father", 3: "Looking back as well as I can at my character", 4: "AFTER HAVING spent two sessions",
         5: "ON RETURNING home from my short", 6: "THESE TWO years and three months", 7: "YOU ALL know well your Mother",
         8: "I saw a good deal of Robert Brown", 9: "AFTER SEVERAL fruitless searches", 10: "During the two last months of the year 1859",
         11: "I have now mentioned all the books"}
CAPS = {"A GERMAN EDITOR": "A German Editor", "AFTER HAVING": "After having", "ON RETURNING": "On returning", "THESE TWO": "These two",
        "DURING THESE": "During these", "YOU ALL": "You all", "AFTER SEVERAL": "After several", "IN THE early": "In the early"}
NOJOIN = {24, 25, 26, 52, 55, 61, 94, 102, 108, 111, 117}      # 这几页的页首正好是新的一段（和 1887 年版的分段对过）
LLSTART = {13: "It is my wish in the present chapter", 14: "When letters were finished, about three", 15: "We his children all took especial pleasure",
           16: "A few of his mental characteristics"}


def die(s): sys.exit("extract.py：" + s)


def words(s): return len(re.sub(r"—|/|>>", " ", MARK.sub("", s)).split())


# ---------- Barlow 版 ----------
class Barlow(HTMLParser):
    """切成块：N 正文，n 脚注，C 居中（标题、图注），R 靠右，T 表格。有几段正文漏了 <p>，也照 N 收。"""
    def __init__(s): super().__init__(); s.out, s.cur, s.em, s.kind, s.table = [], [], [], "N", 0
    def flush(s):
        t = flat("".join(s.cur)); s.cur = []
        if t: s.out.append(("T" if s.table else s.kind, t))
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "p":
            s.flush(); al = a.get("align")
            s.kind = "n" if a.get("class") == "style2" else "X" if a.get("class") == "ednote" else "C" if al == "center" else "R" if al == "right" else "N"
        elif t in ("em", "u"): s.em.append(len(s.cur))
        elif t == "sup": s.cur.append("{^")
        elif t == "br": s.cur.append(" / " if s.table else " ")
        elif t == "div": s.flush(); s.kind = "C"
        elif t == "table": s.flush(); s.table += 1
        elif t == "td": s.cur.append(" ¦ ")
    def handle_endtag(s, t):
        if t in ("p", "div") and not s.table: s.flush(); s.kind = "N"
        elif t in ("em", "u"):
            i = min(s.em.pop() if s.em else 0, len(s.cur)); x = "".join(s.cur[i:]); y = x.strip()       # 斜体的下划线贴着字，空格放外面
            s.cur[i:] = [x[:len(x) - len(x.lstrip())], f"_{y}_", x[len(x.rstrip()):]] if y else [x]
        elif t == "sup": s.cur.append("}")
        elif t == "table": s.flush(); s.table -= 1
    def handle_data(s, d): s.cur.append(d)


def parse(t): b = Barlow(); b.feed(t); b.flush(); return b.out


def join(a, b):
    """跨页的段接回去；行末断词去掉连字符。"""
    return (a[:-1] + b if re.search(r"[a-z]-$", a) else a + " " + b).replace("_ _", " ")


def barlow_pages(bl, first, last):
    """→ [[起始页, 种类, 文字]]，脚注 {(页, 号): 文字}；正文里的脚注号写成 {^页.号}"""
    P, N, pg, broke = [], {}, first, False
    for k, t in bl:
        m = re.match(r"\[page\] (\d+)", t)
        if m:
            pg = int(m[1]); broke = True
            if pg > last: break
            continue
        if re.match(r"\[page|T\.A\.C\.D|_+$|\.\.\.$", t): continue
        if k == "X": continue          # Darwin Online 自己加的注
        if k == "n":
            m = re.match(r"\{\^(\d+) ?\}\s*(.*)", t)
            if m: N[(pg, m[1])] = m[2]
            continue
        if k in "CR":
            if not re.search(r"daguerrotype|silhouette|^Charles Darwin aged", t): P.append([pg, k, t])
            continue
        t = MARK.sub(lambda m: "{^%d.%s}" % (pg, m[0][2:-1].strip()), t)
        if broke and P and P[-1][1] == "N" and k == "N" and pg not in NOJOIN: P[-1][2] = join(P[-1][2], t)
        else: P.append([pg, k, t])
        broke = False
    return P, N


# ---------- 古腾堡文本 ----------
def straight(t): return t.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"').replace("--", "—")


def parens(t):
    """最外层的圆括号 → [(起, 止)]"""
    out, d, a = [], 0, 0
    for i, c in enumerate(t):
        if c == "(":
            if not d: a = i
            d += 1
        elif c == ")" and d:
            d -= 1
            if not d: out.append((a, i + 1))
    return out


def isnote(s):
    """古腾堡本把 1887 年的脚注塞进正文的圆括号里：大写、引号或数字开头，句号收尾"""
    return bool(re.match(r"""\([A-Z'"0-9]""", s) and re.search(r"""\.["']?\)$""", s)) and s not in ("(JANUARY 29, 1839.)",)


def nocaps(t):
    """正文里全大写的词是斜体；人名、标题、缩写不动"""
    keep = "MS|MSS|DARWIN|II|III|IV|CHARLES|LYELL|HOOKER|TO"
    return re.sub(r"\b(?!(?:%s)\b)[A-Z]{2,}(?: (?!(?:%s)\b)[A-Z]{2,})*\b" % (keep, keep), lambda m: "_" + m[0].lower() + "_", t).replace("I'_ve_", "_I've_")


def ll_paras(a, z):
    """古腾堡 #2087 第 a–z 行 → [(行号, 段)]"""
    L, out, cur, at = rd("pg2087.txt").split("\n"), [], [], 0
    for n in range(a, z + 1):
        l = L[n - 1]
        if l.strip():
            if not cur: at = n
            cur.append(l.strip())
        elif cur: out.append((at, straight(" ".join(cur)))); cur = []
    if cur: out.append((at, straight(" ".join(cur))))
    return out


def pull(t, notes, tag):
    """把塞在正文里的脚注抽出来，原处留 {^号}"""
    for a, z in reversed(parens(t)):
        if isnote(t[a:z]):
            n = f"{tag}{len(notes) + 1}"; notes[n] = t[a + 1:z - 1]
            t = t[:a].rstrip() + "{^" + n + "}" + t[z:]
    return t


# ---------- 对两版 ----------
def toks(t):
    """→ [(归一的词, 起, 止)]，标点、大小写、拼写的小差别不算"""
    out = []
    for m in re.finditer(r"£?[A-Za-zÀ-ÿœŒæÆ0-9,]*[A-Za-zÀ-ÿœŒæÆ0-9](?:['’][A-Za-z]+)?|&c?", MARK.sub(lambda m: " " * len(m[0]), t)):
        w = m[0].lower().replace("’", "'").replace(",", "")
        w = w.replace("æ", "ae").replace("œ", "oe").replace("ö", "o").replace("ä", "a").replace("ü", "u")
        w = {"&": "and", "&c": "etc"}.get(w, w)
        if w.startswith("£"): out += [(w[1:], m.start(), m.end()), ("pounds", m.start(), m.end())]
        else: out.append((w, m.start(), m.end()))
    return out


def align(a, b, N=6):
    """a[i] 对到 b[m[i]]，对不上的是 -1。先用两边都只出现一次的六词串定锚，锚之间再用 difflib"""
    def ix(s):
        d = {}
        for i in range(len(s) - N + 1): d.setdefault(tuple(s[i:i + N]), []).append(i)
        return d
    da, db = ix(a), ix(b)
    an = [(v[0], db[g][0]) for g, v in da.items() if len(v) == 1 and len(db.get(g, ())) == 1]; an.sort()
    tails, idx, prev = [], [], [None] * len(an)
    for n, (_, j) in enumerate(an):
        k = bisect.bisect_left(tails, j)
        if k == len(tails): tails.append(j); idx.append(n)
        else: tails[k] = j; idx[k] = n
        prev[n] = idx[k - 1] if k else None
    m, n = [-1] * len(a), idx[-1] if idx else None
    while n is not None:
        for o in range(N): m[an[n][0] + o] = an[n][1] + o
        n = prev[n]
    i = 0
    while i < len(a):
        if m[i] >= 0: i += 1; continue
        e = i
        while e < len(a) and m[e] < 0: e += 1
        ja, jb = m[i - 1] + 1 if i else 0, m[e] if e < len(a) else len(b)
        for x, y, n in difflib.SequenceMatcher(None, a[i:e], b[ja:jb], autojunk=False).get_matching_blocks():
            if n >= 2 or (n == 1 and e - i < 8):
                for o in range(n): m[i + x + o] = ja + y + o
        i = e
    return m


# 词数不到 4、但改了意思或隐去了人名的，也记（在哪一页、1958 年版的几个词）
SHORT = {(2, "Mr. Pemberton"), (2, "Piggott"), (2, "Major B"), (2, "Sherburn"), (2, "The Earl of"), (5, "illegitimate"), (3, "Thomson's Seasons"),
         (8, "Effie"), (6, "facile Princeps Botanicorum"), (3, "Caroline"), (9, "1847")}


REL = []        # 宗教信仰一节从 06 页第几个自然段开始


def tsv(f, n):
    f = os.path.join(ROOT, "tools", f)
    rows = [l.split("\t") for l in open(f, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")] if os.path.exists(f) else []
    for r in rows:
        if len(r) != n: die(f"{f}：这一行不是 {n} 栏：{r}")
    return rows


def load():
    """→ P {段的编号: 文字}，REF {段的编号: 位置}，NOTE {脚注号: (谁的, 文字)}，HEAD [(段的编号, 标题, 谁起的)]，COL"""
    P, REF, NOTE, HEAD, COL = {}, {}, {}, [], []
    cnt = {}
    def add(pg, t, ref):
        cnt[pg] = cnt.get(pg, 0) + 1; k = f"C{pg}.{cnt[pg]}"; P[k] = t; REF[k] = ref; return k
    # 01–11
    h = rd("f1497.html"); i = h.rindex("<p", 0, h.index("[page] 21</a>"))
    bl, N = barlow_pages(parse(h[i:h.index("[page 146]")]), 21, 145)
    add(1, ">> May 31st, 1876 / _Recollections of the Development of my mind and character_", "1958 年版第 21 页")
    pg, head, tail = 1, None, []
    for b, k, t in bl:
        if b == 21 and k == "C": continue
        if k in "CR":
            if b >= 145: tail.append(t.strip("_").replace("_", "").strip())
            else: head = t.strip("_").strip()
            continue
        for a, z in CAPS.items():
            if t.startswith(a): t = z + t[len(a):]; raw = a; break
        else: raw = ""
        if pg < 11 and (raw + t[len(raw):]).startswith(START[pg + 1]): pg += 1
        t = t.replace("interest in the work.{^47.1}", "interest in the work.{^47.2}")       # 底本的脚注号印错
        t = t.replace('"poco curante,"{^46.1}', '"poco curante,"')      # Darwin Online 加的注
        key = add(pg, t, f"1958 年版第 {b} 页")
        if head: HEAD.append((key, head, "手稿")); head = None
    if pg != 11: die(f"切页只切到 {pg}")
    add(11, ">> August 3rd 1876 / This sketch of my life was begun about May 28th. at Hopedene, and since then I have written for nearly an hour on most afternoons.", "1958 年版第 145 页")
    if len(tail) != 2 or "Hopedene" not in tail[1]: die(f"文末的落款不对：{tail}")
    for (b, n), t in N.items():
        m = re.match(r"(.*?)[\s—]*F\. ?D\b\.?", t)
        if m: NOTE[f"{b}.{n}"] = ("弗朗西斯", m[1].strip())
    emma = re.search(r'She writes:—"(.*?E\. D\.)"', N[(87, "1")]); own = re.search(r'"(Written in 1879.*?1881\.)"', N[(95, "1")])
    NOTE["87.1"] = ("艾玛的批注，1882 年 10 月", emma[1] + " 〔批在 have never since doubted… 到 damnable doctrine 这几句旁边〕")
    NOTE["sw"] = ("弗朗西斯", "Swaffham Bulbeck.")          # 1887 年版在正文里加的方括号，fixes.tsv 把它换成脚注号
    NOTE["95.1"] = ("达尔文手稿旁注", own[1])
    nb = [t for k, t in parse(h[h.index("[page] 93 THE"):h.index("[page] 95 THE")]) if k == "n"]
    a = next(n for n, t in enumerate(nb) if t.startswith('"Emma Darwin to her son')); z = next(n for n, t in enumerate(nb) if re.match(r'E\. D\."', t))
    let = join(" ¶ ".join(nb[a + 1:a + 4]), " ¶ ".join(nb[a + 4:z + 1])).rstrip('"')
    NOTE["93.2"] = ("艾玛 1885 年给弗朗西斯的信，要他删掉这一句", let)
    # 12
    i = h.index("NOTE THREE</p>"); T = [t for k, t in parse(h[i:h.index("The second paper is headed")]) if k == "T"]
    cells = [[c.strip() for c in t.split("¦")][1:] for t in T]      # 表一：Work finished 两栏＋第一页；表二：续
    col = lambda a, b: re.sub(r"( /)+ ", " / ", re.sub(r"\s*—\s*", "—", join(re.sub(r"[ /]+$", "", a), b))).strip(" /").replace("/ —", "/ ")
    ref = "1958 年版第 231–232 页（CUL-DAR210.8.1）"
    L = [">> " + cells[0][0] + " / " + col(cells[0][3], cells[1][0]), ">> " + cells[0][2] + " / " + col(cells[0][5], cells[1][2])]
    COL += [(add(12, L[0], ref), "左", "A"), (add(12, L[1], ref), "右", "A")]
    HEAD.append(("C12.1", "第一张笔记：Work finished", "本站"))
    d = rd("dar210.html"); d = d[d.index("<table"):d.index("</div>", d.index("many a happy slave"))]
    d = re.sub(r"<strike >.*?</strike>", "", d, flags=re.S); d = re.sub(r'<span  class="doubleunderline">(.*?)</span>', r"<em>\1</em>", d)
    d = re.sub(r"<p ?><span  class=\"ednote\">.*?</p>", "", d, flags=re.S)
    dash = lambda s: re.sub(r"—(?:—)+", "—", re.sub(r"\s*—\s*", "—", re.sub(r"\s+", " ", s))).replace("_._", ".").replace("' '", "").replace("  ", " ")
    td = [" / ".join(dash(t) for _, t in parse(x) if t.strip()) for x in re.findall(r"<td [^>]*>(.*?)</td>", d, flags=re.S)]
    if len(td) != 5: die(f"dar210 的表有 {len(td)} 格")
    ref = "CUL-DAR210.8.2 第 1 面"; no = lambda s: s.replace("_", "")
    HEAD.append((add(12, ">> " + td[1], ref), "第二张笔记：This is the question", "本站"))
    COL += [(add(12, f">> {no(td[0])} / {td[3]}", ref), "左", "B"), (add(12, f">> {no(td[2])} / {td[4]}", ref), "右", "B")]
    back = [dash(t) for k, t in parse(d[d.index("</table>") + 8:]) if t.strip("\xa0 ") and not re.match(r"\[2\]$", t)]
    ref = "CUL-DAR210.8.2 第 2 面"
    HEAD.append((add(12, f">> {back[0].strip()} / {back[1].strip()}", ref), "第二张笔记的背面", "本站"))
    for t in back[2:]: add(12, t, ref)
    # 13–16
    G = {}; pg = 12
    for ln, t in ll_paras(3016, 4680):
        if t.startswith("LETTERS"): break
        if pg < 16 and t.startswith(LLSTART[pg + 1]): pg += 1
        add(pg, nocaps(pull(t, G, "g")), f"古腾堡 #2087 第 {ln} 行")
    if pg != 16: die(f"第 III 章只切到 {pg}")
    HEAD.append(("C13.1", "Reminiscences of My Father's Everyday Life", "弗朗西斯"))
    # 17
    a = rd("pg2087.txt").split("\n"); ps = ll_paras(16031, next(n for n, l in enumerate(a, 1) if l.startswith("[The following letter is that already")) - 1)
    s = next(n for n, l in enumerate(a, 1) if l.startswith("[The joint paper of Mr. Wallace")); e = next(n for n, l in enumerate(a, 1) if n > s and l.startswith("[The following letter refers to the proof-sheets"))
    ps += ll_paras(s, e - 1)
    hello, last, com = "", None, False
    for ln, t in ps:
        if t == "LETTERS.": continue
        t = pull(t, G, "g"); m = re.match(r"(CHARLES DARWIN TO (?:C\. LYELL|J\.D\. HOOKER)\.) (.*)$", t); ref = f"古腾堡 #2087 第 {ln} 行"
        if m: last = add(17, f">> {m[1]} / {m[2]}", ref); continue
        if re.fullmatch(r"My dear \w+,", t): hello = ">> " + t + "\n"; continue
        if re.search(r"DARWIN\.$", t) and words(t) < 12: P[last] += "\n>> " + t; continue
        if t.startswith("["): com = True; t = t[1:]
        end = com and t.endswith("]")
        last = add(17, hello + nocaps(t[:-1] if end else t), ref + ("（弗朗西斯的按语）" if com else "")); hello = ""
        if end: com = False
    HEAD.append(("C17.1", "The Writing of the 'Origin of Species'", "弗朗西斯"))
    for n, t in list(G.items()): NOTE[n] = ("弗朗西斯", re.sub(r"[\s—]*F\.D\.$", "", t))
    # 18
    b = h[h.rindex("<p", 0, h.index("LETTER ONE</p>")):h.index("These letters are printed in")]; pp = 235
    bl, _ = barlow_pages(parse(b), 235, 238)
    for b, k, t in bl:
        m = re.match(r"LETTER (ONE|TWO)$", t)
        if m: HEAD.append((f"C18.{cnt.get(18, 0) + 1}", f"Letter {m[1].title()}", "1958 年版")); continue
        add(18, MARK.sub("", t), f"1958 年版第 {b} 页")
    return P, REF, NOTE, HEAD, COL


def compare(P, NOTE):
    """自传 01–11 和 1887 年版对：返回 (删节 [(段, 起, 止, 类, 1887 年的样子)]，把 1887 年多出来的脚注补进 NOTE 和 P)"""
    p10 = straight(rd("pg2010.txt")); intro = flat(p10[p10.index("[My father's autobiographical"):p10.index("A German Editor")])
    p10 = p10[p10.index("A German Editor"):p10.index("*** END OF")]
    ll = straight(rd("pg2087.txt"))
    def sec(a, z): i = ll.index(a); return ll[i:ll.index(z, i)]
    ref = {"m": p10, "f": sec('"I may here add a few pages', "Dr. Darwin had six children") + sec('"My brother Erasmus possessed', "Erasmus Darwin's name, though"),
           "r": sec('"During these two years (October', "[The following letters repeat")}
    keys = [k for k in P if int(k[1:].split(".")[0]) <= 11]; reg, r = {}, "m"
    for k in keys:
        if k.startswith("C2."): r = "f"
        elif P[k].startswith("During these two years{^85"): r = "r"
        elif k in ("C3.1", "C7.1"): r = "m"
        reg[k] = r
    cuts, seen, extra = [], [], []
    for r in "mfr":
        T = flat(ref[r]); b = toks(T); A = [(k,) + x for k in keys if reg[k] == r for x in toks(P[k])]
        a = [x[1] for x in A]; m = align(a, [x[0] for x in b]); back = {j: i for i, j in enumerate(m) if j >= 0}
        # 对不上的一段一段
        i = 0
        while i < len(a):
            if m[i] >= 0: i += 1; continue
            e = i
            while e < len(a) and m[e] < 0: e += 1
            ja, jb = m[i - 1] + 1 if i else 0, m[e] if e < len(a) else len(b)
            new = T[b[ja][1]:b[jb - 1][2]] if jb > ja else ""
            q = i
            while q < e:
                k = A[q][0]; w = q
                while w < e and A[w][0] == k: w += 1
                cuts.append((k, A[q][2], A[w - 1][3], w - q, new, r)); q = w
            i = e
        # 1887 年的脚注
        for x, y in parens(T):
            s = T[x:y]
            if not isnote(s): continue
            tj = [j for j, t in enumerate(b) if t[2] <= x]; j = tj[-1]
            while j >= 0 and j not in back: j -= 1
            extra.append((A[back[j]][0], A[back[j]][3], re.sub(r"[\s—]*F\.D\.\)$|\)$", "", s[1:])))
    norm = lambda s: " ".join(x[0].strip("'") for x in toks(s))
    def same(x, t):         # 两版的同一条注：长的看有没有八个词连着一样，短的（文献出处）看年份和大半的词
        r = difflib.SequenceMatcher(None, x, t, autojunk=False)
        if len(x) >= 12: return r.find_longest_match(0, len(x), 0, len(t)).size >= 8
        yr = lambda s: [w for w in s if re.fullmatch(r"1[78]\d\d", w)][:1]
        return yr(x) == yr(t) and r.ratio() > .5
    old = {n: norm(t) for n, (w, t) in NOTE.items() if w == "弗朗西斯" and n[0] != "g"}
    put = {}
    for n, (k, at, s) in enumerate(extra):
        x = norm(s); hit = [o for o, t in old.items() if same(x.split(), t.split())]
        if hit: seen += hit; continue
        # 1958 年版在同一处的旧注号留着也没有字；直接加新号
        NOTE[f"x{n}"] = ("弗朗西斯", s); put.setdefault(k, []).append((at, f"x{n}"))
    for n, (w, t) in NOTE.items():
        if t.startswith("'") and t.count("'") == 1: NOTE[n] = (w, t[1:])        # 底本漏印了另一半引号
    NOTE["intro"] = ("弗朗西斯，1887 年放在自传前面的按语", re.sub(r"[\s—]*F\.D\.\]$", "", intro[1:]))
    return cuts, put


def main():
    os.makedirs(OUT, exist_ok=True); P, REF, NOTE, HEAD, COL = load()
    for k, old, new in tsv("fixes.tsv", 3):
        if P[k].count(old) != 1: die(f"fixes.tsv {k}：「{old}」出现 {P[k].count(old)} 次")
        P[k] = P[k].replace(old, new)
    cuts, put = compare(P, NOTE)
    open(os.path.join(OUT, "para.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{k}] {words(v)} 词\n{v}" for k, v in P.items()) + "\n")
    cutp = {}
    for k, s in tsv("splits.tsv", 2): cutp.setdefault(k, []).append(s)
    rows, secmap, first, notes, used, tot, mx = [], {}, {}, {}, set(), 0, 0
    for pg in range(1, 19):
        n, out = 0, []
        for k in [k for k in P if k.startswith(f"C{pg}.")]:
            x, pos = P[k], [0]
            for s in cutp.pop(k, []):
                if x.count(s) != 1: die(f"splits {k}：「{s}」出现 {x.count(s)} 次")
                q = x.index(s)
                if q <= pos[-1]: die(f"splits {k}：「{s}」没有往后走")
                if x[q - 1] not in " \n—": die(f"splits {k}：「{s}」不在一句的开头")
                pos.append(q)
            first[k] = n + 1
            for a, z in zip(pos, pos[1:] + [len(x)]):
                n += 1; secmap.setdefault(k, []).append((a, z, n)); raw = x[a:z]
                nn = [(m.start() + a, m[0][2:-1]) for m in MARK.finditer(raw)] + [(at, i) for at, i in put.get(k, []) if a < at <= z]
                if pg == 1 and n == 2: nn.append((-1, "intro"))
                for _, i in sorted(nn):
                    if i in NOTE: notes.setdefault(pg, []).append(f"[{pg}.{n}] 〔{NOTE[i][0]}〕 {NOTE[i][1]}\n"); used.add(i)
                y = re.sub(r" +([,.;:])", r"\1", re.sub(r"  +", " ", MARK.sub("", raw))).strip(); w = words(y); tot += w; mx = max(mx, w)
                if "{^" in y or "[page" in y or "N. B." in y: die(f"{pg}.{n} 有残留的记号")
                out.append(f"[{pg}.{n}]\n{y}")
                rows.append((pg, f"{pg}.{n}", w, " ".join(y.replace(">> ", "").split()[:6]), REF[k] + (f"（{len(secmap[k])}）" if len(pos) > 1 else "")))
        open(os.path.join(OUT, f"{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(out) + "\n")
        open(os.path.join(OUT, f"notes-{pg:02}.txt"), "w", encoding="utf-8").write("".join(notes.get(pg, [])))
        if VERBOSE: print(f"{pg:02} {TITLE[pg]}：{n} 段 {sum(r[2] for r in rows if r[0] == pg)} 词，最长 {max(r[2] for r in rows if r[0] == pg)}，注 {len(notes.get(pg, []))}")
    if cutp: die(f"splits 里有不认识的段：{list(cutp)}")
    if set(NOTE) - used: die(f"有注没落到段里：{sorted(set(NOTE) - used)}")
    W = lambda f, h, r: open(os.path.join(OUT, f), "w", encoding="utf-8").write(h + "\n" + "".join("\t".join(map(str, x)) + "\n" for x in r))
    W("index.tsv", "page\tsec\twords\tfirst6\tref", rows)
    W("heads.tsv", "page\tbefore\ttitle\tby", [(k[1:].split(".")[0], f"{k[1:].split('.')[0]}.{first[k]}", t, by) for k, t, by in HEAD])
    W("cols.tsv", "page\tsec\tside\tpair", [(12, f"12.{first[k]}", a, b) for k, a, b in COL])
    REL.append(next(int(k.split(".")[1]) for k in P if P[k].startswith("During these two years{^85")))
    om = omit(P, cuts, secmap)
    W("omit.tsv", "page\tsec\tkind\twhole\twords\tstart\tend\tnote", om)
    print(f"共 {len(rows)} 段 {tot} 词，最长一段 {mx} 词；注 {len(used)} 条，1887 年的改动 {len(om)} 条")


# 从自传正文里拿走、另放在《生平与书信》别处的几句（页、开头、结尾、去了哪里）；整段挪到第 I、VIII 章的不列在这里
MOVED = [(7, "When you were very young", "such days can never return.", "1887 年引在第 1 卷第 III 章（本站 14 页）"),
         (8, "I have known hardly any man", "more lovable than Hooker.", "1887 年引在第 1 卷第 III 章（本站 15 页）"),
         (6, "As for myself I believe", "good to my fellow creatures.", "1887 年放在第 2 卷正文末尾，作全书的收束")]


def omit(P, cuts, secmap):
    """→ [(页, 段号, 类, 整段/段内, 词数, 开头几个词, 末尾几个词, 说明)]"""
    p10 = " ".join(x[0] for x in toks(straight(rd("pg2010.txt")))); rows = []
    dest = {"f": "挪到第 1 卷第 I 章《达尔文一家》", "r": "挪到第 1 卷第 VIII 章《宗教》"}
    done = {}                       # 每段一共删了多少词，用来看整段是不是都没了
    def put(k, s, e, kind, note, least=1):
        for a, z, n in secmap[k]:
            x, y = max(a, s), min(e, z); t = MARK.sub("", P[k][x:y]).strip()
            if y <= x or len(toks(t)) < least: continue
            pg = k[1:].split(".")[0]; ws = t.replace(">> ", "").split(); w = words(t)
            whole = w >= words(P[k][a:z]) - 2; done[(k, n)] = done.get((k, n), 0) + (w if kind != "改" else 0)
            rows.append((int(pg), f"{pg}.{n}", kind, "整段" if whole else "段内", w, " ".join(ws[:6]), " ".join(ws[-5:]), note, x))
    for k, s, e, w, new, r in cuts:
        x = P[k]; pg = int(k[1:].split(".")[0]); old = x[s:e]
        if k == "C1.1" or x.startswith(">> August 3rd"): put(k, 0, len(x), "挪", "1887 年放进开头的按语里"); continue
        short = any(p == pg and a in old.replace("_", "") for p, a in SHORT)
        if w < 4 and not short: continue
        while e < len(x) and x[e] in ".,;:?!)\"'_": e += 1
        if w > 8:       # 两头带上的半句零头（连接词之类）去掉，对齐到句子
            m = [i.end() for i in re.finditer(r"[.?!][\"'_)]*(?:\{\^[^}]*\})?(?= |$)", x[s:e])]
            if m and len(x[s + m[-1]:e].split()) <= 4 and e < len(x) - 2: e = s + m[-1]
        if new.isupper() or new.startswith("FROM MY MARRIAGE"): new = ""
        ws = [t[0] for t in toks(x[s:e])]; six = [" ".join(ws[i:i + 6]) for i in range(len(ws) - 5)]
        if pg == 1 and len(six) > 20 and sum(q in p10 for q in six) > .8 * len(six):
            put(k, s, e, "序", "1887 年没删，放到了虐待小狗那一段后面"); continue
        mv = [(x.index(a), x.index(b, x.index(a)) + len(b), d) for p, a, b, d in MOVED if p == pg and a in x[s:e + 1]]
        note = f"1887 年作：{new}" if new and len(new) < 160 and (w <= 20 or len(new.split()) > 2) else ""
        if w < 4: put(k, s, e, "改", note or "1887 年没有这几个词"); continue
        if s <= 3: s = 0                # 段首的冠词碰巧对上了
        for a, b, d in mv: put(k, s, a, "删", note, 3); put(k, a, b, "挪", d); s = b
        if e > s: put(k, s, e, "删", note, 2)
    for k in P:
        pg = int(k[1:].split(".")[0]); r = "f" if pg == 2 else "r" if pg == 6 and REL[0] <= int(k.split(".")[1]) else None
        if r:
            for a, z, n in secmap[k]:
                if done.get((k, n), 0) < words(P[k][a:z]) - 2: rows.append((pg, f"{pg}.{n}", "挪", "整段", words(P[k][a:z]), " ".join(MARK.sub("", P[k][a:z]).split()[:6]), " ".join(MARK.sub("", P[k][a:z]).split()[-5:]), dest[r], -1))
    rows = sorted(set(rows), key=lambda q: (q[0], int(q[1].split(".")[1]), q[8])); out = []
    for q in rows:                  # 同一段里同一个词改了几处，只记一条
        if not (q[2] == "改" and out and any(o[:3] == q[:3] and o[5].strip(",.") == q[5].strip(",.") for o in out)): out.append(q[:8])
    # 手改：diff 把句末和前文对上了，少算了两个词
    out = [q[:6] + ("not properly appreciate his conversation.",) + q[7:] if q[1] == "8.13" and q[6] == "I did not properly appreciate" else q for q in out]
    return out


if __name__ == "__main__":
    main()
