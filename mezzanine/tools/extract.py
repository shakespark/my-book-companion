#!/usr/bin/env python3
"""从 source/calibre 的 EPUB 提取 The Mezzanine 原文。

用法（在 mezzanine/ 下）：python3 -I tools/extract.py [-v]
产出 source/text/NN.txt，一章一个文件，NN 是原书章号 01–15：
  # NN Chapter X
  ## 正文       [n] 段落（每章从 1 起）；脚注号照原书留在句中：{k}（全书连续 1–50）
  ## 脚注       [fk] 脚注 k；一条有几段的，后面几段写 [fk.2] [fk.3]
斜体写 *…*。第 14 章的次数表一行一条：「项目 | 次数」。
底本是扫描识别的电子书：被硬换行切断的段落（小写开头、上一段没有句末标点）在这里接回去，-v 列出接了哪些。
正常时只打印一行。
"""
import glob, html, os, re, sys, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "source", "text")
ITALIC = ("t1", "t4")
V = "-v" in sys.argv


def clean(s):
    s = re.sub(r"<br[^>]*>", " ", s)
    s = re.sub(r'<span class="(%s)">(.*?)</span>' % "|".join(ITALIC),
               lambda m: re.sub(r"^(\s*)(.*?)(\s*)$", r"\1*\2*\3", m.group(2), flags=re.S) if m.group(2).strip() else m.group(2), s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    s = re.sub(r"\*(\s*)\*", r"\1", s)  # 相邻两段斜体并成一段
    return re.sub(r"\s+", " ", s).strip()


def paras(body, where):
    """[(样式类, 文字)]，丢空段，接回被切断的段。"""
    out = []
    for cl, x in re.findall(r'<p class="([^"]*)">(.*?)</p>', body, re.S):
        t = clean(x)
        if not t:
            continue
        if out and cl == out[-1][0] and re.match(r"[a-z]", t) and not re.search(r"[.?!:;”’)]$", out[-1][1]):
            if V:
                print(f"接 {where}: …{out[-1][1][-40:]} ⏎ {t[:40]}…")
            out[-1][1] += " " + t
            continue
        out.append([cl, t])
    return out


def table(ps):
    """p10 是右对齐的次数，和前一行或后一行的项目配对。"""
    out, i = [], 0
    while i < len(ps):
        cl, t = ps[i]
        nx = ps[i + 1] if i + 1 < len(ps) else None
        if cl == "p" and nx and nx[0] == "p10":
            out.append(["row", f"{t} | {nx[1]}"]); i += 2
        else:
            if cl == "p10":
                print("！次数没配上项目：", t, file=sys.stderr)
            out.append([cl, t]); i += 1
    return out


def main():
    z = zipfile.ZipFile(glob.glob(os.path.join(ROOT, "source", "calibre", "*.epub"))[0])
    text = z.read("OEBPS/Text/003.html").decode("utf8")
    notes, cur = {}, None
    for cl, t in paras(z.read("OEBPS/Text/notes.html").decode("utf8"), "脚注"):
        m = re.match(r"\{(\d+)\}\s*", t)
        if m:
            cur = int(m.group(1)); notes[cur] = [t[m.end():]]
        else:
            notes[cur].append(t)
    parts = re.split(r"<h3[^>]*>(.*?)</h3>", text, flags=re.S)[1:]
    os.makedirs(OUT, exist_ok=True)
    seen, words, nw = [], 0, 0
    for k in range(0, len(parts), 2):
        num = k // 2 + 1
        ps = table(paras(parts[k + 1], f"第 {num} 章"))
        refs = [int(x) for _, t in ps for x in re.findall(r"\{(\d+)\}", t)]
        L = [f"# {num:02d} {clean(parts[k])}", "", "## 正文"] + [f"[{i}] {t}" for i, (_, t) in enumerate(ps, 1)]
        w = sum(len(t.split()) for _, t in ps); f = 0
        if refs:
            L += ["", "## 脚注"]
            for r in refs:
                for j, t in enumerate(notes[r], 1):
                    L.append(f"[f{r}{'' if j == 1 else '.%d' % j}] {t}"); f += len(t.split())
        seen += refs; words += w; nw += f
        open(os.path.join(OUT, f"{num:02d}.txt"), "w").write("\n".join(L) + "\n")
        if V:
            print(f"{num:02d} 正文 {w} 词 {len(ps)} 段，脚注 {len(refs)} 条 {f} 词 {refs}")
    assert seen == sorted(notes) == list(range(1, len(notes) + 1)), "脚注号对不上"
    print(f"{len(parts)//2} 章，正文 {words} 词，脚注 {len(notes)} 条 {nw} 词")


main()
