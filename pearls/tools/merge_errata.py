#!/usr/bin/env python3
"""主编收稿：把报告里「译文问题」的表并进总表。python3 -I tools/merge_errata.py <页id> [要跳过的行号，从 1 数…]"""
import os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
pid, skip = sys.argv[1], set(map(int, sys.argv[2:]))
rep = open(f"{R}/source/reports/{pid}.md", encoding="utf-8").read()
i = rep.find("译文问题", rep.find("\n## "))
m = re.search(r"^## [^\n]*译文问题.*?(?=^## |\Z)", rep, re.S | re.M)
rows = [l for l in m.group(0).splitlines() if l.startswith("|") and not re.match(r"\|[\s\-:|]+\|$", l)][1:] if m else []
p = f"{R}/source/zh/写作中发现的译文问题.md"
s = open(p, encoding="utf-8").read()
out = []
for k, l in enumerate(rows, 1):
    c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
    if k in skip: continue
    if len(c) == 4: c.insert(1, "")
    if len(c) != 5: sys.exit(f"第 {k} 行不是 4 或 5 栏，没有写入：{l}")
    if c[2] and (c[2] in s if len(c[2]) >= 8 else any(r.startswith(f"| {c[0]} |") and f"| {c[2]} |" in r for r in s.splitlines())): print(f"总表里像是已有，跳过：{c[0]} {c[2][:30]}"); continue
    out.append("| " + " | ".join(c) + " |")
j = s.index("## 拿不准的")
s = s[:j].rstrip("\n") + "\n" + "".join(x + "\n" for x in out) + "\n" + s[j:]
open(p, "w", encoding="utf-8").write(s)
print(f"{pid}：表里 {len(rows)} 条，并进 {len(out)} 条")
