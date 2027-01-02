#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py
读 source/text/index.tsv（节、段号、字数、译本小标题和开头）和 source/SECS.tsv（主编定的档和一句话）。页表在下面 PAGES。
不手改 chapters.js；PP_READY 由 tools/accept.py 填，重新生成时保留；accept.py 改过的 t、d 也保留。"""
import json, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)
PARTS = [(1, "第一部分　基础", "第 1–5 章"), (2, "第二部分　性能", "第 6–10 章"), (3, "第三部分　应用", "第 11–15 章"), (4, "书后", "跋和附录")]
# 页 id → (章, 节（None = 这一章全部）, need, 显示的章名（None = 第 N 章）, 标题, 一句话)
# need：sim 有单步演示；drill 有「练一练」；light 轻量页（小节少，主编写）
SD = ["sim", "drill"]
PAGES = [
    ("01", 1, None, SD, None, "开篇", "给磁盘文件排序，先弄清到底要排什么"),
    ("02", 2, None, SD, None, "啊哈！算法", "二分搜索、向量旋转、变位词三个小问题"),
    ("03", 3, None, SD, None, "数据决定程序结构", "把一堆 if 换成一张表"),
    ("04", 4, None, SD, None, "编写正确的程序", "守住一条不变式，写对二分搜索"),
    ("05", 5, None, SD, None, "编程小事", "脚手架、断言、自动测试和几个怪 bug"),
    ("06", 6, None, ["drill"], None, "程序性能分析", "一个程序能在哪几层上提速"),
    ("07", 7, None, SD, None, "粗略估算", "动手之前先在信封背面算一遍"),
    ("08", 8, None, SD, None, "算法设计技术", "同一个问题，从立方算法改到线性"),
    ("09", 9, None, SD, None, "代码调优", "找到热点再动手，二分搜索大手术"),
    ("10", 10, None, SD, None, "节省空间", "一张大半是空的地图怎么存"),
    ("11", 11, None, SD, None, "排序", "插入排序和几种快速排序"),
    ("12", 12, None, SD, None, "取样问题", "从 n 个数里公平地抽出 m 个"),
    ("13", 13, None, SD, None, "搜索", "同一组数，五种存法"),
    ("14", 14, None, SD, None, "堆", "一个数组装下一棵树"),
    ("15", 15, None, SD, None, "字符串", "后缀数组和会写句子的程序"),
    ("ep", 16, None, ["light"], "跋", "两篇跋", "作者隔了十几年回头看这本书"),
    ("qz", 17, [2], ["light"], "附录 B", "估算测验", "给范围，看看你有几成把握"),
    ("ct", 17, [3], ["light"], "附录 C", "时空开销速查", "书里的数和今天机器上的数"),
    ("rl", 17, [4], ["light"], "附录 D", "调优法则速查", "二十几条法则，今天哪些归编译器"),
]
clean = lambda s: re.sub(r"\{注[^}]*\}", "", s).strip()


def opening(s):
    """译本这一节开头的几个字，一字不差，读者在电子书里搜它：取到第一个标点（至少 6 个字），最多 14 个字。"""
    m = re.match(r"[^，。：；！？、「」『』（）《》“”—…,:;!?`$*{]{6,}", s)
    x = m.group(0) if m else re.split(r"[`$*{]", s)[0]
    n = 14
    while n < len(x) and re.match(r"[A-Za-z0-9]{2}", x[n - 1:n + 1]): n += 1      # 不从英文单词中间切开
    return x[:n].strip()


rows, chap = {}, {}
for line in open(S("source/text/index.tsv"), encoding="utf-8").read().splitlines()[1:]:
    c, k, rng, w, code, en_h, zh_h, en, zw, zs = (line.split("\t") + [""] * 10)[:10]
    c, k = int(c), int(k); a, b = map(int, rng.split("–")); z = clean(zh_h)
    if k == 0: chap[c] = z
    rows[(c, k)] = dict(p=[a, b], zw=int(zw), code=int(code), zh="章首" if k == 0 else z, t="开场" if k == 0 else re.sub(r"^\d+\.\d+ |^附录\w ", "", z), lab="章首" if k == 0 else f"{c}.{k}" if c <= 15 else z.split()[0], zs=opening(zs))
chap[16], chap[17] = "跋", "附录"
tab = {}
for line in open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:]:
    if line.strip():
        c, k, tier, ln = line.split("\t"); tab[(int(c), int(k))] = dict(tier=tier, line=ln)
old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {}
m = re.search(r"window\.PP_EDITED = (\{.*?\});", old); edited = json.loads(m.group(1)) if m else {}
m = re.search(r"window\.PP_READY = (\[.*?\]);", old); ready = json.loads(m.group(1)) if m else []

J = lambda x: json.dumps(x, ensure_ascii=False)
js = ["// 全站目录。tools/gen_chapters.py 生成，不手改；PP_READY 和 PP_EDITED（改过的标题、一句话）由 tools/accept.py 填。tools/lint.py 从这里读页和节。",
      "// PP_SECS 一节一行：k 节号，lab 显示的节号（4.2），p 段号范围（source/text/NN.txt 的 [k]），zw 译本字数，code 代码行，t 译本小标题，zs 这一节开头几个字（在电子书里搜），tier 档，line 这一节起什么作用。",
      "window.PP_PARTS = " + J([dict(n=n, zh=z, d=d) for n, z, d in PARTS]) + ";",
      "window.PP_CHAPTERS = " + J([dict(n=c, part=(c + 4) // 5 if c <= 15 else 4, zh=chap[c]) for c in range(1, 18)]) + ";", "window.PP_SECS = {"]
pages, miss = [], []
for c in range(1, 18):
    js.append(f'  "{c:02d}": [')
    for (a, k), r in sorted(rows.items()):
        if a != c: continue
        if (c, k) not in tab:
            if c != 17: miss.append(f"{c}.{k}")
            continue
        js.append("    " + J(dict(k=str(k), **{x: r[x] for x in ("lab", "p", "zw", "code", "t", "zs")}, **tab[(c, k)])) + ",")
    js.append("  ],")
js += ["};", "window.PP_PAGES = ["]
for pid, c, secs, need, lab, t, d in PAGES:
    secs = [str(k) for (a, k) in sorted(tab) if a == c] if secs is None else [str(k) for k in secs]
    t, d = edited.get(pid, [t, d])
    js.append("  " + J(dict(id=pid, ch=c, secs=secs, need=need, **({"lab": lab} if lab else {}), t=t, d=d)) + ",")
js += ["];", 'window.PP_EXTRA = { "00": { t: "开读之前", d: "这本书怎么读，哪些先读，哪些过时了" } };',
       f"window.PP_EDITED = {J(edited)};", f"window.PP_READY = {json.dumps(ready)};"]
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
if miss: print("✗ SECS.tsv 缺：", miss)
for (c, k) in tab:
    zt = re.sub(r"[\s`$*]+", "", open(S(f"source/text/zh/{c:02d}.txt"), encoding="utf-8").read())
    if re.sub(r"[\s`$*]+", "", rows[(c, k)]["zs"]) not in zt or len(rows[(c, k)]["zs"]) < 4: print(f"✗ {c}.{k} 的 zs 不能当搜索词：{rows[(c, k)]['zs']}")
for _, _, _, _, _, t, d in PAGES:
    if len(t) > 10 or len(d) > 24: print("✗ 太长：", t, d)
tot = sum(rows[x]["zw"] for x in tab); core = sum(rows[x]["zw"] for x in tab if tab[x]["tier"] == "先读")
print(f"{len(PAGES)} 页，{len(tab)} 节；先读 {core} / {tot} 字（{100 * core // tot}%）")
