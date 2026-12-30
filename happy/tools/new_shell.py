#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 happy/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
sys.path.insert(0, "tools")
SECS = [("argue", "读之前：这一章讲什么"), ("things", "读之前：当时的人和事"), ("fulltext", "全文"), ("words", "英文里的词和句"), ("route", "读完：一步一步怎么走的"),
        ("use", "读完：能拿来用"), ("life", "罗素这个人"), ("said", "他到底说了什么"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。</p>\n<ul class="verdicts"><li><span class="v ok">今天还成立</span>今天的研究或多数人的看法仍然站在他这边。</li>'
       '<li><span class="v mid">要补一句</span>大方向对，今天要加条件，或者知道得更细。</li><li><span class="v bad">后来改了</span>今天不再这样看。</li>'
       '<li><span class="v dis">有争议</span>今天还没有定论。</li></ul>\n')
KEY = '<p class="lede">把这一章的步子排出来：<b>主张</b>是他要你接受的话，<b>理由</b>是凭什么，<b>例子</b>是搬来的人和事，<b>对方</b>是他替别人说的、他要反驳的想法，<b>回应</b>是他怎么答，<b>药方</b>是他开的办法，<b>落脚</b>是最后停在哪里。</p>\n'
TEST = '<p class="lede">从这一章里挑出能照着做的办法，写成今天的小练习：他的办法是什么，今天具体怎么做，要留意什么。练习是本站照他的意思编的，不是他的原话。</p>\n'
WORDS = '<p class="lede">英文是罗素的原文，1930 年写的，句子干净，是学英文的好材料。这里挑几处值得停一下的词和句，点「记下」会收进书站的词本。</p>\n'
for pid in sys.argv[1:]:
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 幸福之路 · 对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/hp.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in SECS:
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else (LEG if i == "today" else KEY if i == "route" else TEST if i == "use" else WORDS if i == "words" else "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
