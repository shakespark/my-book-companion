#!/usr/bin/env python3
"""生成 assets/chapters.js：python3 -I tools/gen_chapters.py （正常时只打印一行，出错才打印细节）
原书和译本章内都没有小标题，节是本站按段号分的：source/SECS.tsv 一节一行
  章	节	段	本站节名	档	line	en	zs
  段写 3–7（或 3）；档 先读 / 有空 / 可跳过；en、zs 可空：en 默认取这一节第一段的头 6 个英文词，zs 默认取译本这一段开头到第一个标点（6–12 个字）。
  手填的 en 要在第一段里、全章只出现一次；手填的 zs 要一字不差地在译本这一章里（读者拿它在电子书里搜）。
节表要把一章的段号不重不漏地分完；原书空行（{※}）后面那一段必须是某一节的开头；拆页的页界也必须落在节首。还没分节的章不报错（它的页 secs 为空）。
底稿 source/line/ 是 SECS.tsv 的来源。页表写在下面 PAGES 里。已有的 chapters.js 里每页的 t、d 和 LC_READY 保留（作者交稿后主编用 tools/accept.py 填的）。
照 selfimp（按段号分节）和 lily（译本地标、输出格式）的 gen_chapters.py 改。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 全书的线：本站分的五段（原书没有分部）。章 → 段。
PARTS = [(1, "有闲阶级和金钱竞赛"), (2, "炫耀性有闲和炫耀性消费"), (3, "品味和服装"), (4, "掠夺时代的残存"), (5, "宗教、公益和高等学问")]
PART_OF = {n: p for p, a, b in [(1, 1, 2), (2, 3, 5), (3, 6, 7), (4, 8, 11), (5, 12, 14)] for n in range(a, b + 1)}
TITLE_FIX = {}   # 本站章名：译本章名太长或会读歪时在这里改，n → 名字


def _title(path):
    return re.sub(r"^#\s*\d+\s*", "", open(path, encoding="utf-8").readline().strip())


CHAPTERS = [(n, _title(S(f"source/text/{n:02d}.txt")), _title(S(f"source/text/zh/{n:02d}.txt"))) for n in range(1, 15)]
CHAPTERS = [(n, en, zh, TITLE_FIX.get(n, zh), PART_OF[n]) for n, en, zh in CHAPTERS]
# 页 id → (章, 段号范围, need)。这一页包含起始段落在范围里的节。长章按话题的转折拆页（E 步 2026-12-10 定，04 是样板章、已定死；其余「暂定」，底稿可以提议挪几段）。
# need：sim 有一个模拟器，light 轻量页（lint 查）。
SIM = {"02", "04b"}
SPLIT = {3: [("a", 1), ("b", 24)], 4: [("a", 1), ("b", 20)], 6: [("a", 1), ("b", 24), ("c", 47)], 9: [("a", 1), ("b", 25)],
         12: [("a", 1), ("b", 32)], 14: [("a", 1), ("b", 20)]}
PAGES = []
for n in range(1, 15):
    cuts = SPLIT.get(n, [("", 1)])
    for i, (suf, a) in enumerate(cuts):
        b = cuts[i + 1][1] - 1 if i + 1 < len(cuts) else 999
        pid = f"{n:02d}{suf}"
        PAGES.append((pid, n, (a, b), ["sim"] if pid in SIM else []))
EXTRA = {"00": ("开读之前", "作者、作者序和译后记、全书地图、最短读法")}

errs = []


def plain(s):
    return re.sub(r"\{编注\d+\}|\{注\d+\}", "", s).replace("*", "").strip()


def opening(s):
    """译本这一段的开头几个字：一字不差，读者在译本电子书里搜它。取到第一个标点（至少 6 个字），最多 12 个字。"""
    m = re.match(r"[^，。：；！？、「」『』“”‘’（）《》—…,.:;!?\s]{6,}", s)
    if not m and not re.match(r"[\u4e00-\u9fff]", s): m = re.search(r"[\u4e00-\u9fff]{6,}", s[:40])   # 开头是引号、英文时取开头附近第一串连续汉字
    return (m.group(0) if m else s)[:12]


paras, zparas, seps, nparas = {}, {}, {}, {}
for n, *_ in CHAPTERS:
    last = 0
    for line in open(S(f"source/text/{n:02d}.txt"), encoding="utf-8"):
        if line.startswith("## 牛津"): break
        if line.strip() == "{※}": seps.setdefault(n, set()).add(last + 1); continue
        m = re.match(r"\[(\d+)\] (?:> )?(.*)", line)
        if m: last = int(m.group(1)); paras[(n, last)] = plain(re.sub(r" ?\{编注\d+\}", " ¤ ", m.group(2)))   # 编者注在牛津版电子书里是可见的 *：en 不能跨过它
    nparas[n] = last
    for line in open(S(f"source/text/zh/{n:02d}.txt"), encoding="utf-8"):
        if line.startswith("## ") and not line.startswith("## §"): break
        m = re.match(r"\[(\d+)(?:-\d+)?\] (?:> )?(.*)", line)
        if m: zparas[(n, int(m.group(1)))] = plain(m.group(2))
ztext = {n: re.sub(r"\s+", "", "".join(v for (c, _), v in zparas.items() if c == n)) for n, *_ in CHAPTERS}

SECS = {}
if os.path.exists(S("source/SECS.tsv")):
    for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, rng, t, tier, ln, en, zs = [x.strip() for x in (line.split("\t") + [""] * 8)[:8]]
        if not (c.isdigit() and int(c) in nparas): errs.append(f"SECS.tsv 第 {i} 行：章号不对：{c!r}"); continue
        if not k.isdigit(): errs.append(f"SECS.tsv 第 {i} 行：节号不是数字：{k!r}"); continue
        m = re.fullmatch(r"(\d+)(?:[–-](\d+))?", rng)
        if not m: errs.append(f"SECS.tsv 第 {i} 行：段写成 3–7 或 3：{rng!r}"); continue
        c = int(c); a = int(m.group(1)); b = int(m.group(2) or a)
        if tier and tier not in ("先读", "有空", "可跳过"): errs.append(f"SECS.tsv 第 {i} 行：档只能是 先读 / 有空 / 可跳过：{tier!r}")
        if re.search(r"\[\d", t + ln): errs.append(f"SECS.tsv 第 {i} 行：节名或 line 里有读者看不到的段号 [k]")
        first = paras.get((c, a), "")
        if not en: en = " ".join(first.split(" ¤")[0].split()[:6])
        elif en not in first: errs.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 en 不在第 {a} 段里：{en}")
        if en and sum(p.count(en) for (cc, _), p in paras.items() if cc == c) > 1: errs.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 en 在全章出现不止一次，加长一点：{en}")
        if not zs: zs = opening(zparas.get((c, a), ""))
        if re.sub(r"\s+", "", zs) not in ztext[c]: errs.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 zs 在译本这一章里找不到：{zs}")
        elif ztext[c].count(re.sub(r"\s+", "", zs)) > 1: errs.append(f"SECS.tsv 第 {i} 行：{c} §{k} 的 zs 在译本这一章里出现不止一次，读者搜不到准地方，在 zs 列手填长一点：{zs}")
        w = sum(len(paras[(c, j)].replace("¤", "").split()) for j in range(a, b + 1) if (c, j) in paras)
        zw = sum(len(re.findall(r"[一-鿿]", zparas.get((c, j), ""))) for j in range(a, b + 1))
        SECS.setdefault(c, []).append(dict(k=k, lab=f"§{k}", p=f"{a}–{b}" if a != b else str(a), a=a, b=b, w=w, zw=zw, t=t, tier=tier, en=en, zs=zs, line=ln))
for c, rs in SECS.items():
    got = sorted(j for r in rs for j in range(r["a"], r["b"] + 1))
    if got != list(range(1, nparas[c] + 1)): errs.append(f"第 {c} 章的节没有把段 1–{nparas[c]} 不重不漏地分完")
    if [r["k"] for r in rs] != [str(j) for j in range(1, len(rs) + 1)]: errs.append(f"第 {c} 章的节号要从 1 起连续编：{[r['k'] for r in rs]}")
    starts = {r["a"] for r in rs}
    for j in sorted(seps.get(c, set()) - starts): errs.append(f"第 {c} 章：原书空行后的第 {j} 段不是某一节的开头（节界要落在空行上）")
    for pid, ch, (a, b), _ in PAGES:
        if ch == c and a > 1 and a not in starts: errs.append(f"页 {pid} 从第 {a} 段起，但第 {a} 段不是某一节的开头（页界要落在节首；要挪页界改 PAGES 的 SPLIT）")

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.LC_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

pages = []
for pid, ch, (a, b), need in PAGES:
    secs = [r["k"] for r in SECS.get(ch, []) if a <= r["a"] <= b]
    pages.append((pid, ch, (a, min(b, nparas[ch])), secs, need))

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改节表；每页的 t、d 和 LC_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// LC_PARTS：本站分的全书五段。LC_CHAPTERS：n 章号（1–14），en 原书章名，zh 译本章名（照抄），t 本站章名，part 所在的段。",
      "// LC_SECS：每章的节。原书和译本章内都没有小标题，节是本站按段号分的。k 节号（data-sec 写它），lab 显示的节号，p 段号范围（source/text/NN.txt 的 [k]），",
      "//   w 英文词数，zw 译本字数，t 本站中文节名，tier 档（先读 / 有空 / 可跳过），en 这一节英文开头几个词，zs 这一节在译本里开头的几个字（读者在译本电子书里搜它），line 这一节起什么作用。",
      "// LC_PAGES：页。p 这一页的段号范围，secs 这一页包含的节，need（sim：有模拟器，light：轻量页；lint 查），t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。"]
js.append("window.LC_PARTS = [")
for n, zh in PARTS: js.append(f"  {{ n: {n}, zh: {json.dumps(zh, ensure_ascii=False)} }},")
js.append("];")
js.append("window.LC_CHAPTERS = [")
for n, en, zh, t, part in CHAPTERS:
    js.append(f"  {{ n: {n}, part: {part}, en: {json.dumps(en, ensure_ascii=False)}, zh: {json.dumps(zh, ensure_ascii=False)}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.LC_SECS = {")
for c in sorted(SECS):
    js.append(f'  "{c:02d}": [')
    for r in SECS[c]: js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "zw", "t", "tier", "en", "zs", "line")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.LC_PAGES = [")
for pid, ch, (a, b), secs, need in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, p: [{a}, {b}], secs: {json.dumps(secs)}, need: {json.dumps(need)}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append("window.LC_EXTRA = { " + ", ".join(f'"{k}": {{ t: "{t}", d: "{d}" }}' for k, (t, d) in EXTRA.items()) + " };")
js.append(f"window.LC_READY = {json.dumps(ready)};")

if errs:
    print(f"✗ 没有写 chapters.js，{len(errs)} 处问题：")
    for e in errs: print("  " + e)
    sys.exit(1)
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
n = sum(len(v) for v in SECS.values())
core = sum(r["zw"] for v in SECS.values() for r in v if r["tier"] == "先读"); tot = sum(r["zw"] for v in SECS.values() for r in v)
print(f"✓ {len(pages)} 页，{n} 节；已分节 {len(SECS)} / 14 章；先读 {core} / {tot} 字（{100 * core / max(tot, 1):.0f}%）；没定节名的 {sum(1 for v in SECS.values() for r in v if not r['t'])} 节；超过 1800 词的 {sum(1 for v in SECS.values() for r in v if r['w'] > 1800)} 节")
