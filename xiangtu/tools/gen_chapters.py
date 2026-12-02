#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
原书十四篇都没有小标题，节是本站按段号分的：source/SECS.tsv 一节一行（篇 节 段 本站节名 档 line zs），底稿 source/line/ 是它的来源。
  篇：01–14，附录写 16。段：`3–7` 或 `3`（source/text/NN.txt 的 [k]，一篇之内连续，节和节之间不能有空档）。档：先读 / 有空 / 可跳过。
  zs（可省）：读者在电子书里搜的那几个字。不填就取这一节第一段开头到第一个标点（不到 6 个字就往后接，最多 12 个字），
  开头被篇首「经典名句」照抄了的，改取这一段里第一截在全篇唯一的分句；
  填了要一字不差地出自这一节的正文，在这一篇里只出现一次（不唯一时换一截）。
SECS.tsv 里没有的篇：十四篇整篇算一节，附录按原书的七个小节（`## 一`…）分。
已有的 chapters.js 里每页的 t、d 和 XT_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照 Economics 导读的 gen_chapters.py 和 Engineering 导读的分节改。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 篇：n、篇名（照抄）、所在的段（本站分的，原书没有「部」；2026-11-29 按各篇开头的承接句暂定，底稿后再核）
CHAPTERS = [(1, "乡土本色", 0), (2, "文字下乡", 0), (3, "再论文字下乡", 0),
            (4, "差序格局", 1), (5, "维系着私人的道德", 1), (6, "家族", 1), (7, "男女有别", 1),
            (8, "礼治秩序", 2), (9, "无讼", 2), (10, "无为政治", 2), (11, "长老统治", 2),
            (12, "血缘和地缘", 3), (13, "名实的分离", 3), (14, "从欲望到需要", 3),
            (16, "附录　个人·群体·社会", 4)]
PARTS = [(0, "乡土社会什么样", "熟人社会，用不着文字"), (1, "人和人怎么连起来", "差序格局、私人道德、家族、男女有别"),
         (2, "秩序和权力", "礼治、无讼、无为、长老"), (3, "变起来的时候", "血缘到地缘、名实分离、欲望到需要"),
         (4, "四十多年后回头看", "1993 年的自述")]
# 页 id → (篇, need)。need：light 轻量页（fu，小节少，见 AUTHORING.md）
PAGES = [(f"{n:02d}", n, []) for n in range(1, 15)] + [("fu", 16, ["light"])]
EXTRA = {"00": ("开读之前", "作者、成书经过、重刊序言和后记、全书的线、最短读法")}
HAN = re.compile(r"[一-鿿]")
PUNCT = "，。：；！？、“”‘’「」『』（）《》—…,.:;!?()"

errs = []


def han(s): return len(HAN.findall(s))


def load(n):
    """一篇的正文段：{k: 文字}（{引} 并进前一段，读者看到的是连着的）。"""
    paras, last = {}, None
    for line in open(S(f"source/text/{n:02d}.txt"), encoding="utf-8").read().splitlines():
        m = re.match(r"\[(\d+)\] (.*)$", line)
        if m: last = int(m.group(1)); paras[last] = re.sub(r"\{注\d+\}", "", m.group(2)); continue
        if line.startswith("{引} ") and last: paras[last] += line[4:]
    return paras


def subsections(n):
    """附录的原书小节：[(小节名, 第一段, 最后一段)]。"""
    out, cur = [], None
    for line in open(S(f"source/text/{n:02d}.txt"), encoding="utf-8").read().splitlines():
        m = re.match(r"## (\S+)$", line)
        if m: cur = [m.group(1), None, None]; out.append(cur); continue
        m = re.match(r"\[(\d+)\]", line)
        if m and cur:
            k = int(m.group(1)); cur[1] = cur[1] or k; cur[2] = k
    return [tuple(x) for x in out if x[1]]


def opening(s):
    s = s.replace("*", "")
    m = re.match(f"[^{PUNCT}\\s]+", s)
    o = m.group(0) if m else ""
    if len(o) < 6: o = s[:12]
    return o[:12]


body = {n: load(n) for n, _, _ in CHAPTERS}
# 唯一性按读者电子书里这一篇的全部文字算（篇首「经典名句」照抄正文，编者注也在）：去掉行首标记、注号、篇名行和图
flat = {n: "".join(re.sub(r"^(?:\[\d+\]|\{[^}]*\}) |\{注\d+\}|^#.*|^\{图[^}]*\}$", "", l) for l in open(S(f"source/text/{n:02d}.txt"), encoding="utf-8").read().splitlines()).replace("*", "") for n in body}

tab = {}
if os.path.exists(S("source/SECS.tsv")):
    for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, rng, t, tier, ln, zs = (line.split("\t") + [""] * 7)[:7]
        if not (c.isdigit() and int(c) in body): errs.append(f"SECS.tsv 第 {i} 行：篇号不对：{c!r}"); continue
        if not k.isdigit(): errs.append(f"SECS.tsv 第 {i} 行：节号不是数字：{k!r}"); continue
        m = re.fullmatch(r"(\d+)(?:[-–](\d+))?", rng.strip())
        if not m: errs.append(f"SECS.tsv 第 {i} 行：段写成 3–7 或 3：{rng!r}"); continue
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if tier and tier not in ("先读", "有空", "可跳过"): errs.append(f"SECS.tsv 第 {i} 行：档只能是 先读 / 有空 / 可跳过：{tier!r}")
        if re.search(r"\[\d|第 ?\d+ ?段", t + ln): errs.append(f"SECS.tsv 第 {i} 行：节名或 line 里有读者看不到的段号")
        tab.setdefault(int(c), []).append(dict(k=int(k), a=a, b=b, t=t.strip(), tier=tier.strip(), line=ln.strip(), zs=zs.strip()))

SECS = {}
for n, name, _ in CHAPTERS:
    ps = body[n]
    rows = tab.get(n)
    if not rows:
        rows = [dict(k=j + 1, a=a, b=b, t=f"{s}", tier="", line="", zs="") for j, (s, a, b) in enumerate(subsections(n))] if n == 16 else \
               [dict(k=1, a=min(ps), b=max(ps), t="", tier="", line="", zs="")]
    rows.sort(key=lambda r: r["k"])
    if [r["k"] for r in rows] != list(range(1, len(rows) + 1)): errs.append(f"{n:02d}：节号要从 1 连续编：{[r['k'] for r in rows]}")
    want = min(ps)
    for r in rows:
        if r["a"] != want: errs.append(f"{n:02d} §{r['k']}：从第 {r['a']} 段起，应该接着第 {want} 段")
        if r["b"] < r["a"] or r["b"] > max(ps): errs.append(f"{n:02d} §{r['k']}：段 {r['a']}–{r['b']} 不对（这一篇 {min(ps)}–{max(ps)} 段）")
        want = r["b"] + 1
        txt = "".join(ps.get(p, "") for p in range(r["a"], r["b"] + 1)).replace("*", "")
        zs = r["zs"] or opening(ps.get(r["a"], ""))
        if not r["zs"] and flat[n].count(zs) > 1:      # 开头被篇首的「经典名句」照抄了：往后找这一段里第一截唯一的分句（6–12 个字）
            for c in re.findall(f"[^{PUNCT}\\s]{{6,}}", ps.get(r["a"], "").replace("*", "")):
                if flat[n].count(c[:12]) == 1: zs = c[:12]; break
            else: r["dup"] = True                        # 整段都被名句照抄了：还用开头，页面上注明「搜到的第二处」
        if zs not in txt: errs.append(f"{n:02d} §{r['k']}：zs 不在这一节的正文里（要一字不差）：{zs}")
        elif flat[n].count(zs) > 1 and not r.get("dup"): errs.append(f"{n:02d} §{r['k']}：zs 在这一篇里出现 {flat[n].count(zs)} 次，读者搜不准，在 SECS.tsv 的 zs 列换一截（篇首的「经典名句」也算）：{zs}")
        r.update(zs=zs, zw=han(txt), p=f"{r['a']}–{r['b']}" if r["a"] != r["b"] else str(r["a"]))
    if rows and want != max(ps) + 1: errs.append(f"{n:02d}：最后一节到第 {want - 1} 段，这一篇有 {max(ps)} 段")
    SECS[f"{n:02d}"] = rows

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.XT_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 XT_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// XT_PARTS：本站给全书分的五段（原书没有「部」）。XT_CHAPTERS：n 篇号（16 是附录），t 篇名（照抄），part 所在的段。",
      "// XT_SECS：每篇的节。原书十四篇没有小标题，节是本站按段号分的（附录照原书的七个小节）。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），zs 这一节开头的几个字（一字不差，读者在电子书里搜它；zs2 为真时搜到的第一处是篇首的名句，要看第二处），zw 汉字数，",
      "//   t 本站节名，tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// XT_PAGES：页。secs 这一页包含的节，need（light：轻量页；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。"]
js.append("window.XT_PARTS = [")
for n, zh, sub in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)}, sub: {json.dumps(sub, ensure_ascii=False)} }},")
js.append("];")
js.append("window.XT_CHAPTERS = [")
for n, t, part in CHAPTERS: js.append(f"  {{ n: {n}, part: {part}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.XT_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs:
        js.append("    " + json.dumps(dict(k=str(r["k"]), lab=f"§{r['k']}", p=r["p"], zw=r["zw"], zs=r["zs"], **({"zs2": True} if r.get("dup") else {}), t=r["t"], tier=r["tier"], line=r["line"]), ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.XT_PAGES = [")
for pid, ch, need in PAGES:
    t, d = keep.get(pid, ("", ""))
    secs = [str(r["k"]) for r in SECS[f"{ch:02d}"]]
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps(secs)}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.XT_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.XT_READY = {json.dumps(ready)};")

if errs:
    print(f"✗ 没有写 chapters.js，{len(errs)} 处问题：")
    for e in errs: print("  " + e)
    sys.exit(1)
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
n = sum(len(v) for v in SECS.values())
core = sum(r["zw"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["zw"] for v in SECS.values() for r in v)
print(f"✓ {len(PAGES)} 页，{n} 节；先读 {core} / {tot} 字（{100 * core / max(tot, 1):.0f}%）；没定节名的 {sum(1 for v in SECS.values() for r in v if not r['t'])} 节")
