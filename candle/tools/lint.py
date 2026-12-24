#!/usr/bin/env python3
"""页面结构检查：python3 -I tools/lint.py chapters/1a.html …（不给参数就查页表里的每一页）
页 → 讲、段的范围从 assets/chapters.js 的 CD_PAGES 读；全文块交给 tools/gen_text.py 核对（指纹对不上就是过期，要重跑）。
查：十节的标题、顺序和 id，各节的写法、张数、字数，段号链接，图、小演示、写死的颜色、直引号、译名。写法见 AUTHORING.md。
没写的小节（还留着 p.wip）报「未写」，那一行开头是 ○，写完全部才是 ✓。
另报「嫌疑」（？开头，不算不通过，作者在报告里逐条答）。00 是主编页，不走这里，只跑 check。"""
import html, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint_common import check_images, check_markup, page_text
import gen_text as G

SECS = [("argue", "读之前：这一页要弄明白什么"), ("things", "读之前：先认几样东西"), ("fulltext", "全文"), ("exps", "读完：这一页的实验"),
        ("concepts", "读完：化学概念"), ("play", "动手点一点"), ("try", "在家试一试"), ("today", "今天怎么看"), ("views", "本站怎么看"), ("recap", "精彩回顾")]
SIMS = {"2a", "2b", "3a", "4a", "5a", "5b", "6b", "7b"}      # 有小演示的页（LINE.md 的分工）
def secs_for(pid): return [s for s in SECS if s[0] != "play" or pid in SIMS]
VERDICTS = ["今天还成立", "要补一句", "后来改了", "有争议"]
BANNED = {r"法拉弟": "法拉第", r"戴维斯爵士|德维爵士": "戴维", r"铂金": "铂", r"白金": "铂（白金只在说俗名时用，改写）"}
han = lambda s: len(re.findall(r"[一-鿿]", re.sub(r"<[^>]+>", "", s)))
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
PAGES = G.pages(); SECLIST = {}


def secs_of(pid):
    if pid not in SECLIST: SECLIST[pid] = G.page_secs(pid)[1]
    return SECLIST[pid]


def two(s):      # 标题像两句并列
    return bool(re.search(r"[，；].*[^，；]{4,}", s) and re.search(r"也|而|却|又|但|，.*是", s)) and len(s) > 14


paths = sys.argv[1:] or [os.path.join(ROOT, f"chapters/{p}.html") for p in PAGES]
bad = 0
for path in paths:
    t = open(path, encoding="utf-8").read(); errs, todo, sus = [], [], []
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if pid not in PAGES: print(f"✗ {path}  CD_PAGES 里没有页 {pid}（00 是主编页，不跑 lint）"); bad += 1; continue
    want = secs_of(pid)
    if f'<body data-page="{pid}">' not in t: errs.append(f'<body> 应写成 <body data-page="{pid}">')
    blk = G.page_block(t) or ""
    m = re.search(r'data-src="(\w+)"', blk)
    if not blk: errs.append(f"没有全文块，跑 python3 -I tools/gen_text.py {pid}")
    elif not m or m.group(1) != G.fingerprint(pid): errs.append(f"全文块过期：重跑 python3 -I tools/gen_text.py {pid}")
    raw = t.replace(blk, "") if blk else t
    bare = re.sub(r"<!--.*?-->", "", raw, flags=re.S)

    hs = re.findall(r'<h2(?: id="([^"]*)")?>(.*?)</h2>', bare)
    if hs != [(a, b) for a, b in secs_for(pid)]:
        errs.append("小节的标题、id 和顺序应为：" + " → ".join(f"{b}（#{a}）" for a, b in secs_for(pid)))
    def part(k, src=None):
        src = bare if src is None else src
        i = src.find(f'<h2 id="{k}">'); j = src.find("<h2", i + 4)
        return src[i:j if j > 0 else len(src)] if i >= 0 else ""
    W = {}
    for k, name in secs_for(pid):
        if k == "fulltext": continue
        W[k] = 'class="wip"' not in part(k, raw)
        if not W[k]: todo.append(f"未写：{name}")
    def cards(k, cls, pre, lo, hi, tag="h3"):
        """一节里 <div class=cls id=pre-…><h3>…</h3>…</div> 的卡片：张数、id；返回 (标题, 正文)。卡里不能再套 div。"""
        p = part(k)
        cs = re.findall(rf'<div class="{cls}" id="([^"]+)">\s*<{tag}>(.*?)</{tag}>(.*?)</div>', p, flags=re.S)
        if not lo <= len(cs) <= hi or len(cs) != len(re.findall(rf'class="{cls}"', p)): errs.append(f"「{dict(SECS)[k]}」应有 {lo}–{hi} 张 <div class=\"{cls}\" id=\"{pre}-英文\"><{tag}>…</{tag}>…</div>（卡里不套 div），认出 {len(cs)} 张")
        for i, _, _ in cs:
            if not re.fullmatch(pre + r"-[a-z0-9-]+", i): errs.append(f"卡片 id 写成 {pre}- 加小写英文：{i}")
        return [(plain(h), b) for _, h, b in cs]
    def limit(name, body, n):
        if han(body) > n: errs.append(f"{name}：{han(body)} 个汉字，超过 {n}")

    if W["argue"]:
        g = re.findall(r'<div class="gist">(.*?)</div>', part("argue"), flags=re.S)
        if len(g) != 1: errs.append("「这一页要弄明白什么」写成一个 <div class=\"gist\"><p>…</p></div>")
        else: limit("「这一页要弄明白什么」", g[0], 220)
    if W["things"]:
        for h, b in cards("things", "bg", "b", 2, 6): limit(f"「先认几样东西」{h[:12]}", re.sub(r'<p class="see">.*?</p>', "", b), 200)
    if W["exps"]:
        for h, b in cards("exps", "exp", "e", 3, 9):
            if re.findall(r"<dt>(.*?)</dt>", b) != ["他做了", "看到", "说明"]: errs.append(f"实验「{h[:12]}」：<dl> 里三项依次是 他做了 / 看到 / 说明")
            if '<a class="at"' not in b: errs.append(f"实验「{h[:12]}」：要链回全文的段，<p class=\"see\"><a class=\"at\" href=\"#s1.3\">1.3</a></p>")
            limit(f"实验「{h[:12]}」", b, 240)
    if W["concepts"]:
        for h, b in cards("concepts", "concept", "c", 1, 5): limit(f"概念「{h[:12]}」", b, 320)
    if pid in SIMS and W["play"]:
        p = part("play")
        if f'<div class="sim" id="sim-{pid}">' not in p: errs.append(f"小演示：要有 <div class=\"sim\" id=\"sim-{pid}\">")
        if "先猜" not in p: errs.append("小演示之前要有一段 <p>先猜：……</p>")
        if '<ol class="qs">' not in p: errs.append("小演示之后要有 <ol class=\"qs\"> 2–3 个「试试看」")
        if f'<script src="../assets/sim-{pid}.js"></script>' not in t or not os.path.exists(os.path.join(ROOT, f"assets/sim-{pid}.js")): errs.append(f"页末要有 <script src=\"../assets/sim-{pid}.js\"></script>，文件要在")
        if not os.path.exists(os.path.join(ROOT, f"tools/sim-{pid}.mjs")): errs.append(f"要写 tools/sim-{pid}.mjs 照「试试看」点一遍")
    if W["try"]:
        p = part("try")
        if pid[0] == "7" and 'class="try"' not in p:
            if '<p class="lede">' not in p: errs.append("「在家试一试」没有实验时写一句 <p class=\"lede\"> 说明")
        else:
            for h, b in cards("try", "try", "t", 1, 2):
                for c, what in (("need", "要什么："), ("watch", "看什么："), ("safe", "当心：")):
                    if f'<p class="{c}"><b>{what}</b>' not in b: errs.append(f"在家试「{h[:12]}」：缺 <p class=\"{c}\"><b>{what}</b>…</p>")
                if "<ol>" not in b: errs.append(f"在家试「{h[:12]}」：步骤写成 <ol><li>")
                limit(f"在家试「{h[:12]}」", b, 420)
    if W["today"]:
        p = part("today")
        cs = re.findall(r'<div class="today" data-verdict="([^"]*)"><h4>(.*?)</h4>(.*?)</div>', p, flags=re.S)
        if '<ul class="verdicts">' not in p: errs.append("「今天怎么看」要照抄页壳里的图例")
        if not 2 <= len(cs) <= 4 or len(cs) != p.count('class="today"'): errs.append(f"「今天怎么看」应有 2–4 张 <div class=\"today\" data-verdict=\"要补一句\"><h4>他说：……</h4><p>…</p><p class=\"src\">依据：…</p></div>，认出 {len(cs)} 张")
        for v, h4, b in cs:
            h = plain(h4)
            if v not in VERDICTS: errs.append(f"今天怎么看「{h[:14]}」：结论四选一：{' / '.join(VERDICTS)}")
            if b.count('<p class="src">依据：') != 1: errs.append(f"今天怎么看「{h[:14]}」：最后要有 <p class=\"src\">依据：……</p>")
            limit(f"今天怎么看「{h[:14]}」", b, 320)
            if two(h.split("：", 1)[-1]): sus.append(f"今天怎么看「{h[:18]}」：标题像两句并列，结论只能判一句")
    if W["views"]:
        p = part("views")
        vs = re.findall(r'<div class="views"><h4>(.*?)</h4>(.*?)</div>', p, flags=re.S)
        if not 1 <= len(vs) <= 3 or len(vs) != p.count('class="views"'): errs.append(f"「本站怎么看」应有 1–3 块 <div class=\"views\"><h4>…</h4><p>…</p></div>，认出 {len(vs)} 块")
        for h4, b in vs: limit(f"看法「{plain(h4)[:14]}」", b, 400)
        vd = re.findall(r'<p class="verdict"><b>本站的总体看法：</b>(.*?)</p>', p, flags=re.S)
        if len(vd) != 1: errs.append("「本站怎么看」最后要有一句 <p class=\"verdict\"><b>本站的总体看法：</b>…</p>")
        else: limit("「本站的总体看法」", vd[0], 160)
    if W["recap"]:
        p = part("recap")
        if '<p class="recall-line"><b>一句话：</b>' not in p: errs.append("「精彩回顾」要有 <p class=\"recall-line\"><b>一句话：</b>…</p>")
        it = re.findall(r'<div class="item"><b>(.*?)</b><p>(.*?)</p><a class="at" href="#s[\d.]+">[^<]+</a></div>', p, flags=re.S)
        if '<div class="recall">' not in p or not 4 <= len(it) <= 6 or len(it) != p.count('<div class="item">'): errs.append(f"「精彩回顾」：<div class=\"recall\"> 里 4–6 张 <div class=\"item\"><b>标题</b><p>…</p><a class=\"at\" href=\"#s1.3\">1.3</a></div>，认出 {len(it)} 张")
        for b_, p_ in it: limit(f"回顾「{plain(b_)[:12]}」", p_, 100)

    for hr, lab in re.findall(r'<a class="at" href="([^"]*)">(.*?)</a>', bare):
        mm = re.fullmatch(r"(?:(\w+)\.html)?#s(\d\.\d+)", hr); lab = plain(lab)
        if not mm: errs.append(f"a.at 的链接写成 #s1.3（这一页）或 3a.html#s3.4（别的页）：{hr}"); continue
        tp, s = mm.group(1) or pid, mm.group(2)
        if tp not in PAGES or s not in secs_of(tp): errs.append(f"a.at 链到的 {s} 不在页 {tp} 里：{hr}"); continue
        lm = re.fullmatch(r"(\d\.\d+)(?:–(\d\.\d+))?", lab); rng = secs_of(tp)
        if not lm or lm.group(1) != s: errs.append(f"a.at 的文字是段号或「起–止」，起点和链接一致：{lab} → {hr}")
        elif lm.group(2) and (lm.group(2) not in rng or rng.index(lm.group(2)) <= rng.index(s)): errs.append(f"a.at 的范围 {lab} 不对")
    ids = re.findall(r'\bid="([^"]+)"', t)
    for x in sorted({x for x in ids if ids.count(x) > 1}): errs.append(f"id 重复：{x}")
    for hr in re.findall(r'href="#([^"]+)"', bare):
        if hr not in ids: errs.append(f"页内链接 #{hr} 在这一页找不到")
    errs += check_images(bare, path, min_svgs=1, pattern=r"\.\./assets/img/(?:\d[ab]-[a-z0-9-]+\.jpg|fig\d\d\.png)")
    for i in re.findall(r'<img src="\.\./([^"]+)"', blk):
        if not os.path.exists(os.path.join(ROOT, i)): sus.append(f"原书插图还没取到：{i}")
    errs += check_markup(bare)
    txt = page_text(bare)
    for pat, right in BANNED.items():
        for x in sorted(set(re.findall(pat, txt))): errs.append(f"「{x}」：译名表定的是「{right}」")
    for pat, why in ((r"上一节|下一节|上一页|前面说过|前面讲过|前文|上文|下文|后面会讲", "相对位置词，指路用段号链接或小节名"),
                     (r"是一回事|是同一回事|同一件事|等同于|就等于", "等同词：两样东西真的相同吗？"),
                     (r"第一个|首次|唯一|从来没有|证明了", "说得很满，回原文或出处核")):
        for x in sorted(set(re.findall(pat, txt))): sus.append(f"「{x}」：{why}")
    nz = "中文" if 'data-zh="1"' in blk else "只有英文"
    print("✗" if errs else "○" if todo else "✓", os.path.relpath(path), f"全文 {len(want)} 段（{nz}）" + " ".join(
        f"{n} {len(re.findall(p_, bare))}" for n, p_ in ((" 东西", 'class="bg"'), ("实验", 'class="exp"'), ("概念", 'class="concept"'), ("在家", 'class="try"'), ("今天", 'class="today"'), ("看法", 'class="views"'), ("回顾", '<div class="item">'), ("SVG", "<svg"), ("照片", r"\d[ab]-[a-z0-9-]+\.jpg"))))
    for e in errs + todo: print("    " + e)
    for e in sus: print("    ？" + e)
    bad += bool(errs or todo)
sys.exit(1 if bad else 0)
