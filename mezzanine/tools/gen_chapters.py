#!/usr/bin/env python3
"""生成 assets/chapters.js 和 source/PAGES.tsv：python3 -I tools/gen_chapters.py      正常只打印一行，出错才打印细节。
原书一章之内没有分隔，段（§章.段，如 §4.3）由本站分：source/SECS.tsv 一段一行（段、起、止、本站段名、在哪儿），起止是 source/text/NN.txt 的正文段号。
「在哪儿」是这一段的大半落在什么时候：此刻（走向扶梯、站在扶梯上）/ 午休（那个中午早些时候，含断鞋带前后在办公室）/ 从前（小时候、上大学、刚上班）/ 后来（那天以后）/ 琢磨（没有时间，在想一件东西）。
还没分的章自动当成一段（没有段名），所以先分哪几章都行；分了的章要从第 1 段连着排到最后一段。
脚注由脚本挂到它的记号 {k} 所在的段上，并算出记号前已经读了几个词（画带子用）。词数、开头词（全书唯一，读者拿去搜）、记号前的几个词都从原文算。
已有的 chapters.js 里每页的 t、d 和 MZ_READY 保留（tools/accept.py 填）。"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = lambda *p: os.path.join(ROOT, *p)
KINDS = ("此刻", "午休", "从前", "后来", "琢磨")
PAGES = [("01", [1]), ("02", [2, 3]), ("03", [4]), ("04", [5, 6, 7]), ("05", [8]), ("06", [9, 10]), ("07", [11, 12]), ("08", [13]), ("09", [14, 15])]
J = lambda x: json.dumps(x, ensure_ascii=False)
err = []

paras, notes, mark = {}, {}, {}   # (章, 段) → 文字；脚注号 → [各段]；脚注号 → (章, 段, 记号前几个词, 记号前的词)
for c in range(1, 16):
    for line in open(S(f"source/text/{c:02d}.txt"), encoding="utf-8"):
        m = re.match(r"\[(f?)(\d+)(?:\.\d+)?\] (.*)", line)
        if not m: continue
        x = m.group(3).replace("*", "")
        if m.group(1): notes.setdefault(int(m.group(2)), []).append(x); continue
        j = int(m.group(2))
        for f in re.finditer(r"\{(\d+)\}", x):
            before = re.sub(r"\{\d+\}", "", x[:f.start()])
            mark[int(f.group(1))] = (c, j, len(before.split()), " ".join(before.split()[-5:]))
        paras[(c, j)] = re.sub(r"\{\d+\}", "", x)
last = {c: max(j for cc, j in paras if cc == c) for c in range(1, 16)}
if sorted(notes) != sorted(mark): err.append(f"脚注和记号对不上：{sorted(set(notes) ^ set(mark))}")

norm = lambda s: re.sub(r"[‘’]", "'", re.sub(r"[“”]", '"', s)).lower()
everything = "\n".join(list(paras.values()) + [x for v in notes.values() for x in v])
book = norm(everything)
def opener(x):
    """开头 5–10 个词，直到全书只出现一次；章首几个词是全大写，还原成句首大写。遇到引号就停（搜起来会断）。"""
    words, out = re.sub(r"^[“‘\"']+", "", x).split(), []
    caps = 0
    for w in words:
        if re.search(r"[a-z]", w): break
        caps += 1
    for i, w in enumerate(words[:10]):
        if re.search(r"[“”‘\"]", w) and out and len(out) >= 4: break
        if caps > 1 and i < caps and not re.fullmatch(r"I|I’[A-Z]+|CVS", w): w = w.capitalize() if i == 0 else w.lower()
        out.append(w)
        if len(out) >= 5 and book.count(norm(" ".join(out))) == 1: return " ".join(out), True
    return " ".join(out), book.count(norm(" ".join(out))) == 1

rows = {}
for i, line in enumerate(open(S("source/SECS.tsv"), encoding="utf-8").read().splitlines()[1:], 2):
    if not line.strip(): continue
    f = (line.split("\t") + [""] * 5)[:5]
    c, k = map(int, f[0].split("."))
    if f[4] and f[4] not in KINDS: err.append(f"SECS.tsv 第 {i} 行：「在哪儿」只能是 {' / '.join(KINDS)}，现在是 {f[4]}")
    if re.search(r"\[f?\d", f[3]): err.append(f"SECS.tsv 第 {i} 行：段名里有读者看不到的段号")
    rows.setdefault(c, []).append((k, int(f[1]), int(f[2]), f[3].strip(), f[4].strip()))
SECS, notuniq = {}, []
for c in range(1, 16):
    rs = sorted(rows.get(c, [(1, 1, last[c], "", "")])); nxt = 1
    for n, (k, a, b, t, kind) in enumerate(rs, 1):
        if k != n or a != nxt or b < a or b > last[c]: err.append(f"§{c}.{k}：起止 {a}–{b} 接不上（应从 {nxt} 起，这一章共 {last[c]} 段）"); break
        nxt = b + 1
        en, uniq = opener(paras[(c, a)])
        if not uniq: notuniq.append(f"§{c}.{k}")
        fns, w = [], 0
        for j in range(a, b + 1):
            fns += [[n_, w + m[2]] for n_, m in sorted(mark.items()) if m[:2] == (c, j)]
            w += len(paras[(c, j)].split())
        SECS[f"{c}.{k}"] = dict(k=f"{c}.{k}", a=a, b=b, w=w, fns=fns, en=en, t=t, kind=kind)
    if nxt != last[c] + 1 and not err: err.append(f"第 {c} 章分到第 {nxt - 1} 段，后面还有到第 {last[c]} 段的没分")
NOTES = {}
for n, xs in sorted(notes.items()):
    en, uniq = opener(xs[0])
    if not uniq: notuniq.append(f"注 {n}")
    NOTES[n] = dict(w=sum(len(x.split()) for x in xs), en=en, at=mark[n][3], sec=next((k for k, s in SECS.items() if any(f[0] == n for f in s["fns"])), ""))

old = open(S("assets/chapters.js"), encoding="utf-8").read() if os.path.exists(S("assets/chapters.js")) else ""
keep = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r'\{ id: "(\w+)",.*?t: "([^"]*)", d: "([^"]*)" \}', old)}
m = re.search(r"window\.MZ_READY = (\[.*?\]);", old); ready = json.loads(m.group(1)) if m else []
js = ["// 全站目录。tools/gen_chapters.py 从原文和 source/SECS.tsv 生成，别手改；每页的 t、d 和 MZ_READY 由 tools/accept.py 填（重新生成时保留）。",
      "// MZ_SECS：本站分的段。k 段号（页面写 §k），a–b 正文段号范围，w 正文词数，fns [脚注号, 记号前已有几个词]，en 开头几个词（全书唯一，读者拿去搜），t 段名，kind 在哪儿。",
      "// MZ_NOTES：脚注。w 词数，en 开头几个词，at 正文里记号前的几个词，sec 挂在哪一段。",
      "// MZ_PAGES：页。chs 原书章号，w 正文词数，fw 脚注词数，t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。",
      "window.MZ_SECS = {"] + [f'  "{k}": {J(s)},' for k, s in SECS.items()] + ["};", "window.MZ_NOTES = {"] + [f'  "{n}": {J(x)},' for n, x in NOTES.items()] + ["};", "window.MZ_PAGES = ["]
tsv = ["页\t章"]
for pid, chs in PAGES:
    ks = [k for k in SECS if int(k.split(".")[0]) in chs]; fns = [f[0] for k in ks for f in SECS[k]["fns"]]
    t, d = keep.get(pid, ("", ""))
    js.append(f'  {{ id: "{pid}", chs: {J(chs)}, secs: {J(ks)}, fns: {J(fns)}, w: {sum(SECS[k]["w"] for k in ks)}, fw: {sum(NOTES[n]["w"] for n in fns)}, t: {J(t)}, d: {J(d)} }},')
    tsv.append(f"{pid}\t{' '.join(map(str, chs))}")
js += ["];", 'window.MZ_EXTRA = { "00": { t: "开读之前", d: "这本书怎么读，脚注怎么处理" } };', f"window.MZ_READY = {J(ready)};"]
if not err:
    open(S("assets/chapters.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
    open(S("source/PAGES.tsv"), "w", encoding="utf-8").write("\n".join(tsv) + "\n")
for e in err: print("  ✗ " + e)
print(f"{len(PAGES)} 页，{len(SECS)} 段，脚注 {len(NOTES)} 条；没定段名的 {sum(not s['t'] for s in SECS.values())} 段；开头词全书不唯一：{'、'.join(notuniq) or '无'}" + (f"；{len(err)} 处错，没有写文件" if err else ""))
sys.exit(bool(err))
