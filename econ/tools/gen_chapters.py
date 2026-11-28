#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
读 source/text/index.tsv（原书和译本对好的节：段号、词数、两边的小标题、开头）和 source/SECS.tsv（主编定的本站节名、档、line，可省的 zs；底稿 source/line/ 是它的来源）。
SECS.tsv 可以缺行、可以留空：本站节名空着就用译本小标题顶替（章首用「章首」），档和 line 空着就空着。
SECS.tsv 的 zs 列：这一节译本开头的几个字当不了搜索词时，换成这一节里另一截原句（一字不差），这里照样核对。
页表写在下面 PAGES 里；secs 写 None 的页（05）取这一章 index.tsv 里的全部节（第 5 章的分节由 extract.py 的 SPLIT 定）。
已有的 chapters.js 里每页的 t、d 和 EC_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照 Thinking in Systems 导读的 gen_chapters.py 改。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 章：n、原书章名、译本章名（照抄）、本站章名、所在的段（本站分的，原书没有「部」）
CHAPTERS = [
    (0, "Prologue", "引言", "两个孩子的世界", 0),
    (1, "Macroeconomic history", "第一章 宏观经济史", "宏观经济史", 1),
    (2, "Trust", "第二章 信任", "信任", 2),
    (3, "Communities", "第三章 社区", "社区", 2),
    (4, "Markets", "第四章 市场", "市场", 3),
    (5, "Science and Technology as institutions", "第五章 作为制度的Science和Technology", "科学和技术", 3),
    (6, "Households and firms", "第六章 家庭和企业", "家庭和企业", 3),
    (7, "Sustainable economic development", "第七章 可持续的经济发展", "可持续的发展", 4),
    (8, "Social well-being and democratic government", "第八章 社会福祉和民主政府", "福祉和民主政府", 5),
    (9, "Epilogue", "后记", "后记", 5),
]
PARTS = [(0, "开头：两个孩子"), (1, "差距有多大、从哪来"), (2, "没有市场时怎么合作"),
         (3, "市场和别的制度"), (4, "大自然的账"), (5, "政府、福祉和投票")]
# 页 id → (章, 节, need)。need：sim 有一个模拟器，light 轻量页（ep，小节少，见 AUTHORING.md）。节写 None：取这一章的全部节
PAGES = [("in", 0, [1, 2, 3], []),
         ("01", 1, [0, 1, 2, 3], []),
         ("02a", 2, list(range(0, 6)), ["sim"]), ("02b", 2, list(range(6, 13)), ["sim"]),
         ("03", 3, list(range(0, 5)), ["sim"]),
         ("04", 4, list(range(0, 8)), ["sim"]),
         ("05", 5, None, []),
         ("06", 6, list(range(0, 8)), []),
         ("07a", 7, list(range(0, 6)), ["sim"]), ("07b", 7, list(range(6, 11)), []),
         ("08a", 8, list(range(0, 7)), []), ("08b", 8, list(range(7, 13)), ["sim"]),
         ("ep", 9, [0], ["light"])]
EXTRA = {"00": ("开读之前", "作者、林毅夫序言、全书地图、最短读法")}

errs = []


def opening(s):
    """译本这一节第一段的开头几个字：一字不差，读者在译本电子书里搜它。取到第一个标点（至少 6 个字），最多 12 个字。"""
    s = s.replace("*", "")
    m = re.match(r"[^，。：；！？、「」『』“”‘’（）《》—…,.:;!?\s]{6,}", s)
    return (m.group(0) if m else s)[:12]


def zh_label(z):
    return "章首（第一个小标题之前）" if z == "（开头）" else z


def en_label(e):
    """原书小标题。章首没有小标题；第 5 章本站按段分的节（〔本站分节〕）原书也没有小标题，靠 en 列的开头几个词在纸书里找。"""
    if e == "（开头）": return "（章首，第一个小标题之前）"
    if e.startswith("〔本站分节〕"): return "（原书这里没有小标题，本站按段分的；从这句起）"
    return e


rows = {}
for n, line in enumerate(open(S("source/text/index.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
    f = line.split("\t")
    if len(f) != 9: errs.append(f"index.tsv 第 {n} 行不是 9 列"); continue
    c, k, rng, w, en_h, zh_h, en_first, zw, zs = f
    if not c.isdigit(): continue                       # front（Preface）不属于任何页，放在主编写的 00
    a, b = map(int, re.split(r"[-–]", rng))
    zh_h = zh_h.replace("〔本站分节〕", "")
    rows[(int(c), int(k))] = dict(p=[a, b], w=int(w), enh=en_label(en_h), zh=zh_label(zh_h), en=en_first, zw=int(zw), zs=opening(zs))

tab = {}
if os.path.exists(S("source/SECS.tsv")):
    for n, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, t, tier, ln, zs = (line.split("\t") + [""] * 6)[:6]
        if not c.isdigit(): continue
        if not k.isdigit(): errs.append(f"SECS.tsv 第 {n} 行的节号不是数字：{k!r}"); continue
        if tier and tier not in ("先读", "有空", "可跳过"): errs.append(f"SECS.tsv 第 {n} 行的档只能是 先读 / 有空 / 可跳过：{tier!r}")
        if (int(c), int(k)) not in rows: errs.append(f"SECS.tsv 第 {n} 行：index.tsv 里没有 {c} §{k}")
        tab[(int(c), int(k))] = dict(t=t.strip(), tier=tier.strip(), line=ln.strip(), **({"zs": zs.strip()} if zs.strip() else {}))

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.EC_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

pages, SECS, used, untitled = [], {}, set(), 0
for pid, ch, secs, need in PAGES:
    if secs is None: secs = sorted(k for (c, k) in rows if c == ch)
    if not secs: errs.append(f"页 {pid}：第 {ch} 章在 index.tsv 里没有节")
    pages.append((pid, ch, secs, need))
    out = SECS.setdefault(f"{ch:02d}", [])
    for k in secs:
        if (ch, k) not in rows: errs.append(f"页 {pid}：index.tsv 里没有 {ch:02d} §{k}"); continue
        if (ch, k) in used: errs.append(f"{ch:02d} §{k} 落在两页上")
        used.add((ch, k))
        r = dict(k=str(k), lab=f"§{k}", **rows[(ch, k)])
        r.update(tab.get((ch, k), dict(t="", tier="", line="")))
        if not r["t"]:
            untitled += 1
            r["t"] = "章首" if r["zh"].startswith("章首") else r["zh"]
        out.append(r)
for key in sorted(set(rows) - used): errs.append(f"{key[0]:02d} §{key[1]} 不在任何一页上")
for c, k in tab:
    if (c, k) in rows and (c, k) not in used: errs.append(f"SECS.tsv 的 {c:02d} §{k} 不在任何一页上")

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 EC_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// EC_PARTS：本站给全书分的六段（原书没有「部」）。EC_CHAPTERS：n 章号（0 是 Prologue，9 是 Epilogue），en 原书章名，zh 译本章名（照抄），t 本站章名，part 所在的段。",
      "// EC_SECS：每章的节，节就是原书和译本一一对应的小标题；§0 是章首（第一个小标题之前）。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），w 英文词数，enh 原书小标题，en 原文开头几个词，zh 译本小标题（照抄），zs 这一节在译本里开头的几个字（读者在译本电子书里搜它），",
      "//   zw 译本字数，t 本站中文节名（SECS.tsv 没填时是译本小标题），tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// EC_PAGES：页。secs 这一页包含的节，need（sim：有模拟器，light：轻量页；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字，不剧透）。"]
js.append("window.EC_PARTS = [")
for n, zh in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)} }},")
js.append("];")
js.append("window.EC_CHAPTERS = [")
for n, en, zh, t, part in CHAPTERS:
    js.append(f"  {{ n: {n}, part: {part}, en: {json.dumps(en, ensure_ascii=False)}, zh: {json.dumps(zh, ensure_ascii=False)}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.EC_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs:
        js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "zw", "t", "tier", "enh", "en", "zh", "zs", "line")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.EC_PAGES = [")
for pid, ch, secs, need in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps([str(k) for k in secs])}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.EC_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.EC_READY = {json.dumps(ready)};")

for ch, rs in SECS.items():      # zs 要一字不差地在译本这一章里（读者拿它搜），手填的覆盖值也查
    zt = re.sub(r"\s+|\*", "", open(S(f"source/text/zh/{ch}.txt"), encoding="utf-8").read())
    for r in rs:
        if r["zs"] and re.sub(r"\s+|\*", "", r["zs"]) not in zt: errs.append(f"{ch} §{r['k']} 的 zs 在译本里找不到：{r['zs']}")
if errs:
    print(f"✗ 没有写 chapters.js，{len(errs)} 处问题：")
    for e in errs: print("  " + e)
    sys.exit(1)
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
n = sum(len(v) for v in SECS.values())
core = sum(r["zw"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["zw"] for v in SECS.values() for r in v)
print(f"✓ {len(pages)} 页，{n} 节；先读 {core} / {tot} 字（{100 * core / max(tot, 1):.0f}%）；没定节名的 {untitled} 节")
