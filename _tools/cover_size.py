#!/usr/bin/env python3
"""给首页每张书卡写上封面的真实宽高（data-cover="300x450"），封面没到时新书台先占住位置：python3 -I _tools/cover_size.py
可以反复跑：换了封面会改成新的尺寸；data-cover="none" 的不动。"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgsize import size
H = os.path.expanduser("~/tutorials-home/"); n = 0
def f(m):
    global n
    tag, rest = m.group(1), m.group(2)
    if 'data-cover="none"' in tag: return m.group(0)
    slug = re.search(r'<h2[^>]*>\s*<a[^>]* ?href="/?([^"/]+)/?"', rest)
    if not slug: sys.exit("找不到目录名：" + tag)
    w, h = size(f"{H}covers/{slug.group(1)}.jpg"); n += 1
    tag = re.sub(r' data-cover="[^"]*"', "", tag)
    return tag.replace(" style=", f' data-cover="{w}x{h}" style=', 1) + rest
s = open(H + "index.html", encoding="utf-8").read()
t = re.sub(r'(<article class="tut"[^>]*>)(.*?</article>)', f, s, flags=re.S)
if t != s: open(H + "index.html", "w", encoding="utf-8").write(t)
print(f"✓ {n} 本书的封面尺寸已写好")
