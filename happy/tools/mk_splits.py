#!/usr/bin/env python3
"""一次性：给超过 240 词的自然段在句子开头定切点，写 tools/splits.tsv（之后可以手改）。python3 -I tools/mk_splits.py"""
import os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = {}
for b in open(os.path.join(R, "source/text/para.txt"), encoding="utf-8").read().strip().split("\n\n"):
    h, _, v = b.partition("\n"); P[re.match(r"\[(.+?)\]", h)[1]] = v
ABBR = re.compile(r"(Mr|Mrs|Dr|St|Messrs|i\.e|e\.g|cf|viz|etc|p|vol|No)\.$")
out = ["# 段的编号\t新一段开头的几个词（mk_splits.py 生成，可手改）"]
for k, x in P.items():
    W = len(x.split())
    if W <= 240 or k in "EP": continue
    cands = []
    for m in re.finditer(r"(?<=[.?!”’]) (?=[A-Z“‘])", x):
        pre = x[:m.start()]
        if ABBR.search(pre.split()[-1]) or pre[-1] not in ".?!”’" or (pre[-1] in "”’" and pre[-2] not in ".?!"): continue
        if "\n" in x and x.index("\n") < m.end() and x[m.end():].split("\n")[0] is None: continue
        line_start = x.rfind("\n", 0, m.end()) + 1
        if x[line_start:line_start + 3] == ">> ": continue
        cands.append((len(pre.split()), m.end()))
    n = max(2, round(W / 175)); chosen = []
    for i in range(1, n):
        tgt = W * i / n
        c = min(cands, key=lambda c: abs(c[0] - tgt), default=None)
        if c and c not in chosen and abs(c[0] - tgt) < 60: chosen.append(c)
    for wn, pos in sorted(chosen):
        ws = x[pos:].split("\n")[0].split()
        for L in range(4, 12):
            s = " ".join(ws[:L])
            if x.count(s) == 1: out.append(f"{k}\t{s}"); break
        else: print("定不了", k, ws[:8])
open(os.path.join(R, "tools/splits.tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len(out) - 1, "个切点")
