#!/usr/bin/env python3
"""页壳：给页表里的每一页写一个空的 chapters/<页>.html（已有的不动）。用法（在 bastiat/ 下）：python3 -I tools/new_shell.py <页>…，之后跑 gen_text.py。"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lint_secs import secs_for
LEDGER = ('<p class="lede">他每一节都是同一个算法：先指出大家看得见的好处，再找出同一笔钱本来会去哪里、谁因此少了什么。一个例子记一笔账，四格：他举的例子、看得见的、看不见的、他的结论。</p>\n')
ROUTE = ('<p class="lede">这一篇不是一个例子一笔账，换成排他的道理：<b>主张</b>是他要你接受的，<b>理由</b>和<b>例子</b>撑着它，<b>对方</b>是他转述的反对意见，<b>回应</b>是他怎么答，<b>反话</b>不能当真话读，<b>转弯</b>是话题换了方向，<b>落脚</b>是最后停在哪里。</p>\n')
USE = '<p class="lede">拿今天的事练他的那一招。先自己想：钱、时间或者人手，本来会用在哪里？谁少了什么，却没有人看见？写下来，再点开对照。参考答案是本站编的，不是巴斯夏的原话，也不是只有这一种答法。</p>\n'
WORDS = '<p class="lede">英文是十九世纪的译本，大半好懂，有些词的意思和今天不一样。这里挑几处值得停一下的词和句，点「记下」会收进书站的词本。</p>\n'
LEG = ('<p class="lede">每张卡只判标题里冒号后面那一句话，拿今天的经济学来判，不判他这个人。</p>\n<ul class="verdicts"><li><span class="v ok">成立</span>今天多数经济学家还这么看。</li>'
       '<li><span class="v bad">被改写</span>有一部分道理，但条件、理由或结论后来换了，照原样说就不对。</li><li><span class="v dis">有争议</span>今天的经济学家还分成两边。</li></ul>\n')
HEAD = {"ledger": LEDGER, "route": ROUTE, "use": USE, "words": WORDS, "today": LEG}
for pid in sys.argv[1:]:
    if not re.fullmatch(r"0[1-9]|1\d|20", pid): sys.exit(f"没有页 {pid}（01–20）")
    p = f"chapters/{pid}.html"
    if os.path.exists(p): print("已有，跳过", p); continue
    s = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{pid} · 看得见的与看不见的 · 对照导读</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/chapters.js"></script>
<script src="../assets/ba.js"></script>
</head>
<body data-page="{pid}">
<main>

'''
    for i, n in secs_for(pid):
        s += f'<h2 id="{i}">{n}</h2>\n' + ("<!-- TEXT:BEGIN -->\n<!-- TEXT:END -->\n\n" if i == "fulltext" else HEAD.get(i, "") + '<p class="wip">待写</p>\n\n')
    s += "</main>\n" + "</body>\n</html>\n"
    open(p, "w", encoding="utf-8").write(s)
print("done")
