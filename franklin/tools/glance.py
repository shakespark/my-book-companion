#!/usr/bin/env python3
"""主编验收用的速览：python3 -I tools/glance.py <页>。打印报告里的副题建议、审读第一行、练习标题、今天怎么看的标签和标题、看法标题、总体看法。"""
import re, sys, html
pid = sys.argv[1]
t = open(f"chapters/{pid}.html", encoding="utf-8").read()
r = open(f"source/reports/{pid}.md", encoding="utf-8").read()
pl = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
m = re.search(r"副题.*", r); print("副题：", m.group(0)[:160] if m else "？")
m = re.search(r"## 审读\n+(.*)", r); print("审读：", m.group(1)[:200] if m else "没审")
print("练习：", " / ".join(pl(x) for x in re.findall(r'<div class="exp"[^>]*><h3>(.*?)</h3>', t)))
for v, h in re.findall(r'<div class="today" data-verdict="(.*?)"><h4>(.*?)</h4>', t): print(f"  【{v}】{pl(h)}")
print("看法：", " / ".join(pl(x) for x in re.findall(r'<div class="views"><h4>(.*?)</h4>', t)))
m = re.search(r'<p class="verdict">(.*?)</p>', t, re.S); print("总体：", pl(m.group(1)) if m else "？")
print("生平：", " / ".join(pl(x) for x in re.findall(r'<div class="concept"[^>]*><h3>(.*?)</h3>', t)), "| 12356:", t.count("12356"), "| wip:", t.count('class="wip"'))
