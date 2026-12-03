#!/usr/bin/env python3
"""从 Calibre 书库里的 epub（只读）提取文本到 source/text/。
  source/calibre/*.epub   余秋雨《艺术创造学》，长江文艺出版社 2013 年 8 月第 1 版电子版（前身是 1987 年上海文艺版《艺术创造工程》）。读者读的就是这一本。

产出：
  text/00.txt      引论「伟大作品的隐秘结构」（两节）。
  text/01–11.txt   本论十一章，一章一个文件。
  text/index.tsv   一章一行：文件、章名、节数、段数、正文字数、引文条数、图数。

格式：`# NN 章名`；`## 一 节名` 是原书的小节（引论两节，各章 2–5 节）。每行一段。
  [k] 余秋雨的正文（epub 的 p.calibre1），每章从 1 连续编号。**粗体** 是原书的加粗（多是论点句）。
  {引} 成段引的别人的话（p.block：外国理论家、作家的译文，古人的话，诗；第一章 [34]–[39] 附近有余秋雨自己给陆机、刘勰写的白话译文，也排成 block；
     不编段号，跟在前一段后面）。2026-12-03 逐条看过开头，没有混进余秋雨的正文。
  {出处} 引文下面靠右的书名（p.right）。
  {图 文件名} 插图，{图注} 图下的名字（p.img）。多半是 2013 年版编者配的（1987 年版没有这么多图），不复刻，图注不当作者的话，也不拿来给正文断代。
  {注k} 原书仅有的两条注（第一章引陆机《文赋》、刘勰《文心雕龙》的原文；epub 里排在全书末尾，这里挪回 01.txt 末尾）。正文里的注号写成 {注k}。
"""
import glob, html, os, re, sys, zipfile
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")

FILES = {"00": [f"part0004_split_{i:03d}" for i in range(3)],
         **{f"{i:02d}": [f"part0005_split_{i - 1:03d}"] for i in range(1, 12)}}


def inline(s):
    s = re.sub(r"<br\b[^>]*/?>", " ", s)
    s = re.sub(r"<b\b[^>]*>(.*?)</b>", r"**\1**", s, flags=re.S)
    s = re.sub(r"<i\b[^>]*>(.*?)</i>", r"*\1*", s, flags=re.S)
    s = re.sub(r"<sup\b[^>]*>\[(\d+)\]</sup>", r"{注\1}", s)
    s = re.sub(r"<a\b[^>]*>\[(\d+)\]</a>", r"", s)  # 注文前的回链号
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def convert(key, raw, k=0):
    lines, notes, st = [], [], Counter()
    for m in re.finditer(r"<(h\d|p)\b([^>]*)>(.*?)</\1>", raw, re.S):
        tag, attrs, body = m.groups()
        c = re.search(r'class="([^"]*)"', attrs)
        c = c.group(1) if c else ""
        img = re.search(r'<img[^>]*src="[^"]*/([^"/]+)"', body)
        t = inline(body)
        if img and not t:
            lines.append(f"{{图 {img.group(1)}}}"); st["图"] += 1
        elif not t:
            continue
        elif tag == "h1" and t.startswith("本论"):
            continue  # 「本论 艺术创造论」是部名，不是章
        elif tag == "h1" or (tag == "h2" and t.startswith("第")):
            lines.append(f"# {key} {t}")
        elif tag != "p":
            lines.append(f"## {t}"); st["节"] += 1
        elif c == "calibre1":
            k += 1; lines.append(f"[{k}] {t}"); st["chars"] += len(re.sub(r"\s|\*|\{注\d+\}", "", t))
        elif c == "block":
            lines.append(f"{{引}} {t}"); st["引"] += 1
        elif c == "right":
            lines.append(f"{{出处}} {t}")
        elif c == "img":
            lines.append(f"{{图注}} {t}")
        elif c == "note":
            n = re.search(r"\[(\d+)\]", body)
            notes.append(f"{{注{n.group(1)}}} {t}")
        else:
            sys.exit(f"{key}: 没见过的段落 class={c!r}: {t[:40]}")
    st["k"] = k
    return lines, notes, st


def plain(s):
    return re.sub(r"\s", "", html.unescape(re.sub(r"<[^>]+>", "", s)))


def strip_marks(l):
    l = re.sub(r"^\[\d+\] |^\{(引|出处|图注|注\d+)\} |^\{图 [^}]*\}$|^# \S+ |^## ", "", l)
    return re.sub(r"\*|\{注\d+\}", "", l)


def main():
    epub = glob.glob(os.path.join(SRC, "calibre", "*.epub"))
    if len(epub) != 1:
        sys.exit(f"source/calibre/ 里应有一个 epub，找到 {len(epub)} 个")
    z = zipfile.ZipFile(epub[0])
    os.makedirs(OUT, exist_ok=True)
    out, rows, problems, allnotes = {}, [], [], []
    for key, parts in FILES.items():
        lines, total = [], Counter()
        for part in parts:
            raw = z.read(f"text/{part}.html").decode("utf8")
            body = raw[raw.index("<body"):]
            ls, notes, st = convert(key, body, total["k"])
            lines += ls; allnotes += notes
            k = st.pop("k"); total += st; total["k"] = k
            # 字袋比对：epub 里的字一个不少（去掉格式标记后）
            want = Counter(plain(body))
            have = Counter(re.sub(r"\s", "", "".join(strip_marks(l) for l in ls + notes)))
            diff = (want - have) + (have - want)
            diff -= Counter({ch: n for ch, n in diff.items() if ch in "[]12"} if "[1]" in body else {})
            if part.endswith("split_000") and key == "01":
                diff -= Counter("本论艺术创造论")
            if diff:
                problems.append(f"{part}: {dict(diff)}")
        out[key] = lines
        title = next((l.split(" ", 2)[2] for l in lines if l.startswith("# ")), "")
        rows.append([key, title, total["节"], total["k"], total["chars"], total["引"], total["图"]])
    if len(allnotes) != 2:
        problems.append(f"注应有 2 条，找到 {len(allnotes)}")
    out["01"] += allnotes
    for key, lines in out.items():
        open(os.path.join(OUT, f"{key}.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    with open(os.path.join(OUT, "index.tsv"), "w", encoding="utf8") as f:
        f.write("文件\t章名\t节数\t段数\t正文字数\t引文\t图\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    if problems:
        print("字袋对不上：\n" + "\n".join(problems)); sys.exit(1)
    print(f"提取完成：{len(rows)} 个文件，正文 {sum(r[4] for r in rows)} 字 → source/text/")


if __name__ == "__main__":
    main()
