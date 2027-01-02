#!/usr/bin/env python3
"""页面结构检查：python3 -I tools/lint.py chapters/01.html …
页、段、脚注从 assets/chapters.js 读；原文 source/text/NN.txt。照 hour13 的 lint.py 改。
data-p 写「章.段」（2.5）或「章.f脚注号」（2.f7，一条脚注有几段的后面几段写 4.f10.2）；这些号读者看不到，页面文字里写 §2.1 或 {7}。
查：小节标题和顺序；这一页（.drift、.gist）；思绪地图（每段一条，超过 900 词的段要 .at）；脚注地图（每条一条，停 / 跳）；实物和年代；
长句拆开（骨架、每层的 .hook 都在那一段）；英文词条；今天怎么看（五种标签、判的是哪句、出处）；本站怎么看；精彩回顾；图、引用、标记。
「？」开头的是嫌疑，不算不通过，作者在报告里逐条答。00 是主编页，不走这里，只跑 overlap 和 check。通用的几项在 ~/tutorials-deploy/scripts/lint_common.py。"""
import html, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
from lint_common import norm, check_quotes, check_images, check_markup, counts, page_text

H2 = ["这一页", "思绪地图", "脚注地图", "实物和年代", "长句拆开", "原文里的词和句", "今天怎么看", "本站怎么看", "精彩回顾"]
VERDICTS = ["还成立", "变了", "没了", "说错了", "说不准"]
LONG_SEC, PUB = 900, 1988
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
han = lambda s: len(re.findall(r"[一-鿿]", plain(s)))
low = lambda s: norm(s).lower()
QUOTE_IN = re.compile(r"[‘“”\"]|’(?![A-Za-z])(?<!s’)|(?<![A-Za-z])’")  # ’ 夹在字母中间是撇号，放行

js = open(os.path.join(ROOT, "assets/chapters.js"), encoding="utf-8").read()
def table(name):
    b = js[js.index(f"window.{name} = {{"):]; b = b[:b.index("\n};")]
    return {m.group(1): json.loads(m.group(2)) for m in re.finditer(r'^  "([\d.]+)": (\{.*\}),$', b, flags=re.M)}
SECS, NOTES = table("MZ_SECS"), table("MZ_NOTES")
PAGES = {m.group(1): (json.loads(m.group(2)), json.loads(m.group(3)), json.loads(m.group(4))) for m in re.finditer(r'\{ id: "(\w+)", chs: (\[[^\]]*\]), secs: (\[[^\]]*\]), fns: (\[[^\]]*\])', js)}
TEXT, SEC_OF, KEY = {}, {}, {}   # data-p → 文字（脚注记号换成 ¦，跨记号的片段对不上）；data-p → §；data-p → 阅读顺序
for c in range(1, 16):
    for line in open(os.path.join(ROOT, f"source/text/{c:02d}.txt"), encoding="utf-8"):
        m = re.match(r"\[(f?[\d.]+)\] (.*)", line)
        if not m: continue
        p = f"{c}.{m.group(1)}"; TEXT[p] = low(re.sub(r"\{\d+\}", "¦", m.group(2)))
        if m.group(1)[0] == "f":
            n, _, sub = m.group(1)[1:].partition("."); k = NOTES[n]["sec"]
            SEC_OF[p] = k; KEY[p] = (*map(int, k.split(".")), 1, int(n), int(sub or 1))
        else:
            k = next(k for k, s in SECS.items() if k.split(".")[0] == str(c) and s["a"] <= int(m.group(1)) <= s["b"])
            SEC_OF[p] = k; KEY[p] = (*map(int, k.split(".")), 0, int(m.group(1)), 0)
BOOK = "\n".join(TEXT.values())
ERRATA = []
for line in open(os.path.join(ROOT, "source/ERRATA.md"), encoding="utf-8"):
    f = [x.strip() for x in line.split("|")]
    if len(f) > 4 and f[1][:1].isdigit():
        ERRATA.append((int(f[1][:2]), low(re.sub(r"\*\*", "", f[2])), f[3]))

bad = 0
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read(); errs, sus = [], []
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if pid not in PAGES: print(f"✗ {path}  没有页 {pid}（00 是主编页，只跑 overlap 和 check）"); bad += 1; continue
    chs, want, fns = PAGES[pid]
    here = {p for p in TEXT if int(p.split(".")[0]) in chs}
    words = sum(len(TEXT[p].split()) for p in here)
    if f'<body data-page="{pid}">' not in t: errs.append(f'<body> 应写成 <body data-page="{pid}">')
    def part(a):
        i = t.find(f"<h2>{a}</h2>")
        if i < 0: return ""
        j = t.find("<h2>", i + 4)
        return t[i:j if j > 0 else len(t)]
    def loc_in(s, p, where, lo=4, hi=7, sec=None):
        s_ = low(plain(s)).strip("… ").strip(); n = len(s_.split())
        if not lo <= n <= hi: errs.append(f"{where}：原文要 {lo}–{hi} 个词，现在 {n} 个：{s_!r}")
        if lo >= 4 and QUOTE_IN.search(plain(s)): errs.append(f"{where}：不能含引号（搜起来会断）：{plain(s)!r}")
        if p not in here: errs.append(f"{where}：data-p={p} 不是这一页的段号（写 章.段 或 章.f脚注号）：{s_!r}"); return
        if s_ not in TEXT[p]:
            w = [k for k in here if s_ in TEXT[k]]
            errs.append(f"{where}：原文不在 {p}（一字不差，斜体的 * 不抄，不跨脚注记号）：{s_!r}" + (f"（在 {w[0]}）" if w else "（找不到）")); return
        if sec and SEC_OF[p] != sec: errs.append(f"{where}：{p} 在 §{SEC_OF[p]}，标的是 §{sec}")
        if lo >= 4:
            if BOOK.count(s_) > 1: sus.append(f"{where}：{s_!r} 全书出现 {BOOK.count(s_)} 次，能多带一两个词就带上")
            for c, wrong, right in ERRATA:
                if str(c) == p.split(".")[0] and set(s_.split()) & set(wrong.split()) and (wrong in TEXT[p]) and TEXT[p].find(s_) < TEXT[p].find(wrong) + len(wrong) and TEXT[p].find(wrong) < TEXT[p].find(s_) + len(s_):
                    sus.append(f"{where}：碰到底本的扫描错字（{wrong} → {right}），照底本抄，在 .note 里写明应为什么")
    def head_sec(body, where):
        m = re.match(r'\s*<h[34]><span class="sec">§(\d+\.\d+)</span>', body)
        if not m: errs.append(f"{where}：标题要以 <span class=\"sec\">§章.段</span> 开头：{plain(body)[:24]}")
        return m and m.group(1)
    def ordered(ks, where):
        ks = [tuple(map(int, k.split("."))) for k in ks if k]
        if ks != sorted(ks): errs.append(f"{where}按在书里出现的顺序排")

    present = re.findall(r"<h2>(.*?)</h2>", t)
    for x in H2:
        if x not in present: errs.append(f"缺少小节：{x}")
    for x in present:
        if x not in H2: errs.append(f"多出来的小节标题：{x}（标题一个字都不能改）")
    pos = [present.index(x) for x in H2 if x in present]
    if pos != sorted(pos): errs.append("小节顺序不对，应为：" + " → ".join(H2))
    vis = page_text(re.sub(r"<script.*?</script>", "", t, flags=re.S))
    for m in re.finditer(r".{0,16}(?:\[f?\d[\d.–, -]*\]|\bf\d+\b)", vis): errs.append(f"页面上有读者看不到的段号：…{m.group(0).strip()}（正文写 §章.段，脚注写 {{号}}）")
    for k in sorted(set(re.findall(r"§(\d+\.\d+)", vis)) - set(SECS)): errs.append(f"没有 §{k} 这一段")
    for k in sorted(set(re.findall(r'class="sec"[^>]*>§(\d+\.\d+)', t)) - set(want)): errs.append(f"页面上标了 §{k}，不在这一页")
    for m in sorted(set(re.findall(r"§(\d+)(?![\d.])", vis))): errs.append(f"段号写 §章.段，现在有 §{m}")

    # 这一页
    a = part("这一页")
    if a and not re.match(r'<h2>这一页</h2>\s*<div class="drift"></div>', a): errs.append("「这一页」第一行是 <div class=\"drift\"></div>（思绪带由 mz.js 画）")
    g = re.search(r'<div class="gist">(.*?)</div>', a, flags=re.S)
    if not g: errs.append("「这一页」要有 <div class=\"gist\">")
    elif han(g.group(1)) > 200: errs.append(f".gist {han(g.group(1))} 个汉字，超过 200")

    # 思绪地图
    sm = part("思绪地图")
    items = re.findall(r'<li data-sec="([\d.]+)"><span class="what">(.*?)</span></li>', re.sub(r'<span class="at" data-p="([^"]+)">(.*?)</span>', r"‹\1|\2›", sm, flags=re.S), flags=re.S)
    if [i[0] for i in items] != want: errs.append(f"思绪地图应依次有 {want}，认出 {[i[0] for i in items]}（写法：<li data-sec=\"1.1\"><span class=\"what\">…</span></li>，其余由脚本补）")
    for k, what in items:
        if k not in SECS: continue
        ats = re.findall(r"‹([^|]+)\|(.*?)›", what); what = re.sub(r"‹.*?›", "", what)
        if han(what) > 90: errs.append(f"思绪地图 §{k}：{han(what)} 个汉字，超过 90")
        if SECS[k]["w"] > LONG_SEC and not ats: errs.append(f"思绪地图 §{k}：{SECS[k]['w']} 词，要用 <span class=\"at\" data-p=\"…\">原文 4–7 个词</span> 点出转折")
        if len(ats) > 2: errs.append(f"思绪地图 §{k}：.at 至多 2 处")
        for p, s in ats: loc_in(s, p, f"思绪地图 §{k} 的 .at", sec=k)

    # 脚注地图
    fm = part("脚注地图")
    fi = re.findall(r'<li data-fn="(\d+)" data-do="(停|跳)"><span class="what">(.*?)</span></li>', fm, flags=re.S)
    if [int(i[0]) for i in fi] != fns: errs.append(f"脚注地图应依次有 {fns}，认出 {[int(i[0]) for i in fi]}（写法：<li data-fn=\"2\" data-do=\"停\"><span class=\"what\">…</span></li>，data-do 是 停 / 跳）")
    for n, do, what in fi:
        if not 10 <= han(what) <= 90: errs.append(f"脚注地图 {{{n}}}：{han(what)} 个汉字，应 10–90")
    stops = sum(d == "停" for _, d, _ in fi)
    if len(fi) >= 3 and (stops == len(fi) or stops == 0): sus.append(f"脚注地图全标「{fi[0][1]}」，等于没标")

    # 实物和年代
    ob = part("实物和年代"); blks = re.findall(r"(<h3>.*?)(?=<h3>|\Z)", ob, flags=re.S)
    if ob and not 3 <= len(blks) <= 8: errs.append(f"「实物和年代」应有 3–8 个 <h3> 小块，现在 {len(blks)} 个")
    ordered([head_sec(b, "实物和年代") for b in blks], "实物和年代")
    for b in blks:
        body = re.sub(r"<h3>.*?</h3>|<figure.*?</figure>", "", b, flags=re.S)
        if han(body) > 240: errs.append(f"「实物和年代」{plain(b.split('</h3>')[0])}：{han(body)} 个汉字，超过 240（不算图）")

    # 长句拆开
    lg = part("长句拆开"); longs = re.findall(r'<div class="long">(.*?)</div>', lg, flags=re.S); lk = []
    if lg and not 2 <= len(longs) <= 5: errs.append(f"「长句拆开」应有 2–5 句，现在 {len(longs)}")
    for b in longs:
        k = head_sec(b, "长句拆开"); lk.append(k)
        m = re.search(r'<span class="loc" data-p="([^"]+)">(.*?)</span>', b); nm = plain(b.split("</h4>")[0])
        if not m: errs.append(f"长句「{nm}」：要有 <span class=\"loc\" data-p=\"…\">这一句里 4–7 个词</span>"); continue
        loc_in(m.group(2), m.group(1), f"长句「{nm}」", sec=k)
        if '<p class="bone"><b>骨架：</b>' not in b or '<p class="whole"><b>连起来：</b>' not in b: errs.append(f"长句「{nm}」：要有 <p class=\"bone\"><b>骨架：</b>…</p> 和 <p class=\"whole\"><b>连起来：</b>…</p>")
        lis = re.findall(r"<li>(.*?)</li>", b, flags=re.S)
        if not 2 <= len(lis) <= 7: errs.append(f"长句「{nm}」：<ol> 里 2–7 层，现在 {len(lis)}")
        for li in lis:
            h_ = re.match(r'<span class="hook">(.*?)</span>', li)
            if not h_: errs.append(f"长句「{nm}」：每层以 <span class=\"hook\">原文 1–6 个词</span> 开头：{plain(li)[:20]}")
            else: loc_in(h_.group(1), m.group(1), f"长句「{nm}」的 .hook", lo=1, hi=6)
        w = re.search(r'<p class="whole">(.*?)</p>', b, flags=re.S)
        if w and han(w.group(1)) > 90: errs.append(f"长句「{nm}」：连起来 {han(w.group(1))} 个汉字，超过 90")
    ordered(lk, "长句拆开")

    # 英文词条（格式接得进跨书词本）
    ws = part("原文里的词和句")
    ents = re.findall(r'<div class="entry( trap)?"><div class="en">(.*?)</div><div class="loc" data-p="([^"]+)">(.*?)</div><div class="zh">(.*?)</div>(?:<div class="note">(.*?)</div>)?</div>', ws, flags=re.S)
    lo = max(18, round(words / 1000 * 5))
    if t.count('<div class="entry') != len(ents): errs.append("词条只放在「原文里的词和句」里，写法 <div class=\"entry [trap]\"><div class=\"en\">…</div><div class=\"loc\" data-p=\"2.5\">… 4–7 个词 …</div><div class=\"zh\">…</div><div class=\"note\">…</div></div>（.note 可省）")
    if ws and not lo <= len(ents) <= 50: errs.append(f"词条应有 {lo}–50 条，现在 {len(ents)}")
    if ents and sum(bool(e[0]) for e in ents) < len(ents) / 4: errs.append("trap 不到四分之一")
    ens = [plain(e[1]) for e in ents]
    for e in sorted({e for e in ens if ens.count(e) > 1}): errs.append(f".en 重复：{e}")
    prev = None
    for _, en, p, loc, zh, note in ents:
        w = f"词条「{plain(en)[:24]}」"; loc_in(loc, p, w)
        if p in KEY:
            if prev and KEY[p] < prev: errs.append(f"{w}：顺序不对（同一段先正文后脚注，各按出现顺序）")
            prev = KEY[p]
            hs = re.findall(r'<h3 class="sec-head" id="[^"]*">§(\d+\.\d+)', ws[:ws.index(f'data-p="{p}">{loc}</div>')])
            if not hs or hs[-1] != SEC_OF[p]: errs.append(f"{w}：应放在 §{SEC_OF[p]} 的小标题下（<h3 class=\"sec-head\" id=\"w{SEC_OF[p].replace('.', '-')}\">§{SEC_OF[p]} …</h3>）")
        if han(note) > 100: errs.append(f"{w}：.note {han(note)} 个汉字，超过 100")
        if han(zh) > 40: errs.append(f"{w}：.zh {han(zh)} 个汉字，超过 40")

    # 今天怎么看
    td = part("今天怎么看"); nows = re.findall(r'<div class="now" data-v="([^"]*)">(.*?)</div>', td, flags=re.S); nk = []
    if td and not 2 <= len(nows) <= 6: errs.append(f"「今天怎么看」应有 2–6 张卡，现在 {len(nows)}")
    if t.count('class="now"') != len(nows): errs.append("今天怎么看的卡写法：<div class=\"now\" data-v=\"变了\"><h4>…</h4><p class=\"claim\">…</p><p>…</p><p class=\"from\">出处：…</p></div>")
    for v, b in nows:
        nk.append(head_sec(b, "今天怎么看")); nm = plain(b.split("</h4>")[0])
        if v not in VERDICTS: errs.append(f"「{nm}」：data-v 只能是 {' / '.join(VERDICTS)}")
        if '<p class="claim">' not in b: errs.append(f"「{nm}」：要有 <p class=\"claim\">标签判的是哪一句（用自己的话）</p>")
        if v in VERDICTS[1:4] and '<p class="from">出处：' not in b: errs.append(f"「{nm}」标了「{v}」，要有 <p class=\"from\">出处：…</p>")
        if han(b) > 260: errs.append(f"「{nm}」：{han(b)} 个汉字，超过 260")
        rest = re.sub(r'<p class="(?:claim|from)">.*?</p>', "", b, flags=re.S)
        for y in re.findall(r"(?<!\d)(1[89]\d\d|20\d\d)(?!\d)", plain(rest)):
            if int(y) < PUB: sus.append(f"「{nm}」的今天栏里有早于出版年（{PUB}）的年份 {y}：这是今天的事吗？")
    ordered(nk, "今天怎么看")

    # 本站怎么看
    vw = part("本站怎么看")
    if vw:
        for x in ('<p><b>妙在哪：</b>', '<p><b>可能烦在哪：</b>', '<p class="ours"><b>本站的看法：</b>'):
            if x not in vw: errs.append(f"「本站怎么看」的 <div class=\"views\"> 里要有 {x}")
        if han(vw) > 460: errs.append(f"「本站怎么看」{han(vw)} 个汉字，超过 460")

    # 精彩回顾
    rc = part("精彩回顾")
    if rc and '<p class="recall-line"><b>一句话：</b>' not in rc: errs.append("「精彩回顾」要有 <p class=\"recall-line\"><b>一句话：</b>…</p>")
    its = re.findall(r'<div class="item"><b>(.*?)</b><p>(.*?)</p><span class="sec">§[\d.]+</span></div>', rc, flags=re.S)
    if rc and (not 4 <= len(its) <= 6 or len(its) != rc.count('<div class="item">')): errs.append(f"「精彩回顾」应有 4–6 张 <div class=\"item\"><b>标题</b><p>…</p><span class=\"sec\">§1.2</span></div>，认出 {len(its)}")
    for b_, p_ in its:
        if han(p_) > 100: errs.append(f"「精彩回顾」{b_}：{han(p_)} 个汉字，超过 100")

    # 引用、图、标记
    errs += check_quotes(t, 3)
    for q in re.findall(r'<blockquote class="quote">(.*?)<cite>', t, flags=re.S):
        s = low(plain(q)).strip("… ").strip()
        if not any(all(x.strip() in TEXT[p].replace("¦", "") for x in s.split("…") if x.strip()) for p in here): errs.append(f"引用块在这一页的原文里找不到（一字不差，省略处用 …）：{s[:50]!r}")
        if len(s.replace("…", " ").split()) > 25: errs.append(f"引用块超过 25 个词：{s[:50]!r}")
    errs += check_images(t, path, min_photos=4, min_svgs=1, pattern=rf"\.\./assets/img/{pid}-[a-z0-9-]+\.jpg")
    for m in re.findall(r"<img (?![^>]*width=)[^>]*>", t): errs.append(f"图没写宽高，跑 python3 -I ../_tools/imgsize.py {path}：{m[:60]}"); break
    errs += check_markup(t)

    # 嫌疑
    for m in re.finditer(r"上一节|下一节|前面说过|前面讲过|前文|上文|下文|这一章末尾|章末|开头那段|末尾那段", vis): sus.append(f"相对位置词「{m.group(0)}」：写 §章.段、{{脚注号}} 或 h2 的名字")
    for m in re.finditer(r"是一回事|是同一回事|同一件事|是同一个东西|等同于|就等于", vis): sus.append(f"等同词「{m.group(0)}」：书里真的说两件事相同吗？")
    for m in re.finditer(r".{0,10}(?:象征|隐喻|寓意|其实是在说|暗示着).{0,10}", vis): sus.append(f"「{m.group(0).strip()}」：是不是替读者说破了？妙处只指路")
    for m in re.finditer(r".{0,10}(?:第一次|头一回|首次|全书唯一|全书只|再也没|不再出现).{0,10}", vis): sus.append(f"断言「{m.group(0).strip()}」：grep 全书原文，报告里写依据")
    for x, y in re.findall(r"<h4>(.*?)</h4>|<div class=\"item\"><b>(.*?)</b>", t):
        s_ = plain(x or y)
        if re.search(r"[，；].*[，；]|，(?:也|又|还|而|但)", s_): sus.append(f"卡片标题像两句并列：{s_}")

    c = counts(t)
    print("✗" if errs else "✓", path, f"段 {len(want)} 脚注 {len(fi)}（停 {stops}） 实物 {len(blks)} 长句 {len(longs)} 词条 {len(ents)}（trap {c['trap']}） 今天 {len(nows)} 回顾 {len(its)} 照片 {c['照片']} SVG {c['SVG']} 引用 {c['引用']} 原文 {words} 词")
    for e in errs: print("    " + e)
    for e in sus: print("    ？" + e)
    bad += bool(errs)
sys.exit(bool(bad))
