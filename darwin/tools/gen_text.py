#!/usr/bin/env python3
"""全文块生成：把一页的英中对照全文写进章节页的 <!-- TEXT:BEGIN --> … <!-- TEXT:END --> 之间（重跑覆盖，不手改那一段）。

用法（在 darwin/ 下或任何地方都行）：
  python3 -I tools/gen_text.py <页>…              生成并写进 chapters/<页>.html；顺手更新 assets/chapters.js 里这一页的 from、to、n、w、zw
  python3 -I tools/gen_text.py --all              页表里的每一页
  python3 -I tools/gen_text.py --en-only <页>     不读译文，只出英文
  python3 -I tools/gen_text.py --zh 文件 --out 文件 <页>    测试：用别处的译文、写到别处的页面文件（不动 chapters.js）
  python3 -I tools/gen_text.py --check <页>…      只核对页面里的全文块是不是最新的，不写
  python3 -I tools/gen_text.py --slice <页> <目录>    切出这一页的英文：<目录>/en-<页>.txt

输入：
  assets/chapters.js       页表
  source/text/NN.txt       英文，[页.段] 独占一行，「>> 」引文、信的抬头、清单（tools/extract.py 产出）
  text/heads.txt           某一段前面的说明
  source/text/omit.tsv     1887 年版删掉（删）、挪走（挪）的地方，整段或段内；没有这个文件就不标。「序」「改」两类不标
  source/text/cols.tsv     哪两段左右并排（第 12 页）
  text/zh/<页>.txt         中文译文，格式见 tools/TRANSLATE.md：[1.3] 独占一行；「// 英文开头几个词」把一段切成左右对齐的小块；
                           「>> 译文 —— 出处」是引文；末尾「## 注」之后一行一条 [^zN] 注文
                           段里只删一部分的，译文用 {删}……{/删}、{挪}……{/挪} 把对应的话包起来（整段删的不用标，脚本自己加标签）；
  text/marks/<页>.txt      路标：一行一条「节号 | 文字」，插在那一节前面；# 开头是注释

核对：节号、图、表、注一一对上，「// 」后面的英文在那一段里恰好出现一次、顺着往下。有问题全列出来、退出码 1，不写页面。
"""
import hashlib, html, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VERSION = "da1"                     # 改了输出格式就加一，旧页面的指纹随之过期
FILE = {n: f"{n:02}" for n in range(1, 19)}      # 页 → source/text/ 里的文件名
BEGIN, END = "<!-- TEXT:BEGIN", "<!-- TEXT:END -->"
SEC = re.compile(r"^\[(\d+\.\d+)\]$", re.M)
NID = r"z\d+"      # 注号：译者加的 z1 z2…
DO = '<a href="http://darwin-online.org.uk/" rel="noopener">Darwin Online</a>'
def pg(n): return f'<a href="https://www.gutenberg.org/ebooks/{n}" rel="noopener">Project Gutenberg 第 {n} 号</a>'
B1958 = f"取自 {DO} 上 <i>The Autobiography of Charles Darwin 1809–1882</i>（Nora Barlow 编，伦敦 Collins，1958 年）的转写"
B1887 = "取自 <i>The Life and Letters of Charles Darwin</i>（Francis Darwin 编，伦敦 John Murray，1887 年）第一卷，" + pg(2087)
MINE = "本站的改动：长段切开并编号。中文是本站新译。"
NOTED = "那一版的编者是达尔文的孙女，她写的序、注和附录有版权，没有收。"
def group(pid):
    """这一页的英文是谁写的：a 自传正文，m 结婚笔记，f 弗朗西斯，l 1858 年的信，e 艾玛的信。"""
    n = int(pid)
    return "a" if n <= 11 else "m" if n == 12 else "f" if n <= 16 else "l" if n == 17 else "e"
SRC = {   # 组 → (英文是什么, 底本)
    "a": ("英文是达尔文的原文，照手稿，没有删节", f"英文{B1958}，照手稿，1887 年删掉的都补回了；{NOTED}标着「1887 年删」「1887 年挪走」的地方，是拿它和 1887 年的删节本（{pg(2010)}）对出来的。"),
    "m": ("英文是达尔文 1838 年写给自己看的两张笔记，没写完整的句子照原样", f"英文是达尔文的手稿笔记（剑桥大学图书馆 CUL-DAR210.8.2），取自 {DO} 的转写；第一张纸（CUL-DAR210.8.1）的文字{B1958}；{NOTED}"),
    "f": ("英文是儿子弗朗西斯·达尔文的原文，1887 年出版，不是达尔文写的", f"英文{B1887}，第三章。"),
    "l": ("英文是 1858 年的信，登在 1887 年出版的《生平与书信》里", f"英文{B1887}，第十三章开头。"),
    "e": ("英文是妻子艾玛·达尔文的两封信，不是达尔文写的", f"英文{B1958}；{NOTED}"),
}
OM_KEY = ('<p class="ft-how om-key">1887 年儿子弗朗西斯出版这本自传时，删掉了一些话，另有一些挪到了别处。这一页把它们标了出来：'
          '<span class="om-tag">1887 年删</span>是当年没有印的，<span class="om-tag mv">1887 年挪走</span>是当年印在书里别的地方的。'
          '左边有一道竖线的，是整段；只有一两句的，字下面划了线。为什么删，见<a href="18.html">第 18 页</a>。</p>')
def how(pid, moved):
    return (f'<p class="ft-how">中文是本站的新译，{SRC[group(pid)][0]}。每段开头的 <b>{int(pid)}.3</b> 是本站编的段号（第 {int(pid)} 页第 3 段），点它得到这一段的链接。'
            '小号数字是注，点一下打开。标着「导读」的浅色窄条是本站加的路标，不是原文。</p>' + (OM_KEY if moved else ""))
def credit(pid):
    return f'<p class="ft-credit" id="ft-credit"><b>底本：</b>{SRC[group(pid)][1]}{MINE}</p>'


class Bad(Exception):
    pass


def rd(p):
    return open(p, encoding="utf-8").read()


def pages():
    js = rd(os.path.join(ROOT, "assets/chapters.js"))
    out = {}
    for m in re.finditer(r'\{ id: "(\w+)", book: (\d+), from: "([\d.]+)", to: "([\d.]+)"', js):
        out[m.group(1)] = (int(m.group(2)), m.group(3), m.group(4))
    return out


KIND = {"删": ("om-cut", "om-tag", "1887 年删"), "挪": ("om-moved", "om-tag mv", "1887 年挪走")}


def omits(secs):
    """{段号: [(类别, None 或 (起, 止, 词数))]}，照 source/text/omit.tsv 的「删」「挪」；没有这个文件返回 None。
    列：页、段号、类别、整段 / 段内、词数、起词、止词、说明。「序」（同一章里调了先后）、「改」（换了一两个词）不在页面上标。"""
    p = os.path.join(ROOT, "source/text/omit.tsv")
    if not os.path.exists(p): return None
    out = {}
    for i, l in enumerate(rd(p).splitlines()[1:], 2):
        c = [x.strip() for x in l.split("\t")]
        if len(c) < 2 or c[1] not in secs: continue
        if len(c) < 7 or c[2] not in ("删", "挪", "序", "改") or c[3] not in ("整段", "段内"): raise Bad(f"omit.tsv 第 {i} 行认不出：{l[:60]}")
        if c[2] in KIND: out.setdefault(c[1], []).append((c[2], None if c[3] == "整段" else (c[5], c[6], int(c[4]))))
    return out


def om_spans(sec, eng, rows):
    """段里只删一部分的：起止词 → [(起, 止, 类别)]，按位置排好。"""
    out = []
    rx = lambda k: re.compile(r"[\s_]+".join(re.escape(w) for w in k.replace("_", " ").split()))
    for kind, r in rows:
        if not r: continue
        a = rx(r[0]).search(eng)
        bs = [m for m in rx(r[1]).finditer(eng) if a and m.end() >= a.end()]
        b = min(bs, key=lambda m: abs(len(eng[a.start():m.end()].split()) - r[2]), default=None)      # 止词出现不止一次：按词数挑
        if not b: raise Bad(f"omit.tsv [{sec}]：在英文里找不到「{r[0]} …… {r[1]}」")
        out.append((a.start(), b.end(), kind))
    out.sort()
    if any(x[1] > y[0] for x, y in zip(out, out[1:])): raise Bad(f"omit.tsv [{sec}]：几处删改互相重叠")
    return out


def om_slice(eng, a, b, spans):
    """eng[a:b]，删掉、挪走的地方插上 {删}…{/删}；跨行、跨小块的在每一行里各自成对。"""
    ed = []
    for x, y, k in spans:
        x, y = max(x, a), min(y, b)
        for m in re.finditer(r"[^\n]+", eng[x:y]) if x < y else []:
            p, q = x + m.start(), x + m.end()
            if eng.startswith(">> ", p): p += 3
            while q > p and eng[q - 1].isspace(): q -= 1
            if p < q: ed += [(p, 1, "{%s}" % k), (q, 0, "{/%s}" % k)]
    s, at = "", a
    for p, _, t in sorted(ed): s += eng[at:p] + t; at = p
    return s + eng[at:b]


def om_html(s):
    for k, (cls, tag, lab) in KIND.items():
        s = s.replace("{%s}" % k, f'<span class="{cls}"><span class="{tag}">{lab}</span>').replace("{/%s}" % k, "</span>")
    return s


def order(book):
    if not os.path.exists(os.path.join(ROOT, "source/text/index.tsv")): raise Bad("还没有 source/text/index.tsv（先跑 tools/extract.py）")
    rows = [l.split("\t") for l in rd(os.path.join(ROOT, "source/text/index.tsv")).splitlines()[1:]]
    return [r[1] for r in rows if r[0].isdigit() and int(r[0]) == book]


def page_secs(pid):
    pg = pages()
    if pid not in pg:
        raise Bad(f"assets/chapters.js 的 DA_PAGES 里没有页 {pid}")
    book = pg[pid][0]
    o = order(book)      # 一页就是 source/text/ 里的一个文件，整份都要；页表里的 from、to 由 update_js 填
    if not o: raise Bad(f"source/text/index.tsv 里没有第 {book} 页")
    return book, o


def lamb(book, secs):
    """{节号: 英文原始文字}。"""
    t = rd(os.path.join(ROOT, f"source/text/{FILE[book]}.txt"))
    ms = list(SEC.finditer(t))
    out = {m.group(1): t[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(t)].strip()
           for i, m in enumerate(ms) if m.group(1) in secs}
    miss = [s for s in secs if s not in out]
    if miss: raise Bad(f"英文里找不到这些节：{' '.join(miss)}")
    return out


def lamb_notes(book, secs):
    return {}


def folds(secs):
    """{段号: 说明}：默认折起来的段。text/folds.txt 一行一条「段号 | 说明」。样式靠 details.fold 后面的兄弟选择器。"""
    p, out = os.path.join(ROOT, "text/folds.txt"), {}
    for l in (rd(p).splitlines() if os.path.exists(p) else []):
        if not l.strip() or l.startswith("#"): continue
        k, t = [x.strip() for x in l.split("|", 1)]
        if k in secs: out[k] = t
    return out


def cuts(secs):
    """{段号: 说明}：某一段前面的说明。text/heads.txt 一行一条「段号 | 说明」。"""
    out = {}
    for l in rd(os.path.join(ROOT, "text/heads.txt")).splitlines():
        if not l.strip() or l.startswith("#"): continue
        k, t = [x.strip() for x in l.split("|", 1)]
        if k in secs: out[k] = t
    return out


def zh_path(pid):
    return os.path.join(ROOT, f"text/zh/{pid}.txt")


def marks_path(pid):
    return os.path.join(ROOT, f"text/marks/{pid}.txt")


def fingerprint(pid, zh_file=None, en_only=False):
    book, secs = page_secs(pid)
    en = lamb(book, secs)
    zf = zh_file or zh_path(pid)
    zh = "" if en_only or not os.path.exists(zf) else rd(zf)
    mk = rd(marks_path(pid)) if os.path.exists(marks_path(pid)) else ""
    raw = "\x00".join([VERSION, pid, "".join(en[s] for s in secs), "\n".join(cuts(secs).values()), zh, mk, repr(sorted((omits(secs) or {}).items()))])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]


def esc(s):
    return html.escape(s, quote=False)


def parse_zh(text, secs, en_text, en_notes):
    """返回 ({节号: [行]}, {注号: 注文}, [注号按出现顺序])；问题收进列表，一起报。"""
    errs = []
    body, _, notes_part = text.partition("\n## 注")
    notes_part = notes_part.split("\n", 1)[1] if "\n" in notes_part else ""   # 去掉「## 注」那一行剩下的部分
    lines, cur, got = {}, None, []
    for i, l in enumerate(body.splitlines(), 1):
        m = re.fullmatch(r"\s*\[(\d+\.\d+)\]\s*", l)
        if m:
            cur = m.group(1)
            if cur in lines:
                errs.append(f"第 {i} 行：节标记 [{cur}] 重复")
            got.append(cur)
            lines[cur] = []
        elif cur is None:
            if l.strip():
                errs.append(f"第 {i} 行：第一个节标记之前有文字：{l[:30]}")
        else:
            lines[cur].append(l.rstrip())
    if got != secs:
        extra = [s for s in got if s not in secs]
        miss = [s for s in secs if s not in got]
        if extra: errs.append(f"多出来的节标记（不在这一页 {secs[0]}–{secs[-1]} 里）：{' '.join(extra)}")
        if miss: errs.append(f"缺少的节标记：{' '.join(miss)}")
        if not extra and not miss: errs.append("节标记的顺序和底本不一样：" + " ".join(got))
    for s in got:
        if not any(x.strip() for x in lines.get(s, [])):
            errs.append(f"[{s}] 是空节")
    notes = {}
    for l in notes_part.splitlines():
        if not l.strip():
            continue
        m = re.fullmatch(r"\[\^(" + NID + r")\]\s+(.+)", l.strip())
        if not m:
            errs.append(f"「## 注」里认不出的行（应为 [^n] 注文 或 [^zN] 注文）：{l[:30]}")
            continue
        if m.group(1) in notes:
            errs.append(f"注 [^{m.group(1)}] 有两条")
        notes[m.group(1)] = m.group(2).strip()
    refs = []
    for s in got:
        for r in re.findall(r"\[\^([^\]]*)\]", "\n".join(lines.get(s, []))):
            if not re.fullmatch(NID, r):
                errs.append(f"[{s}] 里认不出的注记号 [^{r}]")
            elif r in refs:
                errs.append(f"注记号 [^{r}] 在正文里出现了不止一次")
            else:
                refs.append(r)
    for r in refs:
        if r not in notes: errs.append(f"正文里有 [^{r}]，「## 注」里没有这一条")
    for r in notes:
        if r not in refs: errs.append(f"「## 注」里有 [^{r}]，正文里没有这个记号")
    for r in refs:
        if r[0] != "z" and (r not in en_notes or f"[^{r}]" not in en_text):
            errs.append(f"[^{r}] 不是这一页英文里的注（自己加的注编号用 [^z1] [^z2]…）")
    for s in got:
        for l in lines.get(s, []):
            if '"' in l:
                errs.append(f"[{s}] 里有英文直引号 \"，引号用 “ ” 和 ‘ ’：{l[:30]}")
                break
    for s in got:
        z = "\n".join(l for l in lines[s] if not l.startswith("//"))
        if z.count("“") != z.count("”"): errs.append(f"[{s}] 引号不成对（“ {z.count('“')} 个，” {z.count('”')} 个）")
        t = re.findall(r"\{(/?)([删挪])\}", z)
        if any(x[0] != ("/" if i % 2 else "") or x[1] != t[i - i % 2][1] for i, x in enumerate(t)) or len(t) % 2:
            errs.append(f"[{s}] {{删}}……{{/删}}、{{挪}}……{{/挪}} 要成对，不套着写")
        if any(l.count("{删}") != l.count("{/删}") or l.count("{挪}") != l.count("{/挪}") for l in z.splitlines()): errs.append(f"[{s}] {{删}} 跨了行：每一行里各自成对")
        if re.search(r"[\[\]](?!\^)", re.sub(r"\[\^\w+\]", "", z)): errs.append(f"[{s}] 当场的动作用〔 〕，不用方括号")
    return lines, notes, refs, errs


def fn_btn(num):
    return f'<button type="button" class="fn" aria-expanded="false" aria-controls="n{num}">{num}</button>'


def tidy(s, nmap, en=False):
    s = esc(s.strip())
    s = re.sub(r"\[\^(\w+)\]", lambda m: fn_btn(nmap[m.group(1)]) if m.group(1) in nmap else "", s)
    if en:
        s = re.sub(r"(?<!\w)_([^_]+)_", r"<i>\1</i>", s)
        return om_html(re.sub(r"\[([^\]]+)\]", r'<span class="act">[\1]</span>', s))
    return om_html(re.sub(r"〔([^〕]+)〕", r'<span class="act">〔\1〕</span>', s))


def table(rows, nmap, en=False):
    cells = [[tidy(c, nmap, en) for c in r[2:].split("|")] for r in rows]
    return ('<div class="tw"><table class="ot"><thead><tr>' + "".join(f"<th>{c}</th>" for c in cells[0]) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in cells[1:]) + "</tbody></table></div>")


def chunks(sec, zlines, raw, errs, rows=()):
    """一节 → [(中文行, 英文文字, [(图号, 图注)])]：按中文里的「// 英文开头」切。"""
    eng = re.sub(r"^(\{fig \d+\}|\|\|.*)$", "", raw, flags=re.M).strip()
    out, pos, starts, spans = [([], [])], 0, [0], om_spans(sec, eng, rows)
    for l in zlines:
        if l.startswith("//"):
            k = l[2:].strip()
            if not out[-1][0]: errs.append(f"[{sec}]「// {k}」前面没有中文"); continue
            if eng.count(k) != 1: errs.append(f"[{sec}]「// {k}」在英文这一段里出现 {eng.count(k)} 次，要恰好 1 次"); continue
            i = eng.index(k)
            if i <= pos: errs.append(f"[{sec}]「// {k}」的位置没有往后走"); continue
            if eng[max(0, i - 3):i] == ">> ": i -= 3
            pos = i; starts.append(i); out.append(([], [])); continue
        m = re.fullmatch(r"\{fig (\d+)\}\s*(.*)", l.strip())
        if m:
            if not m.group(2): errs.append(f"[{sec}] 图 {m.group(1)} 没有图注")
            out[-1][1].append((m.group(1), m.group(2)))
        elif l.strip() or out[-1][0]: out[-1][0].append(l)
    ends = starts[1:] + [len(eng)]
    return [(z, om_slice(eng, a, b, spans).strip(), f) for (z, f), a, b in zip(out, starts, ends)]


def render_zh(lines, nmap, col=False):
    out, tab, gap = [], [], False
    def flush():
        if tab: out.append(table(tab, nmap)); tab.clear()
    for l in lines:
        if l.startswith("||"): tab.append(l); continue
        flush()
        if l.startswith(">>"): out.append(column(l, nmap) if col else verse(l, nmap)); gap = False; continue
        if not l.strip(): gap = True; continue
        out.append(f'<p{" class=pb" if gap and out else ""}>{tidy(l, nmap)}</p>'.replace("class=pb", 'class="pb"')); gap = False
    flush()
    return "\n".join(out)


def pairs(secs):
    """{段号: 左 / 右}：source/text/cols.tsv 里左右并排的段（第 12 页）。"""
    p = os.path.join(ROOT, "source/text/cols.tsv")
    rows = [l.split("\t") for l in rd(p).splitlines()[1:]] if os.path.exists(p) else []
    return {r[1]: r[2] for r in rows if len(r) > 2 and r[1] in secs}


def column(l, nmap, en=False):
    """左右两栏里的「>> 栏名 / 一条 / 一条」：第一行当栏名，后面一条一段。"""
    a = [tidy(x, nmap, en) for x in l[2:].strip().split(" / ") if x.strip()]
    return f'<p class="col-t">{a[0]}</p>' + "".join(f"<p>{x}</p>" for x in a[1:])


def verse(l, nmap, en=False):
    """「>> 诗文 / 第二行 —— 出处」→ blockquote；英文那一边没有出处（在下面的英译里）。"""
    b, _, src = l[2:].strip().partition(" —— ") if not en else (l[2:].strip(), "", "")
    b = "<br>".join(tidy(x, nmap, en) for x in b.split(" / "))
    return f'<blockquote class="vs"><p>{b}</p>' + (f"<cite>{tidy(src, nmap)}</cite>" if src else "") + "</blockquote>"


def render_en(text, nmap, col=False):
    out = []
    for l in text.splitlines():
        if l.startswith(">> "): out.append(column(l, nmap, True) if col else verse(l, nmap, True))
        elif l.startswith((">= ", ">n ")):
            x = l[3:].strip(); x = x[1:-1] if x.startswith("[") and x.endswith("]") else x
            out.append(f'<p class="{"vt" if l[1] == "=" else "hz"}">{"" if l[1] == "=" else ""}{"<br>".join(tidy(y, nmap, True) for y in x.split(" / "))}</p>')
        elif l.strip(): out.append(f"<p>{tidy(l, nmap, True)}</p>")
    return "\n".join(out)


def figure(n, cap):
    b = open(os.path.join(ROOT, f"assets/img/fig{int(n):02}.png"), "rb").read(24)   # PNG 头里的宽高：懒加载时先占住地方，跳段号才准
    w, h = int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    return (f'<figure class="ofig" id="fig{n}"><img src="../assets/img/fig{int(n):02}.png" alt="{html.escape(cap)}" loading="lazy" width="{w}" height="{h}">'
            f'<figcaption><b>图 {n}</b>{esc(cap)}</figcaption></figure>')


def build(pid, zh_file=None, en_only=False):
    """返回 (HTML 块, 统计)；有问题抛 Bad。"""
    book, secs = page_secs(pid)
    en = lamb(book, secs)
    en_notes = lamb_notes(book, secs)
    zf = zh_file or zh_path(pid)
    have_zh = not en_only and os.path.exists(zf)
    zl, notes, refs, errs = ({}, {}, [], [])
    if have_zh:
        zl, notes, refs, errs = parse_zh(rd(zf), secs, " ".join(en.values()), en_notes)
    marks = {}
    if os.path.exists(marks_path(pid)):
        for i, l in enumerate(rd(marks_path(pid)).splitlines(), 1):
            if not l.strip() or l.lstrip().startswith("#"):
                continue
            m = re.fullmatch(r"\s*(\d+\.\d+)\s*\|\s*(.+?)\s*", l)
            if not m:
                errs.append(f"text/marks/{pid}.txt 第 {i} 行：应为「节号 | 文字」"); continue
            if m.group(1) not in secs:
                errs.append(f"text/marks/{pid}.txt 第 {i} 行：{m.group(1)} 不在这一页 {secs[0]}–{secs[-1]} 里"); continue
            marks.setdefault(m.group(1), []).append(m.group(2))
    cks, om = {}, omits(secs)
    for s in secs:
        rows = (om or {}).get(s, [])
        want = re.findall(r"^\{fig (\d+)\}$", en[s], re.M)
        nt = len(re.findall(r"^\|\|", en[s], re.M))
        if not have_zh or s not in zl:
            cks[s] = chunks(s, [], en[s], errs, rows); continue
        cks[s] = chunks(s, zl[s], en[s], errs, rows)
        if om is not None:
            need = [k for _, _, k in om_spans(s, en[s], rows)]
            have = re.findall(r"\{([删挪])\}", "\n".join(l for l in zl[s] if not l.startswith("//")))
            if [k for i, k in enumerate(have) if not i or have[i - 1] != k] != [k for i, k in enumerate(need) if not i or need[i - 1] != k]:
                errs.append(f"[{s}] 1887 年版在这一段里动过 {len(need)} 处（{'、'.join(need) or '没有'}，见 omit.tsv），译文里标了 {len(have)} 处：用 {{删}}……{{/删}}、{{挪}}……{{/挪}} 包起对应的话")
        got = [n for c in cks[s] for n, _ in c[2]]
        if got != want: errs.append(f"[{s}] 图应为 {want or '没有'}，译文里是 {got or '没有'}（写成一行「{{fig n}} 图注」）")
        k = sum(l.startswith("||") for l in zl[s])
        if k != nt: errs.append(f"[{s}] 表格 {nt} 行，译文里 {k} 行（每行「|| 」开头）")
        a, b = (sum(l.startswith(">> ") for l in x) for x in (en[s].splitlines(), zl[s]))
        if a != b: errs.append(f"[{s}] 引文英文有 {a} 处，译文里「>> 」有 {b} 处")
    if errs:
        raise Bad("\n".join(errs))
    nmap = {r: str(i) for i, r in enumerate(refs, 1)}
    en_map = {r: n for r, n in nmap.items() if r[0] != "z"}
    where = {}   # 注号 → 它的注文放在哪一节下面（中文记号所在的节）
    for s in secs:
        for r in re.findall(r"\[\^(" + NID + r")\]", "\n".join(zl.get(s, []))):
            where[r] = s
    zw = 0
    out = [f'{BEGIN}（tools/gen_text.py 生成，不要手改：改译文改 text/zh/{pid}.txt，改路标改 text/marks/{pid}.txt，然后重跑） -->',
           f'<article class="fulltext" id="text" data-page="{pid}" data-from="{secs[0]}" data-to="{secs[-1]}" data-zh="{1 if have_zh else 0}" data-src="{fingerprint(pid, zh_file, en_only)}">',
           '<div class="ft-bar"></div>', how(pid, any((om or {}).values()))]
    if not have_zh:
        out.append('<p class="ft-wait">这一段的中文译文还在译，先放英文。</p>')
    ct, fd, pr = cuts(secs), folds(secs), pairs(secs)
    for s in secs:
        if s in ct: out.append(f'<p class="cut">{esc(ct[s])}</p>')
        for mk in marks.get(s, []):
            out.append(f'<aside class="mark" role="note"><span class="mark-tag">导读</span>{esc(mk)}</aside>')
        if pr.get(s) == "左": out.append('<div class="pair">')
        wh = next((KIND[k] for k, r in (om or {}).get(s, []) if not r), None)      # 整段删、整段挪
        out.append(f'<section class="st{" " + wh[0] if wh else ""}" id="s{s}"><a class="st-n" href="#s{s}">{s}</a>' + (f'<p class="om-line"><span class="{wh[1]}">{wh[2]}</span></p>' if wh else ""))
        if s in fd: out.append(f'<details class="fold"><summary>{esc(fd[s])}</summary></details>')
        for k, (zz, ee, figs) in enumerate(cks[s]):
            if have_zh:
                z = render_zh(zz, nmap, s in pr)
                zw += len(re.findall(r"[一-鿿]", re.sub(r"<[^>]+>", "", re.sub(r'<span class="om-tag[^>]*>[^<]*</span>', "", z))))
                out.append(f'<div class="zh" lang="zh-CN">\n{z}\n</div>')
            tab = [l for l in en[s].splitlines() if l.startswith("||")] if k == len(cks[s]) - 1 else []
            out.append(f'<div class="en" lang="en">\n{render_en(ee, en_map, s in pr)}\n</div>')
            out += [figure(n, c) for n, c in figs]
        ns = [r for r in refs if where.get(r) == s]
        if ns:
            out.append('<div class="st-notes">' + "".join(
                f'<p class="fn-t" id="n{nmap[r]}" hidden><b>{nmap[r]}</b>{esc(notes[r])}</p>' for r in ns) + "</div>")
        out.append("</section>" + ("</div>" if pr.get(s) == "右" else ""))
    if "end " + secs[-1] in ct: out.append(f'<p class="cut">〔{esc(ct["end " + secs[-1]])}〕</p>')
    out += [credit(pid), "</article>", END]
    w = sum(len(re.sub(r"\[[^\]]*\]|^>[=n].*$|>>|—|/", " ", en[s], flags=re.M).split()) for s in secs)
    return "\n".join(out), {"n": len(secs), "w": w, "zw": zw, "notes": len(refs), "marks": sum(map(len, marks.values())), "zh": have_zh, "from": secs[0], "to": secs[-1], "om": sum(map(len, (om or {}).values()))}


def write_page(path, block):
    t = rd(path)
    i, j = t.find(BEGIN), t.find(END)
    if i < 0 or j < i:
        raise Bad(f"{os.path.relpath(path, ROOT)} 里没有一对 {BEGIN} -->…{END} 标记")
    new = t[:i] + block + t[j + len(END):]
    if new != t:
        open(path, "w", encoding="utf-8").write(new)


def page_block(t):
    i, j = t.find(BEGIN), t.find(END)
    return t[i:j + len(END)] if 0 <= i < j else None


def update_js(pid, st):
    p = os.path.join(ROOT, "assets/chapters.js")
    s = rd(p)
    s2, k = re.subn(r'(\{ id: "%s", book: \d+, )from: "[\d.]+", to: "[\d.]+", n: \d+, w: \d+, zw: \d+' % re.escape(pid),
                    lambda m: f'{m.group(1)}from: "{st["from"]}", to: "{st["to"]}", n: {st["n"]}, w: {st["w"]}, zw: {st["zw"]}', s)
    if k != 1:
        raise Bad(f"chapters.js 里页 {pid} 那一行的格式认不出（要有 n: …, w: …, zw: …）")
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2)


def main():
    a = sys.argv[1:]
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    def flag(name):
        if name in a:
            a.remove(name); return True
        return False
    zh_file, out_file = opt("--zh"), opt("--out")
    en_only, check, all_ = flag("--en-only"), flag("--check"), flag("--all")
    if "--slice" in a:
        i = a.index("--slice"); pid, d = a[i + 1], a[i + 2]
        try: book, secs = page_secs(pid); en = lamb(book, secs)
        except Bad as e: print("✗ " + str(e)); return 1
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"en-{pid}.txt"), "w", encoding="utf-8") as f:
            f.write("\n\n".join(f"[{s}]\n{en[s].strip()}" for s in secs) + "\n")
        om = omits(secs) or {}
        with open(os.path.join(d, f"omit-{pid}.txt"), "w", encoding="utf-8") as f:
            f.write("1887 年版删掉、挪走的地方（段号 类别 范围）\n" + ("".join(f"{s}\t{k}\t{'整段' if not r else r[0] + ' …… ' + r[1]}\n" for s in secs for k, r in om.get(s, [])) or "这一页没有\n"))
        return 0
    ids = list(pages()) if all_ else a
    if not ids:
        print(__doc__); return 1
    bad, msgs = 0, []
    for pid in ids:
        try:
            if check:
                path = os.path.join(ROOT, f"chapters/{pid}.html")
                blk = page_block(rd(path)) if os.path.exists(path) else None
                m = re.search(r'data-src="(\w+)"', blk or "")
                ok = m and m.group(1) == fingerprint(pid)
                if not ok: bad += 1; msgs.append(f"{pid} 全文块过期或没有，重跑 python3 -I tools/gen_text.py {pid}")
                else: msgs.append(f"{pid} ✓")
                continue
            block, st = build(pid, zh_file, en_only)
            path = out_file or os.path.join(ROOT, f"chapters/{pid}.html")
            write_page(path, block)
            if not out_file:
                update_js(pid, st)
            msgs.append(f"{pid} {st['n']} 节" + (f"，中文 {st['zw']} 字，注 {st['notes']} 条" if st["zh"] else "，只有英文（还没有 text/zh/%s.txt）" % pid if not en_only else "，只有英文（--en-only）")
                        + (f"，路标 {st['marks']} 条" if st["marks"] else "") + (f"，1887 年删改 {st['om']} 处" if st["om"] else ""))
        except Bad as e:
            bad += 1
            print(f"✗ {pid}\n    " + str(e).replace("\n", "\n    "))
    if not bad:
        print("✓ 全文块 " + "；".join(msgs))
    elif check:
        print("✗ " + "；".join(msgs))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
