#!/usr/bin/env python3
"""从 Calibre 书库里的 epub（只读）提取文本到 source/text/。
  source/calibre/*.epub   Anna Katharina Schaffner, The Art of Self-Improvement: Ten Timeless Truths（Yale UP 2021；出版社原版 epub，OPS/*.htm）

产出：
  text/00p.txt         Preface（开头带全书题词 {E}），`# 00p Preface`。
  text/00.txt          Introduction。
  text/01–10.txt       一章一个文件：`# NN 章名`。
  text/11.txt          Conclusion。
  每行一段，行首 [段号]（每个文件连续编号）。原书章内没有小标题，只有空行分隔（linespace），提取成单独一行 `---`；
  本站分节以它为界，长的再按段号拆。
  text/notes.txt       书后注：`## 00p` 这样按文件分组，一行一条 `[n] 注文`。原书注几乎都是出处（书名、页码），偶有补充说明。
  text/index.tsv       文件、段数、词数（不含注号）、章名。
  text/pages.tsv       文件、段号、印本页码（这一段开头所在的页；epub 里的 <a id="pNN"/>）。页面不写页码，只供主编对照。

段落标记：{Q} 缩进的引文段（原书 ex / ext / exb / ex_alone，一段一行）；{E} 题词。*词* 是原书的斜体。
注号写成 [^n]，紧跟在原书注号的位置；`.loc` 和引文里不要带它（Kindle 上是上标）。
章首的首字下沉和小型大写原样拼回（GENUINE SELF-KNOWLEDGE HAS），Kindle 搜索不分大小写。"""
import glob, html, os, re, sys, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "source/text")
e = glob.glob(os.path.join(ROOT, "source/calibre/*.epub"))
if len(e) != 1: sys.exit(f"source/calibre/ 里要正好一个 epub，现在是 {e}")
Z = zipfile.ZipFile(e[0])
read = lambda n: Z.read("OPS/" + n).decode("utf8")
PAGE = re.compile(r'<a id="p([0-9IVXLC]+)"\s*/>')


def text(inner):
    s = re.sub(r"<br[^>]*>", " ", inner)
    s = re.sub(r'<sup><a href="notes\.htm#en[^"]*"[^>]*>(\d+)</a></sup>', r"[^\1]", s)
    if "<sup" in s: sys.exit("有不是注号的上标：" + s[:200])
    s = re.sub(r"<sub[^>]*>(.*?)</sub>", r"_\1", s, flags=re.S)
    s = s.replace("*", "\0")  # 原书里本来就有的星号（第 3 章书名 F**k It），先藏起来
    s = re.sub(r"<i>([\s.,;:!?’”)]*)</i>", r"\1", s)  # 只框住标点的斜体不要
    s = re.sub(r"</?i>", "*", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    s = s.replace("**", "").replace("\0", "*")  # 相邻斜体合并
    return re.sub(r"\s+", " ", s).strip()


FILES = [("00p", "preface.htm"), ("00", "introduction.htm")] + [(f"{i:02d}", f"chapter_{i:02d}.htm") for i in range(1, 11)] + [("11", "conclusion.htm")]
NOTE_KEY = {"P": "00p", "I": "00", "C": "11"}
QUOTE = {"ex", "ext", "exb", "ex_alone"}
BODY = {"txt", "ftxt", "cotx", "linespace"}
os.makedirs(OUT, exist_ok=True)
rows, prow, page = [], [], "?"
for key, fn in FILES:
    src = read(fn)
    title = None
    out, k, words = [], 0, 0
    if key == "00p":
        ep = [text(m) for m in re.findall(r"<p[^>]*>(.*?)</p>", read("epigraph.htm"), re.S)]
        out += ["{E} " + s for s in ep if s]
    for m in re.finditer(r'<p class="([^"]+)"[^>]*>(.*?)</p>', src, re.S):
        cls, inner = m.group(1), m.group(2)
        lead = re.match(r"(\s*<a id=\"p[^\"]+\"\s*/>)+", inner)
        if lead: page = PAGE.findall(lead.group(0))[-1]
        start_page = page
        for p in PAGE.findall(inner): page = p
        s = text(inner)
        if cls in ("cn",): continue
        if cls in ("ct", "ct-", "prect"): title = s; continue
        if not s: continue
        if cls not in BODY | QUOTE: sys.exit(f"{fn}: 没见过的段落类 {cls}：{s[:80]}")
        if cls == "linespace": out.append("---")
        k += 1
        out.append(f"[{k}] {'{Q} ' if cls in QUOTE else ''}{s}")
        prow.append(f"{key}\t{k}\t{start_page}")
        words += len(re.sub(r"\[\^\d+\]", "", s).split())
    out.insert(0, f"# {key} {title}")
    open(os.path.join(OUT, f"{key}.txt"), "w").write("\n".join(out) + "\n")
    rows.append(f"{key}\t{k}\t{words}\t{title}")
open(os.path.join(OUT, "index.tsv"), "w").write("文件\t段\t词\t章名\n" + "\n".join(rows) + "\n")
open(os.path.join(OUT, "pages.tsv"), "w").write("文件\t段\t页\n" + "\n".join(prow) + "\n")

# 书后注
src = read("notes.htm")
notes, cur, n = ["# Notes"], None, 0
for m in re.finditer(r'<p class="endnote">(?:<a id="p[^"]+"\s*/>)*<a href="[^"]*" id="en([^_]+)_(\d+)"><span class="noteblock">[^<]*</span></a>(.*?)</p>', src, re.S):
    g = m.group(1)
    g = NOTE_KEY.get(g, f"{int(g):02d}" if g.isdigit() else g)
    if g != cur: notes.append(f"## {g}"); cur = g
    notes.append(f"[{m.group(2)}] {text(m.group(3))}"); n += 1
open(os.path.join(OUT, "notes.txt"), "w").write("\n".join(notes) + "\n")

# 自查：正文里的注号和书后注一一对应
refs = sum(len(re.findall(r"\[\^\d+\]", open(os.path.join(OUT, f"{k}.txt")).read())) for k, _ in FILES)
if refs != n: sys.exit(f"正文注号 {refs} 个，书后注 {n} 条，对不上")
print(f"提取 {len(rows)} 份正文、{sum(int(r.split(chr(9))[2]) for r in rows)} 词、注 {n} 条 → source/text/")
