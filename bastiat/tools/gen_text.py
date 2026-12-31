#!/usr/bin/env python3
"""全文块生成：把一页的英中对照全文写进章节页的 <!-- TEXT:BEGIN --> … <!-- TEXT:END --> 之间（重跑覆盖，不手改那一段）。

用法（在 bastiat/ 下或任何地方都行）：
  python3 -I tools/gen_text.py <页>…              生成并写进 chapters/<页>.html；顺手更新 assets/chapters.js 里这一页的 from、to、n、w、zw
  python3 -I tools/gen_text.py --all              页表里的每一页
  python3 -I tools/gen_text.py --en-only <页>     不读译文，只出英文
  python3 -I tools/gen_text.py --zh 文件 --out 文件 <页>    测试：用别处的译文、写到别处的页面文件（不动 chapters.js）
  python3 -I tools/gen_text.py --check <页>…      只核对页面里的全文块是不是最新的，不写
  python3 -I tools/gen_text.py --slice <页> <目录>    切出这一页的英文、法文、原注：<目录>/en-<页>.txt、fr-<页>.txt、notes-<页>.txt

输入：
  assets/chapters.js       页表
  source/text/NN.txt       英文，[页.段] 独占一行，「>> 」是标题、抬头（tools/extract.py 产出）
  source/fr/NN.txt         法文，段号一样；只给译者和审读看，不上页面
  text/heads.txt           某一段前面的小标题
  text/zh/<页>.txt         中文译文，格式见 tools/TRANSLATE.md：[1.3] 独占一行；「// 英文开头几个词」把一段切成左右对齐的小块；
                           「>> 译文 —— 出处」是标题、抬头、引的诗；末尾「## 注」之后一行一条 [^zN] 注文
  text/marks/<页>.txt      路标：一行一条「段号 | 文字」，插在那一段前面；「段号 | 反话：文字」样子不一样；# 开头是注释

核对：段号、注一一对上，「// 」后面的英文在那一段里恰好出现一次、顺着往下。有问题全列出来、退出码 1，不写页面。
"""
import hashlib, html, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VERSION = "ba1"                     # 改了输出格式就加一，旧页面的指纹随之过期
FILE = {n: f"{n:02}" for n in range(1, 21)}      # 页 → source/text/ 里的文件名
BEGIN, END = "<!-- TEXT:BEGIN", "<!-- TEXT:END -->"
SEC = re.compile(r"^\[(\d+\.\d+)\]$", re.M)
NID = r"z\d+"      # 注号：译者加的 z1 z2…
def pg(n): return f'<a href="https://www.gutenberg.org/ebooks/{n}" rel="noopener">Project Gutenberg 第 {n} 号</a>'
SRC15962 = (f"英文取自 <i>Essays on Political Economy</i>（纽约 G. P. Putnam &amp; Sons，1874 年第三版，英译者没有署名），{pg(15962)}；"
            "漏排的一页和几处错字，照同一译本的伦敦第四版补正。")
SRC44145 = f"英文取自 <i>Economic Sophisms</i>（Patrick James Stirling 译，爱丁堡 Oliver and Boyd，1873 年），{pg(44145)}。"
def fr(vol, n): return f"译文逐段对过法文原文：Paillottet 编《巴斯夏全集》第 {vol} 卷，{pg(n)}。"
MINE = "长段切开、短段并在一起，编号是本站加的。英译者和法文版编者的注没有收。中文是本站新译。"
def group(pid):
    """这一页是哪一篇：V 看得见的与看不见的，P 请愿书，E 国家，L 法律，M 什么是货币，C 资本与利息。"""
    n = int(pid)
    return "V" if n <= 8 else "P" if n == 9 else "E" if n == 10 else "L" if n <= 14 else "M" if n <= 17 else "C"
SRC = {"V": SRC15962 + fr(5, 46626), "P": SRC44145 + fr(4, 46625), "E": SRC15962 + fr(4, 46625), "L": SRC15962 + fr(4, 46625), "M": SRC15962 + fr(5, 46626), "C": SRC15962 + fr(5, 46626)}
def how(pid):
    return (f'<p class="ft-how">巴斯夏用法文写。旁边的英文是十九世纪的英译，中文是本站新译：从英译译出，再逐段对过法文；英译和法文对不上的地方照法文译，并加注说明。'
            f'每段开头的 <b>{int(pid)}.3</b> 是本站编的段号（第 {int(pid)} 页第 3 段），点它得到这一段的链接。'
            '小号数字是注，点一下打开。标着「导读」的浅色窄条是本站加的路标，标着「反话」的提醒你下面别当真话读，都不是原文。</p>')
def credit(pid):
    return f'<p class="ft-credit" id="ft-credit"><b>底本：</b>{SRC[group(pid)]}{MINE}</p>'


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


def order(book):
    if not os.path.exists(os.path.join(ROOT, "source/text/index.tsv")): raise Bad("还没有 source/text/index.tsv（先跑 tools/extract.py）")
    rows = [l.split("\t") for l in rd(os.path.join(ROOT, "source/text/index.tsv")).splitlines()[1:]]
    return [r[1] for r in rows if r[0].isdigit() and int(r[0]) == book]


def page_secs(pid):
    pg = pages()
    if pid not in pg:
        raise Bad(f"assets/chapters.js 的 BA_PAGES 里没有页 {pid}")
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


def cuts(secs):
    """{段号: 小标题}：某一段前面的小标题。text/heads.txt 一行一条「段号 | 小标题」。"""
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
    raw = "\x00".join([VERSION, pid, "".join(en[s] for s in secs), "\n".join(cuts(secs).values()), zh, mk])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]


def esc(s):
    return html.escape(s, quote=False)


def parse_zh(text, secs):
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
                errs.append(f"第 {i} 行：段标记 [{cur}] 重复")
            got.append(cur)
            lines[cur] = []
        elif cur is None:
            if l.strip():
                errs.append(f"第 {i} 行：第一个段标记之前有文字：{l[:30]}")
        else:
            lines[cur].append(l.rstrip())
    if got != secs:
        extra = [s for s in got if s not in secs]
        miss = [s for s in secs if s not in got]
        if extra: errs.append(f"多出来的段标记（不在这一页 {secs[0]}–{secs[-1]} 里）：{' '.join(extra)}")
        if miss: errs.append(f"缺少的段标记：{' '.join(miss)}")
        if not extra and not miss: errs.append("段标记的顺序和底本不一样：" + " ".join(got))
    for s in got:
        if not any(x.strip() for x in lines.get(s, [])):
            errs.append(f"[{s}] 是空段")
    notes = {}
    for l in notes_part.splitlines():
        if not l.strip():
            continue
        m = re.fullmatch(r"\[\^(" + NID + r")\]\s+(.+)", l.strip())
        if not m:
            errs.append(f"「## 注」里认不出的行（应为 [^zN] 注文）：{l[:30]}")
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
    for s in got:
        for l in lines.get(s, []):
            if '"' in l:
                errs.append(f"[{s}] 里有英文直引号 \"，引号用 “ ” 和 ‘ ’：{l[:30]}")
                break
    for s in got:
        z = "\n".join(l for l in lines[s] if not l.startswith("//"))
        if z.count("“") != z.count("”"): errs.append(f"[{s}] 引号不成对（“ {z.count('“')} 个，” {z.count('”')} 个）")
        if re.search(r"[\[\]](?!\^)", re.sub(r"\[\^\w+\]", "", z)): errs.append(f"[{s}] 正文里不用方括号，译者补的字也不用")
    return lines, notes, refs, errs


def fn_btn(num):
    return f'<button type="button" class="fn" aria-expanded="false" aria-controls="n{num}">{num}</button>'


def tidy(s, nmap, en=False):
    s = esc(s.strip())
    s = re.sub(r"\[\^(\w+)\]", lambda m: fn_btn(nmap[m.group(1)]) if m.group(1) in nmap else "", s)
    return re.sub(r"(?<!\w)_([^_]+)_", r"<i>\1</i>", s) if en else s


def chunks(sec, zlines, raw, errs):
    """一段 → [(中文行, 英文文字)]：按中文里的「// 英文开头」切。"""
    eng = raw.strip()
    out, pos, starts = [[]], 0, [0]
    for l in zlines:
        if l.startswith("//"):
            k = l[2:].strip()
            if not out[-1]: errs.append(f"[{sec}]「// {k}」前面没有中文"); continue
            if eng.count(k) != 1: errs.append(f"[{sec}]「// {k}」在英文这一段里出现 {eng.count(k)} 次，要恰好 1 次"); continue
            i = eng.index(k)
            if i <= pos: errs.append(f"[{sec}]「// {k}」的位置没有往后走"); continue
            if eng[max(0, i - 3):i] == ">> ": i -= 3
            pos = i; starts.append(i); out.append([]); continue
        if l.strip() or out[-1]: out[-1].append(l)
    if len(out) > 1 and not out[-1]: errs.append(f"[{sec}] 最后一个「// 」后面没有中文")
    return [(z, eng[a:b].strip()) for z, a, b in zip(out, starts, starts[1:] + [len(eng)])]


def verse(l, nmap, en=False):
    """「>> 一行 / 第二行 —— 出处」→ blockquote；英文那一边不写出处。"""
    b, _, src = l[2:].strip().partition(" —— ") if not en else (l[2:].strip(), "", "")
    b = "<br>".join(tidy(x, nmap, en) for x in b.split(" / "))
    return f'<blockquote class="vs"><p>{b}</p>' + (f"<cite>{tidy(src, nmap)}</cite>" if src else "") + "</blockquote>"


def render_zh(lines, nmap):
    """每行一个自然段；空一行（英文那边的一段）前面多留一点空。"""
    out, gap = [], False
    for l in lines:
        if not l.strip(): gap = True; continue
        if l.startswith(">>"): out.append(verse(l, nmap))
        else: out.append(f'<p{' class="pb"' if gap and out else ""}>{tidy(l, nmap)}</p>')
        gap = False
    return "\n".join(out)


def render_en(text):
    return "\n".join(verse(l, {}, True) if l.startswith(">> ") else f"<p>{tidy(l, {}, True)}</p>" for l in text.splitlines() if l.strip())


def build(pid, zh_file=None, en_only=False):
    """返回 (HTML 块, 统计)；有问题抛 Bad。"""
    book, secs = page_secs(pid)
    en = lamb(book, secs)
    zf = zh_file or zh_path(pid)
    have_zh = not en_only and os.path.exists(zf)
    zl, notes, refs, errs = ({}, {}, [], [])
    if have_zh:
        zl, notes, refs, errs = parse_zh(rd(zf), secs)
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
    cks = {}
    for s in secs:
        cks[s] = chunks(s, zl.get(s, []), en[s], errs)
        if not have_zh or s not in zl: continue
        a, b = (sum(l.startswith(">> ") for l in x) for x in (en[s].splitlines(), zl[s]))
        if a != b: errs.append(f"[{s}] 标题、抬头这类「>> 」英文有 {a} 处，译文里有 {b} 处")
    if errs:
        raise Bad("\n".join(errs))
    nmap = {r: str(i) for i, r in enumerate(refs, 1)}
    where = {}   # 注号 → 它的注文放在哪一节下面（中文记号所在的节）
    for s in secs:
        for r in re.findall(r"\[\^(" + NID + r")\]", "\n".join(zl.get(s, []))):
            where[r] = s
    zw = 0
    out = [f'{BEGIN}（tools/gen_text.py 生成，不要手改：改译文改 text/zh/{pid}.txt，改路标改 text/marks/{pid}.txt，然后重跑） -->',
           f'<article class="fulltext" id="text" data-page="{pid}" data-from="{secs[0]}" data-to="{secs[-1]}" data-zh="{1 if have_zh else 0}" data-src="{fingerprint(pid, zh_file, en_only)}">',
           '<div class="ft-bar"></div>', how(pid)]
    if not have_zh:
        out.append('<p class="ft-wait">这一段的中文译文还在译，先放英文。</p>')
    ct = cuts(secs)
    for s in secs:
        if s in ct: out.append(f'<p class="cut">{esc(ct[s])}</p>')
        for mk in marks.get(s, []):
            irony = mk.startswith("反话：")
            out.append(f'<aside class="mark{" irony" if irony else ""}" role="note"><span class="mark-tag">{"反话" if irony else "导读"}</span>{esc(mk[3:] if irony else mk)}</aside>')
        out.append(f'<section class="st" id="s{s}"><a class="st-n" href="#s{s}">{s}</a>')
        for zz, ee in cks[s]:
            if have_zh:
                z = render_zh(zz, nmap)
                zw += len(re.findall(r"[一-鿿]", re.sub(r"<[^>]+>", "", z)))
                out.append(f'<div class="zh" lang="zh-CN">\n{z}\n</div>')
            out.append(f'<div class="en" lang="en">\n{render_en(ee)}\n</div>')
        ns = [r for r in refs if where.get(r) == s]
        if ns:
            out.append('<div class="st-notes">' + "".join(
                f'<p class="fn-t" id="n{nmap[r]}" hidden><b>{nmap[r]}</b>{esc(notes[r])}</p>' for r in ns) + "</div>")
        out.append("</section>")
    out += [credit(pid), "</article>", END]
    w = sum(len(re.sub(r">>|—|/", " ", en[s]).split()) for s in secs)
    return "\n".join(out), {"n": len(secs), "w": w, "zw": zw, "notes": len(refs), "marks": sum(map(len, marks.values())), "zh": have_zh, "from": secs[0], "to": secs[-1]}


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
        for k in ("fr", "notes"):
            src = os.path.join(ROOT, f"source/fr/{pid}.txt" if k == "fr" else f"source/text/notes-{pid}.txt")
            with open(os.path.join(d, f"{k}-{pid}.txt"), "w", encoding="utf-8") as f: f.write(rd(src) or "这一页没有巴斯夏自己的脚注\n")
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
            msgs.append(f"{pid} {st['n']} 段" + (f"，中文 {st['zw']} 字，注 {st['notes']} 条" if st["zh"] else "，只有英文（还没有 text/zh/%s.txt）" % pid if not en_only else "，只有英文（--en-only）")
                        + (f"，路标 {st['marks']} 条" if st["marks"] else "") + "")
        except Bad as e:
            bad += 1
            print(f"✗ {pid}\n    " + str(e).replace("\n", "\n    "))
    if not bad:
        print(f"✓ 全文块 {len(ids)} 页，有译文的 {sum('中文' in m and '还没有' not in m for m in msgs)} 页" if all_ and not check else "✓ 全文块 " + "；".join(msgs))
    elif check:
        print("✗ " + "；".join(msgs))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
