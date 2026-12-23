#!/usr/bin/env python3
"""主编收稿：python3 -I tools/accept.py <页id> "<标题>" "<一句话>" —— 填 chapters.js 里这一页的 t、d，并把页加进 BE_READY。
标题不超过 10 个字，一句话不超过 24 个字（按字符数算），超了拒收；不能含英文直引号。00（开读之前）的 t、d 写在 gen_chapters.py 的 EXTRA 里，这里只把它加进 BE_READY。
照 Economics: A Very Short Introduction 导读的 accept.py 改。"""
import os, re, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/chapters.js")
if len(sys.argv) != 4: sys.exit(__doc__)
pid, t, d = sys.argv[1:4]
if pid != "00":
    if len(t) > 10: sys.exit(f"标题 {len(t)} 个字，超过 10：{t}")
    if len(d) > 24: sys.exit(f"一句话 {len(d)} 个字，超过 24：{d}")
    if '"' in t + d or "\\" in t + d: sys.exit("标题和一句话里不能有英文直引号或反斜杠")
s = open(p, encoding="utf-8").read()
s, n = re.subn(r'(\{ id: "%s",.*?t: )"[^"]*", d: "[^"]*"' % re.escape(pid), lambda m: f'{m.group(1)}"{t}", d: "{d}"', s)
if n != 1 and pid != "00": sys.exit(f"BE_PAGES 里找不到页 {pid}")
m = re.search(r"window\.BE_READY = \[(.*?)\];", s)
ready = [x.strip().strip('"') for x in m.group(1).split(",") if x.strip()]
if pid not in ready: ready.append(pid)
order = ["00"] + re.findall(r'\{ id: "(\w+)", ch:', s)
ready.sort(key=order.index)
s = s.replace(m.group(0), "window.BE_READY = [" + ", ".join(f'"{x}"' for x in ready) + "];")
open(p, "w", encoding="utf-8").write(s)
print("READY:", " ".join(ready))
