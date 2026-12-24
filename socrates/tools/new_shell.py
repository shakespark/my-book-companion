#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 socrates/ 下）：python3 -I tools/new_shell.py <页>…
之后 python3 -I tools/gen_text.py --en-only <页> 先填英文，译文到了再跑一次 gen_text.py <页>。"""
import os, re, sys
sys.path.insert(0, "tools")
WIP = '<p class="wip">待写</p>\n\n'
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。</p>\n<ul class="verdicts"><li><span class="v ok">站得住</span>今天多数研究者接受这一句。</li>'
       '<li><span class="v mid">部分站得住</span>方向对，但要加限定或换个说法。</li><li><span class="v bad">多数不买账</span>多数研究者认为这一句有漏洞。</li>'
       '<li><span class="v dis">有争议</span>至今两边都有人，各有道理。</li></ul>\n')
for pid in sys.argv[1:]:
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    secs = [("argue", "读之前：这一段在争什么"), ("people", "读之前：出场的人"), ("background", "读之前：需要的背景")]
    if pid == "03b": secs.append(("skipped", "读之前：中间跳过的部分"))
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 苏格拉底之死对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/sc.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in secs: s += f'<h2 id="{i}">{n}</h2>\n{WIP}'
    s += '<h2 id="fulltext">全文</h2>\n<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n'
    for i, n in [("route", "读完：论证路线"), ("concepts", "读完：概念")]: s += f'<h2 id="{i}">{n}</h2>\n{WIP}'
    s += f'<h2 id="today">今天怎么看</h2>\n{LEG}{WIP}<h2 id="views">本站怎么看</h2>\n{WIP}<h2 id="recap">精彩回顾</h2>\n{WIP}</main>\n</body>\n</html>\n'
    open(p, "w", encoding="utf-8").write(s)
print("done")
