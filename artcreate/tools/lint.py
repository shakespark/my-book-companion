#!/usr/bin/env python3
"""页面结构检查：python3 -I tools/lint.py chapters/06.html …
页 id → 章和节从 assets/chapters.js 读（AC_PAGES 的 secs、need，AC_SECS 每节的 k、lab、段号范围 p）。页 yl 是引论（ch 0，原文 00.txt），01–11 是十一章。
原文从 source/text/NN.txt 读：[k] 余秋雨的正文段，{引} 成段引的别人的话（现代译文，有版权），{图注} 图下的名字（这一版编者配的）。
照 xiangtu（乡土中国）的 lint.py 改：「书里的人和作品」（人物卡、经文块 .pd、旧说法 ul.old），没有「作者后来怎么说」；
节标签写 § 加 lab（§开篇、§一、§一·2），由 AC_SECS 映射到 k 和段号；分节地图的 data-sec 仍写 k。
引用块是中文（每页至多 3 处，每处不超过 50 个汉字，只引这一章余秋雨的正文 [k]，不引 {引} 和 {图注}）。经文块只认 source/pd/*.txt（公有领域古文）。
和原文连续 12 个汉字相同的检查在 tools/overlap.py，不在这里。
查：小节标题和顺序、读之前、分节地图（每节一条，只写 .what）、概念块、书里的人和作品、经文块、引用块、读完、今天怎么看、本站怎么看、精彩回顾、图片、理解检查和「想一想」、
节标签、把图注当成余秋雨的话、写死的颜色、直引号、原书材料的路径。
另报「嫌疑」（？开头，不算不通过，作者在报告里逐条答）：相对位置词、「今天」栏里不晚于成书年的年份、卡片标题两句并列、「是一回事 / 同一件事」这类等同词、「没给出处 / 没点名」。
00 是主编页「开读之前」，不走这里，只跑 overlap 和 check。通用的几项在 ~/tutorials-deploy/scripts/lint_common.py。"""
import glob, html, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
from lint_common import check_images, check_markup, counts, page_text

PEOPLE_SEC = "书里的人和作品"
SECS = ["这一页在做什么", "读之前：这一页在全书的哪里", "分节地图", "先用中文过一遍：这一页的概念",
        PEOPLE_SEC, "读完：作者到底说了什么", "今天怎么看", "本站怎么看", "检查一下理解", "精彩回顾"]
LIGHT = ["这一页在做什么", "读之前：这一页在全书的哪里", "分节地图", PEOPLE_SEC,
         "读完：作者到底说了什么", "本站怎么看", "精彩回顾"]                     # 轻量页（need 里有 light）只有这七节；这本书目前没有轻量页
# 成书年：「今天」栏里不晚于它的年份多半该放进「当时」。引论 [17] 说教材「后来改成《艺术创造论》」（2005 年才有这个书名），引论是那以后写的；
# 各章是 1987 年上海文艺版《艺术创造工程》的论断和例子（措辞 2000 年后改过）
PUB_YEARS, PUB_YEAR_DEFAULT = {"yl": 2005}, 1987
QUOTE_MAX, QUOTE_HAN = 3, 50                                                           # 引用块：每页至多 3 处，每处不超过 50 个汉字
# 人物卡：<div class="who"><div><b>名字</b><span class="en">生卒年</span>一句话</div>…</div>，一人一张（照 Engineering 导读）
WHO_RE = r'<div class="who">(?:\s*<div><b>[^<]+</b><span class="en">[^<]*</span>(?:(?!</?div\b)[\s\S])*?</div>)+\s*</div>'
PD_RE = r'<div class="pd" data-p="(\d+)"><h4><span class="sec">(§[^<]+)</span>(.*?)</h4>\s*<blockquote class="pd-orig">(.*?)</blockquote>\s*<p class="pd-zh"><b>本站白话：</b>(.*?)</p>(?:\s*<p class="pd-note">(.*?)</p>)?\s*</div>'
OLD_RE = r'<ul class="old">(.*?)</ul>'
LAB_RE = r"§((?:开篇|[一二三四五六七八九十]+)(?:[·・]\d+)?|\d+)"                          # 节标签：§ 加 lab（§开篇、§一、§一·2）；写成数字也认出来，好报错
VERDICTS = ["成立", "部分成立", "被改写", "有争议"]
han = lambda s: len(re.findall(r"[一-鿿]", re.sub(r"<[^>]+>", "", s)))
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
MARK = re.compile(r"^(?:\[\d+\]|\{[^}]*\}) |\{注\d+\}")                                  # 行首的 [k]、{引}、{图注}…和正文里的注号：比对前去掉，不然标记里的字会混进来
two = lambda s: "；" in s or ";" in s or "。" in s.rstrip("。")                  # 卡片标题两句并列：有分号，或中间有句号
HZ = lambda s: "".join(re.findall(r"[一-鿿]", MARK.sub("", s)))                       # 只留汉字：比对原文时标点、引号的写法不算差别

js = open(os.path.join(ROOT, "assets/chapters.js"), encoding="utf-8").read()
PAGES = {}
for m in re.finditer(r'\{ id: "(\w+)", ch: (\d+), secs: (\[[^\]]*\]), need: (\[[^\]]*\]), t: "([^"]*)", d: "([^"]*)" \}', js[js.index("window.AC_PAGES"):]):
    PAGES[m.group(1)] = (int(m.group(2)), json.loads(m.group(3)), json.loads(m.group(4)))
SEC_TAB, LAB_TAB = {}, {}   # 章 → {节号 k: (第一段, 最后一段)}；章 → {lab: k}
for m in re.finditer(r'"(\d\d)": \[\n(.*?)\n  \]', js[js.index("window.AC_SECS"):], flags=re.S):
    for r in (json.loads(x.strip().rstrip(",")) for x in m.group(2).splitlines()):
        a, b = (r["p"].split("–") + [r["p"]])[:2]
        SEC_TAB.setdefault(int(m.group(1)), {})[r["k"]] = (int(a), int(b))
        LAB_TAB.setdefault(int(m.group(1)), {})[r["lab"]] = r["k"]


def load(ch, want):
    """读 source/text/NN.txt。返回 paras {段号: 余秋雨的正文 [k]（只这一页的节）}、secs [(节号 k, 第一段, 最后一段, 汉字数（含成段引文）)]、
    yin 这一章 {引} 行的汉字（别人的话：引用块不能引，报错时用来说明原因）。"""
    tab = SEC_TAB.get(ch, {})
    rng = {k: tab[k] for k in want if k in tab}
    inpage = lambda p: any(a <= p <= b for a, b in rng.values())
    paras, full, last, yin = {}, {}, None, []
    for line in open(os.path.join(ROOT, f"source/text/{ch:02d}.txt"), encoding="utf-8").read().splitlines():
        m = re.match(r"\[(\d+)\] (.*)$", line)
        if m:
            last = int(m.group(1))
            if inpage(last): paras[last] = full[last] = MARK.sub("", m.group(2)).replace("*", "")
            continue
        if line.startswith("{引} "):
            yin.append(HZ(line))
            if last in full: full[last] += line[4:]
    secs = [(k, a, b, sum(han(full.get(p, "")) for p in range(a, b + 1))) for k, (a, b) in rng.items()]
    return paras, secs, yin


def book_lines(tag):
    """全书 source/text/*.txt 里以 tag 开头的行（只留汉字）：tag 是 "[" 时取余秋雨的正文段。"""
    out = []
    for f in glob.glob(os.path.join(ROOT, "source/text/*.txt")):
        out += [HZ(x) for x in open(f, encoding="utf-8").read().splitlines() if x.startswith(tag)]
    return out


def pd_corpus():
    """公有领域的古文（source/pd/*.txt，主编或底稿放的，比如陆机、刘勰），只留汉字。目录可能还没有。书里的 {引} 不算（多是有版权的现代译文），和 overlap.py 一致。"""
    return [HZ(open(f, encoding="utf-8").read()) for f in glob.glob(os.path.join(ROOT, "source/pd/*.txt"))]


def ids(path, cls):
    return re.findall(rf'<div class="{cls}" id="([^"]+)">', open(path, encoding="utf-8").read())


PD_ALL = pd_corpus()
CAPTIONS = [x for x in book_lines("{图注} ") if x]          # 图注：这一版编者配的，不是余秋雨的话
YU_ALL = "".join(book_lines("["))                           # 全书余秋雨的正文 [k]
YIN_ALL = book_lines("{引} ")                              # 全书成段引的别人的话：引用块引了它时，报错说清原因

bad = 0
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read(); errs, sus = [], []
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if pid not in PAGES: print(f"✗ {path}  chapters.js 的 AC_PAGES 里没有页 {pid}"); bad += 1; continue
    ch, want, need = PAGES[pid]
    light = "light" in need
    pub_year = PUB_YEARS.get(pid, PUB_YEAR_DEFAULT)
    paras, secs, yin = load(ch, want)
    if not secs: print(f"✗ {path}  chapters.js 的 AC_SECS 里没有第 {ch} 章的节 {want}"); bad += 1; continue
    lab2k = {lab: k for lab, k in LAB_TAB.get(ch, {}).items() if k in want}       # 这一页可用的节标签 → k
    k2lab = {k: lab for lab, k in lab2k.items()}
    labs_ok = "、".join("§" + k2lab[k] for k in want if k in k2lab)
    norm = lambda x: x.replace("・", "·")
    ks_of = lambda label: {lab2k[norm(x)] for x in re.findall(LAB_RE, label) if norm(x) in lab2k}   # 标签里写到的节 → k 的集合
    show = lambda ks: "、".join("§" + k2lab.get(k, k) for k in sorted(ks, key=int))
    if f'<body data-page="{pid}">' not in t: errs.append(f'<body> 应写成 <body data-page="{pid}">')
    def part(a):
        i = t.find(f"<h2>{a}</h2>")
        if i < 0: return ""
        j = t.find("<h2>", i + 4)
        return t[i:j if j > 0 else len(t)]
    def at_p(s, where):
        """data-p="18 21" 里的段号都要在这一页（余秋雨正文 [k] 的段号）。"""
        return [f"{where}：data-p 里的 {x} 不是这一页的段号" for x in s.split() if not x.isdigit() or int(x) not in paras]
    def cover(dp, label, where):
        """data-p 里每一段所在的节，都要列在节标签里（「§一 §三」）：跨节了标签只写一节，读者回书时会找错地方。"""
        want_ = {next((s[0] for s in secs if s[1] <= int(x) <= s[2]), None) for x in dp.split() if x.isdigit()} - {None}
        miss = want_ - ks_of(label)
        return [f"{where}：data-p 里有 {show(miss)} 的段，节标签（{plain(label)}）要列全"] if miss else []

    # 小节标题和顺序：十节一节不少（轻量页只有 LIGHT 那七节）
    allowed = LIGHT if light else SECS
    present = [x for x in SECS if f"<h2>{x}</h2>" in t]
    for x in allowed:
        if x not in present: errs.append(f"缺少小节：{x}")
    for x in set(present) - set(allowed): errs.append(f"这一页不该有「{x}」（看 chapters.js 的 need）")
    pos = [t.find(f"<h2>{x}</h2>") for x in present]
    if pos != sorted(pos): errs.append("小节顺序不对，应为：" + " → ".join(SECS))
    for x in re.findall(r"<h2>(.*?)</h2>", t):
        if x not in SECS: errs.append(f"多出来的小节标题：{x}（标题一个字都不能改）")
    if 'class="gate"' in t: errs.append("这本书没有读前 / 读后的分界线，不写 div.gate")
    if re.search(r"取图|没找到可用的|没找到合适的(老)?照片", re.sub(r"<!--.*?-->", "", t, flags=re.S)): errs.append("页面上不写制作说明（「取图时没找到照片」之类）：要什么图写进报告（07，2026-11-30）")
    if re.search(r"凭记忆|待核|记忆，待", re.sub(r"<!--.*?-->", "", t, flags=re.S)): errs.append("页面上不写「凭记忆」「待核」：核不了的列进报告的「拿不准」，不写进页面（06，2026-11-29）")
    g = re.search(r'<div class="gist">(.*?)</div>', t, flags=re.S)
    if not g: errs.append("「这一页在做什么」要有 <div class=\"gist\">")
    elif han(g.group(1)) > 200: errs.append(f"「这一页在做什么」{han(g.group(1))} 个汉字，超过 200")
    # 读之前
    pre = part("读之前：这一页在全书的哪里")
    if '<div class="linehere"></div>' not in pre: errs.append("「读之前」第一行要写 <div class=\"linehere\"></div>（由 ac.js 画）")
    if '<div class="crux">' not in pre: errs.append("「读之前」要有一个 <div class=\"crux\">")
    nq = len(re.findall(r"<li>", re.search(r'<ol class="qs">(.*?)</ol>', pre, flags=re.S).group(1))) if '<ol class="qs">' in pre else 0
    if not 2 <= nq <= 4: errs.append(f"「读之前」带着读的问题（<ol class=\"qs\">）应有 2–4 个，现在 {nq} 个")
    lead = re.sub(r'<div class="crux">.*?</div>|<ol class="qs">.*?</ol>|<p class="lede">.*?</p>|<div class="heads-up">.*?</div>', "", pre, flags=re.S)
    if han(lead) > 200: errs.append(f"「读之前」那段话 {han(lead)} 个汉字，超过 200")
    hu = re.findall(r'<div class="heads-up">(.*?)</div>', t, flags=re.S)
    if len(hu) > 1 or t.count('<div class="heads-up">') != pre.count('<div class="heads-up">'): errs.append("「别被带歪」框（div.heads-up）一页至多一个，只放在「读之前」里")
    for x in hu:
        if han(x) > 120: errs.append(f"「别被带歪」框 {han(x)} 个汉字，超过 120")

    # 分节地图：每节一条，只写 .what（节名、开头几个字、字数、档由 ac.js 从 chapters.js 补）
    sm = part("分节地图")
    items = re.findall(r'<li data-sec="(\w+)"><span class="what">(.*?)</span></li>', sm, flags=re.S)
    if ([i[0] for i in items] != want or sm.count("<li") != len(items)):
        errs.append(f"分节地图的节号应为 {want}，实际认出 {[i[0] for i in items]}（写法：<li data-sec=\"k\"><span class=\"what\">…</span></li>，其余由脚本补）")
    for k, what in items:
        if han(what) > 90: errs.append(f"分节地图 §{k}：说明 {han(what)} 个汉字，超过 90")

    # 概念块
    cp = part("先用中文过一遍：这一页的概念")
    blocks = re.findall(r'<div class="concept" id="([^"]+)">(.*?)</div>\s*(?=<div class="concept"|<h2>|<p[ >]|<figure|$)', cp, flags=re.S)
    if cp.count('<div class="concept"') != len(blocks): errs.append("概念块的写法不对：<div class=\"concept\" id=\"c-…\"><h3>…</h3><p>…</p><p class=\"use\">…</p></div>")
    if not (0 if light else 2) <= len(blocks) <= 5: errs.append(f"概念块应有 {'0' if light else '2'}–5 个，现在 {len(blocks)} 个")
    for cid, body in blocks:
        if not re.fullmatch(r"c-[a-z0-9-]+", cid): errs.append(f"概念块 id 要写成 c- 加小写英文：{cid}")
        if not re.match(r'\s*<h3><span class="sec">§[^<]+</span>', body): errs.append(f"概念块 {cid}：要以 <h3><span class=\"sec\">§一</span>中文名</h3> 开头（节标签是 § 加 {labs_ok} 之一；书里给了外文的，加 <span class=\"en\">English</span>）")
        use = re.findall(r'<p class="use"><b>在这一页：</b>(.*?)</p>', body, flags=re.S)
        if len(use) != 1: errs.append(f"概念块 {cid}：要有一句 <p class=\"use\"><b>在这一页：</b>…</p>")
        elif han(use[0]) > 80: errs.append(f"概念块 {cid}：「在这一页」{han(use[0])} 个汉字，超过 80")
        main_ = re.sub(r'<h3>.*?</h3>|<p class="use">.*?</p>|<figure.*?</figure>|<svg.*?</svg>', "", body, flags=re.S)
        if han(main_) > 320: errs.append(f"概念块 {cid}：{han(main_)} 个汉字，超过 320")
    others = [o for o in glob.glob(os.path.join(ROOT, "chapters/*.html")) if os.path.abspath(o) != os.path.abspath(path)]
    for other in others:
        for cid in set(ids(other, "concept")) & {b[0] for b in blocks}:
            errs.append(f"概念 {cid} 在 {os.path.basename(other)} 里已经写过，这里改成 <a class=\"term\" href=\"{os.path.basename(other)}#{cid}\">…</a>")
    for href_, cid in re.findall(r'<a class="term" href="(\w+)\.html#(c-[a-z0-9-]+)">', t):
        f = os.path.join(ROOT, f"chapters/{href_}.html")
        if os.path.exists(f) and cid not in ids(f, "concept"): errs.append(f"概念链接 {href_}.html#{cid}：那一页没有这个概念块")

    scripts = re.findall(r"<script(?![^>]*src=)[^>]*>.*?</script>", t, flags=re.S)
    styles = re.findall(r"<style[^>]*>.*?</style>", t, flags=re.S)
    if scripts or styles: errs.append("这本书没有模拟器，页面里不能有 <script> 或 <style>")
    bare = t

    # 书里的人和作品：一句 .lede，3–8 个（轻量页 2–6 个）<h3><span class="sec">§一</span>标题</h3> 小块，按节的顺序不倒序；
    # 每块不算人物卡、经文块、旧说法和图不超过 260 个汉字；.who、.pd、ul.old 只在这一节
    pw = part(PEOPLE_SEC)
    nwho = len(re.findall(r'<div class="who">', t)); npeople = 0
    if nwho != pw.count('<div class="who">'): errs.append(f"人物卡（.who）只放在「{PEOPLE_SEC}」里")
    if nwho != len(re.findall(WHO_RE, t)): errs.append("人物卡的写法不对：<div class=\"who\"><div><b>名字</b><span class=\"en\">生卒年</span>一句话</div></div>（一人一个内层 <div>）")
    if pw:
        head, *blks = pw.split("<h3>"); npeople = len(blks)
        lo_b, hi_b = (2, 6) if light else (3, 8)
        if '<p class="lede">' not in head: errs.append(f"「{PEOPLE_SEC}」开头要有一句 <p class=\"lede\">…</p>（照抄样板）")
        if not lo_b <= len(blks) <= hi_b: errs.append(f"「{PEOPLE_SEC}」应有 {lo_b}–{hi_b} 个 <h3> 小块，现在 {len(blks)} 个")
        last_k = -1
        for b in blks:
            ttl = plain(b.split("</h3>")[0])
            m = re.match(r'<span class="sec">(§[^<]+)</span>', b)
            kk = sorted(ks_of(m.group(1)), key=int) if m else []
            if not m: errs.append(f"「{PEOPLE_SEC}」小块标题前要有节标签 <span class=\"sec\">§一</span>（这一页可用 {labs_ok}）：{ttl}")
            elif not kk: pass                                                          # 标签认不出：下面「节标签」那条统一报
            elif int(kk[0]) < last_k: errs.append(f"「{PEOPLE_SEC}」按在书里出现的顺序排：{ttl} 排在 {show([str(last_k)])} 之后")
            else: last_k = int(kk[0])
            body = re.sub(WHO_RE + r'|<figure.*?</figure>|<div class="pd".*?</div>\s*(?=<h3>|<div|<p|<ul|<figure|$)|' + OLD_RE, "", b.split("</h3>", 1)[-1], flags=re.S)
            if han(body) > 260: errs.append(f"「{PEOPLE_SEC}」{ttl}：{han(body)} 个汉字，超过 260（不算人物卡、经文块、旧说法和图）")
    # 经文块：原文一字不差出自 source/pd/*.txt（公有领域古文；标点不算）；书里的 {引} 不算（多是有版权的现代译文）。本站白话是完整的白话译文
    pds = re.findall(PD_RE, t, flags=re.S)
    if t.count('<div class="pd"') != len(pds): errs.append("经文块的写法不对：<div class=\"pd\" data-p=\"段号\"><h4><span class=\"sec\">§一</span>出处：几个字</h4><blockquote class=\"pd-orig\">原文</blockquote><p class=\"pd-zh\"><b>本站白话：</b>…</p><p class=\"pd-note\">…</p></div>（.pd-note 可省）")
    if t.count('<div class="pd"') != pw.count('<div class="pd"'): errs.append(f"经文块（.pd）只放在「{PEOPLE_SEC}」里")
    for dp, k, h4, orig, zh_, note in pds:
        name = plain(h4)[:14]
        errs += at_p(dp, f"经文块「{name}」") + cover(dp, k, f"经文块「{name}」")
        if not re.search(r"《[^》]+》", h4): errs.append(f"经文块「{name}」：<h4> 要写出处的书名（《文心雕龙·神思》）")
        bits = [HZ(x) for x in re.split(r"…+", plain(orig)) if HZ(x)]
        if not bits or any(not any(x in c for c in PD_ALL) for x in bits):
            errs.append(f"经文块「{name}」：原文在 source/pd/*.txt 里找不到{'（source/pd/ 还没有文件：请主编或底稿先放进去）' if not PD_ALL else ''}"
                        "（要一字不差，省略处用 …；只收公有领域的古文。余秋雨的话、书里成段引的别人的话（{引}，多是有版权的现代译文）都不能放进经文块）")
        if note and han(note) > 120: errs.append(f"经文块「{name}」：.pd-note {han(note)} 个汉字，超过 120")
    # 旧说法：1987 年版的译名和用语（如「凡高」），今天怎么说
    for ul in re.findall(OLD_RE, t, flags=re.S):
        for li in re.findall(r"<li>(.*?)</li>", ul, flags=re.S):
            if not li.startswith("<b>"): errs.append(f"旧说法每条写成 <li><b>书里的说法</b>今天怎么说、指什么</li>：{plain(li)[:16]}")
            if han(li) > 60: errs.append(f"旧说法「{plain(li)[:10]}」：{han(li)} 个汉字，超过 60")
    if t.count('<ul class="old">') != pw.count('<ul class="old">'): errs.append(f"旧说法（ul.old）只放在「{PEOPLE_SEC}」里")

    # 引用块：至多 3 处，每处不超过 50 个汉字，只引这一章余秋雨的正文 [k]；不引 {引}（别人的话，多是有版权的现代译文）和 {图注}（编者配的）
    rd = part("读完：作者到底说了什么")
    qs = re.findall(r'<blockquote class="quote">(.*?)<cite>(.*?)</cite>', t, flags=re.S)
    if len(qs) > QUOTE_MAX: errs.append(f"引用块 {len(qs)} 处，超过 {QUOTE_MAX} 处")
    if len(qs) != t.count('<blockquote class="quote">'): errs.append("引用块的写法：<blockquote class=\"quote\">原文<cite>— §一</cite></blockquote>")
    for q, cite in qs:
        bits = [HZ(x) for x in re.split(r"…+", plain(q)) if HZ(x)]
        if han(q) > QUOTE_HAN: errs.append(f"引用块 {han(q)} 个汉字，超过 {QUOTE_HAN}：{plain(q)[:20]}")
        if not bits or any(not any(x in HZ(v) for v in paras.values()) for x in bits):
            miss = [x for x in bits if not any(x in HZ(v) for v in paras.values())]
            if miss and all(any(x in y for y in yin + YIN_ALL) for x in miss):
                why = "这是书里成段引的别人的话（{引}，多是有版权的现代译文），不是余秋雨写的，不能放进引用块；要提就用自己的话转述，并写明是谁说的"
            elif miss and all(any(x in c for c in CAPTIONS) for x in miss):
                why = "这是图注（这一版编者配的），不是余秋雨写的，不能放进引用块"
            else:
                why = "要一字不差，省略处用 …；只能引这一页余秋雨的正文"
            errs.append(f"引用块在这一章余秋雨的正文里找不到（{why}）：{plain(q)[:20]}")
        else:
            ps_ = [p for p, v in paras.items() if bits[0] in HZ(v)]
            ks = {next((s_[0] for s_ in secs if s_[1] <= p <= s_[2]), None) for p in ps_} - {None}
            if not ks & ks_of(cite): errs.append(f"引用块的 <cite> 要写它所在的节（{show(ks)}）：{plain(q)[:20]}")
    if t.count('<blockquote class="quote">') != rd.count('<blockquote class="quote">'):
        errs.append("引用块只放在「读完：作者到底说了什么」里")

    # 把图注当成余秋雨的话：页面上「」里的话（8 个汉字以上）出自某条 {图注}、却不在余秋雨的正文 [k] 里
    for q in re.findall(r"「([^」]{8,})」", page_text(bare)):
        z = HZ(q)
        if len(z) >= 8 and z not in YU_ALL and any(z in c for c in CAPTIONS): errs.append(f"「{q[:20]}」出自图注，图注是这一版编者配的，不是余秋雨写的；要用就写明是编者配的图注，且换成自己的话")

    # 读完：作者到底说了什么
    claims = re.findall(r'<div class="claim"><h4>(.*?)</h4><p>(.*?)</p><span class="sec" data-p="([^"]+)">(§[^<]+)</span></div>', rd, flags=re.S)
    if rd and (not 3 <= len(claims) <= 5 or len(claims) != rd.count('<div class="claim">')): errs.append(f"「读完」应有 3–5 条论点，写法 <div class=\"claim\"><h4>论点</h4><p>…</p><span class=\"sec\" data-p=\"段号 段号\">§一</span></div>，现在认出 {len(claims)} 条")
    for h4, body, dp, where in claims:
        if han(body) > 150: errs.append(f"「读完」{plain(h4)[:12]}…：{han(body)} 个汉字，超过 150")
        errs += at_p(dp, f"「读完」{plain(h4)[:12]}…") + cover(dp, where, f"「读完」{plain(h4)[:12]}…")
        if two(plain(h4)): sus.append(f"「读完」「{plain(h4)[:16]}」：标题像两句并列（有「；」或句号），一条论点只写一句；收窄成一句或拆成两条")
    sw = re.findall(r'<p class="sowhat"><b>合起来：</b>(.*?)</p>', rd, flags=re.S)
    if rd and len(sw) != 1: errs.append("「读完」最后要有一句 <p class=\"sowhat\"><b>合起来：</b>…</p>")
    elif sw and han(sw[0]) > 120: errs.append(f"「合起来」{han(sw[0])} 个汉字，超过 120")
    rd_body = re.sub(r'<p class="lede">.*?</p>|<blockquote.*?</blockquote>', "", rd, flags=re.S)
    if han(rd_body) > 1100: errs.append(f"「读完」正文 {han(rd_body)} 个汉字，超过 1100（不算引用块）")

    # 今天怎么看：1–3 张卡
    td = part("今天怎么看")
    tcs = re.findall(r'<div class="today" data-verdict="([^"]+)"><h4>(.*?)</h4><dl>(.*?)</dl></div>', td, flags=re.S)
    if td and (not 1 <= len(tcs) <= 3 or len(tcs) != td.count('<div class="today"')): errs.append(f"「今天怎么看」应有 1–3 张卡片，写法 <div class=\"today\" data-verdict=\"成立\"><h4>书里的说法：…</h4><dl>…</dl></div>，现在认出 {len(tcs)} 张")
    if td and '<ul class="verdicts">' not in td: errs.append("「今天怎么看」要照抄样板的结论图例 <ul class=\"verdicts\">")
    if t.count('<div class="today"') != td.count('<div class="today"'): errs.append("今天怎么看的卡片只放在「今天怎么看」里")
    for v, h4, dl in tcs:
        name = plain(h4)[:16]
        if v not in VERDICTS: errs.append(f"今天怎么看「{name}」：结论四选一：{' / '.join(VERDICTS)}")
        if not plain(h4).startswith("书里的说法："): errs.append(f"今天怎么看「{name}」：<h4> 以「书里的说法：」开头，结论判的就是这一句")
        dts = re.findall(r"<dt>(.*?)</dt>", dl)
        if dts[:3] != ["书里", "当时", "今天"] or not set(dts[3:]) <= {"另一边"}: errs.append(f"今天怎么看「{name}」：<dt> 依次是 书里 / 当时 / 今天（可再加 另一边），现在是 {dts}")
        if not re.search(r'<span class="asof">核对于 20\d\d-\d\d', dl): errs.append(f"今天怎么看「{name}」：「今天」最后要有 <span class=\"asof\">核对于 2026-10。依据：…</span>")
        m = re.search(r'<dt>书里</dt>\s*<dd>.*?<span class="at" data-p="([^"]+)">§[^<]+</span>', dl, flags=re.S)
        if not m: errs.append(f"今天怎么看「{name}」：「书里」要标出处 <span class=\"at\" data-p=\"段号\">§一</span>")
        else: errs += at_p(m.group(1), f"今天怎么看「{name}」")
        if han(dl) > 360: errs.append(f"今天怎么看「{name}」：{han(dl)} 个汉字，超过 360")
        m = re.search(r"<dt>今天</dt>\s*<dd>(.*?)</dd>", dl, flags=re.S)
        old = sorted({y for y in re.findall(r"(?<!\d)(1[89]\d\d|20[0-2]\d)(?!\d)", re.sub(r'<span class="asof">.*?</span>', "", m.group(1) if m else "")) if int(y) <= pub_year})
        if old: sus.append(f"今天怎么看「{name}」：「今天」栏里有 {pub_year} 年和更早的年份 {'、'.join(old)}，余秋雨写这{'篇引论' if pid == 'yl' else '一章（1987 年版）'}时已有的事放「当时」（是后来的研究回头讲旧事就不用改）")
        head = plain(h4).replace("书里的说法：", "", 1)
        if two(head) or re.search(r"[^，；]{4,}[，；][^，；]{4,}", head): sus.append(f"今天怎么看「{name}」：标题像两句并列，结论标签只能判一句；收窄成一句")

    # 本站怎么看：2–3 块看法，最后一句总体看法
    vw = part("本站怎么看")
    vws = re.findall(r'<div class="views"><h4>(.*?)</h4>\s*<p><b>主流看法：</b>(.*?)</p>\s*<p><b>作者的看法：</b>(.*?)</p>\s*<p class="ours"><b>本站的评论：</b>(.*?)</p></div>', vw, flags=re.S)
    if t.count('<div class="views">') != len(vws) or vw.count('<div class="views">') != len(vws): errs.append("看法块的写法不对，或不在「本站怎么看」里：<div class=\"views\"><h4>问题</h4><p><b>主流看法：</b>…</p><p><b>作者的看法：</b>…</p><p class=\"ours\"><b>本站的评论：</b>…</p></div>")
    if vw and not 2 <= len(vws) <= 3: errs.append(f"「本站怎么看」应有 2–3 块看法，现在 {len(vws)} 块")
    for h4, a, b, c_ in vws:
        if han(a + b + c_) > 420: errs.append(f"看法块「{plain(h4)[:14]}」{han(a + b + c_)} 个汉字，超过 420")
        m = re.search(r'<span class="at" data-p="([^"]+)">§[^<]+</span>', b)
        if not m: errs.append(f"看法块「{plain(h4)[:14]}」：「作者的看法」要标出处 <span class=\"at\" data-p=\"段号\">§一</span>")
        else: errs += at_p(m.group(1), f"看法块「{plain(h4)[:14]}」")
    vd = re.findall(r'<p class="verdict"><b>本站的总体看法：</b>(.*?)</p>', vw, flags=re.S)
    if vw and len(vd) != 1: errs.append("「本站怎么看」最后要有一句 <p class=\"verdict\"><b>本站的总体看法：</b>…</p>")
    elif vd and han(vd[0]) > 160: errs.append(f"「本站的总体看法」{han(vd[0])} 个汉字，超过 160")

    # 检查一下理解：5–7 题、一句话、想一想
    ck = part("检查一下理解")
    if ck and f'data-key="{pid}-oneline"' not in ck: errs.append(f"「检查一下理解」要有 <textarea class=\"note\" data-key=\"{pid}-oneline\">")
    if ck and not re.search(r'<div class="ponder"><p>想一想：.*?</p>\s*<textarea class="note" data-key="' + pid + r'-ponder"', ck, flags=re.S): errs.append(f"「检查一下理解」最后要有 <div class=\"ponder\"><p>想一想：…</p><textarea class=\"note\" data-key=\"{pid}-ponder\"></textarea></div>")
    for k in re.findall(r'class="note" data-key="([^"]+)"', t):
        if not k.startswith(f"{pid}-"): errs.append(f"笔记的 data-key 要以 {pid}- 开头：{k}")

    # 精彩回顾
    rc = part("精彩回顾")
    if rc and '<p class="recall-line">' not in rc: errs.append("「精彩回顾」要有 <p class=\"recall-line\"><b>一句话：</b>…</p>")
    items_r = re.findall(r'<div class="item"><b>(.*?)</b><p>(.*?)</p><span class="sec">(§[^<]+)</span></div>', rc, flags=re.S)
    if rc and (not 4 <= len(items_r) <= 6 or len(items_r) != rc.count('<div class="item">')): errs.append(f"「精彩回顾」应有 4–6 张卡片，写法 <div class=\"item\"><b>标题</b><p>…</p><span class=\"sec\">§一</span></div>，现在认出 {len(items_r)} 张")
    for b_, p_, _ in items_r:
        if han(p_) > 100: errs.append(f"「精彩回顾」{b_}：{han(p_)} 个汉字，超过 100")
        if two(plain(b_)): sus.append(f"「精彩回顾」「{plain(b_)[:16]}」：标题像两句并列（有「；」或句号），一张卡只写一句")

    for dp, lab in re.findall(r'<span class="at" data-p="([^"]+)">(§[^<]+)</span>', t): errs += cover(dp, lab, "标出处的 <span class=\"at\">")

    # 节标签：页面上每个 § 后面都要是这一页的 lab（§开篇、§一、§一·2；不写数字 k）
    nocomm = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    for x in sorted({norm(x) for x in re.findall(LAB_RE, nocomm)} - set(lab2k)):
        errs.append(f"页面上标了 §{x}，这一页没有这个节标签；可用的是 {labs_ok}（§ 加原书小节号，不写数字）")
    n_bad = len(re.findall(r"§", nocomm)) - len(re.findall(LAB_RE, nocomm))
    if n_bad: errs.append(f"有 {n_bad} 处 § 后面认不出节标签（写法：§开篇、§一、§一·2；这一页可用 {labs_ok}）")

    # 嫌疑（只提示，不算不通过；作者在报告里逐条答：改了，或者为什么不改）
    txt = page_text(bare)
    for m in re.finditer(r"上一节|下一节|上一页说|前面说过|前面讲过|前文|上文|下文|后面会讲|本章末尾|这一章末尾|章末|节末|开头那段|末尾那段", txt):
        sus.append(f"相对位置词「{m.group(0)}」：指路用 h2 的名字、§一 这样的节标签或这一节开头的几个字")
    for m in re.finditer(r"是一回事|是同一回事|同一件事|是同一个东西|等同于|就等于", txt):
        sus.append(f"等同词「{m.group(0)}」：书里真的说两件事相同吗？多半是「相关 / 相似」，回原文看一眼")
    for m in re.finditer(r"没(?:有)?(?:给|注明|交代)(?:出)?(?:处|来源)|没(?:有)?点名|没说是谁|未注明出处", txt):
        sus.append(f"「{m.group(0)}」：原书只有两条注（都在第一章），引文下面只写书名；先看前后几段有没有点名，再查 source/LINE.md")

    errs += check_images(t, path, min_photos=0 if light else 3, min_svgs=0 if light else 2, pattern=r"\.\./assets/img/(yl|\d\d)-[a-z0-9-]+\.jpg")
    c = counts(t)
    if ck and not 5 <= c["检查题"] <= 7: errs.append(f"理解检查应有 5–7 题，现在 {c['检查题']} 题")
    errs += check_markup(bare)
    total = sum(s[3] for s in secs)
    print(("✗" if errs else "✓"), path, f"照片 {c['照片']} SVG {c['SVG']} 引用 {len(qs)} 检查题 {c['检查题']} 概念 {len(blocks)} 人和作品 {npeople}（人物卡 {nwho} 经文 {len(pds)}）",
          f"今天 {len(tcs)} 看法 {len(vws)} 回顾 {len(items_r)} 原文 {total} 字")
    for e in errs: print("    " + e)
    for e in sus: print("    ？" + e)
    bad += bool(errs)
sys.exit(1 if bad else 0)
