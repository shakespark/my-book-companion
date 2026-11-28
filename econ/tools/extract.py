#!/usr/bin/env python3
"""从 Calibre 书库里的两份 epub（只读）提取文本到 source/text/。
  source/calibre/*.epub      Partha Dasgupta, Economics: A Very Short Introduction（OUP 2007）
  source/calibre-zh/*.epub   《牛津通识读本：大众经济学》（叶硕、谭静 译，译林出版社 2013）。读者主要读这个。

产出：
  text/front.txt     Preface（译本「前言」）。
  text/00.txt        Prologue（译本「引言」）：贝基和德丝塔。
  text/01–08.txt     一章一个文件。
  text/09.txt        Epilogue（译本「后记」）。
  text/back.txt      Further reading（译本没有）。
  text/index.tsv     一节一行：章、节、段（起–止）、词、原书小标题、译本小标题、en（原书这一节开头几个词）、字（译本字数）、zs（译本开头 16 字）。
  text/zh/front.txt、00–09.txt  译本，章号、节号和英文一一对应。
  text/zh/lin.txt    译本独有的林毅夫「序言」（英文 Foreword 是同一篇，不收）。

格式：`# NN 章名`；小标题前标 §k：`## §k`（原书 h3）、`### §k`（h4）、`#### §k`（h5）；章开头、第一个小标题之前的正文是 §0。
  没有正文的小标题并进下一节（两行小标题共用一个 §）。第 5 章原书没有小标题，整章是 §0，分节由底稿定。
  英文每行一段，行首 [段号]（每章连续编号）；译本每行一段，不编段号。
  *词* 是斜体（译本把原书的斜体排成粗体，也写成 *词*）；^x 上标，_x 下标。
  {图：文件名} 原书的图（不复刻）；{F} 图注、表题、表下出处；{T} 表格（原书的表是图片，转写在 source/imgtext/，提取时并进来）。
  原书第 3 章正文里的分数 2/7 是小图片（images/00009.jpg），提取成「2/7」。
  译本的「——译者注」：正文里写 {注k}，章末 `## 译者注` 收 `[nk] …`。
"""
import glob, html, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")

EN = {"front": [7], "00": [10], **{f"{i:02d}": [10 + i] for i in range(1, 9)}, "09": [19], "back": [20]}
ZH = {"front": ["part0002"], "lin": ["part0003"], "00": ["part0005"], "01": ["part0006"], "02": ["part0007"],
      "03": ["part0008"], "04": ["part0009"], "05": ["part0010"], "06": ["part0011"], "07": ["part0012"],
      "08": ["part0013"], "09": ["part0014"]}
TITLES = {"front": ("Preface", "前言"), "lin": (None, "序言（林毅夫）"), "00": ("Prologue", "引言"),
          "01": ("Macroeconomic history", "宏观经济史"), "02": ("Trust", "信任"), "03": ("Communities", "社区"),
          "04": ("Markets", "市场"), "05": ("Science and Technology as institutions", "作为制度的Science和Technology"),
          "06": ("Households and firms", "家庭和企业"), "07": ("Sustainable economic development", "可持续的经济发展"),
          "08": ("Social well-being and democratic government", "社会福祉和民主政府"), "09": ("Epilogue", "后记"),
          "back": ("Further reading", None)}
INLINE_FRAC = {"00009.jpg": "2/7"}
# 原书没有小标题的章，本站按段分节：{章: {起始段号: 本站节名}}。英文按 [段号]，译本按正文段的序号（两边段落一一对应，提取时核对）。
# 第 5 章两边都是 24 段；切在哪里由 G 步的底稿提，主编填进来重跑。小标题写成「## §k 〔本站分节〕节名」，原书和译本相同。
SPLIT = {"05": {6: "公款养研究", 10: "优先权：赢家通吃", 15: "优先权的来历", 17: "保密和专利", 20: "科学靠规范，技术靠法", 22: "启蒙运动做成了什么"}}
TABLES_EN = {"00006.jpg", "00016.jpg", "00017.jpg"}
TABLES_ZH = {"00005.jpeg", "00014.jpeg", "00015.jpeg"}
BLOCK = re.compile(r"<(h[1-6]|p|blockquote)\b([^>]*)>(.*?)</\1>", re.S)


def inline(s, zh=False):
    s = re.sub(r"<br\b[^>]*/?>", " ", s)
    for f, v in INLINE_FRAC.items():
        s = re.sub(r'<img[^>]*src="[^"]*' + re.escape(f) + r'"[^>]*/?>', v, s)
    s = re.sub(r"<sup\b[^>]*>(.*?)</sup>", lambda m: "^" + strip(m.group(1)), s, flags=re.S)
    s = re.sub(r"<sub\b[^>]*>(.*?)</sub>", lambda m: "_" + strip(m.group(1)), s, flags=re.S)
    if zh:
        s = re.sub(r'<span class="bold">(.*?)</span>', lambda m: "*" + strip(m.group(1)) + "*", s, flags=re.S)
    else:
        s = re.sub(r"<em\b[^>]*>(.*?)</em>", lambda m: "*" + strip(m.group(1)) + "*", s, flags=re.S)
    s = strip(s)
    s = re.sub(r"\*(\s*)\*", r"\1", s)  # 相邻两段斜体合并
    return s


def strip(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    return " ".join(s.split())


def blocks(paths, zh=False):
    """依次给出 (kind, text)：kind 是 h3/h4/h5（译本一律 h）、p、img、cap。"""
    last = None
    for path in paths:
        t = open(path, encoding="utf-8").read()
        t = t[t.find("<body"):]
        for m in BLOCK.finditer(t):
            tag, attrs, body = m.groups()
            cls = (re.search(r'class="([^"]*)"', attrs) or [None, ""])[1]
            imgs = [os.path.basename(x) for x in re.findall(r'<img[^>]*src="([^"]+)"', body)]
            imgs = [x for x in imgs if x not in INLINE_FRAC]
            txt = inline(body, zh)
            if imgs and not txt:
                for x in imgs:
                    yield "img", x
                last = "img"
                continue
            if not txt or tag == "h1" or (tag == "h2" and not zh):
                continue
            if zh:
                if tag == "h2":
                    kind = "h"
                elif cls == "imgdescript":
                    kind = "cap"
                elif cls == "bodycontent1" and len(txt) <= 30 and not txt.strip("*").startswith(("【", "[")):
                    kind = "h"
                else:
                    kind = "p"
            elif tag in ("h3", "h4", "h5"):
                kind = tag
            elif cls == "calibre_16" or re.match(r"^Table \d+\. ", txt) or (last == "img" and re.match(r"^\d+\. ", txt)):
                kind = "cap"
            else:
                kind = "p"
            last = kind
            yield kind, txt


def table(name, zh):
    f = os.path.join(SRC, "imgtext", ("zh-" if zh else "en-") + os.path.splitext(name)[0] + ".txt")
    if not os.path.exists(f):
        return []
    return ["{T} " + l.rstrip() for l in open(f, encoding="utf-8") if l.strip()]


NOTE_ZH = re.compile(r"^\[(\d+)\]\s*(.*——(?:译者|序言作者)注)$")


def build(key, zh):
    if zh:
        paths = []
        for p in ZH[key]:
            paths += sorted(glob.glob(os.path.join(SRC, "epub-zh/text", p + "*.html")))
    else:
        paths = [os.path.join(SRC, "epub", f"index_split_{n:03d}.html") for n in EN[key]]
    title = TITLES[key][1 if zh else 0]
    lines = [f"# {key} {title}"]
    secs = []  # [§, 小标题列表, 段起, 段止, 正文]
    cur = [0, [], None, None, []]
    k = 0
    notes = []
    pk = 0
    for kind, txt in blocks(paths, zh):
        if kind == "p" and not (zh and (NOTE_ZH.match(txt) or txt.strip("*") == "【注释】")):
            pk += 1
            name = SPLIT.get(key, {}).get(pk)
            if name:
                if cur[4]:
                    secs.append(cur)
                    cur = [0, [], None, None, []]
                cur[1].append(("h3", "〔本站分节〕" + name))
        if kind in ("h3", "h4", "h5", "h"):
            if key == "front" and txt in ("Preface", "前言"):
                continue
            if cur[4]:  # 没有正文的小标题并进下一节
                secs.append(cur)
                cur = [0, [], None, None, []]
            cur[1].append((kind, txt.replace("*", "")))
            continue
        if zh and kind == "p":
            mm = NOTE_ZH.match(txt)
            if mm:
                notes.append(f"[n{mm.group(1)}] {mm.group(2)}")
                continue
            if txt.strip("*") == "【注释】":
                continue
            txt = re.sub(r"\^\[(\d+)\]", r"{注\1}", txt)
        if kind == "img":
            if txt in (TABLES_ZH if zh else TABLES_EN):
                cur[4].append(f"{{图：{txt}}}")
                cur[4] += table(txt, zh)
            else:
                cur[4].append(f"{{图：{txt}}}")
            continue
        if kind == "cap":
            cur[4].append("{F} " + txt)
            continue
        if not zh:
            k += 1
            cur[2] = cur[2] or k
            cur[3] = k
            cur[4].append(f"[{k}] {txt}")
        else:
            cur[4].append(txt)
    if cur[4] or cur[1]:
        secs.append(cur)
    # 编 §：有小标题的从 1 起；第一个小标题之前的正文是 §0
    n = 0
    for s in secs:
        if s[1]:
            n += 1
            s[0] = n
        else:
            s[0] = 0
    for s in secs:
        for kind, h in s[1]:
            lev = {"h3": "##", "h4": "###", "h5": "####"}.get(kind, "##")
            lines.append(f"{lev} §{s[0]} {h}")
        if not s[1] and s[0] == 0 and key not in ("front", "back", "lin"):
            lines.append("## §0 （开头）")
        lines += s[4]
    if notes:
        lines.append("## 译者注")
        lines += notes
    return lines, secs


def main():
    os.makedirs(os.path.join(OUT, "zh"), exist_ok=True)
    idx = ["章\t节\t段\t词\t原书小标题\t译本小标题\ten\t字\tzs"]
    problems = []
    for key in EN:
        en_lines, en_secs = build(key, False)
        open(os.path.join(OUT, f"{key}.txt"), "w", encoding="utf-8").write("\n".join(en_lines) + "\n")
        if key not in ZH:
            continue
        zh_lines, zh_secs = build(key, True)
        open(os.path.join(OUT, "zh", f"{key}.txt"), "w", encoding="utf-8").write("\n".join(zh_lines) + "\n")
        # 译本的小标题层级照原书改
        if len(en_secs) != len(zh_secs):
            problems.append(f"{key}: 原书 {len(en_secs)} 节，译本 {len(zh_secs)} 节")
            continue
        for e, z in zip(en_secs, zh_secs):
            if len(e[1]) != len(z[1]):
                problems.append(f"{key} §{e[0]}: 小标题数不一样 {e[1]} / {z[1]}")
            body = [l for l in e[4] if l.startswith("[")]
            words = sum(len(re.sub(r"^\[\d+\] ", "", l).split()) for l in body)
            first = re.sub(r"^\[\d+\] ", "", body[0]).replace("*", "") if body else ""
            zbody = [l for l in z[4] if not l.startswith("{")]
            zt = "".join(zbody).replace("*", "")
            idx.append("\t".join([key, str(e[0]), f"{e[2]}-{e[3]}", str(words),
                                  " / ".join(h for _, h in e[1]) or "（开头）", " / ".join(h for _, h in z[1]) or "（开头）",
                                  " ".join(first.split()[:8]), str(len(re.sub(r"\s", "", zt))), zt[:16]]))
    # 层级：把译本文件里的 ## 换成原书的层级
    for key in ZH:
        if key not in EN:
            continue
        en = [l for l in open(os.path.join(OUT, f"{key}.txt"), encoding="utf-8") if re.match(r"#{2,4} §", l)]
        zf = os.path.join(OUT, "zh", f"{key}.txt")
        zl = open(zf, encoding="utf-8").read().split("\n")
        heads = [i for i, l in enumerate(zl) if re.match(r"## §", l)]
        if len(en) == len(heads):
            for i, e in zip(heads, en):
                zl[i] = e.split(" ", 1)[0] + " " + zl[i].split(" ", 1)[1]
            open(zf, "w", encoding="utf-8").write("\n".join(zl))
        else:
            problems.append(f"{key}: 小标题行数 原书 {len(en)} / 译本 {len(heads)}")
    lin, _ = build("lin", True)
    open(os.path.join(OUT, "zh", "lin.txt"), "w", encoding="utf-8").write("\n".join(lin) + "\n")
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("\n".join(idx) + "\n")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"extract: {len(idx) - 1} 节，写到 source/text/")


if __name__ == "__main__":
    main()
