#!/usr/bin/env python3
"""生成 assets/chapters.js 和 source/PAGES.tsv：python3 -I tools/gen_chapters.py      正常只打印一行，出错才打印细节。
节就是原书的场景分隔（source/text/NN.txt 的 `## §k`，提取时认出来的），不由本站分。source/SECS.tsv 一节一行（章、节、本站节名、谁的场面），
底稿填节名和「谁」；没有这个文件时按原文生成一份空的。
词数、段号范围由脚本从原文算；en（这一节第一段开头的几个词，读者在 Kindle 里搜它）也由脚本取：从第一段开头取 5 个词起，
直到在全书里只出现一次为止（这本书故意重复场面，同一句开头可能出现在几章里），最多 10 个词；去掉开头的引号，遇到引号就停。
页表写在下面 PAGES 里：一章一页，05、04、01 拆两页，02 拆三页，13 和尾声（提取时接在 13.txt 末尾当 §4）一页。
zh 段号范围是译本那一边（译本有删节和自己的分段，段号对不上，拆页处手工对过）。pack.sh 从 source/PAGES.tsv 读。
已有的 chapters.js 里每页的 t、d 和 TH_READY 保留（作者交稿后主编用 tools/accept.py 填）。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)

# 章：n、开头时刻（原书第一节的时间戳）、24 小时制的小时（画钟带用）、本站中文章名
CHAPTERS = [
    (12, "9:22 P.M.", 21.37, "第十二章"), (11, "8:12 P.M.", 20.2, "第十一章"), (10, "7:02 P.M.", 19.03, "第十章"),
    (9, "6:01 P.M.", 18.02, "第九章"), (8, "5:00 P.M.", 17, "第八章"), (7, "4:03 P.M.", 16.05, "第七章"),
    (6, "3:00 P.M.", 15, "第六章"), (5, "2:00 P.M.", 14, "第五章"), (4, "1 P.M.", 13, "第四章"),
    (3, "NOON", 12, "第三章"), (2, "11:00 A.M.", 11, "第二章"), (1, "10:00 A.M.", 10, "第一章"),
    (13, "10 P.M.", 22, "第十三章＋后记"),
]
# 页 id → (章, 英文段号范围, 译本段号范围)。按阅读顺序排（12 最先，13 最后）。
PAGES = [
    ("12", 12, (1, 999), (1, 999)), ("11", 11, (1, 999), (1, 999)), ("10", 10, (1, 999), (1, 999)),
    ("09", 9, (1, 999), (1, 999)), ("08", 8, (1, 999), (1, 999)), ("07", 7, (1, 999), (1, 999)),
    ("06", 6, (1, 999), (1, 999)),
    ("05a", 5, (1, 155), (1, 154)), ("05b", 5, (156, 999), (155, 999)),
    ("04a", 4, (1, 211), (1, 211)), ("04b", 4, (212, 999), (212, 999)),
    ("03", 3, (1, 999), (1, 999)),
    ("02a", 2, (1, 166), (1, 159)), ("02b", 2, (167, 336), (160, 328)), ("02c", 2, (337, 999), (329, 999)),
    ("01a", 1, (1, 200), (1, 201)), ("01b", 1, (201, 999), (202, 999)),
    ("13", 13, (1, 999), (1, 999)),
]

err = []
paras, heads = {}, {}   # (章, 段号) → 文字（去掉 *）；(章, 节号) → (原书节头, 第一段段号)
for c, *_ in CHAPTERS:
    k = 0
    for line in open(S(f"source/text/{c:02d}.txt"), encoding="utf-8"):
        m = re.match(r"## §(\d+) ?(.*)", line)
        if m: k = int(m.group(1)); heads[(c, k)] = [m.group(2).strip(), None, None]; continue
        m = re.match(r"\[(\d+)\] (.*)", line)
        if not m: continue
        j = int(m.group(1)); paras[(c, j)] = m.group(2).replace("*", "")
        h = heads[(c, k)]; h[1] = h[1] or j; h[2] = j
nparas = {c: max(j for (cc, j) in paras if cc == c) for c, *_ in CHAPTERS}
norm = lambda s: re.sub(r"[‘’]", "'", re.sub(r"[“”]", '"', s)).lower()
book = norm("\n".join(paras.values()))

_all = "\n".join(paras.values())
_mid = {}
for w in re.findall(r"[a-z,;] ([A-Z][a-z’'-]+)", _all): _mid[w] = _mid.get(w, 0) + 1
_low = {}
for w in re.findall(r"\b[a-z][a-z’'-]+", _all): _low[w] = _low.get(w, 0) + 1
upmid = set(re.findall(r"[a-z,;] ([A-Z]{2,}\d*)\b(?! [A-Z]{2})", _all))   # 句中的缩写（TV、SUV）
titled = {w for w, n in _mid.items() if n > _low.get(w.lower(), 0)}   # 句中大写多过小写的：人名、地名
def decap(words):
    # 原书每节开头几个词是小型大写（提取出来是全大写），显示时还原成普通大小写：第一个词首字母大写，后面的词在全书里以首字母大写出现过（人名）才大写。Kindle 搜索不分大小写
    out = []
    for i, w in enumerate(words):
        if re.sub(r"[^\w]", "", w) in upmid: pass
        elif w == "A" and i: w = "a"
        elif len(re.sub(r"[^A-Za-z]", "", w)) > 1 and w.upper() == w:
            cap = w[:1] + w[1:].lower()
            w = cap if i == 0 or re.sub(r"[^\w’'-]", "", cap) in titled else w.lower()
        out.append(w)
    return out

def opener(c, a):
    words = decap(paras[(c, a)].lstrip("“‘\"'").split())
    out = []
    for w in words[:10]:
        if re.search(r"[“”‘\"]", w) or (re.search(r"’", w) and not re.search(r"\w’\w", w)):
            if len(out) >= 4: break
        out.append(w)
        if len(out) >= 5 and book.count(norm(" ".join(out))) == 1: return " ".join(out), True
    return " ".join(out), book.count(norm(" ".join(out))) == 1

rows = {}
if os.path.exists(S("source/SECS.tsv")):
    for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
        if not line.strip(): continue
        c, k, t, who = (line.split("\t") + [""] * 4)[:4]
        if (int(c), int(k)) not in heads: err.append(f"SECS.tsv 第 {i} 行：第 {c} 章没有 §{k}")
        if re.search(r"\[\d", t): err.append(f"SECS.tsv 第 {i} 行：节名里有读者看不到的段号 [k]")
        rows[(int(c), int(k))] = (t.strip(), who.strip())
else:
    with open(S("source/SECS.tsv"), "w", encoding="utf-8") as f:
        f.write("章\t节\t本站节名\t谁的场面\n" + "".join(f"{c}\t{k}\t\t\n" for (c, k) in heads))

SECS, notuniq = {}, []
for (c, k), (head, a, b) in heads.items():
    en, uniq = opener(c, a)
    if not uniq: notuniq.append(f"{c} §{k}")
    t, who = rows.get((c, k), ("", ""))
    w = sum(len(paras[(c, j)].split()) for j in range(a, b + 1))
    stamp = "" if head == "• • •" else head
    SECS.setdefault(f"{c:02d}", []).append(dict(k=str(k), lab=f"§{k}", p=f"{a}–{b}" if a != b else str(a), a=a, b=b, w=w, en=en, stamp=stamp, t=t, who=who))

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.TH_READY = (\[.*?\]);", old)
ready = json.loads(m.group(1)) if m else []

pages, tsv = [], ["页\t章\t英文起\t英文止\t译本起\t译本止"]
for pid, ch, (a, b), (za, zb) in PAGES:
    rs = SECS[f"{ch:02d}"]
    secs = [r["k"] for r in rs if a <= r["a"] <= b]
    if b != 999 and not any(r["b"] == b for r in rs): err.append(f"页 {pid}：英文段 {b} 不是节的最后一段（拆页要落在节界上）")
    b = min(b, nparas[ch])
    w = sum(r["w"] for r in rs if r["k"] in secs)
    pages.append((pid, ch, secs, w))
    tsv.append(f"{pid}\t{ch}\t{a}\t{b}\t{za}\t{zb}")

js = ["// 全站目录。tools/gen_chapters.py 生成，别手改；每页的 t、d 和 TH_READY 由 tools/accept.py 填（重新生成时保留）。tools/lint.py 从这里读页和节。",
      "// TH_CHAPTERS：按阅读顺序（12 最先、13 最后）。n 原书章号，stamp 原书第一节的时间戳，h 开头时刻（24 小时制的小时数，画钟带用），t 本站章名。",
      "// TH_SECS：每章的节，就是原书的场景分隔（原书只在第一节印时间戳，其余不印符号）。k 节号（data-sec 写它），lab 显示的节号，",
      "//   p 段号范围（source/text/NN.txt 的 [k]），w 英文词数，en 这一节第一段开头的几个词（全书唯一，读者在 Kindle 里搜它），stamp 原书印的时间戳，t 本站节名，who 谁的场面。",
      "// TH_PAGES：页，按阅读顺序。secs 这一页包含的节，w 词数，t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。"]
js.append("window.TH_CHAPTERS = [")
for n, stamp, h, t in CHAPTERS: js.append(f"  {{ n: {n}, stamp: {json.dumps(stamp)}, h: {h}, t: {json.dumps(t, ensure_ascii=False)} }},")
js.append("];")
js.append("window.TH_SECS = {")
for ch, rs in SECS.items():
    js.append(f'  "{ch}": [')
    for r in rs: js.append("    " + json.dumps({x: r[x] for x in ("k", "lab", "p", "w", "en", "stamp", "t", "who")}, ensure_ascii=False) + ",")
    js.append("  ],")
js.append("};")
js.append("window.TH_PAGES = [")
for pid, ch, secs, w in pages:
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", ch: {ch}, secs: {json.dumps(secs)}, w: {w}, t: {json.dumps(t, ensure_ascii=False)}, d: {json.dumps(d, ensure_ascii=False)} }},')
js.append("];")
js.append('window.TH_EXTRA = { "00": { t: "开读之前", d: "作者的话、人物表、全书时间线怎么读" } };')
js.append(f"window.TH_READY = {json.dumps(ready)};")
open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
open(S("source/PAGES.tsv"), "w", encoding="utf-8").write("\n".join(tsv) + "\n")

if err: print("\n".join("  ✗ " + e for e in err))
n = sum(len(v) for v in SECS.values())
print(f"{len(pages)} 页，{n} 节；没定节名的 {sum(1 for v in SECS.values() for r in v if not r['t'])} 节；开头词全书不唯一的 {len(notuniq)} 节{('（' + '、'.join(notuniq) + '）') if notuniq else ''}" + ("" if not err else f"；{len(err)} 处错"))
sys.exit(1 if err else 0)
