#!/usr/bin/env python3
"""把底稿 source/line/NN.md 里的节表 TSV 并进 source/SECS.tsv，再盖上主编的改动（OVER）。SECS.tsv 里已有的行（样板 07、11 和手填的 zs）不丢。
只在底稿齐了以后跑一次；之后直接改 SECS.tsv。用法：python3 -I tools/merge_secs.py"""
import os, re, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OVER = {  # (章, 节): 档 —— 主编裁的，全书先读压在三分之一左右
    (23, 14): "有空", (26, 9): "有空", (1, 1): "先读",
}
P = "source/SECS.tsv"
head, *old = open(P, encoding="utf-8").read().splitlines()
rows = {}
for l in old:
    f = (l.split("\t") + [""] * 6)[:6]; rows[int(f[0]), int(f[1])] = f
for p in sorted(glob.glob("source/line/??.md")):
    for l in open(p, encoding="utf-8").read().splitlines():
        if re.match(r"\d+\t\d+\t", l):
            f = (l.split("\t") + [""] * 6)[:6]; k = int(f[0]), int(f[1])
            f[5] = f[5] or rows.get(k, [""] * 6)[5]; rows[k] = f
for k, t in OVER.items():
    if k in rows: rows[k][3] = t
open(P, "w", encoding="utf-8").write("\n".join([head] + ["\t".join(rows[k]) for k in sorted(rows)]) + "\n")
W = {}
for l in open("source/text/index.tsv", encoding="utf-8").read().splitlines()[1:]:
    f = l.split("\t"); W[int(f[0]), int(f[1])] = int(f[3])
by = {}
for k, w in W.items():
    if k[0]: a = by.setdefault(k[0], [0, 0]); a[1] += w; a[0] += w * (rows.get(k, [""] * 6)[3] == "先读")
print("缺：", [k for k in W if k[0] and k not in rows])
print("先读 {:.0%}：".format(sum(a for a, _ in by.values()) / sum(b for _, b in by.values())), " ".join(f"{c}:{a/b:.0%}" for c, (a, b) in by.items()))
