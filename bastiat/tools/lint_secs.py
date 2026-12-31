"""每一页的小节：id、标题、先后。lint.py 和 new_shell.py 共用。正文八页（01–08）记账，附录十二页（09–20）排论证路线。"""
SECS = [("argue", "读之前：这一页讲什么"), ("things", "读之前：1848 年前后的人和事"), ("fulltext", "全文"), ("words", "英文里的词和句"), ("ledger", "读完：这一节的账"), ("route", "读完：论证一步一步"),
        ("concepts", "读完：几个词说清楚"), ("use", "能拿来用：找出看不见的那一半"), ("said", "作者到底说了什么"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]


def secs_for(pid): return [x for x in SECS if x[0] != ("route" if int(pid) <= 8 else "ledger")]
