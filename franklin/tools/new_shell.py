#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 franklin/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
sys.path.insert(0, "tools")
SECS = [("argue", "读之前：这一章讲什么"), ("things", "读之前：当时的人和事"), ("fulltext", "全文"), ("words", "英文里的词和句"), ("route", "读完：这一章的事，一件一件"),
        ("use", "读完：能拿来用"), ("life", "书外面的事"), ("said", "这一章他讲了什么"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。</p>\n<ul class="verdicts"><li><span class="v ok">对得上</span>别的史料，或者今天的研究，站在他这边。</li>'
       '<li><span class="v mid">要补一句</span>大体不错，但他少说了一截，或者今天知道得更细。</li><li><span class="v bad">对不上</span>别的史料或今天的研究不支持。</li>'
       '<li><span class="v dis">有争议</span>史家或研究者还没有定论。</li></ul>\n')
KEY = '<p class="lede">把这一章的事按先后排出来：<b>经过</b>是发生了什么，<b>转弯</b>是日子从这里拐了方向，<b>办法</b>是他想出来、做成了的主意，<b>失误</b>是他自己认的错（他借印刷的行话叫 errata，勘误），<b>感想</b>是他停下来说的道理，<b>落脚</b>是这一章停在哪里。</p>\n'
TEST = '<p class="lede">从这一章里挑出能照着做的办法，写成今天的小练习：他的办法是什么，今天具体怎么做，要留意什么。练习是本站照他的意思编的，不是他的原话。</p>\n'
WORDS = '<p class="lede">英文是富兰克林的原文，十八世纪写的，拼法和用词有些和今天不一样。这里挑几处值得停一下的词和句，点「记下」会收进书站的词本。</p>\n'
for pid in sys.argv[1:]:
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 富兰克林自传 · 对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/bf.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in SECS:
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else (LEG if i == "today" else KEY if i == "route" else TEST if i == "use" else WORDS if i == "words" else "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
