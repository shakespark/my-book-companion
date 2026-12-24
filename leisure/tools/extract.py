"""从 Calibre 书库里的两份 epub（只读）提取文本到 source/text/。
  source/calibre/*.epub      Thorstein Veblen, The Theory of the Leisure Class（Oxford World's Classics，Martha Banta 编，2007）。
                             正文 1899 年，公版；牛津版的 Introduction、Note on the Text、Bibliography、Chronology、Explanatory Notes 有版权。
  source/calibre-zh/*.epub   《有闲阶级论》（凌复华、彭婧珞译，上海译文出版社 2019，简体，有译注）。读者主要读这个（2026-12-10 从人大 2017 本换过来）。
先把两份 epub 解到 source/epub/、source/epub-zh/（unzip）。

产出：
  text/00.txt        作者序（Preface）；text/01–14.txt  十四章。
  text/zh/00.txt、01–14.txt   译本，章号对应；text/zh/after.txt  译后记（译本独有，有版权）。
  text/oup/*.txt     牛津版编者的东西（导言、版本说明、书目、年表），只供主编和底稿代理查背景，有版权，不引不转述。
  text/index.tsv     一章一行：章、段数、词、原书章名、译本章名、字（译本字数）、译本段数、空行分隔处的段号。

格式：`# NN 章名`；原书章内没有小标题，整章是 `## §0 （开头）`，节由底稿按段号分。
  两边每行一段，行首 [段号]（每章连续编号）；译本的段号是对应的英文段号：译本把诗按行拆的已并回一段，
  并了两段英文的标 [k-m]（ZH_MERGE，06 有两处）。
  `> ` 是整段引文（原书 indent2，译本 yinwen）；{※} 是原书章中的空行分隔（epub 里分隔后一段是 noindent2，上方留空；12 章是居中的 *）。
  *词* 是斜体。<br> 换成空格。段首的大写首字（I<small>F</small>）还原成 If。
  {编注k} 是牛津版编者注的位置（原书没有这些注）；章末 `## 牛津版编者注（有版权，只供查背景）` 收 `[编注k] 词条: 注文`。
  {注k} 是译注的位置（译本每章从 (1) 编号），章末 `## 译注` 收 `[注k] 注文`。原书没有注。
  译本章中上方留空的段（bodyContent-1-top）前面标 {※}，和原书的空行对一下就知道两边分隔是否一致。
"""
import html, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")
EN = os.path.join(SRC, "epub", "ops", "xhtml")
ZH = os.path.join(SRC, "epub-zh", "OEBPS", "Text")
EN_FILES = {"00": "preface.html", **{f"{i:02d}": f"ch{i:02d}.html" for i in range(1, 15)}}
ZH_FILES = {"after": "part0018.xhtml", "00": "part0002.xhtml", **{f"{i:02d}": f"part{i + 3:04d}.xhtml" for i in range(1, 15)}}
OUP = {"introduction": "introduction.html", "note": "note.html", "bibliography": "bibliography.html", "chronology": "chronology.html"}


class Blocks(HTMLParser):
    """把 body 里的块（h1–h3、p）按顺序收成 (tag, class, 文本)。行内：em/i → *，br → 空格，small 原样记号，a 记注号。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.cur, self.cls, self.tag = [], None, "", ""
        self.note = None  # 正在读的 a 的注号

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("p", "h1", "h2", "h3"):
            self.cur, self.cls, self.tag = [], a.get("class", ""), tag
        elif self.cur is None:
            return
        elif tag in ("em", "i"):
            self.cur.append("*")
        elif tag == "br":
            self.cur.append(" ")
        elif tag == "small":
            self.cur.append("\x01")
        elif tag == "a":
            m = re.search(r"expl-note[-_](\d+)", a.get("href", "") + " " + a.get("id", ""))
            z = re.search(r"#jz_\d+_\d+$", a.get("href", ""))   # 译注号：<a href=…#jz_1_14><sup>(1)</sup></a>，号取链接文字
            self.note = ("en", m.group(1)) if m else ("zh", "") if z else None
            if self.note:
                self.cur.append("\x02")

    def handle_startendtag(self, tag, attrs):
        if tag == "br" and self.cur is not None:
            self.cur.append(" ")

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        if tag in ("em", "i"):
            self.cur.append("*")
        elif tag == "small":
            self.cur.append("\x03")
        elif tag == "a" and self.note:
            self.cur.append("\x04" + self.note[0] + self.note[1] + "\x05")
            self.note = None
        elif tag == self.tag:
            t = "".join(self.cur)
            self.out.append((tag, self.cls, t))
            self.cur = None

    def handle_data(self, d):
        if self.cur is not None:
            self.cur.append(d)


def blocks(path):
    p = Blocks()
    p.feed(open(path, encoding="utf-8").read())
    return p.out


def clean(t, first=False):
    t = re.sub(r"\x02[^\x04]*\x04en(\d+)\x05", r"{编注\1}", t)       # 正文里的编者注号（链接文字是 *）
    t = re.sub(r"\x02\s*\((\d+)\)\s*\x04zh\x05", r"{注\1}", t)
    if first:  # 段首大写首字：I<small>F</small> → If
        t = re.sub(r"^\s*([A-Z])\x01([A-Z’']+)\x03", lambda m: m.group(1) + m.group(2).lower(), t)
    t = t.replace("\x01", "").replace("\x03", "")
    t = re.sub(r"\*(\s*)\*", r"\1", t)  # 相邻斜体合并
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\*\s+([^*]+?)\s*\*", r"*\1*", t)
    return t


def en_notes():
    """编者注：enotes.html 里 <a id=expl-note-k>词条</a>: 注文。"""
    notes = {}
    for tag, cls, t in blocks(os.path.join(EN, "enotes.html")):
        m = re.match(r"\x02(.*?)\x04en(\d+)\x05\s*:?\s*(.*)", t, re.S)
        if m:
            notes[m.group(2)] = (clean(m.group(1)), clean(m.group(3)))
    return notes


SMALL = {"of", "the", "as", "in", "and", "a", "an", "to"}


def tcase(t):
    ws = t.lower().split()
    return " ".join(w if i and w in SMALL else w[:1].upper() + w[1:] for i, w in enumerate(ws))


def words(s):
    return len(re.findall(r"[A-Za-z0-9’'-]+", re.sub(r"\{[^}]*\}", "", s)))


# 牛津版 epub 在页首把一段拆成两段、后半段标 noindent（只此一处；06 [10] 以 page_82 开头，蔡受百和人大两个译本都是一段）。
# 其余章中的 noindent（02 [7]、04 [20]）两个译本都是另起一段，照常算段，不当分隔。
EN_JOIN = {("06", 10)}


def do_en(key, notes):
    bs = blocks(os.path.join(EN, EN_FILES[key]))
    title, lines, n, breaks, used = "", [], 0, [], []
    for tag, cls, t in bs:
        if tag.startswith("h"):
            title = title or tcase(re.sub(r"^CHAPTER [IVXL]+\s*", "", clean(t)))
            continue
        if cls == "center":  # 章内分隔花饰
            lines.append("{※}")
            continue
        first = n == 0 or lines and lines[-1] == "{※}"
        s = clean(t, first=True)
        if not s:
            continue
        if n > 0 and cls == "noindent" and (key, n + 1) in EN_JOIN:  # 跨页被拆开的一段，接回上一段
            lines[-1] += " " + s
            continue
        if n > 0 and cls == "noindent2" and lines[-1] != "{※}" and not lines[-1].startswith("> "):  # 上方留空的段 = 空行分隔
            lines.append("{※}")
        n += 1
        if lines and lines[-1] == "{※}":
            breaks.append(n)
        used += re.findall(r"\{编注(\d+)\}", s)
        lines.append(("> " if cls == "indent2" else "") + f"[{n}] " + s)
    if key == "00":
        title = "Preface"
    out = [f"# {key} {title}", "## §0 （开头）"] + lines
    if used:
        out += ["", "## 牛津版编者注（有版权，只供查背景）"] + [f"[编注{k}] {notes[k][0]}: {notes[k][1]}" for k in used if k in notes]
    body = "\n".join(lines)
    return "\n".join(out) + "\n", title, n, words(body), breaks


WATERMARK = re.compile(r"\[?书籍分享|微信|V信|公众号")


def do_zh(key):
    bs = blocks(os.path.join(ZH, ZH_FILES[key]))
    title, lines, notes = "", [], []
    for tag, cls, t in bs:
        if tag.startswith("h"):
            title = title or clean(t)
            continue
        s = clean(t)
        if not s or WATERMARK.search(s):
            continue
        if cls.startswith("fnContent"):
            notes.append(re.sub(r"^\((\d+)\)\s*", r"[注\1] ", s))
            continue
        if cls.startswith("sign"):   # 译后记末尾的署名、日期
            lines.append(s)
            continue
        if cls == "bodyContent-1-top" and lines and key not in ("after", "00"):
            lines.append("{※}")
        lines.append(("> " if "fangsong" in cls else "") + s)
    title = re.sub(r"^第[一二三四五六七八九十]+章\s*", "", title)
    if key != "after":
        lines = number_zh(key, lines)
    out = [f"# {key} {title}", "## §0 （开头）"] + lines
    if notes:
        out += ["", "## 译注"] + notes
    paras = [l for l in lines if l != "{※}"]
    return "\n".join(out) + "\n", title, len(paras), len(re.findall(r"[一-鿿]", "\n".join(paras)))


# 译本并段：{章: {英文段号: 这一段译本盖住几段英文}}（06 [10] 那处原是英文 epub 拆段，见 EN_JOIN）。
# 上海译文本 06 有两处把两段英文并成一段：[5]+[6]（宗教和科学精神那两段）、[42]+[43]（马的模仿和女性美），2026-12-10 逐段对过。
# 其余一一对应（译本把一段诗按行拆成几段 yinwen，先并回一段）。
ZH_MERGE = {"06": {5: 2, 42: 2}}


def number_zh(key, lines):
    """给译本段落标上对应的英文段号 [k]（并段的标 [k-m]），pack.py 和作者可以两边用同一个段号切。"""
    merged = []
    for l in lines:
        if l.startswith("> ") and merged and merged[-1].startswith("> "):
            merged[-1] += " " + l[2:]
        else:
            merged.append(l)
    out, k = [], 1
    for l in merged:
        if l == "{※}":
            out.append(l)
            continue
        span = ZH_MERGE.get(key, {}).get(k, 1)
        tag = f"[{k}]" if span == 1 else f"[{k}-{k + span - 1}]"
        out.append(("> " + tag + " " + l[2:]) if l.startswith("> ") else f"{tag} {l}")
        k += span
    return out


def main():
    os.makedirs(os.path.join(OUT, "zh"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "oup"), exist_ok=True)
    notes = en_notes()
    rows = ["章\t段\t词\t原书章名\t译本章名\t字\t译本段\t空行分隔（段号）"]
    for key in EN_FILES:
        txt, t, n, w, br = do_en(key, notes)
        open(os.path.join(OUT, f"{key}.txt"), "w").write(txt)
        ztxt, zt, zn, zc = do_zh(key)
        open(os.path.join(OUT, "zh", f"{key}.txt"), "w").write(ztxt)
        rows.append(f"{key}\t{n}\t{w}\t{t}\t{zt}\t{zc}\t{zn}\t{','.join(map(str, br))}")
    open(os.path.join(OUT, "zh", "after.txt"), "w").write(do_zh("after")[0])
    for k, f in OUP.items():
        ls = [("## " if tag.startswith("h") else "") + clean(t) for tag, cls, t in blocks(os.path.join(EN, f))]
        open(os.path.join(OUT, "oup", f"{k}.txt"), "w").write("\n".join(l for l in ls if l.strip("# ")) + "\n")
    open(os.path.join(OUT, "index.tsv"), "w").write("\n".join(rows) + "\n")
    print(f"ok: 15 份英文、16 份译本、{len(OUP)} 份牛津版材料、编者注 {len(notes)} 条 -> source/text/")


if __name__ == "__main__":
    main()
