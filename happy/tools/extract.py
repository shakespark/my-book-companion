#!/usr/bin/env python3
"""提取罗素《幸福之路》（The Conquest of Happiness，古腾堡 #77894，1930 年伦敦初版）→ 按段编号的正文。

用法：python3 -I tools/extract.py      读 source/raw/，写 source/text/；正常只打印两行。
产出：
  source/text/para.txt   原书的自然段，编号 C2.7＝第二章第 7 段，E＝卷首惠特曼的诗，P＝序
  source/text/NN.txt     一页一章（01–17）。每段前独占一行 [页.段]，如 [10.3]；「>> 」是他引的诗，换行处写成 / 。
  source/text/notes-NN.txt  罗素自己的脚注（全书四条），给译者写注时用
  source/text/index.tsv  页、段号、英文词数、开头六个词、原书的位置
长段的切点在 tools/splits.tsv（段的编号 <Tab> 新一段开头的几个词，在那一段里恰好出现一次，按先后排）；改了要重跑，段号会变。
底本的印刷错误在 tools/fixes.tsv 改（段的编号、原样、改成；原样在那一段里恰好出现一次）。
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, OUT = os.path.join(ROOT, "source/raw"), os.path.join(ROOT, "source/text")
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII".split()
CN = "一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七".split()
VERBOSE = "-v" in sys.argv


def words(s): return len(re.sub(r"—|/|>>", " ", s).split())


def paras(c):      # 空行分段；缩进的是诗，接在前一段里
    out = []
    for b in re.split(r"\n[ \t]*\n", c):
        ls = [l for l in b.split("\n") if l.strip()]
        if not ls: continue
        if all(l.startswith("  ") for l in ls):
            v, cur = [], ""
            for l in ls:                       # 缩进更深的一行是上一行折下来的
                if cur and len(l) - len(l.lstrip()) > 4 and not re.match(r"\s{20,}", l): cur += " " + l.strip()
                else:
                    if cur: v.append(cur)
                    cur = l.strip()
            v.append(cur); out.append(">> " + " / ".join(v))
        else: out.append(re.sub(r"\s+", " ", b).strip())
    return out


def load():
    t = open(os.path.join(RAW, "pg77894.txt"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    P, N = {}, {}
    i = t.index("    I think I could turn and live"); j = t.index("PREFACE", i)
    P["E"] = paras(t[i:j])[0]
    k = t.index("CONTENTS", j); P["P"] = " ".join(paras(t[j:k])[1:])
    body = t[t.index("CHAPTER I\n", t.index("INDEX", k)):]
    foot = body[body.index("FOOTNOTES:"):body.index("Transcriber")]
    for m in re.finditer(r"\[(\d+)\] (.*?)(?=\n\n|\Z)", foot, re.S): N[m[1]] = re.sub(r"\s+", " ", m[2]).strip()
    end = re.search(r"^ +INDEX$", body, re.M)
    body = body[:end.start() if end else body.index("FOOTNOTES:")]
    chs = re.split(r"^ +CHAPTER ([IVX]+)\n", "    " + body.replace("CHAPTER I\n", "    CHAPTER I\n", 1).lstrip(), flags=re.M)
    title, notes = {}, {}
    for r, c in zip(chs[1::2], chs[2::2]):
        n = ROMAN.index(r) + 1
        c = re.sub(r"\n +PART II\n\n +CAUSES OF HAPPINESS\s*$", "\n", c)
        ps = paras(c); title[n] = ps[0].replace(">> ", ""); k = 0
        for p in ps[1:]:
            if p.startswith(">> ") and k: P[f"C{n}.{k}"] += "\n" + p; continue
            if k and P[f"C{n}.{k}"].split("\n")[-1].startswith(">> ") and re.match(r"[a-z]", p): P[f"C{n}.{k}"] += "\n" + p; continue
            k += 1; P[f"C{n}.{k}"] = p
        for k in [k for k in P if k.startswith(f"C{n}.")]:
            for m in re.findall(r"\[(\d+)\]", P[k]): notes.setdefault(n, []).append((k, N[m]))
            P[k] = re.sub(r"\s*\[\d+\]", "", P[k])
    return P, title, notes


def tsv(f, n):
    if not os.path.exists(f): return []
    rows = [l.split("\t") for l in open(f, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
    for r in rows:
        if len(r) != n: sys.exit(f"{f}：这一行不是 {n} 栏：{r}")
    return rows


def where(k):
    if k == "E": return "卷首引的诗（惠特曼）"
    if k == "P": return "序"
    c, p = k[1:].split("."); return f"第{CN[int(c) - 1]}章第 {p} 段"


def main():
    os.makedirs(OUT, exist_ok=True); P, title, notes = load()
    for k, old, new in tsv(os.path.join(ROOT, "tools/fixes.tsv"), 3):
        if P[k].count(old) != 1: sys.exit(f"fixes.tsv {k}：「{old}」出现 {P[k].count(old)} 次")
        P[k] = P[k].replace(old, new)
    open(os.path.join(OUT, "para.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{k}] {words(v)} 词\n{v}" for k, v in P.items()) + "\n")
    cut = {}
    for k, s in tsv(os.path.join(ROOT, "tools/splits.tsv"), 2): cut.setdefault(k, []).append(s)
    rows, tot, mx = [], 0, 0
    for pg in range(1, 18):
        ks = (["E", "P"] if pg == 1 else []) + [k for k in P if k.startswith(f"C{pg}.")]
        secs = []
        for k in ks:
            x, pos = P[k], [0]
            for s in cut.pop(k, []):
                if x.count(s) != 1: sys.exit(f"splits {k}：「{s}」出现 {x.count(s)} 次")
                q = x.index(s)
                if q <= pos[-1]: sys.exit(f"splits {k}：「{s}」没有往后走")
                if x[q - 1] not in " \n—": sys.exit(f"splits {k}：「{s}」不在一句的开头")
                pos.append(q)
            pcs = [x[a:z].strip() for a, z in zip(pos, pos[1:] + [len(x)])]
            secs += [(where(k) + (f"（{n}）" if len(pcs) > 1 else ""), y) for n, y in enumerate(pcs, 1)]
        ws = [words(y) for _, y in secs]; tot += sum(ws); mx = max(mx, max(ws))
        rows += [(pg, f"{pg}.{n}", w, " ".join(y.replace(">> ", "").split()[:6]), ref) for n, ((ref, y), w) in enumerate(zip(secs, ws), 1)]
        open(os.path.join(OUT, f"{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{pg}.{n}]\n{y}" for n, (_, y) in enumerate(secs, 1)) + "\n")
        open(os.path.join(OUT, f"notes-{pg:02}.txt"), "w", encoding="utf-8").write("".join(f"[{k}] {v}\n" for k, v in notes.get(pg, [])))
        if VERBOSE: print(f"{pg:02} {title[pg]}：{len(secs)} 段 {sum(ws)} 词，最长 {max(ws)}")
    if cut: sys.exit(f"splits 里有不认识的段：{list(cut)}")
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("page\tsec\twords\tfirst6\tref\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    print(f"共 {len(rows)} 段 {tot} 词，最长一段 {mx} 词；脚注 {sum(len(v) for v in notes.values())} 条")


if __name__ == "__main__":
    main()
