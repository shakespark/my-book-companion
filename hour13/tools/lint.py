#!/usr/bin/env python3
"""页面结构检查：python3 -I tools/lint.py chapters/10.html …
页 → 章和节从 assets/chapters.js 读（TH_PAGES 的 secs，TH_SECS 每节的段号范围 p）；原文 source/text/NN.txt，译本 source/text/zh/NN.txt；伏笔登记表 source/CLUES.tsv。
照 selfimp 的 lint.py 改，译本的两条照 algernon：.zhv 里「」引的译文要真在译本里，.zhv 之外不能和译本连续 12 个汉字相同。
查：小节标题和顺序；这一小时（.clock、.gist、章的第一页要 .loop）；分节地图（每节一条，只写 .what；超过 1500 词的节一处 .at）；
书里的人和美国背景（.lede、3–8 块、人物卡带译本译名）；英文词条（.loc 在那一段、20–40 条、trap 三分之一）；伏笔和回声（.clue / .payoff 的 id 在登记表里、落在这一页的都有卡，.payoff / .echo 两边的 .loc 各在各的章）；
译本删改（.cut，英文前一句 4–9 个词在那一段，.zloc 在译本这一章里）；引用块；检查一下理解；精彩回顾；图片（照片 3、SVG 1）；写死的颜色、直引号、原书材料的路径。
原书每节开头几个词是小型大写，提取出来是全大写：和原文比对一律不分大小写（Kindle 搜索也不分）。
另报「嫌疑」（？开头，不算不通过，作者在报告里逐条答）：相对位置词、等同词、卡片标题两句并列、「第一次」类断言、.loc 在全书出现不止一次（Kindle 搜出几处）。
00 是主编页，不走这里，只跑 overlap 和 check。通用的几项在 ~/tutorials-deploy/scripts/lint_common.py。"""
import glob, html, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.expanduser("~/tutorials-deploy/scripts"))
from lint_common import norm, check_entries, check_quotes, check_images, check_markup, counts, page_text

SECS = ["这一小时", "分节地图", "书里的人和美国背景", "原文里的词和句", "伏笔和回声", "译本删改", "检查一下理解", "精彩回顾"]
LOOP_DT = ["出发点", "他知道的", "他做了什么", "结果"]
LONG_SEC = 1500
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
han = lambda s: len(re.findall(r"[一-鿿]", plain(s)))
HZ = lambda s: "".join(re.findall(r"[一-鿿]", s))
low = lambda s: norm(s).lower()
QUOTE_IN = re.compile(r"[‘“”\"]|’(?![A-Za-z])(?<!s’)|(?<![A-Za-z])’")  # ’ 夹在字母中间是撇号，放行
SEC_RE = r"§(\d+)"

js = open(os.path.join(ROOT, "assets/chapters.js"), encoding="utf-8").read()
PAGES, ORDER = {}, []
for m in re.finditer(r'\{ id: "(\w+)", ch: (\d+), secs: (\[[^\]]*\]), w: \d+, t: "([^"]*)", d: "([^"]*)" \}', js[js.index("window.TH_PAGES"):]):
    PAGES[m.group(1)] = (int(m.group(2)), json.loads(m.group(3))); ORDER.append(m.group(1))
prange = lambda p: tuple(map(int, p.split("–"))) if "–" in p else (int(p), int(p))
SEC_TAB = {}   # 章 → {节号: (第一段, 最后一段, 词数)}
for m in re.finditer(r'"(\d\d)": \[\n(.*?)\n  \]', js[js.index("window.TH_SECS"):js.index("window.TH_PAGES")], flags=re.S):
    SEC_TAB[int(m.group(1))] = {r["k"]: prange(r["p"]) + (r["w"],) for r in (json.loads(x.strip().rstrip(",")) for x in m.group(2).splitlines())}


def text(ch, zh=False):
    """{段号: 文字}（英文去掉 *，不归一化）。"""
    out = {}
    for line in open(os.path.join(ROOT, f"source/text/{'zh/' if zh else ''}{ch:02d}.txt"), encoding="utf-8").read().splitlines():
        m = re.match(r"\[(\d+)\] (.*)$", line)
        if m: out[int(m.group(1))] = m.group(2).replace("*", "")
    return out
EN = {c: {p: low(v) for p, v in text(c).items()} for c in SEC_TAB}
BOOK = "\n".join(v for c in EN.values() for v in c.values())
ZH = {c: text(c, zh=True) for c in SEC_TAB}
ZH_HZ = {c: HZ("".join(v.values())) for c, v in ZH.items()}
ZH_GRAMS = {g[i:i + 12] for g in ZH_HZ.values() for i in range(len(g) - 11)}
CLUES = {}
if os.path.exists(os.path.join(ROOT, "source/CLUES.tsv")):
    for line in open(os.path.join(ROOT, "source/CLUES.tsv"), encoding="utf-8").read().splitlines()[1:]:
        f = line.split("\t")
        if len(f) >= 3 and f[0].strip(): CLUES[f[0].strip()] = f

bad = 0
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read(); errs, sus = [], []
    pid = re.search(r"(\w+)\.html$", path).group(1)
    if pid not in PAGES: print(f"✗ {path}  chapters.js 的 TH_PAGES 里没有页 {pid}（00 是主编页，只跑 overlap 和 check）"); bad += 1; continue
    ch, want = PAGES[pid]
    tab = SEC_TAB[ch]
    secs = [(k,) + tab[k] for k in want]
    paras = {p: v for p, v in EN[ch].items() if any(a <= p <= b for _, a, b, _ in secs)}
    first_of_ch = next(x for x in ORDER if PAGES[x][0] == ch) == pid
    if f'<body data-page="{pid}">' not in t: errs.append(f'<body> 应写成 <body data-page="{pid}">')
    def part(a):
        i = t.find(f"<h2>{a}</h2>")
        if i < 0: return ""
        j = t.find("<h2>", i + 4)
        return t[i:j if j > 0 else len(t)]
    def cover(dp, label, where):
        want_ = {next((s[0] for s in secs if s[1] <= int(x) <= s[2]), None) for x in dp.split() if x.isdigit()} - {None}
        miss = sorted(want_ - set(re.findall(SEC_RE, label)), key=int)
        return [f"{where}：data-p 里有 §{'、§'.join(miss)} 的段，节号标签（{plain(label)}）要列全"] if miss else []
    def loc_in(s, p, where, src=None, lo=4, hi=7):
        """原文定位：lo–hi 个连续的词，不含引号，不分大小写一字不差在第 p 段；全书不止一处的报嫌疑。"""
        src = paras if src is None else src
        s_ = low(plain(s)).strip("… ").strip()
        n = len(s_.split())
        if not lo <= n <= hi: errs.append(f"{where}：原文要 {lo}–{hi} 个词，现在 {n} 个：{s_!r}")
        if QUOTE_IN.search(plain(s)): errs.append(f"{where}：不能含引号（Kindle 里不好搜），换几个不带引号的词：{plain(s)!r}")
        if p not in src: errs.append(f"{where}：data-p={p} 不是这一页（或那一章）的段号：{s_!r}"); return
        if s_ not in src[p]:
            w = [k for k, v in src.items() if s_ and s_ in v]
            errs.append(f"{where}：原文不在第 {p} 段（要一字不差，斜体的 * 不抄）：{s_!r}" + (f"（在第 {w[0]} 段）" if w else "（找不到）"))
        elif BOOK.count(s_) > 1: sus.append(f"{where}：{s_!r} 在全书出现 {BOOK.count(s_)} 次，Kindle 会搜出几处，能多带一两个词就带上")

    # 小节标题和顺序
    present = [x for x in SECS if f"<h2>{x}</h2>" in t]
    for x in SECS:
        if x not in present: errs.append(f"缺少小节：{x}")
    pos = [t.find(f"<h2>{x}</h2>") for x in present]
    if pos != sorted(pos): errs.append("小节顺序不对，应为：" + " → ".join(SECS))
    for x in re.findall(r"<h2>(.*?)</h2>", t):
        if x not in SECS: errs.append(f"多出来的小节标题：{x}（标题一个字都不能改）")
    vis = re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", t, flags=re.S))
    for m in re.finditer(r".{0,20}\[\d[\d–, -]*\]", vis): errs.append(f"页面上有读者看不到的段号 [k]：…{m.group(0).strip()}（写 §k 或原文 4–7 个词）")
    if 'class="gate"' in t or 'class="after"' in t: errs.append("这本书不防剧透，没有读前 / 读后的分界线")

    # 这一小时：钟带、.gist（不超过 200 字）、章的第一页要 Nick 这一轮（.loop），别的页不写
    hr = part("这一小时")
    if hr and not re.match(r'<h2>这一小时</h2>\s*<div class="clock"></div>', hr): errs.append("「这一小时」第一行是 <div class=\"clock\"></div>（钟带由 th.js 画）")
    g = re.search(r'<div class="gist">(.*?)</div>', hr, flags=re.S)
    if not g: errs.append("「这一小时」要有 <div class=\"gist\">")
    elif han(g.group(1)) > 200: errs.append(f"「这一小时」的 .gist {han(g.group(1))} 个汉字，超过 200")
    lp = re.search(r'<div class="loop"><dl>(.*?)</dl></div>', hr, flags=re.S)
    if first_of_ch and not lp: errs.append("这是这一章的第一页，「这一小时」要有 <div class=\"loop\"><dl><dt>出发点</dt><dd>…</dd>…</dl></div>")
    if not first_of_ch and 'class="loop"' in t: errs.append("「Nick 这一轮」（.loop）只写在这一章的第一页")
    if lp:
        dts = re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", lp.group(1), flags=re.S)
        if [d for d, _ in dts] != LOOP_DT: errs.append(f".loop 的 <dt> 依次是 {' / '.join(LOOP_DT)}，现在认出 {[d for d, _ in dts]}")
        for d, v in dts:
            if han(v) > 120: errs.append(f".loop「{d}」{han(v)} 个汉字，超过 120")
    if t.count('class="loop"') > 1: errs.append(".loop 一页只有一个")

    # 分节地图：每节一条，只写 .what（节号、节名、谁、时间戳、英文开头、词数由 th.js 补）；超过 1500 词的节一处 .at 点出转折
    sm = part("分节地图")
    items = re.findall(r'<li data-sec="(\w+)"><span class="what">(.*?)</span></li>', sm, flags=re.S)
    if [i[0] for i in items] != want or len(re.findall(r"<li[ >]", sm)) != len(items):
        errs.append(f"分节地图的节号应为 {want}，实际认出 {[i[0] for i in items]}（写法：<li data-sec=\"k\"><span class=\"what\">…</span></li>，其余由脚本补）")
    sinfo = {s[0]: s for s in secs}
    for k, what in items:
        if han(what) > 90: errs.append(f"分节地图 §{k}：说明 {han(what)} 个汉字，超过 90")
        ats = re.findall(r'<span class="at" data-p="(\d+)">(?!§)(.*?)</span>', what)
        if k in sinfo:
            _, a, b, w = sinfo[k]
            if w > LONG_SEC and not ats: errs.append(f"分节地图 §{k}：这一节 {w} 词，超过 {LONG_SEC}，要用一处 <span class=\"at\" data-p=\"段号\">原文 4–7 个词</span> 点出节里的转折")
            if len(ats) > 1: errs.append(f"分节地图 §{k}：.at 只用一处，现在 {len(ats)} 处")
            for dp, _ in ats:
                if not a <= int(dp) <= b: errs.append(f"分节地图 §{k}：.at 的 data-p={dp} 不在这一节（第 {a}–{b} 段）")
    for dp, at in re.findall(r'<span class="at" data-p="([^"]*)">(?!§)(.*?)</span>', t, flags=re.S):
        if dp.isdigit(): loc_in(at, int(dp), ".at")
        else: errs.append(f".at 的 data-p 只写一个段号：{dp!r}")

    # 书里的人和美国背景
    PEOPLE = "书里的人和美国背景"
    pw = part(PEOPLE)
    who_cards = re.findall(r'<div class="who">(.*?)</div>\s*</div>', t, flags=re.S)
    if t.count('<div class="who">') != pw.count('<div class="who">'): errs.append(f"人物卡（.who）只放在「{PEOPLE}」里")
    cards = re.findall(r'<div><b>([^<]+)</b><span class="zh">译本：([^<]*)</span>(.*?)</div>', pw, flags=re.S)
    ncard = len(re.findall(r'<div class="who">\s*<div>|</div>\s*<div><b>', pw)) and pw.count("<div><b>")
    if ncard != len(cards): errs.append("人物卡的写法：<div class=\"who\"><div><b>英文原名</b><span class=\"zh\">译本：舒灵译名</span>一句话</div>…</div>（一人一个内层 <div>；译本没出现这个人就写「译本：—」）")
    for nm, zn, body in cards:
        if zn not in ("—", "-") and HZ(zn) and HZ(zn) not in "".join(ZH_HZ.values()): errs.append(f"人物卡 {nm}：译本译名「{zn}」在译本里找不到")
        if han(body) > 120: errs.append(f"人物卡 {nm}：{han(body)} 个汉字，超过 120")
    nblk = 0
    if pw:
        head, *blks = pw.split("<h3>"); nblk = len(blks)
        if '<p class="lede">' not in head: errs.append(f"「{PEOPLE}」开头要有一句 <p class=\"lede\">…</p>（照抄样板）")
        if not 3 <= len(blks) <= 8: errs.append(f"「{PEOPLE}」应有 3–8 个 <h3> 小块，现在 {len(blks)} 个")
        last_k = 0
        for b in blks:
            ttl = plain(b.split("</h3>")[0])
            m = re.match(r'<span class="sec">§(\d+)</span>', b)
            if not m: errs.append(f"「{PEOPLE}」小块标题前要有节号 <span class=\"sec\">§k</span>：{ttl}")
            elif int(m.group(1)) < last_k: errs.append(f"「{PEOPLE}」按在书里出现的顺序排：{ttl} 排在 §{last_k} 之后")
            else: last_k = int(m.group(1))
            body = re.sub(r'<div class="who">.*?</div>\s*</div>|<figure.*?</figure>', "", b.split("</h3>", 1)[-1], flags=re.S)
            if han(body) > 240: errs.append(f"「{PEOPLE}」{ttl}：{han(body)} 个汉字，超过 240（不算人物卡和图）")

    # 英文词条：英文伴读的格式（接得进跨书词本）；.loc 4–7 个词、在 data-p 那一段；20–40 条，trap 三分之一以上
    WORD = "原文里的词和句"
    ws = part(WORD)
    if t.count('<div class="entry') != ws.count('<div class="entry'): errs.append(f"词条（.entry）只放在「{WORD}」里")
    ents = re.findall(r'<div class="entry( trap)?"><div class="en">(.*?)</div><div class="loc" data-p="(\d+)">(.*?)</div><div class="zh">(.*?)</div>(?:<div class="note">(.*?)</div>)?</div>', ws, flags=re.S)
    if ws.count('<div class="entry') != len(ents): errs.append("词条的写法不对：<div class=\"entry [trap]\"><div class=\"en\">…</div><div class=\"loc\" data-p=\"段号\">… 4–7 个词 …</div><div class=\"zh\">…</div><div class=\"note\">…</div></div>（.note 可省）")
    if ws and not 20 <= len(ents) <= 40: errs.append(f"词条应有 20–40 条，现在 {len(ents)} 条")
    ws_low = re.sub(r'(<div class="loc" data-p="\d+">)(.*?)(</div>)', lambda m: m.group(1) + m.group(2).lower() + m.group(3), ws)
    if ents: errs += check_entries(ws_low, paras, trap_ratio=1 / 3, max_loc_words=7, scope="这一页")
    for trap, en_, p, loc, zh_, note in ents:
        if len(low(plain(loc)).strip("… ").split()) < 4: errs.append(f".loc 太短（要 4–7 个词）：{plain(loc)!r}")
        if QUOTE_IN.search(plain(loc)): errs.append(f".loc 不能含引号（Kindle 里不好搜）：{plain(loc)!r}")
        s_ = low(plain(loc)).strip("… ").strip()
        if BOOK.count(s_) > 1: sus.append(f"词条「{plain(en_)[:20]}」的 .loc 在全书出现 {BOOK.count(s_)} 次，Kindle 会搜出几处，能多带一两个词就带上")
        n_ = re.sub(r'<span class="zhv">.*?</span>', "", note or "", flags=re.S)
        if han(n_) > 100: errs.append(f"词条「{plain(en_)[:20]}」：.note {han(n_)} 个汉字，超过 100（不算 .zhv）")
        if han(zh_) > 40: errs.append(f"词条「{plain(en_)[:20]}」：.zh {han(zh_)} 个汉字，超过 40")

    # 译本译法 .zhv：「」里引的译文要真在译本这一章里（只比汉字），不超过 20 个汉字；一页至多 8 处
    zhvs = re.findall(r'<span class="zhv">(.*?)</span>', t, flags=re.S)
    if len(zhvs) > 8: errs.append(f".zhv 有 {len(zhvs)} 处，一页至多 8 处")
    for z in zhvs:
        if not plain(z).startswith("译本："): errs.append(f".zhv 要以「译本：」开头：{plain(z)[:30]}")
        for q in re.findall(r"「(.*?)」", plain(z)):
            for piece in q.split("……"):
                if HZ(piece) and HZ(piece) not in ZH_HZ[ch]: errs.append(f".zhv 引的译文在译本第 {ch} 章里找不到（要一字不差，省略用 ……）：「{piece}」")
            if han(q) > 20: errs.append(f".zhv 引的译文 {han(q)} 个汉字，超过 20：「{q[:20]}…」")

    # 伏笔和回声：2–8 张卡。.clue（埋在这一页）和 .payoff（用上在这一页）的 id 都在 source/CLUES.tsv 里，登记表里落在这一页的每一条都要有卡；
    # .payoff、.echo 各两个 .loc：这一页的（只有 data-p）和那一次的（data-ch 写章号，得是这一页之前读过的章）
    CL = part("伏笔和回声")
    kinds = ("clue", "payoff", "echo")
    if sum(t.count(f'class="{k}"') for k in kinds) != sum(CL.count(f'class="{k}"') for k in kinds): errs.append("伏笔卡、接上卡和回声卡只放在「伏笔和回声」里")
    clues = re.findall(r'<div class="clue" id="([^"]+)">(.*?)</div>', CL, flags=re.S)
    pays = re.findall(r'<div class="payoff" id="([^"]+)">(.*?)</div>', CL, flags=re.S)
    echoes = re.findall(r'<div class="echo"(?: id="[^"]+")?>(.*?)</div>', CL, flags=re.S)
    ncards = len(clues) + len(pays) + len(echoes)
    if CL and not 2 <= ncards <= 8: errs.append(f"「伏笔和回声」应有 2–8 张卡，现在 {ncards} 张")
    if CL.count('class="clue"') != len(clues) or CL.count('class="payoff"') != len(pays): errs.append("伏笔卡 / 接上卡的写法：<div class=\"clue\" id=\"k-登记表里的 id\">（或 payoff）<h4>…</h4>…</div>")
    read_before = {PAGES[x][0] for x in ORDER[:ORDER.index(pid)]}
    def here_(cp):   # 「章:段」落在这一页吗
        m = re.match(r"\s*(\d+):(\d+)", cp or "")
        return bool(m) and int(m.group(1)) == ch and int(m.group(2)) in paras
    for cid, f in CLUES.items():
        if here_(f[1]) and cid not in [c for c, _ in clues]: errs.append(f"登记表里 {cid} 埋在这一页（{f[1]}），要有 <div class=\"clue\" id=\"{cid}\"> 伏笔卡")
        if here_(f[2]) and cid not in [c for c, _ in pays]: errs.append(f"登记表里 {cid} 在这一页用上（{f[2]}），要有 <div class=\"payoff\" id=\"{cid}\"> 接上卡")
    for cid, body in clues + pays:
        if not cid.startswith("k-"): errs.append(f"伏笔 / 接上卡的 id 以 k- 开头：{cid}")
        if CLUES and cid not in CLUES: errs.append(f"{cid} 不在 source/CLUES.tsv 里（id 用登记表里的，新线索在报告里报给主编）")
        elif not CLUES: sus.append(f"source/CLUES.tsv 还没有，{cid} 没法核对 id")
    for cid, body in clues:
        if '<p class="pay"><b>后来：</b>' not in body: errs.append(f"伏笔卡 {cid}：要有 <p class=\"pay\"><b>后来：</b>后面哪一页怎么用上</p>")
    for body in [b for _, b in clues] + [b for _, b in pays] + echoes:
        ttl = plain(re.search(r"<h4>(.*?)</h4>", body, flags=re.S).group(1)) if "<h4>" in body else ""
        if not re.search(r'<h4><span class="sec">§\d+</span>', body): errs.append(f"伏笔 / 接上 / 回声卡的 <h4> 要以 <span class=\"sec\">§k</span> 开头：{ttl or body[:30]}")
        if han(re.sub(r'<span class="zhv">.*?</span>', "", body, flags=re.S)) > 260: errs.append(f"伏笔 / 接上 / 回声卡「{ttl}」超过 260 个汉字（不算 .zhv）")
        here = re.findall(r'<span class="loc" data-p="(\d+)">(.*?)</span>', body)
        there = re.findall(r'<span class="loc" data-ch="(\d+)" data-p="(\d+)">(.*?)</span>', body)
        if not here: errs.append(f"伏笔 / 接上 / 回声卡「{ttl}」要有一个这一页的 <span class=\"loc\" data-p=\"段号\">原文 4–7 个词</span>")
        for p, s_ in here: loc_in(s_, int(p), f"「{ttl}」的 .loc")
        for c, p, s_ in there:
            c = int(c)
            if c not in EN: errs.append(f"「{ttl}」：没有第 {c} 章"); continue
            if c not in read_before and c != ch: errs.append(f"「{ttl}」：data-ch 的第 {c} 章在这一页之后才读（读的顺序 12…1、13），这里只往回看（往后的写进伏笔卡的「后来」）")
            loc_in(s_, int(p), f"「{ttl}」那一次的 .loc", src=EN[c])
    for _, e in pays:
        if not re.search(r'data-ch="\d+"', e): errs.append("接上卡要有一个 <span class=\"loc\" data-ch=\"章号\" data-p=\"段号\">埋的那一句 4–7 个词</span>")
    for e in echoes:
        if not re.search(r'data-ch="\d+"', e): errs.append("回声卡要有一个 <span class=\"loc\" data-ch=\"章号\" data-p=\"段号\">那一次的原文 4–7 个词</span>")

    # 译本删改：<div class="cut" data-kind="删|改">，h4 带 §k；英文前一句里连续 4–9 个词（data-p 是前一句所在段），.zloc 译本前一句里连续 6–20 个字（在译本这一章里）
    ZC = part("译本删改")
    cuts = re.findall(r'<div class="cut" data-kind="([^"]*)">(.*?)</div>', ZC, flags=re.S)
    if t.count('class="cut"') != len(cuts): errs.append("删改卡只放在「译本删改」里，写法 <div class=\"cut\" data-kind=\"删\">（或 改）")
    if ZC and not cuts and '<p class="lede">' not in ZC: errs.append("「译本删改」没有卡片时写一句 <p class=\"lede\">…</p> 说明这一页译本没有影响理解的删改")
    if len(cuts) > 8: errs.append(f"删改卡 {len(cuts)} 张，一页至多 8 张（连着删的几段合成一张）")
    for kind, body in cuts:
        ttl = plain(re.search(r"<h4>(.*?)</h4>", body, flags=re.S).group(1)) if "<h4>" in body else body[:30]
        if kind not in ("删", "改"): errs.append(f"删改卡「{ttl}」：data-kind 只能是 删 / 改")
        if not re.search(r'<h4><span class="sec">§\d+</span>', body): errs.append(f"删改卡「{ttl}」：<h4> 要以 <span class=\"sec\">§k</span> 开头")
        locs = re.findall(r'<span class="loc" data-p="(\d+)">(.*?)</span>', body)
        if len(locs) != 1: errs.append(f"删改卡「{ttl}」：要有一个 <span class=\"loc\" data-p=\"段号\">被删那句的前一句里连续 4–9 个英文词</span>")
        for p, s in locs: loc_in(s, int(p), f"删改卡「{ttl}」", hi=9)
        zl = re.findall(r'<span class="zloc">(.*?)</span>', body)
        if len(zl) != 1: errs.append(f"删改卡「{ttl}」：要有一个 <span class=\"zloc\">译本里前一句的连续 6–20 个字</span>")
        for z in zl:
            zz = re.sub(r"\s", "", plain(z))
            if not 6 <= han(zz) <= 20: errs.append(f"删改卡「{ttl}」：.zloc 要 6–20 个汉字，现在 {han(zz)} 个")
            if not any(zz in re.sub(r"\s", "", v) for v in ZH[ch].values()): errs.append(f"删改卡「{ttl}」：.zloc 在译本第 {ch} 章里找不到（要一字不差，标点照抄）：{zz}")
        if han(re.sub(r'<span class="(zhv|zloc)">.*?</span>', "", body, flags=re.S)) > 200: errs.append(f"删改卡「{ttl}」超过 200 个汉字（不算 .zhv、.zloc）")

    # 译本：.zhv、.zloc、人物卡译名之外，不能和译本连续 12 个汉字相同
    bare_zh = HZ(plain(re.sub(r'<span class="(zhv|zloc)">.*?</span>|<span class="zh">译本：[^<]*</span>', "", t, flags=re.S)))
    hits = {bare_zh[i:i + 12] for i in range(len(bare_zh) - 11) if bare_zh[i:i + 12] in ZH_GRAMS}
    for h_ in sorted(hits)[:5]: errs.append(f"和译本连续 12 个汉字相同（引译本只能放在 .zhv 里）：{h_}")

    # 引用块：不超过 3 处，一字不差出自这一页的原文，25 词以内
    errs += check_quotes(t, 3)
    for q in re.findall(r'<blockquote class="quote">(.*?)<cite>', t, flags=re.S):
        s = low(plain(q)).strip("… ").strip()
        if not any(all(x.strip() in v for x in s.split("…") if x.strip()) for v in paras.values()): errs.append(f"引用块在这一页的原文里找不到（要一字不差，省略处用 …）：{s[:50]!r}")
        if len(s.replace("…", " ").split()) > 25: errs.append(f"引用块超过 25 个词：{s[:50]!r}")

    # 检查一下理解：4–6 题、一句话
    ck = part("检查一下理解")
    if ck and f'data-key="{pid}-oneline"' not in ck: errs.append(f"「检查一下理解」最后要有 <textarea class=\"note\" data-key=\"{pid}-oneline\">")
    for k in re.findall(r'class="note" data-key="([^"]+)"', t):
        if not k.startswith(f"{pid}-"): errs.append(f"笔记的 data-key 要以 {pid}- 开头：{k}")

    # 精彩回顾
    rc = part("精彩回顾")
    if rc and '<p class="recall-line">' not in rc: errs.append("「精彩回顾」要有 <p class=\"recall-line\"><b>一句话：</b>…</p>")
    items_r = re.findall(r'<div class="item"><b>(.*?)</b><p>(.*?)</p><span class="sec">(§[^<]+)</span></div>', rc, flags=re.S)
    if rc and (not 4 <= len(items_r) <= 6 or len(items_r) != rc.count('<div class="item">')): errs.append(f"「精彩回顾」应有 4–6 张卡片，写法 <div class=\"item\"><b>标题</b><p>…</p><span class=\"sec\">§k</span></div>，现在认出 {len(items_r)} 张")
    for b_, p_, _ in items_r:
        if han(p_) > 100: errs.append(f"「精彩回顾」{b_}：{han(p_)} 个汉字，超过 100")

    for dp, lab in re.findall(r'<span class="at" data-p="([^"]+)">(§[^<]+)</span>', t): errs += cover(dp, lab, "标出处的 <span class=\"at\">")
    # 节号不能写到这一页以外（回声卡里那一次的章不算：它不标 §）
    for k in sorted(set(re.findall(r'class="(?:sec|at)"[^>]*>' + SEC_RE, t)) - set(want), key=int):
        errs.append(f"页面上标了 §{k}，这一页只有 {want}")

    # 嫌疑
    bare = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    txt = page_text(bare)
    for m in re.finditer(r"上一节|下一节|前面说过|前面讲过|前文|上文|下文|本章末尾|这一章末尾|章末|节末|开头那段|末尾那段", txt):
        sus.append(f"相对位置词「{m.group(0)}」：指路用 h2 的名字、§k 或原文 4–7 个词（书倒着读，「前面」「后面」尤其容易歧义）")
    for m in re.finditer(r"是一回事|是同一回事|同一件事|是同一个东西|等同于|就等于", txt):
        sus.append(f"等同词「{m.group(0)}」：书里真的说两件事相同吗？回原文看一眼")
    for m in re.finditer(r".{0,12}(?:第一次|头一回|头一次|首次|全书唯一|全书只|再也没|不再出现).{0,12}", txt.replace("人物卡只给这一页第一次出场", "")):
        sus.append(f"「第一次」类断言「{m.group(0).strip()}」：grep 之前读过的章（含谁的视角，看 SECS.tsv）和全书原文，报告里写依据")
    for h4 in re.findall(r"<h4>(.*?)</h4>|<div class=\"item\"><b>(.*?)</b>", t):
        s_ = plain(h4[0] or h4[1])
        if re.search(r"[，；].*[，；]|，(?:也|又|还|而|但)", s_): sus.append(f"卡片标题像两句并列：{s_}（一张卡一件事）")

    errs += check_images(t, path, min_photos=3, min_svgs=1, pattern=r"\.\./assets/img/\d\d[abc]?-[a-z0-9-]+\.jpg")
    c = counts(t)
    if ck and not 4 <= c["检查题"] <= 6: errs.append(f"理解检查应有 4–6 题，现在 {c['检查题']} 题")
    errs += check_markup(bare)
    total = sum(s[3] for s in secs)
    print(("✗" if errs else "✓"), path, f"词条 {len(ents)}（trap {c['trap']}） .zhv {len(zhvs)} 照片 {c['照片']} SVG {c['SVG']} 引用 {c['引用']} 检查题 {c['检查题']}",
          f"人和背景 {nblk}（人物卡 {len(cards)}） 伏笔 {len(clues)} 接上 {len(pays)} 回声 {len(echoes)} 删改 {len(cuts)} 回顾 {len(items_r)} 原文 {total} 词")
    for e in errs: print("    " + e)
    for e in sus: print("    ？" + e)
    bad += bool(errs)
sys.exit(1 if bad else 0)
