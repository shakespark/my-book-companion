#!/usr/bin/env python3
"""页面结构检查：python3 -I tools/lint.py chapters/05.html …（不给参数就查页表里的每一页）
页 → 讲、段的范围从 assets/chapters.js 的 BA_PAGES 读；全文块交给 tools/gen_text.py 核对（指纹对不上就是过期，要重跑）。
查：各节的标题、顺序和 id，各节的写法、张数、字数，段号链接，图、小演示、写死的颜色、直引号、译名。写法见 AUTHORING.md。
没写的小节（还留着 p.wip）报「未写」，那一行开头是 ○，写完全部才是 ✓。
另报「嫌疑」（？开头，不算不通过，作者在报告里逐条答）。00 是主编页，不走这里，只跑 check。"""
import html, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint_common import check_images, check_markup, page_text
import gen_text as G
from lint_secs import SECS, secs_for

KINDS = ["起头", "主张", "例子", "理由", "对方", "回应", "反话", "转弯", "落脚"]
ACCT = ["他举的例子", "看得见的", "看不见的", "他的结论"]
VERDICTS = ["成立", "被改写", "有争议"]
BANNED = {r"巴师夏|巴斯蒂亚特|巴斯提亚|巴斯蒂特": "巴斯夏", r"普鲁东|蒲鲁敦|普鲁登": "蒲鲁东", r"拉马廷": "拉马丁", r"路易·布朗(?!基)|路易·勃朗克": "路易·勃朗", r"国家工场|国立工场|国家作坊": "国民工场",
          r"罗伯斯比尔": "罗伯斯庇尔", r"卢骚": "卢梭", r"费奈隆|费内隆": "费讷隆", r"博叙埃|鲍绪埃": "波舒哀", r"孔西德朗": "孔西代朗", r"圣茹斯特": "圣鞠斯特", r"夏多布利昂": "夏多布里昂"}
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
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if not os.path.exists(path): print(f"○ {os.path.relpath(path)}  还没有这一页（python3 -I tools/new_shell.py {pid}）"); bad += 1; continue
    t = open(path, encoding="utf-8").read(); errs, todo, sus = [], [], []
    if pid not in PAGES: print(f"✗ {path}  BA_PAGES 里没有页 {pid}（00 是主编页，不跑 lint）"); bad += 1; continue
    try: want = secs_of(pid)
    except G.Bad as e: print(f"✗ {os.path.relpath(path)}  {e}"); bad += 1; continue
    num = int(pid)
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
        if not lo <= len(cs) <= hi or len(cs) != len(re.findall(rf'class="{cls}"', p)): errs.append(f"「{dict(SECS)[k]}」应有 {lo}–{hi} 张 <div class=\"{cls.replace("(?: era)?", "")}\" id=\"{pre}-英文\"><{tag}>…</{tag}>…</div>（卡里不套 div），认出 {len(cs)} 张")
        for i, _, _ in cs:
            if not re.fullmatch(pre + r"-[a-z0-9-]+", i): errs.append(f"卡片 id 写成 {pre}- 加小写英文：{i}")
        return [(plain(h), b) for _, h, b in cs]
    def limit(name, body, n):
        if han(body) > n: errs.append(f"{name}：{han(body)} 个汉字，超过 {n}")

    if W["argue"]:
        g = re.findall(r'<div class="gist">(.*?)</div>', part("argue"), flags=re.S)
        if len(g) != 1: errs.append("「这一页讲什么」写成一个 <div class=\"gist\"><p>…</p></div>")
        else: limit("「这一页讲什么」", g[0], 220)
        w = re.findall(r'<p class="when"><b>[^<]*\d{4}[^<]*</b>(.*?)</p>', part("argue"), flags=re.S)
        if len(w) != 1 or "语气" not in w[0]: errs.append('「这一页讲什么」开头要有一行 <p class="when"><b>1850 年 7 月</b> · 反驳谁 · 语气：正话</p>（语气写：正话 / 正话里夹反话 / 整篇反话 / 两个人对话）')
        elif pid == "09" and "反话" not in w[0]: errs.append("09 页整篇是反话，p.when 的语气要写明")
    if W["things"]:
        for h, b in cards("things", "bg(?: era)?", "b", 2, 5): limit(f"「人和事」{h[:12]}", re.sub(r'<p class="see">.*?</p>', "", b), 200)
        if 'class="bg era"' not in part("things"): sus.append("「人和事」没有背景卡（<div class=\"bg era\" id=\"b-…\">），这一页真用不着吗")
    if W.get("ledger"):
        two_secs = pid in ("02", "04", "07", "08")
        for h, b in cards("ledger", "acct", "a", 2 if two_secs else 1, 6):
            if re.findall(r"<dt>(.*?)</dt>", b) != ACCT: errs.append(f"账「{h[:12]}」：<dl> 里四项依次是 {' / '.join(ACCT)}")
            dd = re.findall(r"<dd>(.*?)</dd>", b, flags=re.S)
            if not dd or '<a class="at"' not in dd[-1]: errs.append(f"账「{h[:12]}」：「他的结论」要带段号链接，指到说结论的那一段")
            limit(f"账「{h[:12]}」", b, 280)
    if W.get("route"):
        li = re.findall(r'<li data-kind="([^"]*)">(.*?)</li>', part("route"), flags=re.S)
        ks = [k for k, _ in li]
        if not 7 <= len(li) <= 14: errs.append(f"「论证一步一步」应有 8–14 步，认出 {len(li)} 步")
        for k in sorted(set(ks) - set(KINDS)): errs.append(f"路线的类别 {k} 不在这几类里：{' / '.join(KINDS)}")
        if ks and (ks[0] != "起头" or ks[-1] != "落脚" or ks.count("起头") != 1 or ks.count("落脚") != 1): errs.append("路线第一步是「起头」、最后一步是「落脚」，各一个")
        for k, b in li:
            if '<a class="at"' not in b: errs.append(f"路线「{plain(b)[:14]}」：要有段号链接")
            limit(f"路线「{plain(b)[:14]}」", b, 80)
        if pid == "09" and "反话" not in ks: errs.append("09 页的路线要有「反话」：标出哪几步是照着对方的道理说反话")
    if W["concepts"]:
        for h, b in cards("concepts", "concept", "c", 1, 3):
            if '<p class="use"><b>在这一页：</b>' not in b: errs.append(f"概念「{h[:12]}」：最后一行写 <p class=\"use\"><b>在这一页：</b>…<a class=\"at\" …></p>")
            limit(f"概念「{h[:12]}」", b, 280)
    if W["use"]:
        for h, b in cards("use", "exp", "e", 1, 3):
            if b.count('<p class="case">') != 1: errs.append(f"练习「{h[:12]}」：情境写成一个 <p class=\"case\">…</p>")
            dk = re.findall(r'<textarea class="note" data-key="([^"]+)" aria-label="[^"]+"', b)
            if len(dk) != 1 or not re.fullmatch(pid + r"-[a-z0-9-]+", dk[0]): errs.append(f"练习「{h[:12]}」：情境后面放一个答题框 <textarea class=\"note\" data-key=\"{pid}-英文\" aria-label=\"…\" placeholder=\"…\"></textarea>")
            d = re.findall(r"<details><summary>.*?</summary>(.*?)</details>", b, flags=re.S)
            if len(d) != 1 or re.findall(r"<dt>(.*?)</dt>", d[0]) != ["看得见的", "看不见的", "没有标准答案的地方"]: errs.append(f"练习「{h[:12]}」：参考答案收在一个 <details><summary>…</summary><dl>…</dl></details> 里，三项依次是 看得见的 / 看不见的 / 没有标准答案的地方")
            if '<a class="at"' not in b: errs.append(f"练习「{h[:12]}」：要链回全文的段，<p class=\"see\">全文 <a class=\"at\" href=\"#s4.3\">4.3</a></p>")
            limit(f"练习「{h[:12]}」", b, 380)
    if W["words"]:
        p = part("words"); es = re.findall(r'<div class="entry( trap)?"><div class="en">(.*?)</div><div class="loc" data-p="([\d.]+)">(.*?)</div><div class="zh">(.*?)</div>(?:<div class="note">(.*?)</div>)?</div>', p, flags=re.S)
        if not 8 <= len(es) <= 16 or len(es) != len(re.findall(r'class="entry', p)): errs.append(f"「英文里的词和句」应有 10–16 条，写法照样板，认出 {len(es)} 条，class=\"entry\" 有 {len(re.findall(r'class="entry', p))} 处")
        if sum(bool(x[0]) for x in es) * 3 < len(es): errs.append("词条里 trap（每个字都认识、合起来变了意思，或熟词生义）至少三分之一")
        EN = G.lamb(PAGES[pid][0], want); flat = lambda x: re.sub(r"\s+", " ", re.sub(r"[_>/]", " ", x)).strip(); seen = set(); last = -1
        for _, en, sec, loc, zh, note in es:
            en = plain(en); q = flat(plain(loc).strip("… "))
            if en in seen: errs.append(f"词条重复：{en}")
            seen.add(en)
            if sec not in want: errs.append(f"词条「{en}」：段号 {sec} 不在这一页"); continue
            if want.index(sec) < last: errs.append(f"词条「{en}」：按段号顺序排")
            last = want.index(sec)
            if q not in flat(EN[sec]): errs.append(f"词条「{en}」：.loc 不是 {sec} 里连续的原文：{q}")
            if not 4 <= len(q.split()) <= 9: errs.append(f"词条「{en}」：.loc 取连续 4–9 个词，现在 {len(q.split())} 个")
    if W["said"]:
        g = re.findall(r'<div class="gist">(.*?)</div>', part("said"), flags=re.S)
        if len(g) != 1: errs.append("「作者到底说了什么」写成一个 <div class=\"gist\"><p>…</p></div>")
        else: limit("「作者到底说了什么」", g[0], 260)
    if W["today"]:
        p = part("today")
        cs = re.findall(r'<div class="today" data-verdict="([^"]*)"><h4>(.*?)</h4>(.*?)</div>', p, flags=re.S)
        if '<ul class="verdicts">' not in p: errs.append("「今天怎么看」要照抄页壳里的图例")
        if not 2 <= len(cs) <= 4 or len(cs) != p.count('class="today"'): errs.append(f"「今天怎么看」应有 2–4 张 <div class=\"today\" data-verdict=\"成立\"><h4>他说：……</h4><p>…</p><p class=\"other\"><b>另一边怎么说：</b>…</p><p class=\"src\">依据：…</p></div>，认出 {len(cs)} 张")
        for v, h4, b in cs:
            h = plain(h4)
            if v not in VERDICTS: errs.append(f"今天怎么看「{h[:14]}」：结论选一个：{' / '.join(VERDICTS)}")
            if "：" not in h: errs.append(f"今天怎么看「{h[:14]}」：标题写成「他说：……」，标签判的是冒号后面那一句")
            if b.count('<p class="other"><b>另一边怎么说：</b>') != 1: errs.append(f"今天怎么看「{h[:14]}」：要有一行 <p class=\"other\"><b>另一边怎么说：</b>…</p>，写不同意的人是谁、最强的那条理由")
            if not re.search(r"19[3-9]\d|20\d\d", plain(b)): sus.append(f"今天怎么看「{h[:14]}」：正文和依据里没有 1930 年以后的研究、教科书或年份，判的是今天吗")
            if b.count('<p class="src">依据：') != 1: errs.append(f"今天怎么看「{h[:14]}」：最后要有 <p class=\"src\">依据：……</p>")
            limit(f"今天怎么看「{h[:14]}」", b, 420)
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
        if '<div class="recall">' not in p or not 4 <= len(it) <= 6 or len(it) != p.count('<div class="item">'): errs.append(f"「精彩回顾」：<div class=\"recall\"> 里 4–6 张 <div class=\"item\"><b>标题</b><p>…</p><a class=\"at\" href=\"#s4.3\">4.3</a></div>，认出 {len(it)} 张")
        for b_, p_ in it: limit(f"回顾「{plain(b_)[:12]}」", p_, 100)

    for hr, lab in re.findall(r'<a class="at" href="([^"]*)">(.*?)</a>', bare):
        mm = re.fullmatch(r"(?:(\w+)\.html)?#s(\d+\.\d+)", hr); lab = plain(lab)
        if not mm: errs.append(f"a.at 的链接写成 #s4.3（这一页）或 03.html#s3.4（别的页）：{hr}"); continue
        tp, s = mm.group(1) or pid, mm.group(2)
        if tp not in PAGES or s not in secs_of(tp): errs.append(f"a.at 链到的 {s} 不在页 {tp} 里：{hr}"); continue
        lm = re.fullmatch(r"(\d+\.\d+)(?:–(\d+\.\d+))?", lab); rng = secs_of(tp)
        if not lm or lm.group(1) != s: errs.append(f"a.at 的文字是段号或「起–止」，起点和链接一致：{lab} → {hr}")
        elif lm.group(2) and (lm.group(2) not in rng or rng.index(lm.group(2)) <= rng.index(s)): errs.append(f"a.at 的范围 {lab} 不对")
    mf = os.path.join(ROOT, f"text/marks/{pid}.txt")
    mk = [l for l in open(mf, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")] if os.path.exists(mf) else []
    if not todo and not 3 <= len(mk) <= 9: errs.append(f"路标 text/marks/{pid}.txt 应有 4–9 条（短的页 3 条也行），现在 {len(mk)} 条")
    for l in mk:
        if han(l.split("|", 1)[-1]) > 40: errs.append(f"路标太长：{l[:24]}")
        if l.split("|")[0].strip() not in want: errs.append(f"路标的段号不在这一页：{l[:16]}")
    ids = re.findall(r'\bid="([^"]+)"', t)
    for x in sorted({x for x in ids if ids.count(x) > 1}): errs.append(f"id 重复：{x}")
    for hr in re.findall(r'href="#([^"]+)"', bare):
        if hr not in ids: errs.append(f"页内链接 #{hr} 在这一页找不到")
    errs += check_images(bare, path, min_svgs=1, pattern=r"\.\./assets/img/\d\d-[a-z0-9-]+\.jpg")
    for i in re.findall(r'<img src="\.\./([^"]+)"', blk):
        if not os.path.exists(os.path.join(ROOT, i)): sus.append(f"原书插图还没取到：{i}")
    errs += check_markup(bare, r"\.epub|\.pdf|split_0\d\d|filepos|(?<!re)source/")
    txt = page_text(bare)
    for pat, right in BANNED.items():
        for x in sorted(set(re.findall(pat, txt))): errs.append(f"「{x}」：译名表定的是「{right}」")
    for pat, why in ((r"上一节|下一节|上一页|前面说过|前面讲过|前文|上文|下文|后面会讲", "相对位置词，指路用段号链接或小节名"),
                     (r"是一回事|是同一回事|同一件事|等同于|就等于", "等同词：两样东西真的相同吗？"),
                     (r"第一个|首次|唯一|从来没有|证明了", "说得很满，回原文或出处核"),
                     (r"经济学证明|经济学家都|所有经济学家|经济学公认|经济学认为", "哪一派、多少人这么看？各派都同意的才这么写"),
                     (r"政府一定|政府总是|市场一定|市场总是|任何干预", "说得太满：他自己有没有留余地，回原文核")):
        for x in sorted(set(re.findall(pat, txt))): sus.append(f"「{x}」：{why}")
    for k in ("ledger", "route", "said"):      # 时代错位：他 1850 年去世，不知道的东西
        for x in sorted(set(re.findall(r"凯恩斯|乘数|机会成本|GDP|外部性|公共品|央行|通货膨胀率|福利国家", plain(part(k))))): sus.append(f"「{dict(SECS)[k]}」里有「{x}」：他那时没有这个词，放到「几个词说清楚」「今天怎么看」里讲")
    nz = "中文" if 'data-zh="1"' in blk else "只有英文"
    print("✗" if errs else "○" if todo else "✓", os.path.relpath(path), f"全文 {len(want)} 段（{nz}）" + " ".join(
        f"{n} {len(re.findall(p_, bare))}" for n, p_ in ((" 背景", r'class="bg(?: era)?"'), ("账", 'class="acct"'), ("步", "<li data-kind"), ("概念", 'class="concept"'), ("练习", 'class="exp"'), ("词条", 'class="entry'), ("今天", 'class="today"'), ("看法", 'class="views"'), ("回顾", '<div class="item">'), ("SVG", "<svg"), ("照片", r"\d\d-[a-z0-9-]+\.jpg"))))
    for e in errs + todo: print("    " + e)
    for e in sus: print("    ？" + e)
    bad += bool(errs or todo)
sys.exit(1 if bad else 0)
