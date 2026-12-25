#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 montaigne/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
sys.path.insert(0, "tools")
SECS = [("argue", "读之前：这一篇在问什么"), ("things", "读之前：人物和典故"), ("fulltext", "全文"), ("route", "读完：他是怎么绕过来的"),
        ("stories", "读完：他搬来的故事"), ("life", "蒙田这个人"), ("said", "他到底说了什么"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。</p>\n<ul class="verdicts"><li><span class="v ok">今天还成立</span>今天的研究或多数人的看法仍然站在他这边。</li>'
       '<li><span class="v mid">要补一句</span>大方向对，今天要加条件，或者知道得更细。</li><li><span class="v bad">后来改了</span>今天不再这样看。</li>'
       '<li><span class="v dis">有争议</span>今天还没有定论。</li></ul>\n')
KEY = '<p class="lede">他爱跑题。这里把一路的脚步排出来：<b>主路</b>是他真正在说的事，<b>故事</b>是拿来撑腰的例子，<b>岔开</b>是跑题，<b>转弯</b>是他改了主意或把话反过来说，<b>落脚</b>是最后停在哪里。</p>\n'
for pid in sys.argv[1:]:
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 蒙田随笔对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/mt.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in SECS:
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else (LEG if i == "today" else KEY if i == "route" else "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
