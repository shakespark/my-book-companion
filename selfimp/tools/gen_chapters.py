#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py      正常只打印一行，出错才打印细节。
原书章内没有小标题，只有空行（source/text/NN.txt 里单独一行 `---`）。节是本站分的：source/SECS.tsv 一节一行（章、节、段、本站节名、档、line、en），底稿 source/line/ 是它的来源。
每个 `---` 都要落在节界上（空行后的那一段是某一节的第一段）；超过 1800 词的节在汇总行里数出来，由主编决定拆不拆。
词数由脚本从 source/text/NN.txt 算（不算注号）；en（这一节第一段开头 4–7 个词，读者在 Kindle 里搜）要一字不差地在那一段里、不跨注号，且全章只出现一次。
节表要把每章的正文段号不重不漏地分完；还没分节的章不报错。页表写在下面 PAGES 里。已有的 chapters.js 里每页的 t、d 和 SI_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
needs：本站对这一章关乎引论五种基本需求中哪几种的读法（不是作者的分法），由主编照 source/LINE.md 填。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 五种基本需求（引论 [21]–[28]）：社交关系 social relations、地位 status、学习 learning、新鲜 variety、利他 altruism
NEEDS = ["社交关系", "地位", "学习", "新鲜", "利他"]
# 章：n、原书章名、本站章名、所在的格（一章一格；0 引论不进带子）、needs
CHAPTERS = [
    (0, "Introduction", "引论", 0, []),
    (1, "Know Thyself", "认识你自己", 1, ["学习", "利他"]),
    (2, "Control Your Mind", "管住你的心", 2, ["地位", "社交关系"]),
    (3, "Let It Go", "放下", 3, ["地位", "利他"]),
    (4, "Be Good", "做个好人", 4, ["利他", "社交关系"]),
    (5, "Be Humble", "谦卑", 5, ["学习", "地位"]),
    (6, "Simplify", "化繁为简", 6, ["地位", "社交关系"]),
    (7, "Use Your Imagination", "运用想象", 7, ["新鲜", "学习"]),
    (8, "Persevere", "坚持", 8, ["地位", "学习"]),
    (9, "Mentalize", "读懂人心", 9, ["社交关系", "地位"]),
    (10, "Be Present", "活在当下", 10, ["利他", "社交关系"]),
    (11, "Conclusion", "结语", 11, ["利他", "学习"]),
]
PARTS = [(n, en, zh) for n, en, zh, part, _ in CHAPTERS if n]
# 页 id → (章, 段号范围, need)。一章一页（用户定的）。need：light 轻量页（lint 查）。
# Preface（00p.txt）和引论（00.txt）不做作者页，放在主编写的 00「开读之前」；引论的节照样可以写进 SECS（最短读法用）。
PAGES = [(f"{n:02d}", n, (1, 999), []) for n in range(1, 11)] + [("11", 11, (1, 999), ["light"])]

err = []
paras = {}   # (章, 段号) → 文字
raw = {}     # (章, 段号) → 留着注号 [^n] 的文字（en 不能跨注号）
seps = {}    # 章 → 空行（---）后面那一段的段号
for c, *_ in CHAPTERS:
    last = 0
    for line in open(S(f"source/text/{c:02d}.txt"), encoding="utf-8"):
        if line.strip() == "---": seps.setdefault(c, set()).add(last + 1); continue
        m = re.match(r"\[(\d+)\] (.*)", line)
        if not m: continue
        last = int(m.group(1))
        r = re.sub(r"^\{[QE]\} ", "", m.group(2)).replace("*", "")
        raw[(c, last)] = r; paras[(c, last)] = re.sub(r"\[\^\d+\]", "", r)
nparas = {c: max(k for (cc, k) in paras if cc == c) for c, *_ in CHAPTERS}

SECS = {}
if os.path.exists(S("source/SECS.tsv")):
    for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, rng, t, tier, ln, en = (line.split("\t") + [""] * 7)[:7]
        c = int(c); a, b = (map(int, rng.split("–")) if "–" in rng else (int(rng), int(rng)))
        w = sum(len(paras[(c, j)].split()) for j in range(a, b + 1) if (c, j) in paras)
        if en and en not in raw.get((c, a), ""): err.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 en 不在第 {a} 段里（或跨了注号）：{en}")
        if en and sum(p.count(en) for (cc, _), p in paras.items() if cc == c) > 1: err.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 en 在全章出现不止一次：{en}")
        if re.search(r"\[\d", t + ln): err.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的节名或 line 里有读者看不到的段号 [k]，改成原文开头几个词或「下一节」")
        if tier and tier not in ("先读", "有空", "可跳过"): err.append(f"SECS.tsv 第 {i} 行：档只能是 先读 / 有空 / 可跳过：{tier}")
        SECS.setdefault(f"{c:02d}", []).append(dict(k=k, lab=f"§{k}", p=f"{a}–{b}" if a != b else str(a), a=a, b=b, w=w, t=t, tier=tier, en=en, line=ln))
for ch, rs in SECS.items():
    got = sorted(j for r in rs for j in range(r["a"], r["b"] + 1))
    if got != list(range(1, nparas[int(ch)] + 1)): err.append(f"第 {int(ch)} 章的节没有把段 1–{nparas[int(ch)]} 不重不漏地分完")
    starts = {r["a"] for r in rs}
    for j in sorted(seps.get(int(ch), set()) - starts): err.append(f"第 {int(ch)} 章：原书空行后的第 {j} 段不是某一节的开头（节界要落在空行上）")
long_n = sum(1 for v in SECS.values() for r in v if r["w"] > 1800)

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.SI_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

pages = []
for pid, ch, (a, b), need in PAGES:
    secs = [r["k"] for r in SECS.get(f"{ch:02d}", []) if a <= r["a"] <= b]
    pages.append((pid, ch, secs, need))

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 SI_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// SI_PARTS：全书十个主题加结语（一章一格）。SI_CHAPTERS：n 章号（0 是引论），en 原书章名，t 本站章名，part 所在的格，needs 本站读法：关乎五种基本需求中的哪几种。",
      "// SI_SECS：每章的节。原书章内没有小标题，节是本站按段号分的。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），w 英文词数，en 这一节第一段开头几个词（读者在 Kindle 里搜它），t 本站中文节名，tier 档（先读 / 有空 / 可跳过），line 这一节起什么作用。",
      "// SI_PAGES：页（一章一页）。secs 这一页包含的节，need（light：轻量页；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。"]
js.append("window.SI_PARTS = [")
for n, en, zh in PARTS: js.append(f"  {{ n: {n}, en: {json.dumps(en)}, zh: {json.dumps(zh, ensure_ascii=False)} }},")
js.append("];")
js.append("window.SI_CHAPTERS = [")
for n, en, t, part, needs in CHAPTERS:
    if set(needs) - set(NEEDS): err.append(f"第 {n} 章的 needs 只能取 {NEEDS}：{needs}")
    js.append(f"  {{ n: {n}, part: {part}, en: {json.dumps(en, ensure_ascii=False)}, t: {json.dumps(t, ensure_ascii=False)}, needs: {json.dumps(needs, ensure_ascii=False)} }},")
js.append("];")
js.append("window.SI_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs: js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "t", "tier", "en", "line")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.SI_PAGES = [")
for pid, ch, secs, need in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps(secs)}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append('window.SI_EXTRA = { "00": { t: "开读之前", d: "作者、全书地图、五种需求、最短读法", sch: 0, secs: ["1", "2", "3", "4", "5"] } };   // sch：节表取 SI_SECS 的哪一章（引论是 0）')
js.append(f"window.SI_READY = {json.dumps(ready)};")
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")

n = sum(len(v) for v in SECS.values())
core = sum(r["w"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["w"] for v in SECS.values() for r in v)
if err: print("\n".join("  ✗ " + e for e in err))
print(f"{len(pages)} 页，{n} 节；先读 {core} / {tot} 词（{100 * core / max(tot, 1):.0f}%）；没定节名的 {sum(1 for v in SECS.values() for r in v if not r['t'])} 节；超过 1800 词的 {long_n} 节；已分节 {len(SECS)} / {len(CHAPTERS)} 章" + ("" if not err else f"；{len(err)} 处错"))
sys.exit(1 if err else 0)
