#!/usr/bin/env python3
"""提取密尔：《论自由》全文（古腾堡 #34901）＋《自传》第五章（古腾堡 #10378）→ 按段编号的正文。

用法：python3 -I tools/extract.py      读 source/raw/，写 source/text/；自己核对，正常只打印几行。
产出：
  source/text/para.txt   原书的自然段，编号 L2.7＝《论自由》第二章第 7 段，A.3＝《自传》第五章第 3 段，D＝献辞，L3n13＝第三章的长注 [13]
  source/text/NN.txt     一页一个文件（01–18）。每段前独占一行 [页.段]，如 [10.3]；「>> 」是他引的诗，换行处写成 / 。
  source/text/notes-NN.txt  没收进正文的短注（出处之类），给译者写注时用
  source/text/index.tsv  页、段号、英文词数、开头六个词、原书的位置
长段的切点在 tools/splits-*.tsv（段的编号 <Tab> 新一段开头的几个词，在那一段里恰好出现一次，按先后排）；改了要重跑，段号会变。
底本的印刷错误在 tools/fixes.tsv 改（段的编号、原样、改成；原样在那一段里恰好出现一次）。
"""
import glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, OUT = os.path.join(ROOT, "source/raw"), os.path.join(ROOT, "source/text")
R = lambda c, a, b, *n: [f"L{c}.{k}" for k in range(a, b + 1)]
A = lambda a, b: [f"A.{k}" for k in range(a, b + 1)]
PAGES = {   # 页 → 原书的自然段；长注放在它注的那一段后面
    1: ["D"] + R(1, 1, 8), 2: R(1, 9, 16),
    3: R(2, 1, 1) + ["L2n6"] + R(2, 2, 9), 4: R(2, 10, 17), 5: R(2, 18, 19) + ["L2n10"] + R(2, 20, 20), 6: R(2, 21, 26), 7: R(2, 27, 33), 8: R(2, 34, 44),
    9: R(3, 1, 9), 10: R(3, 10, 14) + ["L3n13"] + R(3, 15, 19),
    11: R(4, 1, 12), 12: R(4, 13, 15) + ["L4n14"] + R(4, 16, 21),
    13: R(5, 1, 10), 14: R(5, 11, 15), 15: R(5, 16, 23),
    16: A(1, 15), 17: A(16, 21), 18: A(22, 29),
}
CN = "一二三四五"


def rd(p): return open(os.path.join(RAW, p), encoding="utf-8-sig").read().replace("\r\n", "\n")
def words(s): return len(re.sub(r"—|/|>>", " ", s).split())


def typo(s):      # 直引号变弯引号，-- 变破折号
    s = s.replace("--", "—")
    s = re.sub(r'(^|[\s(—\[_“‘])"', r"\1“", s); s = s.replace('"', "”")
    s = re.sub(r"(^|[\s(—\[“])'", r"\1‘", s); return s.replace("'", "’")


def paras(c):      # 空行分段；缩进的是诗，接在前一段里
    out = []
    for b in re.split(r"\n[ \t]*\n", c):
        if not b.strip(): continue
        verse = all(l.startswith("  ") for l in b.split("\n") if l.strip())
        if verse: out.append(">> " + " / ".join(typo(l.strip()) for l in b.split("\n") if l.strip()))
        else: out.append(typo(re.sub(r"\s+", " ", b).strip()))
    return out


def load():
    P, short = {}, {}
    t = rd("pg34901.txt"); i = t.index("_To the beloved"); P["D"] = typo(re.sub(r"\s+", " ", t[i:t.index("INTRODUCTION", i)]).strip()).strip("_")
    k = [m.start() for m in re.finditer(r"^CHAPTER I\.$", t, re.M)][-1]; b = t[k:t.index("*** END")]
    for n, c in enumerate(re.split(r"^CHAPTER [IV]+\.\n", b, flags=re.M)[1:], 1):
        body, _, foot = c.partition("FOOTNOTE")
        ps = paras(body)[1:]                                   # 第 0 段是章名
        for k, p in enumerate(ps, 1): P[f"L{n}.{k}"] = re.sub(r"\s*\[\d+\]", "", p)
        cur = None
        for p in paras(foot)[1:]:
            m = re.match(r"\[(\d+)\] ", p)
            if m: cur = f"L{n}n{m.group(1)}"; P[cur] = p[m.end():]
            else: P[cur] += "\n" + p
    a = rd("pg10378.txt"); i = [m.start() for m in re.finditer(r"^CHAPTER V$", a, re.M)][-1]; j = [m.start() for m in re.finditer(r"^CHAPTER VI\.?$", a, re.M)][-1]
    k = 0
    for p in paras(a[i:j])[2:]:
        if p.startswith(">> ") or (k and P[f"A.{k}"].split("\n")[-1].startswith(">> ") and re.match(r"[a-z]", p)): P[f"A.{k}"] += "\n" + p
        else: k += 1; P[f"A.{k}"] = p
    return P


def tsv(f, n):
    return [l.split("\t") for l in open(f, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#") and len(l.split("\t")) == n or (l.strip() and not l.startswith("#") and sys.exit(f"{f}：这一行不是 {n} 栏：{l}"))]


def where(k):
    if k == "D": return "献辞"
    m = re.match(r"L(\d)([.n])(\d+)", k)
    if m: return f"《论自由》第{CN[int(m[1]) - 1]}章" + (f"第 {m[3]} 段" if m[2] == "." else "密尔的长注")
    return f"《自传》第五章第 {k[2:]} 段"


def main():
    os.makedirs(OUT, exist_ok=True); P = load()
    fx = os.path.join(ROOT, "tools/fixes.tsv")
    for k, old, new in tsv(fx, 3) if os.path.exists(fx) else []:
        if P[k].count(old) != 1: sys.exit(f"fixes.tsv {k}：「{old}」出现 {P[k].count(old)} 次")
        P[k] = P[k].replace(old, new)
    open(os.path.join(OUT, "para.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{k}] {words(v)} 词\n{v}" for k, v in P.items()) + "\n")
    cut = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "tools/splits-*.tsv"))):
        for k, s in tsv(f, 2): cut.setdefault(k, []).append(s)
    used = [k for v in PAGES.values() for k in v]
    if len(used) != len(set(used)): sys.exit("有自然段放进了两页")
    left = [k for k in P if k not in used]
    rows, tot = [], 0
    for pg, ks in PAGES.items():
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
        ws = [words(y) for _, y in secs]; tot += sum(ws)
        rows += [(pg, f"{pg}.{n}", w, " ".join(y.replace(">> ", "").split()[:6]), ref) for n, ((ref, y), w) in enumerate(zip(secs, ws), 1)]
        open(os.path.join(OUT, f"{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{pg}.{n}]\n{y}" for n, (_, y) in enumerate(secs, 1)) + "\n")
        chs = {k[1] for k in ks if k[0] == "L"}
        open(os.path.join(OUT, f"notes-{pg:02}.txt"), "w", encoding="utf-8").write("".join(f"[{k}] {P[k]}\n" for k in left if k[1] in chs and "n" in k))
        print(f"{pg:02} {len(secs)} 段 {sum(ws)} 词，最长 {max(ws)}")
    if cut: sys.exit(f"splits 里有不认识的段：{list(cut)}")
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("page\tsec\twords\tfirst6\tref\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    print(f"共 {len(rows)} 段 {tot} 词；没收进正文的短注：{left}")


if __name__ == "__main__":
    main()
