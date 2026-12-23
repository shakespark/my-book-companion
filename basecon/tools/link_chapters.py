#!/usr/bin/env python3
"""全书写完后补页间链接：python3 -I tools/link_chapters.py [--write]
每页正文（p、li、dd，不进勘误、分节地图、svg、script、h 标题、已有的 <a>）里，对别的章每章只链第一处「第 N 章」；13、23 按同一段的关键词分到 a / b，分不出就到 a。
想链到概念锚点的，写进 ANCHOR（页, 章）-> 目标。默认只打印，--write 才写。已经链过那一页的（任何形式）不再加。"""
import glob, os, re, sys
W = "--write" in sys.argv
ANCHOR = {("04", 18): "18.html#c-property-rights", ("19", 20): "20.html#c-pay-as-you-go", ("09", 14): "14.html", ("16", 17): "17.html#c-deflation"}
B13 = "石油|油砂|储量|现值|库存|备货|果树"; B23 = "文化|殖民|奴隶|人口|帝国|制度|法治"
ready = set(re.findall(r'"(\w+)"', re.search(r"BE_READY = \[(.*?)\]", open("assets/chapters.js", encoding="utf-8").read()).group(1)))
def target(pid, n, ctx):
    if (pid, n) in ANCHOR: return ANCHOR[pid, n]
    if n in (13, 23): return f"{n}{'b' if re.search(B13 if n == 13 else B23, ctx) else 'a'}.html"
    return f"{n:02d}.html"
tot = 0
for f in sorted(glob.glob("chapters/*.html")):
    pid = os.path.basename(f)[:-5]
    if pid == "00": continue
    own = int(re.match(r"\d+", pid).group())
    s = open(f, encoding="utf-8").read()
    linked = set(re.findall(r'href="(\d\d[ab]?)\.html', s)); done = {int(re.match(r"\d+", x).group()) for x in linked}
    skip = [m.span() for m in re.finditer(r'<svg.*?</svg>|<script.*?</script>|<a [^>]*>.*?</a>|<ol class="secmap">.*?</ol>|<h[1-4].*?</h[1-4]>|<blockquote.*?</blockquote>|<button.*?</button>|<[^>]*>', s, flags=re.S)]
    for m in re.finditer(r"<h2>译本勘误</h2>.*?(?=<h2>)", s, flags=re.S): skip.append(m.span())
    out = []
    for m in re.finditer(r"第 (\d{1,2}) 章", s):
        n = int(m.group(1))
        if n == own or n in done or any(a <= m.start() < b for a, b in skip): continue
        ctx = s[max(0, m.start() - 90):m.end() + 60]
        t = target(pid, n, re.sub(r"<[^>]+>", "", ctx))
        if t.split(".")[0] not in ready: print(f"{pid}: 第 {n} 章的页没上线，跳过"); continue
        done.add(n); out.append((m.span(), t)); print(f"{pid} → {t}：…{re.sub(r'<[^>]*>|<[^>]*$|^[^<]*>', '', s[m.start()-26:m.end()+18])}…".replace("\n", " "))
    for (a, b), t in reversed(out): s = s[:a] + f'<a href="{t}">{s[a:b]}</a>' + s[b:]
    tot += len(out)
    if W and out: open(f, "w", encoding="utf-8").write(s)
print(f"{'写入' if W else '试跑'} {tot} 处")
