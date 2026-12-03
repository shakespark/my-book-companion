#!/usr/bin/env python3
"""和原书连续 12 个汉字相同的检查（版权红线）：python3 -I tools/overlap.py chapters/06.html …
共用的 ~/tutorials-deploy/scripts/overlap.py 按英文词切分，查不了中文，这本书用这一个（照乡土中国导读的改）。
比对时两边都只留汉字（标点、引号、空格的写法不算差别，整句照抄换了标点也查得出）。
原书语料：source/text/ 的正文、成段引文 {引}（多是现代译文，也有版权）、出处、图注。章名行和小节名行（`#`、`## `）不算：页面要照写原书小节名。
豁免：引用块 blockquote.quote（处数和字数由 lint.py 管）、经文块里的 blockquote.pd-orig（lint.py 核对出自 source/pd/），
  以及 source/pd/*.txt 里公有领域古文的片段（陆机、刘勰这类古人的原话，主编或底稿放进去）。正常时一页打印一行。"""
import glob, html, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N = 12
MARK = re.compile(r"^(?:\[\d+\]|\{[^}]*\}) |\{注\d+\}")     # 行首标记和附录行内的注号，比对前去掉
HZ = lambda s: "".join(re.findall(r"[一-鿿]", MARK.sub("", s)))


def grams(s): return {s[i:i + N] for i in range(len(s) - N + 1)}


src, pd = set(), set()
for f in sorted(glob.glob(os.path.join(ROOT, "source/text/*.txt"))):
    for line in open(f, encoding="utf-8").read().splitlines():
        if line.startswith("#") or re.match(r"\{图 ", line): continue
        src.update(grams(HZ(line)))
for f in glob.glob(os.path.join(ROOT, "source/pd/*.txt")):
    pd |= grams(HZ(open(f, encoding="utf-8").read()))
if not src: sys.exit("✗ source/text/ 里没有原文，查不了")

bad = 0
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<blockquote class=\"(?:quote|pd-orig)\">.*?</blockquote>", " ", t, flags=re.S)
    z = HZ(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    hit = [i for i in range(len(z) - N + 1) if z[i:i + N] in src and z[i:i + N] not in pd]
    runs, cur = [], None                      # 连着的命中并成一段，报原样的最长片段
    for i in hit:
        if cur and i <= cur[1] + 1: cur[1] = i
        else: cur = [i, i]; runs.append(cur)
    nq = len(re.findall(r'<blockquote class="quote">', open(path, encoding="utf-8").read()))
    if runs:
        bad += 1
        print(f"✗ {path}  和原书连续 {N} 个汉字以上相同 {len(runs)} 处（要么改成自己的话，要么放进引用块并守引用上限）：")
        for a, b in runs[:8]: print(f"    {z[a:b + N]}")
    else:
        print(f"✓ {path}  全部通过（引用块 {nq} 处）")
sys.exit(1 if bad else 0)
