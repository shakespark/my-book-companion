#!/usr/bin/env python3
"""查译文里停在半句上的节（末尾不是句号、问号、叹号、冒号、引号、破折号）：python3 -I tools/cutcheck.py [页…]"""
import glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../text/zh")
for p in sorted(glob.glob(R + "/*.txt")):
    pid = os.path.basename(p)[:-4]
    if sys.argv[1:] and pid not in sys.argv[1:]: continue
    body = open(p, encoding="utf-8").read().partition("\n## 注")[0]
    bad = []
    for m in re.finditer(r"\[(\d{3}[a-e])\]\n(.*?)(?=\n\[\d{3}[a-e]\]\n|\Z)", body, re.S):
        t = re.sub(r"\[\^[^\]]*\]", "", m.group(2)).strip()
        if not re.search(r"[。？！：…—”’]$", t): bad.append(f"{m.group(1)}「{t[-12:]}」")
    print(pid, len(bad), " ".join(bad))
