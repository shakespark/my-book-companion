#!/usr/bin/env python3
"""主编收稿：python3 -I tools/accept.py <页id> ["<标题>" "<一句话>"] —— 把页加进 PP_READY；标题、一句话不给就用 gen_chapters.py 里的。"""
import json, os, re, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/chapters.js")
s = open(p, encoding="utf-8").read(); pid = sys.argv[1]
order = ["00"] + re.findall(r'\{"id": "(\w+)", "ch"', s)
if pid not in order: sys.exit(f"没有页 {pid}")
if len(sys.argv) == 4 and pid != "00":
    t, d = sys.argv[2:4]
    if len(t) > 10 or len(d) > 24: sys.exit("标题不超过 10 个字，一句话不超过 24 个字")
    s = re.sub(r'(\{"id": "%s",.*?"t": )"[^"]*", "d": "[^"]*"' % pid, lambda m: f'{m.group(1)}{json.dumps(t, ensure_ascii=False)}, "d": {json.dumps(d, ensure_ascii=False)}', s)
    ed = json.loads(re.search(r"PP_EDITED = (\{.*?\});", s).group(1)); ed[pid] = [t, d]
    s = re.sub(r"PP_EDITED = \{.*?\};", lambda m: f"PP_EDITED = {json.dumps(ed, ensure_ascii=False)};", s)
ready = json.loads(re.search(r"PP_READY = (\[.*?\]);", s).group(1))
ready = sorted(set(ready) | {pid}, key=order.index)
s = re.sub(r"PP_READY = \[.*?\];", f"PP_READY = {json.dumps(ready)};", s)
open(p, "w", encoding="utf-8").write(s); print("READY:", " ".join(ready))
