#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
读 source/text/index.tsv（原书和译本对好的节：段号、词数、两边的小标题、开头）和 source/SECS.tsv（主编定的本站节名、档、line，可省的 zs；底稿 source/line/ 是它的来源）。
SECS.tsv 可以缺行、可以留空：本站节名空着就用译本小标题顶替（信首用「信首」），档和 line 空着就空着。
SECS.tsv 的 zs 列：这一节译本开头的几个字当不了搜索词时，换成这一节里另一截原句（一字不差），这里照样核对。
页表写在下面 PAGES 里；secs 写 None 取这封信 index.tsv 里的全部节（01 的分节由 extract.py 的 SEP_SPLIT 定）。
已有的 chapters.js 里每页的 t、d 和 LL_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照 econ（Economics: A Very Short Introduction 导读）的 gen_chapters.py 改：章就是信，一封信一页。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 章就是信：n、原书信名、译本信名（照抄）、本站名（默认译本信名）、所在的束。从 source/text/NN.txt 的第一行读，不手抄。
# 束（PARTS）是原书的 8 束，名字照译本；束页只有标题，没有正文。
PARTS = [(1, "这是些什么信？"), (2, "爱与友谊"), (3, "暴力与恐惧"), (4, "信仰与知识"),
         (5, "权力与秩序"), (6, "自我与他人"), (7, "生与死"), (8, "身体与头脑")]
PART_OF = {n: p for p, a, b in [(1, 1, 2), (2, 3, 6), (3, 7, 10), (4, 11, 14), (5, 15, 18), (6, 19, 22), (7, 23, 26), (8, 27, 30)] for n in range(a, b + 1)}
TITLE_FIX = {}   # 本站信名：译本信名太长或会读歪时在这里改，n → 名字
def _title(path):
    return re.sub(r"\{注\d+\}", "", re.sub(r"^#\s*\d+\s*", "", open(path, encoding="utf-8").readline().strip()))
CHAPTERS = [(n, _title(S(f"source/text/{n:02d}.txt")), _title(S(f"source/text/zh/{n:02d}.txt")), None, PART_OF[n]) for n in range(1, 31)]
CHAPTERS = [(n, en, zh, TITLE_FIX.get(n, zh), part) for n, en, zh, _, part in CHAPTERS]
# 页 id → (信, 节, need)。一封信一页，页 id 是两位信号。need：sim 有一个模拟器，light 轻量页（小节少，见 AUTHORING.md）。节写 None：取这封信的全部节
SIM = {21, 23}
PAGES = [(f"{n:02d}", n, None, ["sim"] if n in SIM else []) for n in range(1, 31)]
EXTRA = {"00": ("开读之前", "作者、两篇序跋、全书地图、最短读法")}

errs = []


def opening(s):
    """译本这一节第一段的开头几个字：一字不差，读者在译本电子书里搜它。取到第一个标点（至少 6 个字），最多 12 个字。"""
    s = s.replace("*", "")
    m = re.match(r"[^，。：；！？、「」『』“”‘’（）《》—…,.:;!?\s]{6,}", s)
    return (m.group(0) if m else s)[:12]


def zh_label(z):
    z = re.sub(r"\{注\d+\}", "", z)
    if z.startswith("〔本站分节〕"): return f"（没有小标题·本站分节 {z[6:]}）"
    return "信首（第一个小标题之前）" if z == "（开头）" else z


def en_label(e):
    """原书小标题。信首没有小标题；01 本站分的节（〔本站分节〕）原书也没有小标题，靠 en 列的开头几个词在纸书里找。"""
    if e == "（开头）": return "（信首，第一个小标题之前）"
    if e.startswith("〔本站分节〕"): return "（原书这里没有小标题，本站在分隔花饰处分的；从这句起）"
    return e


rows = {}
for n, line in enumerate(open(S("source/text/index.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
    f = line.split("\t")
    if len(f) != 10: errs.append(f"index.tsv 第 {n} 行不是 10 列"); continue
    c, _part, k, rng, w, en_h, zh_h, en_first, zw, zs = f
    zs = re.sub(r"^亲爱的莉莉[：:，,]?", "", zs)          # 每封信都这样开头，搜它没用：取称呼后面的几个字
    a, b = map(int, re.split(r"[-–]", rng))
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
m = re.search(r"window\.LL_READY = (\[.*?\]);", old)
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
            r["t"] = "信首" if r["zh"].startswith("信首") else r["zh"]
        out.append(r)
for key in sorted(set(rows) - used): errs.append(f"{key[0]:02d} §{key[1]} 不在任何一页上")
for c, k in tab:
    if (c, k) in rows and (c, k) not in used: errs.append(f"SECS.tsv 的 {c:02d} §{k} 不在任何一页上")

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 LL_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// LL_PARTS：原书的 8 束（名字照译本）。LL_CHAPTERS：n 信号（1–30），en 原书信名，zh 译本信名（照抄），t 本站信名，part 所在的束。",
      "// LL_SECS：每封信的节，节就是原书和译本一一对应的小标题；§0 是信首（第一个小标题之前）；01 没有小标题，本站在分隔花饰处分节。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），w 英文词数，enh 原书小标题，en 原文开头几个词，zh 译本小标题（照抄），zs 这一节在译本里开头的几个字（读者在译本电子书里搜它），",
      "//   zw 译本字数，t 本站中文节名（SECS.tsv 没填时是译本小标题），tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// LL_PAGES：页。secs 这一页包含的节，need（sim：有模拟器，light：轻量页；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字，不剧透）。"]
js.append("window.LL_PARTS = [")
for n, zh in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)} }},")
js.append("];")
js.append("window.LL_CHAPTERS = [")
for n, en, zh, t, part in CHAPTERS:
    js.append(f"  {{ n: {n}, part: {part}, en: {json.dumps(en, ensure_ascii=False)}, zh: {json.dumps(zh, ensure_ascii=False)}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.LL_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs:
        js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "zw", "t", "tier", "enh", "en", "zh", "zs", "line")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.LL_PAGES = [")
for pid, ch, secs, need in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps([str(k) for k in secs])}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.LL_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.LL_READY = {json.dumps(ready)};")

for ch, rs in SECS.items():      # zs 要一字不差地在译本这一章里（读者拿它搜），手填的覆盖值也查
    zt = re.sub(r"\s+|\*|\{注\d+\}", "", open(S(f"source/text/zh/{ch}.txt"), encoding="utf-8").read())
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
