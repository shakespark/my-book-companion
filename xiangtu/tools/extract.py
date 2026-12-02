#!/usr/bin/env python3
"""从 Calibre 书库里的 epub（只读）提取文本到 source/text/。
  source/calibre/*.epub   费孝通《乡土中国》，北京大学出版社「未名社科·大学经典」电子版（据上海观察社 1947 年版排印）。读者读的就是这一本。

产出：
  text/front.txt   编者的「经典作家小传」「名师点评」（不是费孝通写的）。
  text/00.txt      重刊序言（1984）。
  text/01–14.txt   十四篇，一篇一个文件。
  text/15.txt      后记（1948 年 2 月）。
  text/16.txt      附录「个人·群体·社会」（1993 年的自述，1994 年刊出）。
  text/index.tsv   一篇一行：文件、篇名、段数、正文字数、编者注条数、引文条数、编者图数。

格式：`# NN 篇名`；每行一段。
  [k] 费孝通的正文（epub 的 p.calibre1），每篇从 1 连续编号。
  {引} 正文里成段引的《论语》《大学》（epub 排成 p.block，但属于正文；不编段号，跟在前一段后面）。
  {题记} 附录开头作者的题记。
  {名句} 篇首编者摘的「经典名句」（照抄正文里的句子）。
  {编} 编者加的注释和图注（p.block、p.img），不是费孝通写的。页面不能把它当成费孝通的话。
  {图 文件名} 编者加的插图，不复刻。2026-11-29 看过：篇首图是今天拍的古镇、街巷照片（装饰），文中有人物照、《世纪评论》封面，
    06 篇的 00020.jpeg 是编者画的宗亲称谓图（高祖到玄孙、本宗到族兄弟，图注「父系关系图——编者」）。
  {署} 落款、出处；{注k} 附录的作者注。`## 一` 是附录的小节号（全书只有附录有小节，十四篇都没有小标题，分节在底稿里定）。
  *词* 是斜体（书名、英文）。
"""
import glob, html, os, re, sys, zipfile
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")

FILES = {"front": ["part0002", "part0003"], "00": ["part0004"],
         **{f"{i:02d}": [f"part{i + 5:04d}"] for i in range(1, 15)},
         "15": ["part0020"], "16": ["part0021"]}


def inline(s):
    s = re.sub(r"<i\b[^>]*>(.*?)</i>", r"*\1*", s, flags=re.S)
    s = re.sub(r"<sup\b[^>]*>\[(\d+)\]</sup>", r"{注\1}", s)
    s = re.sub(r"<a\b[^>]*>\[(\d+)\]</a>", r"", s)  # 注文前的回链号
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def convert(key, raw, part):
    lines, k, st = [], 0, Counter()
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
        elif tag == "h1":
            lines.append(f"# {key} {t}")
        elif tag != "p" and t == "经典名句":
            continue  # 下面的 {名句} 行自带说明；不和附录的 `## 一` 混用 ##
        elif tag != "p":
            lines.append(f"## {t}")
        elif c == "calibre1":
            k += 1; lines.append(f"[{k}] {t}"); st["chars"] += len(re.sub(r"\s", "", t))
        elif c == "block" and t.startswith("◆"):
            lines.append(f"{{名句}} {t[1:]}")
        elif c == "block" and ("子曰" in t or t.startswith("古之欲")):
            lines.append(f"{{引}} {t}"); st["引"] += 1
        elif c == "block" and part == "part0021":
            lines.append(f"{{题记}} {t}")
        elif c in ("block", "img"):
            lines.append(f"{{编}} {t}"); st["编"] += 1
        elif c == "right":
            lines.append(f"{{署}} {t}")
        elif c == "note":
            lines.append(f"{{注}} {t}")
        elif re.fullmatch(r"[一二三四五六七八九十]+", t):  # 附录的小节号
            lines.append(f"## {t}")
        else:  # 小传、点评等编者页面；附录的题目、署名
            lines.append(t)
    st["k"] = k
    return lines, st


def plain(s):
    return re.sub(r"\s", "", html.unescape(re.sub(r"<[^>]+>", "", s)))


def main():
    epub = glob.glob(os.path.join(SRC, "calibre", "*.epub"))
    if len(epub) != 1:
        sys.exit(f"source/calibre/ 里应有一个 epub，找到 {len(epub)} 个")
    z = zipfile.ZipFile(epub[0])
    os.makedirs(OUT, exist_ok=True)
    rows, problems = [], []
    for key, parts in FILES.items():
        lines, total = [], Counter()
        for part in parts:
            raw = z.read(f"text/{part}.html").decode("utf8")
            body = raw[raw.index("<body"):]
            ls, st = convert(key, body, part)
            lines += ls; total += st
            # 字袋比对：epub 里的字一个不少（去掉格式标记后）
            want = Counter(plain(body).replace("经典名句", ""))
            have = Counter(re.sub(r"\s", "", "".join(
                re.sub(r"^\[\d+\] |^\{(引|题记|名句|编|署|注)\} |^\{图 [^}]*\}$|^# \S+ |^## |\*|\{注\d+\}", "", l) for l in ls)))
            have["◆"] += sum(1 for l in ls if l.startswith("{名句}"))
            diff = (want - have) + (have - want)
            if part == "part0021":  # 只有附录有注号 [1]
                diff -= Counter({ch: n for ch, n in diff.items() if ch in "[]1"})
            if diff:
                problems.append(f"{part}: {dict(diff)}")
        open(os.path.join(OUT, f"{key}.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
        title = next((l.split(" ", 2)[2] for l in lines if l.startswith("# ")), "")
        rows.append([key, title, total["k"], total["chars"], total["编"], total["引"], total["图"]])
    with open(os.path.join(OUT, "index.tsv"), "w", encoding="utf8") as f:
        f.write("文件\t篇名\t段数\t正文字数\t编者注\t引文\t编者图\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    if problems:
        print("字袋对不上：\n" + "\n".join(problems)); sys.exit(1)
    print(f"提取完成：{len(rows)} 个文件，正文 {sum(r[3] for r in rows if r[0] != 'front')} 字 → source/text/")


if __name__ == "__main__":
    main()
