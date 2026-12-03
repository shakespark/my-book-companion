#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
节默认就是原书的小节（`## 一 节名`）；第一个小节之前的正文（「节前」）单独算一节，lab「开篇」。
source/SECS.tsv（可省，底稿填）一节一行：篇 节 段 本站节名 档 line zs
  篇：0（引论）、1–11。节：这一章里从 1 连续编号。段：`3–7` 或 `3`（source/text/NN.txt 的 [k]，节和节之间不能有空档；一节不能跨原书小节）。
  一个原书小节拆成几节时 lab 自动写成「一·1」「一·2」。本站节名（可省）：拆开的节要填，显示成「原书节名 · 本站节名」。档：先读 / 有空 / 可跳过。
  zs（可省）：读者在电子书里搜的那几个字。不填就取这一节第一段开头到第一个标点（不到 6 个字就往后接，最多 12 个字），
  在这一章（含引文、图注、小节名）里不唯一时改取这一段里第一截唯一的分句；填了要一字不差地出自这一节的正文，在这一章里只出现一次。
  SECS.tsv 里出现的章，要把整章的节都列上；没出现的章按原书小节分，档和 line 空着。
已有的 chapters.js 里每页的 t、d 和 AC_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照乡土中国导读的 gen_chapters.py 改。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 章：n（0 是引论）、章名（照抄，不带「第几章」）、所在的段（本站分的，原书没有「部」；2026-12-03 按各章开头的承接句定：
#   07 开头说前面各章「勉强能纳入」内容范畴，从这里转到形式；02 开头接着 01 的定义往下讲；10 开头说「最终」一道工序）
CHAPTERS = [(0, "伟大作品的隐秘结构", 0),
            (1, "艺术本性", 1), (2, "艺术眼光", 1),
            (3, "人生意识", 2), (4, "哲理品格", 2), (5, "未知和两难", 2), (6, "集体深层心理", 2),
            (7, "直觉", 3), (8, "造型", 3), (9, "象征", 3),
            (10, "接受和参与", 4), (11, "宏观的创造", 4)]
PARTS = [(0, "引论", "两大隐秘结构：两难、双层"), (1, "艺术是什么", "本性、眼光"),
         (2, "写什么", "人生、哲理、未知、深层心理"), (3, "怎么写", "直觉、造型、象征"),
         (4, "给谁，往哪去", "接受和参与、宏观的创造")]
# 页 id → (章, need)
PAGES = [("yl", 0, [])] + [(f"{n:02d}", n, []) for n in range(1, 12)]
EXTRA = {"00": ("开读之前", "作者、几个版本、全书的路线、最短读法")}
CN = "〇一二三四五六七八九十"
HAN = re.compile(r"[一-鿿]")
PUNCT = "，。：；！？、“”‘’「」『』（）《》—…,.:;!?()·"

errs = []


def han(s): return len(HAN.findall(s))


def load(n):
    """一章：段 {k: 文字}（{引} 并进前一段，读者看到的是连着的），段 → 原书小节序号，小节表 [(序号, lab, 节名)]，整章的字（查 zs 唯一用）。"""
    paras, where, subs, last, cur = {}, {}, [], None, 0
    flat = []
    for line in open(S(f"source/text/{n:02d}.txt"), encoding="utf-8").read().splitlines():
        m = re.match(r"## (\S+) (.+)$", line)
        if m:
            cur += 1; subs.append((cur, m.group(1), m.group(2))); flat.append(m.group(2)); continue
        m = re.match(r"\[(\d+)\] (.*)$", line)
        if m:
            last = int(m.group(1)); paras[last] = re.sub(r"\{注\d+\}", "", m.group(2)); where[last] = cur; flat.append(paras[last]); continue
        if line.startswith("{引} ") and last: paras[last] += line[4:]
        m = re.match(r"\{(?:引|出处|图注)\} (.*)$", line)
        if m: flat.append(m.group(1))
    if 0 in where.values(): subs.insert(0, (0, "开篇", "第一个小节之前"))
    return paras, where, subs, "".join(flat).replace("*", "")


def opening(s):
    s = s.replace("*", "")
    m = re.match(f"[^{PUNCT}\\s]+", s)
    o = m.group(0) if m else ""
    if len(o) < 6: o = s[:12]
    return o[:12]


book = {n: load(n) for n, _, _ in CHAPTERS}

tab = {}
if os.path.exists(S("source/SECS.tsv")):
    for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, rng, t, tier, ln, zs = (line.split("\t") + [""] * 7)[:7]
        if not (c.isdigit() and int(c) in book): errs.append(f"SECS.tsv 第 {i} 行：章号不对（0–11）：{c!r}"); continue
        if not k.isdigit(): errs.append(f"SECS.tsv 第 {i} 行：节号不是数字：{k!r}"); continue
        m = re.fullmatch(r"(\d+)(?:[-–](\d+))?", rng.strip())
        if not m: errs.append(f"SECS.tsv 第 {i} 行：段写成 3–7 或 3：{rng!r}"); continue
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if tier and tier not in ("先读", "有空", "可跳过"): errs.append(f"SECS.tsv 第 {i} 行：档只能是 先读 / 有空 / 可跳过：{tier!r}")
        if re.search(r"\[\d|第 ?\d+ ?段", t + ln): errs.append(f"SECS.tsv 第 {i} 行：节名或 line 里有读者看不到的段号")
        tab.setdefault(int(c), []).append(dict(k=int(k), a=a, b=b, t=t.strip(), tier=tier.strip(), line=ln.strip(), zs=zs.strip()))

SECS = {}
for n, name, _ in CHAPTERS:
    ps, where, subs, flat = book[n]
    rows = tab.get(n)
    if not rows:
        rows = []
        for j, (q, lab, on) in enumerate(subs):
            ks = [k for k in ps if where[k] == q]
            rows.append(dict(k=j + 1, a=min(ks), b=max(ks), t="", tier="", line="", zs=""))
    rows.sort(key=lambda r: r["k"])
    if [r["k"] for r in rows] != list(range(1, len(rows) + 1)): errs.append(f"{n:02d}：节号要从 1 连续编：{[r['k'] for r in rows]}")
    want = min(ps)
    for r in rows:
        if r["a"] != want: errs.append(f"{n:02d} 节 {r['k']}：从第 {r['a']} 段起，应该接着第 {want} 段")
        if r["b"] < r["a"] or r["b"] > max(ps): errs.append(f"{n:02d} 节 {r['k']}：段 {r['a']}–{r['b']} 不对（这一章 {min(ps)}–{max(ps)} 段）"); want = r["b"] + 1; continue
        want = r["b"] + 1
        q = where[r["a"]]
        if where[r["b"]] != q: errs.append(f"{n:02d} 节 {r['k']}：段 {r['a']}–{r['b']} 跨了原书小节，在小节交界处断开")
        r["q"] = q
        txt = "".join(ps.get(p, "") for p in range(r["a"], r["b"] + 1)).replace("*", "")
        zs = r["zs"] or opening(ps.get(r["a"], ""))
        if not r["zs"] and flat.count(zs) > 1:      # 开头的几个字在这一章别处也有：往后找这一段里第一截唯一的分句（6–12 个字）
            for c in re.findall(f"[^{PUNCT}\\s]{{6,}}", ps.get(r["a"], "").replace("*", "")):
                if flat.count(c[:12]) == 1: zs = c[:12]; break
        if zs not in txt: errs.append(f"{n:02d} 节 {r['k']}：zs 不在这一节的正文里（要一字不差）：{zs}")
        elif flat.count(zs) > 1: errs.append(f"{n:02d} 节 {r['k']}：zs 在这一章里出现 {flat.count(zs)} 次，读者搜不准，在 SECS.tsv 的 zs 列换一截：{zs}")
        r.update(zs=zs, zw=han(txt), p=f"{r['a']}–{r['b']}" if r["a"] != r["b"] else str(r["a"]))
    if rows and want != max(ps) + 1: errs.append(f"{n:02d}：最后一节到第 {want - 1} 段，这一章有 {max(ps)} 段")
    sub = {q: (lab, on) for q, lab, on in subs}
    for r in rows:
        if "q" not in r: continue
        same = [x for x in rows if x.get("q") == r["q"]]
        lab, on = sub[r["q"]]
        r["lab"] = lab if len(same) == 1 else f"{lab}·{same.index(r) + 1}"
        r["on"] = on
        if len(same) > 1 and not r["t"]: errs.append(f"{n:02d} 节 {r['k']}：原书小节「{on}」拆成了几节，每节要填本站节名")
    SECS[f"{n:02d}"] = rows

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.AC_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 AC_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// AC_PARTS：本站给全书分的五段（原书没有「部」）。AC_CHAPTERS：n 章号（0 是引论），t 章名（照抄，不带「第几章」），part 所在的段。",
      "// AC_SECS：每章的节，默认是原书的小节。k 节号（data-sec 写它），lab 显示的节号（开篇 / 一 / 一·1），on 原书小节名，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），zs 这一节开头的几个字（一字不差，读者在电子书里搜它），zw 汉字数（含成段引文），",
      "//   t 本站节名（拆开的小节才有），tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// AC_PAGES：页。secs 这一页包含的节，need（lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。"]
js.append("window.AC_PARTS = [")
for n, zh, sub in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)}, sub: {json.dumps(sub, ensure_ascii=False)} }},")
js.append("];")
js.append("window.AC_CHAPTERS = [")
for n, t, part in CHAPTERS: js.append(f"  {{ n: {n}, part: {part}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.AC_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs:
        js.append("    " + json.dumps(dict(k=str(r["k"]), lab=r.get("lab", "?"), on=r.get("on", ""), p=r.get("p", ""), zw=r.get("zw", 0), zs=r.get("zs", ""), t=r["t"], tier=r["tier"], line=r["line"]), ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.AC_PAGES = [")
for pid, ch, need in PAGES:
    t, d = keep.get(pid, ("", ""))
    secs = [str(r["k"]) for r in SECS[f"{ch:02d}"]]
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps(secs)}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.AC_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.AC_READY = {json.dumps(ready)};")

if errs:
    print(f"✗ 没有写 chapters.js，{len(errs)} 处问题：")
    for e in errs: print("  " + e)
    sys.exit(1)
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
n = sum(len(v) for v in SECS.values())
core = sum(r["zw"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["zw"] for v in SECS.values() for r in v)
print(f"✓ {len(PAGES)} 页，{n} 节；先读 {core} / {tot} 字（{100 * core / max(tot, 1):.0f}%）；没定档的 {sum(1 for v in SECS.values() for r in v if not r['tier'])} 节")
