#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
读 source/text/index.tsv（原书和译本对好的节：段号、词数、两边的小标题、开头）和 source/SECS.tsv（主编定的本站节名、档、line，可省的 zs；底稿 source/line/ 是它的来源）。
SECS.tsv 可以缺行、可以留空：本站节名空着就用译本小标题顶替（章首用「章首」），档和 line 空着就空着。
SECS.tsv 的 zs 列：这一节译本开头的几个字当不了搜索词时，换成这一节里另一截原句（一字不差），这里照样核对。
页表由下面的 CHAPTERS、SPLIT、FULL、SIM 拼出来；不拆页的章取 index.tsv 里这一章的全部节。
已有的 chapters.js 里每页的 t、d 和 BE_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照 Economics: A Very Short Introduction 导读的 gen_chapters.py 改。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 章：n、原书章名、译本章名（照抄）、本站章名、所在的部分（原书的七个部分；第 1 章在七部分之前，算 0）
CHAPTERS = [
    (1, "What Is Economics?", "第 1 章 什么是经济学?", "什么是经济学", 0),
    (2, "The Role of Prices", "第 2 章 价格的作用", "价格的作用", 1),
    (3, "Price Controls", "第 3 章 价格管制有效吗？", "价格管制", 1),
    (4, "An Overview of Prices", "第 4 章 关于价格的其他问题", "价格总览", 1),
    (5, "The Rise and Fall of Businesses", "第 5 章 企业的兴衰", "企业的兴衰", 2),
    (6, "The Role of Profits—and Losses", "第 6 章 利润与亏损的作用", "利润与亏损", 2),
    (7, "The Economics of Big Business", "第 7 章 大厂商的经济学", "大公司", 2),
    (8, "Regulation and Anti-Trust Laws", "第 8 章 管制与反托拉斯法", "管制与反托拉斯", 2),
    (9, "Market and Non-Market Economies", "第 9 章 市场与非市场行为", "市场与非市场", 2),
    (10, "Productivity and Pay", "第 10 章 生产率与报酬", "生产率与报酬", 3),
    (11, "Minimum Wage Laws", "第 11 章 最低工资法只会带来失业？", "最低工资", 3),
    (12, "Special Problems in Labor Markets", "第 12 章 劳动力市场中的其他问题", "劳动力市场", 3),
    (13, "Investment", "第 13 章 投资与投机", "投资与投机", 4),
    (14, "Stocks, Bonds and Insurance", "第 14 章 股票、债券和保险", "股票、债券和保险", 4),
    (15, "Special Problems of Time and Risk", "第 15 章 关于时间与风险的其他问题", "时间与风险", 4),
    (16, "National Output", "第 16 章 国民产出", "国民产出", 5),
    (17, "Money and the Banking System", "第 17 章 货币与银行系统", "货币与银行", 5),
    (18, "Government Functions", "第 18 章 政府职能", "政府职能", 5),
    (19, "Government Finance", "第 19 章 政府财政", "政府财政", 5),
    (20, "Special Problems in the National Economy", "第 20 章 关于国民经济的其他问题", "国民经济的其他问题", 5),
    (21, "International Trade", "第 21 章 国际贸易", "国际贸易", 6),
    (22, "International Transfers of Wealth", "第 22 章 财富的国际转移", "财富的国际转移", 6),
    (23, "International Disparities in Wealth", "第 23 章 财富的国际差异", "财富的国际差异", 6),
    (24, "Myths About Markets", "第 24 章 市场迷思", "市场迷思", 7),
    (25, "“Non-Economic” Values", "第 25 章 “非经济”价值", "「非经济」价值", 7),
    (26, "The History of Economics", "第 26 章 经济学史", "经济学史", 7),
    (27, "Parting Thoughts", "第 27 章 最后一点想法", "最后一点想法", 7),
]
PARTS = [(0, "开头：什么是经济学", ""), (1, "价格与市场", "Prices and Markets"), (2, "工业与商业", "Industry and Commerce"),
         (3, "劳动与报酬", "Work and Pay"), (4, "时间与风险", "Time and Risk"), (5, "国民经济", "The National Economy"),
         (6, "国际经济", "The International Economy"), (7, "经济学的一些问题", "Special Economic Issues")]
# 页 id → (章, 节, need)。need：light 轻量页（小节少，见 AUTHORING.md「两种页」），没有 light 就是完整页；sim 有一个模拟器。节写 None：取这一章的全部节。
# 完整页 11 章 13 页（13、23 各拆两页），其余 16 章各一张轻量页。
SPLIT = {13: [("13a", 0, 7), ("13b", 8, 11)], 23: [("23a", 0, 5), ("23b", 6, 14)]}      # 13：投资和投机 / 库存、现值、自然资源；23：地理 / 文化、人口、帝国主义
FULL = {2, 3, 6, 8, 10, 11, 13, 17, 18, 21, 23}
SIM = {"03", "10", "11", "17", "21"}
PAGES = []
for _n, *_ in CHAPTERS:
    for _pid, _a, _b in SPLIT.get(_n, [(f"{_n:02d}", None, None)]):
        PAGES.append((_pid, _n, None if _a is None else list(range(_a, _b + 1)), ([] if _n in FULL else ["light"]) + (["sim"] if _pid in SIM else [])))
EXTRA = {"00": ("开读之前", "索维尔是谁、全书地图、最短读法、译本要留意什么")}

errs = []
BOOK = re.sub(r"\s+|\*", "", "".join(open(S(f"source/text/zh/{c:02d}.txt"), encoding="utf-8").read() for c in range(28)))


def opening(s):
    """译本这一节第一段的开头几个字：一字不差，读者在译本电子书里搜它。取到第一个标点（至少 6 个字），最多 12 个字。"""
    s = s.replace("*", "")
    m = re.match(r"[^，。：；！？、「」『』“”‘’（）《》—…,.:;!?\s]{6,}", s)
    a = (m.group(0) if m else s)[:12]
    return a if BOOK.count(re.sub(r"\s+", "", a)) == 1 else s[:14].rstrip("，、。；：")       # 全书不止一处的，多取几个字（可以跨过逗号）


def zh_label(z):
    return "章首（第一个小标题之前）" if z == "（开头）" else z


def en_label(e):
    """原书小标题。章首没有小标题。"""
    return "（章首，第一个小标题之前）" if e == "（开头）" else e


rows = {}
for n, line in enumerate(open(S("source/text/index.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
    f = line.split("\t")
    if len(f) != 9: errs.append(f"index.tsv 第 {n} 行不是 9 列"); continue
    c, k, rng, w, en_h, zh_h, en_first, zw, zs = f
    if not c.isdigit() or c == "00": continue          # 00（前言、致谢）、q（思考题）不属于任何页，放在主编写的 00
    a, b = map(int, re.split(r"[-–]", rng))
    zh_h = re.sub(r"(?<=[\u4e00-\u9fff]) (?=[\u4e00-\u9fff])", "", zh_h) if len(zh_h) <= 5 else zh_h      # 译本两个字的小标题中间排了空格（「利 润」）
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
m = re.search(r"window\.BE_READY = (\[.*?\]);", old)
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

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 BE_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// BE_PARTS：原书的七个部分（0 是七部分之前的第 1 章），zh 照译本。BE_CHAPTERS：n 章号，en 原书章名，zh 译本章名（照抄），t 本站章名，part 所在的部分。",
      "// BE_SECS：每章的节，节就是原书和译本一一对应的小标题；§0 是章首（第一个小标题之前）。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），w 英文词数，enh 原书小标题，en 原文开头几个词，zh 译本小标题（照抄），zs 这一节在译本里开头的几个字（读者在译本电子书里搜它），",
      "//   zw 译本字数，t 本站中文节名（SECS.tsv 没填时是译本小标题），tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// BE_PAGES：页。secs 这一页包含的节，need（light：轻量页，没有就是完整页；sim：有模拟器；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字，不剧透）。"]
js.append("window.BE_PARTS = [")
for n, zh, en in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)}, en: {json.dumps(en)} }},")
js.append("];")
js.append("window.BE_CHAPTERS = [")
for n, en, zh, t, part in CHAPTERS:
    js.append(f"  {{ n: {n}, part: {part}, en: {json.dumps(en, ensure_ascii=False)}, zh: {json.dumps(zh, ensure_ascii=False)}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.BE_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs:
        js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "zw", "t", "tier", "enh", "en", "zh", "zs", "line")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.BE_PAGES = [")
for pid, ch, secs, need in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps([str(k) for k in secs])}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.BE_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.BE_READY = {json.dumps(ready)};")

for ch, rs in SECS.items():      # zs 要一字不差地在译本这一章里（读者拿它搜），手填的覆盖值也查
    zt = re.sub(r"\s+|\*", "", open(S(f"source/text/zh/{ch}.txt"), encoding="utf-8").read())
    for r in rs:
        if r["zs"] and re.sub(r"\s+|\*", "", r["zs"]) not in zt: errs.append(f"{ch} §{r['k']} 的 zs 在译本里找不到：{r['zs']}")
warn = [f"{ch} §{r['k']} 的 zs 在译本里出现 {BOOK.count(re.sub(chr(92) + 's+', '', r['zs']))} 次，搜不准，在 SECS.tsv 的 zs 列换一截：{r['zs']}" for ch, rs in SECS.items() for r in rs if r["zs"] and BOOK.count(re.sub(r"\s+", "", r["zs"])) > 1]
if errs:
    print(f"✗ 没有写 chapters.js，{len(errs)} 处问题：")
    for e in errs: print("  " + e)
    sys.exit(1)
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
n = sum(len(v) for v in SECS.values())
core = sum(r["zw"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["zw"] for v in SECS.values() for r in v)
print(f"✓ {len(pages)} 页，{n} 节；先读 {core} / {tot} 字（{100 * core / max(tot, 1):.0f}%）；没定节名的 {untitled} 节")
for w in warn: print("  ？" + w)
