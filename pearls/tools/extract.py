#!/usr/bin/env python3
"""从两份 epub（只读）提取文本到 source/text/。跑法：python3 -I tools/extract.py
  source/calibre/*.epub      Programming Pearls, 2nd ed.（英文）
  source/zh/编程珠玑.epub     《编程珠玑（第2版·修订版）》黄倩、钱丽艳 译（校对过的电子版，用户读的是这份）

产出（英文在 text/，译本在 text/zh/，文件名、节号一一对应）：
  01–15.txt  十五章。`## §k 标题`，k 就是原书节号的后半（§2 = 1.2 节）；§0 是章首。
  00.txt     §1 前言，§2–§4 三个部分的引言。
  16.txt     §1 第 1 版跋，§2 第 2 版跋。
  17.txt     附录：§1–§5 = 附录 1–5（译本 A–E）。
  18.txt     习题提示：§k = 第 k 章。    19.txt  习题答案：§k = 第 k 章。
  index.tsv  一节一行。    img/、zh/img/  两边的图（只给作者看，不上页面）。
  ../code_diff.txt  英文代码里照译本改过的字符，和两边仍不同的代码块。

标记：英文每段行首 [段号]（每个文件连续编号）；*斜体*；^{上标} _{下标}；{图：文件名}；{脚注}；{T} 表格一行，格子用 | 隔开。
  代码块用 ``` 围住，缩进照原样。译本 `行内代码`；公式是 LaTeX，复杂的用 $…$；译本的注在文件末尾 `## 译者注`，正文里是 {注K}。
英文 epub 的代码把 l 和 1、O 和 0 认混了很多（heap(l,n) 应是 heap(1,n)）。只差这几个字符的代码块，按译本（已对过纸书）改正；
正文里的没改。"""
import glob, html, os, re, sys, zipfile, difflib
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC, OUT = os.path.join(ROOT, "source"), os.path.join(ROOT, "source/text")
one = lambda p: (lambda g: zipfile.ZipFile(g[0]) if len(g) == 1 else sys.exit(f"{p} 要正好一个，现在是 {g}"))(glob.glob(p))
E, Z = one(f"{SRC}/calibre/*.epub"), one(f"{SRC}/zh/*.epub")
BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "li", "blockquote", "figure", "figcaption", "section", "ul", "ol", "hr", "table"}


class P(HTMLParser):
    """拆成块：(类型, 文字)。类型：h1 h2 h3 p code img fn tr"""
    def __init__(self, zh):
        super().__init__(convert_charrefs=True)
        self.zh, self.out, self.buf, self.kind, self.cls = zh, [], [], "p", ""
        self.math = self.ann = self.skip = self.row = 0; self.tex = ""; self.infn = 0
    def flush(self):
        s = "".join(self.buf); self.buf = []
        if self.kind == "code":
            s = s.replace("\xa0", " ").strip("\n"); s = "\n".join(l.rstrip() for l in s.split("\n"))
        else:
            s = re.sub(r"\s+", " ", s).strip(); s = re.sub(r"\*\*|\* \*", "", s)
        if s and not (self.cls == "codelink"): self.out.append(("fn" if self.infn or self.cls == "footnote" else self.kind, s))
        self.kind, self.cls = "p", ""
    def handle_starttag(self, t, a):
        a = dict(a); c = a.get("class") or ""
        if self.math:
            if t == "annotation": self.ann = 1; self.tex = ""
            return
        if t == "math": self.math = 1; return
        if t == "br": self.buf.append("\n" if self.kind == "code" else " "); return
        if t == "img": self.flush(); self.out.append(("img", "{图：" + os.path.basename(a.get("src", "")) + "}")); return
        if t == "tr": self.flush(); self.row = 1; self.kind = "tr"; self.buf = ["{T} "]; self.n = 0; return
        if t in ("td", "th"):
            if self.n: self.buf.append(" | ")
            self.n += 1; return
        if t == "pre" or t == "p" and c.startswith("pre"): self.flush(); self.kind = "code"; return
        if t == "section" and "footnotes" in c: self.flush(); self.infn = 1; return
        if t in BLOCK and not self.row:
            self.flush(); self.cls = c
            if t in ("h1", "h2", "h3"): self.kind = t
            return
        if t == "a" and "fn-back" in c: self.skip = 1
        if self.kind == "code": return
        if t in ("em", "i"): self.buf.append("*")
        elif t == "sup": self.buf.append("{注" if "fn-ref" in c else "^{")
        elif t == "sub": self.buf.append("_{")
        elif t == "code": self.buf.append("`")
    def handle_startendtag(self, t, a):
        if t in ("br", "img"): self.handle_starttag(t, a)
        elif t == "hr": self.flush()
    def handle_endtag(self, t):
        if self.math:
            if t == "annotation":
                self.ann = 0; x = re.sub(r"\s+", " ", self.tex).strip()
                self.buf.append(x if re.fullmatch(r"[\w\s+\-*/=<>()\[\].,|]+", x) and "_" not in x else f"${x}$")
            elif t == "math": self.math = 0
            return
        if t == "tr": self.flush(); self.row = 0; return
        if t == "a": self.skip = 0
        if t == "pre" or t in BLOCK and not self.row: self.flush(); return
        if t == "section": self.infn = 0
        if self.kind == "code": return
        if t in ("em", "i"):
            self.buf.append("*")
        elif t in ("sup", "sub"): self.buf.append("}")
        elif t == "code": self.buf.append("`")
    def handle_data(self, d):
        if self.ann: self.tex += d
        elif not self.math and not self.skip: self.buf.append(d.replace("<br>", " ") if self.row else d)


def blocks(z, name, zh):
    p = P(zh); s = z.read(name).decode("utf-8"); p.feed(s[s.find("<body"):]); p.flush()
    out = []
    for k, s in p.out:                                   # 英文偶有一段代码分成几个 p.pre：保持分开
        if k == "fn" and re.fullmatch("注释", s): continue
        out.append((k, s))
    return out


# 英文代码照译本改 l/1、O/0
CF = str.maketrans({"l": "1", "I": "1", "O": "0", "X": "x", "–": "-"})
key = lambda s: re.sub(r"\s+", "", s).translate(CF)
ZCODE, log = {}, []
def fix(code, where):
    z = ZCODE.get(key(code))
    if z is None:                                        # 译本改过几个字（或原书有误）：差得少就找最像的一块，只改 l/1、O/0
        log.append(("DIFF", where, code)); k = key(code)
        sm = max((difflib.SequenceMatcher(None, k, c, autojunk=False) for c in ZCODE if abs(len(c) - len(k)) < 20 and len(k) > 40),
                 key=lambda m: m.ratio(), default=None)
        if sm is None or sm.ratio() < .93: return code.replace("–", "-")
        zc, out = re.sub(r"\s+", "", ZCODE[sm.b]), list(code); at = [i for i, ch in enumerate(code) if not ch.isspace()]
        for i, j, n in sm.get_matching_blocks():
            for d in range(n): out[at[i + d]] = zc[j + d]
        return "".join(out).replace("–", "-")
    zc, i, out, n = re.sub(r"\s+", "", z), 0, [], 0
    for ch in code:
        if ch.isspace(): out.append(ch); continue
        if zc[i] != ch: n += ch != "–"
        out.append(zc[i]); i += 1
    if n: log.append(("FIX", where, f"{n} 处"))
    return "".join(out)


def secs(bl, mode, pre=0):
    """[(节号, 标题, [块])]。mode：ch 按 n.k 分；col 按「Column n / 第 n 章」分；one 整个一节（pre 是节号）"""
    S = [[pre, "", []]]
    for k, s in bl:
        if k in ("h1", "h2", "h3"):
            t = s.strip("* ")
            m = re.match(r"\d+\.(\d+)\s", t) if mode == "ch" else re.search(r"(?:Column|第)\s*(\d+)", t) if mode == "col" else None
            if m: S.append([int(m.group(1)), t, []]); continue
            if not S[-1][1] and not S[-1][2]: S[-1][1] = t; continue
            S[-1][2].append(("sub", t)); continue
        S[-1][2].append((k, s))
    return [s for s in S if s[2] and not (mode == "col" and s[0] == 0)]


ename = lambda b: f"OEBPS/{b}.html"
zname = lambda n: f"OEBPS/Text/ch{n:02d}.xhtml"
ZH = {1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 13, 7: 14, 8: 15, 9: 16, 10: 17, 11: 19, 12: 20, 13: 21, 14: 22, 15: 23}
PLAN = [("00", "one", ["pref01", "part01", "part02", "part03"], [5, 6, 12, 18])]
PLAN += [(f"{c:02d}", "ch", [f"ch{c:02d}"], [f]) for c, f in ZH.items()]
PLAN += [("16", "one", ["app01", "app02"], [24, 25]), ("17", "one", ["app03", "app04", "app05", "app06", "app07"], [26, 27, 28, 29, 30]),
         ("18", "col", ["app08"], [31]), ("19", "col", ["app09"], [32])]
for _, _, _, fs in PLAN:
    for f in fs:
        for k, s in blocks(Z, zname(f), True):
            if k == "code": ZCODE.setdefault(key(re.sub("[①-⑳]", "", s)), re.sub("[①-⑳]", "", s))

for d in ("img", "zh/img"): os.makedirs(f"{OUT}/{d}", exist_ok=True)
for z, d in ((E, "img"), (Z, "zh/img")):
    for n in z.namelist():
        if re.search(r"\.(jpe?g|png|gif)$", n, re.I): open(f"{OUT}/{d}/{os.path.basename(n)}", "wb").write(z.read(n))


def render(title, ss, zh, num):
    L, notes, n = [f"# {title}", ""], [], 0; rng = {}
    for k, t, bl in ss:
        L.append(f"## §{k} {t or ('（章首）' if zh else '(opening)')}"); a = n + 1
        for kd, s in bl:
            if kd == "sub": L.append("### " + s); continue
            if kd == "fn" and zh: notes.append(s); continue
            if kd == "code":
                L += ["```", s if zh else fix(s, f"{num} §{k}"), "```"]; continue
            if zh or kd in ("img", "tr"): L.append(s); continue
            n += 1; L.append(f"[{n}] " + ("{脚注} " if kd == "fn" else "") + s)
        rng[k] = f"{a}–{n}" if n >= a else ""
    if notes: L += ["", "## 译者注"] + notes
    return "\n".join(L) + "\n", rng


rows, bad = [], []
for num, mode, ef, zf in PLAN:
    es, zs = [], []
    for i, (a, b) in enumerate(zip(ef, zf), 1):
        es += secs(blocks(E, ename(a), False), mode, i if mode == "one" else 0)
        zs += secs(blocks(Z, zname(b), True), mode, i if mode == "one" else 0)
    if [s[0] for s in es] != [s[0] for s in zs]: bad.append((num, [s[0] for s in es], [s[0] for s in zs]))
    te, rng = render(es[0][1] if mode == "ch" else {"00": "Preface & Parts", "16": "Epilogs", "17": "Appendices", "18": "Hints", "19": "Solutions"}[num], es, False, num)
    tz, _ = render(zs[0][1] if mode == "ch" else {"00": "前言和各部分引言", "16": "跋", "17": "附录", "18": "部分习题提示", "19": "部分习题答案"}[num], zs, True, num)
    open(f"{OUT}/{num}.txt", "w", encoding="utf-8").write(te); open(f"{OUT}/zh/{num}.txt", "w", encoding="utf-8").write(tz)
    zd = {s[0]: s for s in zs}
    for k, t, bl in es:
        w = sum(len(s.split()) for kd, s in bl if kd in ("p", "fn")); z = zd.get(k, [0, "", []])
        cw = sum(s.count("\n") + 1 for kd, s in bl if kd == "code")
        f = lambda b: next((s for kd, s in b if kd == "p"), "")
        rows.append("\t".join([num, str(k), rng.get(k, ""), str(w), str(cw), t or "(opening)", z[1] or "（章首）", " ".join(f(bl).replace("*", "").split()[:6]),
                               str(sum(len(re.findall(r"[一-鿿]", s)) for kd, s in z[2] if kd in ("p", "tr"))), re.sub(r"[`*$]", "", f(z[2]))[:16]]))
open(f"{OUT}/index.tsv", "w", encoding="utf-8").write("章\t节\t段\t词\t代码行\t原书小标题\t译本小标题\ten\t字\tzs\n" + "\n".join(rows) + "\n")
with open(f"{SRC}/code_diff.txt", "w", encoding="utf-8") as f:
    f.write("# FIX：英文代码照译本改了 l/1、O/0 的块。DIFF：两边还有别的不同，英文照原样，用时看译本和纸书扫描。\n")
    for k, w, s in log: f.write(f"{k}\t{w}\t" + (s if k == "FIX" else "\n" + s + "\n") + "\n")
print(f"{len(PLAN)} 个文件，{len(rows)} 节；代码改正 {sum(l[0]=='FIX' for l in log)} 块，仍不同 {sum(l[0]=='DIFF' for l in log)} 块" + (f"；节对不上：{bad}" if bad else "；两边节号全对上"))
