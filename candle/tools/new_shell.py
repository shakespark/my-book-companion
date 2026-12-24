#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 candle/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
sys.path.insert(0, "tools")
SIMS = {"2a", "2b", "3a", "4a", "5a", "5b", "6b", "7b"}
SECS = [("argue", "读之前：这一页要弄明白什么"), ("things", "读之前：先认几样东西"), ("fulltext", "全文"), ("exps", "读完：这一页的实验"),
        ("concepts", "读完：化学概念"), ("play", "动手点一点"), ("try", "在家试一试"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。</p>\n<ul class="verdicts"><li><span class="v ok">今天还成立</span>今天的教科书仍然这样讲。</li>'
       '<li><span class="v mid">要补一句</span>大方向对，今天要加条件，或者知道得更细。</li><li><span class="v bad">后来改了</span>今天不再这样讲。</li>'
       '<li><span class="v dis">有争议</span>今天还没有定论。</li></ul>\n')
for pid in sys.argv[1:]:
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 蜡烛的故事对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/cd.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in SECS:
        if i == "play" and pid not in SIMS: continue
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else (LEG if i == "today" else "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + (f'<script src="../assets/sim-{pid}.js"></script>\n' if pid in SIMS else "") + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
