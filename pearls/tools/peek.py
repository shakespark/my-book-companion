#!/usr/bin/env python3
"""主编验收用：打印一页的几节正文（去标签）。python3 -I tools/peek.py chapters/04.html [节名的开头…]"""
import re, sys
t = open(sys.argv[1], encoding="utf-8").read()
t = re.sub(r"<svg.*?</svg>|<script>.*?</script>", "[图]", t, flags=re.S)
t = re.sub(r'data-(?:verdict|kind)="([^"]+)">', r'>【\1】', t)
for n in sys.argv[2:] or ["读完", "练一练", "今天怎么看", "本站怎么看"]:
    i = t.find(f"<h2>{n}")
    if i < 0: continue
    j = t.find("<h2>", i + 5)
    print("=====", n); print(re.sub(r"\n\s*\n+", "\n", re.sub(r"<[^>]+>", "", t[i:j if j > 0 else len(t)])).strip())
