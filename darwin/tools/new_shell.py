#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 darwin/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SECS = [("argue", "读之前：这一页讲什么"), ("things", "读之前：当时的人和事"), ("fulltext", "全文"), ("words", "英文里的词和句"), ("route", "读完：这一页的事，一件一件"),
        ("use", "读完：能拿来用"), ("life", "书外面的事"), ("said", "这一页说了什么"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
LEG = ('<p class="lede">结论判的是卡片标题里冒号后面那一句。讲往事的和讲科学的，用两套标签。</p>\n<p class="verdict-h">判他的回忆（事情是不是这样）</p>\n<ul class="verdicts"><li><span class="v ok">对得上</span>信、笔记本、别人的记录站在这边。</li>'
       '<li><span class="v mid">要补一句</span>大体不错，但少说了一截，或者记混了一点。</li><li><span class="v bad">对不上</span>别的史料不支持。</li></ul>\n'
       '<p class="verdict-h">判科学结论（放到今天还成不成立）</p>\n<ul class="verdicts"><li><span class="v ok">站得住</span>今天的研究还这么看。</li><li><span class="v mid">要改写</span>方向对，说法或者理由后来换了。</li><li><span class="v bad">站不住</span>今天的研究已经不这么看。</li></ul>\n'
       '<ul class="verdicts"><li><span class="v dis">有争议</span>两套都用：史家或研究者还没有定论。</li></ul>\n')
KEY = '<p class="lede">把这一页的事按先后排出来：<b>经过</b>是发生了什么，<b>转弯</b>是日子从这里拐了方向，<b>想法</b>是他看出来的道理、提出来的理论，<b>办法</b>是他怎么干活、怎么过日子，<b>自评</b>是他对自己的评价，<b>落脚</b>是这一页停在哪里。</p>\n'
TEST = '<p class="lede">从这一页里挑出能照着做的办法，写成今天的小练习：他的办法是什么，今天具体怎么做，要留意什么。练习是本站照原文的意思编的，不是原话。</p>\n'
WORDS = '<p class="lede">英文是十九世纪写的，大半好懂，有些词的意思和今天不一样。这里挑几处值得停一下的词和句，点「记下」会收进书站的词本。</p>\n'
for pid in sys.argv[1:]:
    if not re.fullmatch(r"0[1-9]|1[0-8]", pid): sys.exit(f"没有页 {pid}（01–18）")
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 达尔文自传 · 对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/da.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in SECS:
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else (LEG if i == "today" else KEY if i == "route" else TEST if i == "use" else WORDS if i == "words" else "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
