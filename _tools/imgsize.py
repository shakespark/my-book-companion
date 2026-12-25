#!/usr/bin/env python3
"""给页面里站内图片补上 width / height，懒加载时先占住地方，点段号跳转才跳得准：python3 -I ../_tools/imgsize.py chapters/*.html"""
import os, re, struct, sys
def size(p):
    b = open(p, "rb").read()
    if b[:8] == b"\x89PNG\r\n\x1a\n": return struct.unpack(">II", b[16:24])
    i = 2
    while i < len(b):
        if b[i] != 0xFF: i += 1; continue
        m = b[i + 1]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9]); return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    sys.exit("读不出尺寸 " + p)
def add(t, base):
    def f(m):
        if " width=" in m.group(0): return m.group(0)
        w, h = size(os.path.join(base, m.group(1)))
        return m.group(0)[:-1] + f' width="{w}" height="{h}">'
    return re.sub(r'<img src="(?!https?:)([^"]+)"[^>]*>', f, t)
if __name__ == "__main__":
    for p in sys.argv[1:]:
        s = open(p, encoding="utf-8").read(); n = add(s, os.path.dirname(p))
        if n != s: open(p, "w", encoding="utf-8").write(n)
    print(f"✓ {len(sys.argv) - 1} 页的图片都有宽高")
