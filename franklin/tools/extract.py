#!/usr/bin/env python3
"""提取富兰克林《自传》（古腾堡 #20203，Frank Woodworth Pine 编，1916 年纽约版）→ 按段编号的正文。

用法：python3 -I tools/extract.py [-v]     读 source/raw/，写 source/text/；正常只打印一行。
产出：
  source/text/para.txt   原书的自然段，编号 C2.7＝第二章第 7 段；脚注号 [n] 还留在里面
  source/text/NN.txt     一页一章（01–19）。每段前独占一行 [页.段]，如 [10.3]；「>> 」是引的诗、碑文、表，换行处写成 / 。
  source/text/notes-NN.txt  编者 Pine 的脚注（含他转引的 W. T. F.＝孙子 William Temple Franklin 的注），[页.段] 开头
  source/text/ills.tsv   1916 年版的插图：页、在哪一段后面、图注
  source/text/index.tsv  页、段号、英文词数、开头六个词、原书的位置
章是 Pine 分的，章名也是他起的；富兰克林的手稿只分四部分。
长段的切点在 tools/splits.tsv（段的编号 <Tab> 新一段开头的几个词，在那一段里恰好出现一次，按先后排）；改了要重跑，段号会变。
底本的印刷错误在 tools/fixes.tsv 改（段的编号、原样、改成；原样在那一段里恰好出现一次）。
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW, OUT = os.path.join(ROOT, "source/raw"), os.path.join(ROOT, "source/text")
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI".split()
CN = "一 二 三 四 五 六 七 八 九 十 十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一".split()
VERBOSE = "-v" in sys.argv
NREF = re.compile(r"\s*\[(\d+)\]")

CHART = (">> _Form of the pages._ / TEMPERANCE. / EAT NOT TO DULLNESS. DRINK NOT TO ELEVATION. / "
         "[a table: S. M. T. W. T. F. S. across the top; T. S. O. R. F. I. S. J. M. C. T. C. down the side; black spots in the squares]")
SCHED = (">> The Morning. _Question._ What good shall I do this day? / 5–7: Rise, wash, and address _Powerful Goodness_! "
         "Contrive day's business, and take the resolution of the day; prosecute the present study, and breakfast. / 8–11: Work. / "
         "Noon. 12–1: Read, or overlook my accounts, and dine. / 2–5: Work. / "
         "Evening. _Question._ What good have I done to-day? / 6–9: Put things in their places. Supper. Music or diversion, or conversation. "
         "Examination of the day. / Night. 10–4: Sleep.")


def words(s): return len(re.sub(r"—|/|>>|\[\d+\]", " ", s).split())


def flat(b): return re.sub(r"\s+", " ", b).strip()


def verse(ls):
    ind = [len(l) - len(l.lstrip()) for l in ls]
    centred = max(ind) - min(ind) > 6
    v, cur = [], ""
    for l, i in zip(ls, ind):       # 比第一行多缩进 4 格以上的是上一行折下来的（居中的碑文不算）
        if cur and not centred and i - ind[0] >= 4: cur += " " + l.strip()
        else:
            if cur: v.append(cur)
            cur = l.strip()
    v.append(cur)
    return ">> " + " / ".join(v)


def cut(t, a, z, new, incl=False):
    i = t.index(a); j = t.index(z, i) + (len(z) if incl else 0)
    return t[:i] + new + t[j:]


def load():
    t = open(os.path.join(RAW, "pg20203.txt"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    b = t[t.index("\nI\n\nANCESTRY AND EARLY YOUTH"):t.index("\nAPPENDIX\n")]
    b = re.sub(r"\n\[Transcriber's note:.*?\]\n", "\n", b, flags=re.S)      # 古腾堡抄录员的说明，不是书里的
    i = b.index("_Form of the pages._"); j = b.rindex("+----+", 0, b.index("I determined to give a week's strict attention"))
    j = b.index("\n", j)
    b = b[:i] + "__CHART__\n" + b[j:]
    i = b.index("                            { 5}  Rise, wash"); j = b.index("I enter'd upon the execution of this plan")
    b = b[:i] + "__SCHED__\n\n" + b[j:]
    i = b.index("Two pages from _Poor Richard's Almanac_"); j = b.index("\n\n", b.rindex("_better than the_", i, i + 9000))
    m = re.compile(r"\n\n(?=[A-Z\"])").search(b, j)
    b = b[:i] + b[m.end():]
    b = b.replace("--", "—")
    chs = re.split(r"\n\n\n+([IVX]+)\n\n", "\n\n\n" + b.lstrip("\n") if not b.startswith("\n\n\n") else b)
    # 附录：20 页《致富之路》（节选，1758 年年鉴的序），21 页三篇短的（风筝的信、《哨子》、给马瑟的信）
    ap = t[t.index("\nAPPENDIX\n"):t.index("\nBIBLIOGRAPHY\n")].replace("--", "—").replace("[Philadelphia]", "Philadelphia")
    seg = lambda a, z: ap[ap.index(a) + len(a):ap.index(z, ap.index(a))]
    way = seg("for 1758.)\n", "\nTHE WHISTLE\n")
    kite = seg("ELECTRICAL KITE\n", "[Illustration:"); whi = seg("THE WHISTLE\n", "\nA LETTER TO SAMUEL MATHER"); mat = seg("A LETTER TO SAMUEL MATHER\n", "\nTHE END")
    chs += ["XX", "THE WAY TO WEALTH\n\n" + way, "XXI", "THREE SHORT PIECES\n\n" + kite + "\n\n" + whi + "\n\n" + mat]
    P, title, notes, ills = {}, {}, {}, []
    for r, c in zip(chs[1::2], chs[2::2]):
        n = ROMAN.index(r) + 1; blocks = re.split(r"\n[ \t]*\n", c); title[n] = flat(blocks[0]); k = 0; infn = None; N = {}
        for x in blocks[1:]:
            ls = [l for l in x.split("\n") if l.strip()]
            if not ls: continue
            if x.lstrip().startswith("[Illustration"):
                ills.append((n, f"C{n}.{k}", flat(x)[len("[Illustration:"):].rstrip("]").strip())); continue
            m = re.match(r" {4}\[(\d+)\] ", ls[0])
            if m: infn = m[1]; N[infn] = flat(x)[len(m[1]) + 3:]; continue
            indented = all(l.startswith(" ") for l in ls)
            if infn and indented: N[infn] += " ¶ " + (verse(ls)[3:] if len(ls) > 1 and min(len(l) - len(l.lstrip()) for l in ls) != 4 else flat(x)); continue
            infn = None
            key = f"C{n}.{k}"
            if x.strip() in ("__CHART__", "__SCHED__"): P[key] += "\n" + (CHART if "CHART" in x else SCHED); continue
            if indented:
                p = verse(ls)
                if k: P[key] += "\n" + p; continue
            else: p = flat(x)
            p = re.sub(r'^\[([^\d].*?)\]((?:\[\d+\])*)$', r'\1\2', p)      # 手稿上他自己记的「写到这里」，底本加了方括号
            if k and P[key].split("\n")[-1].startswith(">> ") and re.match(r"[a-z]", p): P[key] += "\n" + p; continue
            k += 1; P[f"C{n}.{k}"] = p
        notes[n] = N
    return P, title, notes, ills


def tsv(f, n):
    if not os.path.exists(f): return []
    rows = [l.split("\t") for l in open(f, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
    for r in rows:
        if len(r) != n: sys.exit(f"{f}：这一行不是 {n} 栏：{r}")
    return rows


def where(k):
    c, p = k[1:].split(".")
    if int(c) > 19: return f"附录{'《致富之路》' if c == '20' else '（三篇短文）'}第 {p} 段"
    return f"第{CN[int(c) - 1]}章第 {p} 段"


def main():
    os.makedirs(OUT, exist_ok=True); P, title, notes, ills = load()
    for k, old, new in tsv(os.path.join(ROOT, "tools/fixes.tsv"), 3):
        if P[k].count(old) != 1: sys.exit(f"fixes.tsv {k}：「{old}」出现 {P[k].count(old)} 次")
        P[k] = P[k].replace(old, new)
    open(os.path.join(OUT, "para.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{k}] {words(v)} 词\n{v}" for k, v in P.items()) + "\n")
    cutp = {}
    for k, s in tsv(os.path.join(ROOT, "tools/splits.tsv"), 2): cutp.setdefault(k, []).append(s)
    rows, tot, mx, nn, last = [], 0, 0, 0, {}
    for pg in range(1, len(ROMAN) + 1):
        secs = []
        for k in [k for k in P if k.startswith(f"C{pg}.")]:
            x, pos = P[k], [0]
            for s in cutp.pop(k, []):
                if x.count(s) != 1: sys.exit(f"splits {k}：「{s}」出现 {x.count(s)} 次")
                q = x.index(s)
                if q <= pos[-1]: sys.exit(f"splits {k}：「{s}」没有往后走")
                if x[q - 1] not in " \n—": sys.exit(f"splits {k}：「{s}」不在一句的开头")
                pos.append(q)
            pcs = [x[a:z].strip() for a, z in zip(pos, pos[1:] + [len(x)])]
            secs += [(where(k) + (f"（{n}）" if len(pcs) > 1 else ""), y) for n, y in enumerate(pcs, 1)]
            last[k] = len(secs)
        nl = []
        for n, (_, y) in enumerate(secs, 1):
            for m in NREF.findall(y):
                if m in notes[pg]: nl.append(f"[{pg}.{n}] 〔原注 {m}〕 {notes[pg][m]}\n")
                else: sys.exit(f"{pg}.{n}：脚注 [{m}] 没找到")
        nn += len(nl)
        secs = [(r, NREF.sub("", y)) for r, y in secs]
        ws = [words(y) for _, y in secs]; tot += sum(ws); mx = max(mx, max(ws))
        rows += [(pg, f"{pg}.{n}", w, " ".join(y.replace(">> ", "").split()[:6]), ref) for n, ((ref, y), w) in enumerate(zip(secs, ws), 1)]
        open(os.path.join(OUT, f"{pg:02}.txt"), "w", encoding="utf-8").write("\n\n".join(f"[{pg}.{n}]\n{y}" for n, (_, y) in enumerate(secs, 1)) + "\n")
        open(os.path.join(OUT, f"notes-{pg:02}.txt"), "w", encoding="utf-8").write("".join(nl))
        if VERBOSE: print(f"{pg:02} {title[pg]}：{len(secs)} 段 {sum(ws)} 词，最长 {max(ws)}，注 {len(nl)}")
    if cutp: sys.exit(f"splits 里有不认识的段：{list(cutp)}")
    open(os.path.join(OUT, "ills.tsv"), "w", encoding="utf-8").write("page\tafter\tcaption\n" + "".join(f"{n}\t{n}.{last.get(k, 0)}\t{c}\n" for n, k, c in ills))
    open(os.path.join(OUT, "titles.tsv"), "w", encoding="utf-8").write("".join(f"{n}\t{title[n]}\n" for n in title))
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("page\tsec\twords\tfirst6\tref\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
    print(f"共 {len(rows)} 段 {tot} 词，最长一段 {mx} 词；脚注 {nn} 条，插图 {len(ills)} 幅")


if __name__ == "__main__":
    main()
