#!/usr/bin/env python3
"""章节页检查：python3 -I tools/lint.py chapters/04.html …
✗ 是不通过；？ 是嫌疑（不算不通过，作者在报告里逐条答：改了，或者为什么不改）。规则的依据见 AUTHORING.md。"""
import html, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
from lint_common import check_images, check_markup, check_quotes, counts, page_text

SECS = ["这一章在做什么", "读之前：这一章在全书的哪里", "分节地图", "先过一遍：这一章的概念", "动手：单步演示", "读完：作者到底说了什么",
        "习题挑着做", "练一练：找错、估算、选方案", "今天怎么看", "本站怎么看", "精彩回顾"]
SIM_SEC, DRILL_SEC = "动手：单步演示", "练一练：找错、估算、选方案"
LIGHT = ["这一章在做什么", "分节地图"]        # 轻量页（ep qz ct rl）必有的节；别的节可写可不写，也可以有自己的节名
VERDICTS, KINDS = ["还成立", "要打折", "过时了", "有争议"], ["找错", "估算", "选方案"]
PUB_YEAR = 2000
han = lambda s: len(re.findall(r"[一-鿿]", re.sub(r"<[^>]+>", "", s)))
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
sq = lambda s: re.sub(r"\s+", "", s)
js = open(os.path.join(ROOT, "assets/chapters.js"), encoding="utf-8").read()
PAGES = {r["id"]: r for r in (json.loads(x.strip().rstrip(",")) for x in re.search(r"PP_PAGES = \[\n(.*?)\n\];", js, re.S).group(1).splitlines())}
TAB = {int(c): {r["k"]: r for r in (json.loads(x.strip().rstrip(",")) for x in b.splitlines())} for c, b in re.findall(r'"(\d\d)": \[\n(.*?)\n  \]', js, re.S)}
TITLES = sorted({sq(r["t"]) for v in TAB.values() for r in v.values()} | {sq(x) for x in re.findall(r'"zh": "([^"]+)"', js)}, key=len, reverse=True)
read = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()


def book_code(ch):
    """这一章和答案里的代码行（两边都收），去空白；用来查页面是不是照抄了书里的代码。"""
    out = set()
    for d in ("source/text", "source/text/zh"):
        for f in (f"{ch:02d}.txt", "19.txt"):
            for blk in re.findall(r"```\n(.*?)```", read(d, f), re.S): out |= {sq(x) for x in blk.splitlines() if len(sq(x)) >= 8}
    return out


bad = 0
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read(); E, W = [], []
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if pid == "00": PAGES["00"] = dict(ch=0, secs=[], need=["light"])
    if pid not in PAGES: print(f"✗ {path}  chapters.js 里没有页 {pid}"); bad += 1; continue
    pg = PAGES[pid]; ch, need = pg["ch"], pg["need"]; light, sim = "light" in need, "sim" in need
    labs = [TAB[ch][k]["lab"] for k in pg["secs"]] if ch else []
    scripts = "\n".join(re.findall(r"<script>(.*?)</script>", t, re.S))
    bare = re.sub(r"<script>.*?</script>|<style>.*?</style>", "", t, flags=re.S)
    nocode = re.sub(r"<pre\b.*?</pre>|<code>.*?</code>", " ¤ ", bare, flags=re.S)
    def part(a):
        i = t.find(f"<h2>{a}</h2>")
        j = t.find("<h2>", i + 4) if i >= 0 else -1
        return t[i:j if j > 0 else len(t)] if i >= 0 else ""
    if f'<body data-page="{pid}">' not in t: E.append(f'<body> 应写成 <body data-page="{pid}">')

    # 小节
    allowed = [x for x in SECS if (x != SIM_SEC or sim) and (x != DRILL_SEC or "drill" in need)]
    h2 = re.findall(r"<h2>(.*?)</h2>", t)
    for x in ([] if pid == "00" else LIGHT if light else allowed):
        if x not in h2: E.append(f"缺少小节：{x}")
    if not light:
        for x in h2:
            if x not in allowed: E.append(f"多出来的小节标题：{x}（标题一个字都不能改）")
        if [x for x in h2 if x in allowed] != [x for x in allowed if x in h2]: E.append("小节顺序不对，应为：" + " → ".join(allowed))

    def cap(name, s, n):
        if han(s) > n: E.append(f"{name}：{han(s)} 个汉字，超过 {n}")
    g = re.search(r'<div class="gist">(.*?)</div>', t, re.S)
    if g: cap("「这一章在做什么」", g.group(1), 200)
    elif pid != "00": E.append('「这一章在做什么」要有 <div class="gist">')
    pre = part(SECS[1])
    if pre:
        if '<div class="linehere"></div>' not in pre: E.append('「读之前」第一行要写 <div class="linehere"></div>')
        if pre.count('<div class="crux">') != 1: E.append('「读之前」要有一个 <div class="crux">')
        q = re.search(r'<ol class="qs">(.*?)</ol>', pre, re.S); nq = q.group(1).count("<li>") if q else 0
        if not 2 <= nq <= 4: E.append(f"「读之前」带着读的问题应有 2–4 个，现在 {nq} 个")
    for x in re.findall(r'<div class="heads-up">(.*?)</div>', t, re.S): cap("「别被带歪」", x, 120)

    # 分节地图：一节不少
    if pid != "00":
        got = re.findall(r'<li data-sec="(\d+)">\s*<span class="what">(.*?)</span>\s*</li>', part("分节地图"), re.S)
        if [k for k, _ in got] != pg["secs"]: E.append(f"分节地图应依次是 {pg['secs']}，现在 {[k for k, _ in got]}")
        for k, w in got: cap(f"分节地图 data-sec={k}", w, 90)

    # 概念
    cs = re.findall(r'<div class="concept" id="(c-[a-z0-9-]+)">(.*?)\n</div>', t, re.S)
    if len(cs) != t.count('<div class="concept"'): E.append("概念块写法：<div class=\"concept\" id=\"c-…\"> 换行写内容，</div> 单独一行")
    if not light and not 2 <= len(cs) <= 4: E.append(f"概念应有 2–4 个，现在 {len(cs)} 个")
    for i, b in cs:
        cap(f"概念 {i}", re.sub(r'<svg.*?</svg>|<p class="use">.*?</p>', "", b, flags=re.S), 300)
        if '<p class="use"><b>在这一章：</b>' not in b: E.append(f'概念 {i} 缺 <p class="use"><b>在这一章：</b>…</p>')

    # 演示
    sims = re.findall(r'<div class="sim" id="([^"]+)">', t)
    for m in re.finditer(r"(?:选了?|轮到|改选)\s*[1-4](?=[，；。、：）]|$)", part(DRILL_SEC)):
        E.append(f"选方案的选项显示成 A–D，分析里别写数字：「{m.group(0)}」")
    if sim:
        for x in sims:
            if not x.startswith(f"sim-{pid}"): E.append(f"演示的 id 要以 sim-{pid} 开头：{x}")
        if not 1 <= len(sims) <= 2: E.append(f"演示应有 1–2 个，现在 {len(sims)} 个")
        if scripts.count("PP.stepper(") != len(sims): E.append("每个演示对应一次 PP.stepper(…)")
        na = len(re.findall(r"\bask\s*:", scripts))
        if na < 2: E.append(f"演示里的提问（ask）应有至少 2 处，现在 {na} 处")
        if "试试看" not in part(SIM_SEC): E.append("演示后面要有 <ol class=\"qs\"> 2–3 条「试试看」")
        if '<details class="reveal">' not in part(SIM_SEC): E.append("「试试看」后面要有折起来的答案：<details class=\"reveal\">")
        if not os.path.exists(os.path.join(ROOT, f"tools/sim{pid}.mjs")): E.append(f"缺 tools/sim{pid}.mjs")
        if "Math.random" in scripts: E.append("演示里不用 Math.random，用 PP.rng(种子)")
    elif sims and not light: E.append("这一页不该有演示（看 chapters.js 的 need）")

    # 读完
    cl = re.findall(r'<div class="claim"><h4>(.*?)</h4>\s*<p>(.*?)</p>\s*<span class="sec">(.*?)</span></div>', t, re.S)
    if len(cl) != t.count('<div class="claim">'): E.append('主张的写法：<div class="claim"><h4>…</h4><p>…</p><span class="sec">4.2</span></div>')
    if not light and not 3 <= len(cl) <= 5: E.append(f"「读完」应有 3–5 条主张，现在 {len(cl)} 条")
    for a, p, _ in cl: cap(f"主张「{plain(a)[:12]}」", p, 150)
    if not light and '<p class="sowhat"><b>合起来：</b>' not in t: E.append('「读完」最后要有 <p class="sowhat"><b>合起来：</b>…</p>')

    # 习题、题目
    ex = re.findall(r'<div class="exer">(.*?)\n</div>', t, re.S)
    if not light and not 2 <= len(ex) <= 4: E.append(f"「习题挑着做」应有 2–4 道，现在 {len(ex)} 道")
    for b in ex:
        m = re.search(r'<h3><span class="sec">习题 \d+(?:、\d+)*</span>(.*?)</h3>', b)
        if not m: E.append('习题标题写法：<h3><span class="sec">习题 2</span>……</h3>')
        if '<details class="reveal">' not in b: E.append("习题的思路要折叠：<details class=\"reveal\">")
        cap(f"习题「{plain(m.group(1)) if m else '?'}」", re.sub(r"<pre.*?</pre>", "", b, flags=re.S), 320)
    dr = re.findall(r'<div class="drill" id="(d-[a-z0-9-]+)" data-kind="([^"]*)">(.*?)\n</div>', t, re.S)
    if len(dr) != t.count('<div class="drill"'): E.append('题目写法：<div class="drill" id="d-…" data-kind="找错"> 换行写内容，</div> 单独一行')
    if "drill" in need and not 3 <= len(dr) <= 5: E.append(f"「练一练」应有 3–5 道，现在 {len(dr)} 道")
    if "drill" in need and len({k for _, k, _ in dr}) < 2: E.append("「练一练」至少要有两种题型")
    for i, k, b in dr:
        if k not in KINDS: E.append(f"{i}：data-kind 只能是 {KINDS}")
        for need_ in ('<div class="scene">', '<p class="ask">', '<details class="reveal">', '<p class="where">'):
            if need_ not in b: E.append(f"{i} 缺 {need_}")
        sc = re.search(r'<div class="scene">(.*?)</div>', b, re.S); an = re.search(r'<details class="reveal">(.*?)</details>', b, re.S)
        nop = lambda m: re.sub(r"<pre.*?</pre>", "", m.group(1), flags=re.S) if m else ""
        cap(f"{i} 的处境", nop(sc), 260); cap(f"{i} 的分析", nop(an), 320)
        if k == "找错" and '<pre class="src">' not in b: E.append(f"{i}：找错题要有代码 <pre class=\"src\">")
        if k == "估算" and not re.search(r'<div class="guess" data-a="[\d.e+]+" data-unit="[^"]*"(?: data-tol="[\d.]+")?></div>', b): E.append(f'{i}：估算题要有 <div class="guess" data-a="1.7e9" data-unit="次"></div>')
    for x in re.findall(r'id="(d-[^"]+)"', t):
        for other in PAGES:
            f = os.path.join(ROOT, f"chapters/{other}.html")
            if other != pid and os.path.exists(f) and f'id="{x}"' in open(f, encoding="utf-8").read(): E.append(f"题目 id {x} 和 {other} 页重复")

    # 今天怎么看、本站怎么看
    td = re.findall(r'<div class="today" data-verdict="([^"]*)">(.*?)\n</div>', t, re.S)
    if len(td) != t.count('<div class="today"'): E.append('「今天」卡写法：<div class="today" data-verdict="要打折"> 换行写内容，</div> 单独一行')
    if not light and not 2 <= len(td) <= 4: E.append(f"「今天怎么看」应有 2–4 张，现在 {len(td)} 张")
    for v, b in td:
        h4 = plain((re.search(r"<h4>(.*?)</h4>", b, re.S) or [0, ""])[1])
        if v not in VERDICTS: E.append(f"data-verdict 只能是 {VERDICTS}：{v}")
        if not h4.startswith("书里的说法："): E.append(f"「今天」卡标题以「书里的说法：」开头：{h4[:20]}")
        if re.search(r"[，；].*[，；]|，(?:而且|并且|同时|也)|；", h4): W.append(f"卡片标题像是两句并列，只判一句：{h4}")
        dts = re.findall(r"<dt>(.*?)</dt>", b)
        if dts[:3] != ["书里", "当时", "今天"] or dts[3:] not in ([], ["另一边"]): E.append(f"「今天」卡的 dt 依次是 书里 / 当时 / 今天 /（另一边）：{h4[:20]}")
        if 'class="asof"' not in b: E.append(f"「今天」卡缺 <span class=\"asof\">核对于 2027-01。依据：…</span>：{h4[:20]}")
        cap(f"「今天」卡 {h4[:16]}", b, 360)
        now = plain((re.search(r"<dt>今天</dt>\s*<dd>(.*?)</dd>", re.sub(r'<span class="asof">.*?</span>', "", b, flags=re.S), re.S) or [0, ""])[1])
        for y in re.findall(r"(?<!\d)(1[89]\d\d)(?!\d)", now): W.append(f"「今天」栏里有 {y} 年，早于出版：{h4[:20]}")
    vw = re.findall(r'<div class="views">(.*?)\n</div>', t, re.S)
    if not light and not 1 <= len(vw) <= 2: E.append(f"「本站怎么看」应有 1–2 块，现在 {len(vw)} 块")
    for b in vw:
        for x in ("主流看法：", "作者的看法：", "本站的评论："):
            if x not in b: E.append(f"看法块缺「{x}」")
        cap("看法块", b, 380)
    if not light and '<p class="verdict"><b>本站的总体看法：</b>' not in t: E.append('「本站怎么看」最后要有 <p class="verdict"><b>本站的总体看法：</b>…</p>')

    # 精彩回顾
    rc = part("精彩回顾")
    if rc:
        if '<p class="recall-line"><b>一句话：</b>' not in rc: E.append('「精彩回顾」要有 <p class="recall-line"><b>一句话：</b>…</p>')
        it = re.findall(r'<div class="item"><b>(.*?)</b><p>(.*?)</p><span class="sec">[^<]+</span></div>', rc, re.S)
        if not 4 <= len(it) <= 6 or len(it) != rc.count('<div class="item">'): E.append(f"「精彩回顾」应有 4–6 张，写法 <div class=\"item\"><b>…</b><p>…</p><span class=\"sec\">4.2</span></div>，认出 {len(it)} 张")
        for a, p in it: cap(f"回顾 {plain(a)}", p, 100)

    # 节号都要存在（别的章的节也可以指，但要真有）
    every = {r["lab"] for v in TAB.values() for r in v.values()}
    for x in re.findall(r'<span class="sec">(.*?)</span>', bare):
        for y in re.split(r"[ 、]+", plain(x)):
            if y and not re.fullmatch(r"习题|\d+|章首|附录|[A-E]|跋", y) and y not in every: E.append(f"节号标签写 4.2 这种，译本里没有「{y}」")
            elif re.fullmatch(r"\d+\.\d+", y) and ch <= 15 and ch and not y.startswith(f"{ch}."): W.append(f"节号标签 {y} 不是这一章的")

    # 代码：不抄书；和书里连续 4 行相同算抄
    book = book_code(ch) if 1 <= ch <= 15 else set()
    blocks = [html.unescape(re.sub(r"<[^>]+>", "", b)).splitlines() for b in re.findall(r'<pre class="src">(.*?)</pre>', t, re.S)] + [re.findall(r'"((?:[^"\\]|\\.)*)"', m) for m in re.findall(r"code:\s*(?:\(\w*\)\s*=>\s*)?(\[.*?\n?\s*\])\s*,", scripts, re.S)]
    for bl in blocks:
        run = 0
        for ln in [x for x in bl if len(sq(x)) >= 8]:
            run = run + 1 if sq(ln) in book else 0
            if run == 4: E.append(f"代码和书里连续 4 行相同，换成本站自己的写法：{ln.strip()}")
        if any(len(x) > 62 for x in bl): W.append(f"代码行超过 62 个字符，手机上要横着滑：{max(bl, key=len).strip()[:50]}")

    # 译本：不抄（12 个汉字），不评译文
    txt = page_text(nocode)
    if 1 <= ch <= 17:
        zh = sq(re.sub(r"[`*$]", "", read(f"source/text/zh/{ch:02d}.txt") + (read("source/text/zh/18.txt") + read("source/text/zh/19.txt") if ch <= 15 else "")))
        rest = sq(txt)
        for x in TITLES: rest = rest.replace(x, "¤") if len(x) > 4 else rest
        hit = [rest[i:i + 12] for i in range(len(rest) - 11) if re.fullmatch(r"[一-鿿]{12}", rest[i:i + 12]) and rest[i:i + 12] in zh]
        for x in hit[::6][:5]: E.append(f"和译本有 12 个汉字以上相同：{x}")
    for m in re.finditer(r".{0,12}(?:译错|误译|漏译|译文有误|译本(?:里)?(?:写成|写作|译作|译成|印成|错)|勘误|校对).{0,10}", txt): E.append(f"页面上不提译文的错（记进报告的「译文问题」）：{m.group(0)}")
    if re.search(r"(?:第 ?\d+ ?页|页码|PDF)", txt): E.append("不写页码")
    for m in re.finditer(r"上一节|下一节|前面说过|前面讲过|前文|上文|下文|后面会讲|章末|节末|末尾那段", txt): W.append(f"相对位置词「{m.group(0)}」：改用节号或 h2 的名字")
    for m in re.finditer(r"是一回事|是同一回事|同一件事|等同于|就等于", txt): W.append(f"等同词「{m.group(0)}」：真的相同，还是相近？")
    for m in re.finditer(r"作者没(?:有)?(?:提|说|想到)|书里没(?:有)?(?:提|说|给)", txt): W.append(f"「{m.group(0)}」：先在全书（含 18 提示、19 答案）里 grep 一遍，只在这一章没有的写「这一章没有提」")
    for m in re.finditer(r"值得注意的是|让我们|总而言之|综上所述", txt): E.append(f"套话：{m.group(0)}")

    E += check_quotes(t, 2)
    E += check_images(t, path, min_photos=0, min_svgs=0 if light else 1, pattern=r"\.\./assets/img/(?:\d\d|ep|qz|ct|rl)-[a-z0-9-]+\.jpg")
    E += check_markup(re.sub(r"<pre\b.*?</pre>|<code>.*?</code>", "", bare, flags=re.S))
    if re.search(r"<style>", t) and not all(x.strip().startswith(f"#sim-{pid}") for x in re.findall(r"(?:^|\})\s*([^{}]+)\{", re.search(r"<style>(.*?)</style>", t, re.S).group(1))): E.append(f"页内 <style> 的选择器都要以 #sim-{pid} 开头")
    c = counts(t)
    print("✗" if E else "✓", path, f"概念 {len(cs)} 演示 {len(sims)} 习题 {len(ex)} 题 {len(dr)} 今天 {len(td)} 看法 {len(vw)} SVG {c['SVG']} 照片 {c['照片']} 正文 {han(nocode)} 字")
    for e in E: print("    " + e)
    for e in W: print("    ？" + e)
    bad += bool(E)
sys.exit(1 if bad else 0)
