#!/usr/bin/env python3
"""取原书 38 幅插图（Wikisource 抠好的 PNG，公有领域）→ assets/img/figNN.png，已有的跳过。
用法：python3 -I tools/fetch_figs.py     清单来自 source/raw/commons-info.json；限流规则用 ~/tutorials-deploy/scripts/fetch_img.py 里的 fetch。"""
import json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
src = open(os.path.expanduser("~/tutorials-deploy/scripts/fetch_img.py"), encoding="utf-8").read()
ns = {"__name__": "fetch_img"}
exec(compile(src[:src.index("OK = re.compile")], "fetch_img.py", "exec"), ns)
todo = []
for p in json.load(open("source/raw/commons-info.json"))["query"]["pages"].values():
    m = re.search(r"Figure ?(\d+)\.png", p["title"])
    if m: todo.append((int(m[1]), p["imageinfo"][0]["url"]))
for n, u in sorted(todo):
    f = f"assets/img/fig{n:02}.png"
    if os.path.exists(f) and os.path.getsize(f) > 500: continue
    d = ns["fetch"](u, 40)
    if d[:4] != b"\x89PNG": print("不是 PNG：", n); continue
    open(f, "wb").write(d); print("已取", n, len(d), flush=True)
print("齐了" if all(os.path.exists(f"assets/img/fig{n:02}.png") for n, _ in todo) else "还缺")
