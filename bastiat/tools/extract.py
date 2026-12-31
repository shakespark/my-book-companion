#!/usr/bin/env python3
"""提取巴斯夏六篇：英文正文按段编号，每段配上法文原文。

用法：python3 -I tools/extract.py [-v]     读 source/raw/，写 source/text/、source/fr/；正常只打印一行，-v 打印每页的段数词数
底本（都在 source/raw/，不入库）：
  pg15962.txt  英译《Essays on Political Economy》，1874 年纽约 Putnam 第三版（译者没有署名）：正文和《国家》《法律》《什么是货币》《资本与利息》
  pg44145.txt  英译《Economic Sophisms》，Patrick James Stirling 译，爱丁堡 1873 年：《烛工请愿书》
  pg46625.txt、pg46626.txt  法文《全集》第 4、5 卷（Paillottet 编，Guillaumin）：六篇的法文
  ia-essaysonpolitica00bast.txt  同一英译的伦敦第四版（扫描件的文字），用来补古腾堡漏排的一页（tools/fixes.tsv 里 V 那条长的）
产出：
  source/text/para.txt       底本的自然段，编号 V12＝正文第 12 段；P 请愿书，E 国家，L 法律，M 货币，C 资本（tools/ 里几张表用这个编号）
  source/text/NN.txt         一页一份。每段前独占一行 [页.段]；「>> 」是请愿书的标题、抬头；_斜体_；一段里可以有几个自然段，一行一个
  source/text/notes-NN.txt   巴斯夏自己的脚注（英文、法文），[页.段] 开头；空文件就是没有。英译者和法文版编者的注不收
  source/text/index.tsv      页、段号、英文词数、开头六个词、底本的自然段编号
  source/text/heads.tsv      底本里的小标题在哪一段前面
  source/fr/NN.txt           法文，段号和英文一样。〔!〕开头的行是本站的提醒（英译漏掉的句子、对得不齐的地方），不是原文
手改的几张表：
  tools/cuts.tsv    每一段从哪里开始：页、英文自然段编号、开头几个词（空＝段首）、法文自然段编号、开头几个词（空＝段首）
  tools/fixes.tsv   底本的错：自然段编号、原样、改成（原样在那一段里恰好出现一次；¶ 表示另起一段）
  tools/gaps.tsv    英译漏掉的法文句子、对不齐的地方：法文自然段编号、法文里的几个词、提醒的话
改了 cuts.tsv 段号会变，译文也要跟着改。
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(ROOT, "source/raw")
VERBOSE = "-v" in sys.argv
HEAD = re.compile(r"[IVX]+\.--.*|Capital and Interest\.|The Sack of Corn\.|The House\.|The Plane\.")
FHEAD = re.compile(r"[IVX]+\. .{3,40}|CAPITAL ET RENTE\.|LE SAC DE BLÉ\.?|LA MAISON\.?|LE RABOT\.?|INTRODUCTION\.", re.I)
# 篇 → 英文文件、第一行、到这一行为止；法文文件、同上（都是那一行的全文；数字是第几次出现，从 0 数，目录里也有一次）
WORKS = {
    "V": (("pg15962.txt", "That Which Is Seen, and That Which Is Not Seen", 0, "Government.", 0), ("pg46626.txt", "CE QU'ON NE VOIT PAS[50].", 0, "ABONDANCE[61].", 0)),
    "P": (("pg44145.txt", "VII. OF THE MANUFACTURERS", 0, "VIII. DIFFERENTIAL DUTIES.", 0), ("pg46625.txt", "VII.--PÉTITION", 0, "VIII.--DROITS DIFFÉRENTIELS.", 0)),
    "E": (("pg15962.txt", "Government.", 0, "What Is Money?", 0), ("pg46625.txt", "L'ÉTAT[76].", 0, "LA LOI[79].", 0)),
    "L": (("pg15962.txt", "The Law.", 0, "Footnotes", 0), ("pg46625.txt", "LA LOI[79].", 0, "PROPRIÉTÉ ET SPOLIATION.", 0)),
    "M": (("pg15962.txt", "What Is Money?", 0, "The Law.", 0), ("pg46626.txt", "MAUDIT ARGENT[25].", 0, "GRATUITÉ DU CRÉDIT.", 0)),
    "C": (("pg15962.txt", "Capital and Interest.", 1, "That Which Is Seen, and That Which Is Not Seen", 0), ("pg46626.txt", "CAPITAL ET RENTE[14].", 0, "MAUDIT ARGENT[25].", 0)),
}
NAMES = {"V": "看得见的与看不见的", "P": "烛工请愿书", "E": "国家", "L": "法律", "M": "什么是货币", "C": "资本与利息"}
OWN_EN = {4, 7, 9, 10}                     # 英译书后注里巴斯夏自己的四条；其余是译者加的
OWN_FR = {("pg46626.txt", 58): 4, ("pg46625.txt", 81): 7, ("pg46625.txt", 82): 9, ("pg46625.txt", 85): 10}      # 法文哪一卷、注号 → 英文注号


def die(s): sys.exit("extract.py：" + s)
def flat(s): return re.sub(r"\s+", " ", s).strip()
def words(s): return len(re.sub(r"—|/|>>", " ", s).split())


def lines(f):
    return open(os.path.join(RAW, f), encoding="utf-8-sig").read().replace("\r", "").split("\n")


def tsv(f, n):
    p = os.path.join(ROOT, "tools", f)
    rows = [l.split("\t") for l in open(p, encoding="utf-8").read().splitlines() if l.strip() and not l.startswith("#")]
    for r in rows:
        if len(r) != n: die(f"{f}：这一行应有 {n} 列：{chr(9).join(r)[:60]}")
    return rows


def body(spec):
    f, a, na, b, nb = spec
    L = lines(f)
    i = [k for k, l in enumerate(L) if l.rstrip() == a]
    if not i: die(f"{f} 里找不到「{a}」")
    j = [k for k, l in enumerate(L) if l.rstrip() == b and k > i[na]]
    if not j: die(f"{f} 里「{a}」之后找不到「{b}」")
    return "\n".join(L[i[na] + 1:j[nb]])


def paras(t): return [flat(p) for p in re.split(r"\n\s*\n", t) if p.strip()]


def en_tidy(s):
    s = re.sub(r"(?<!-)----(?!-)", "——", s).replace("--", "—")
    return re.sub(r"\b([FB])\.\.", r"\1.", s)


def load():
    """{自然段编号: 文字}（英文、法文），{英文自然段编号: 前面的小标题}，{注号: 自然段编号}。"""
    EN, FR, H, NOTE = {}, {}, {}, {}
    for w, (e, f) in WORKS.items():
        k = 0
        for p in paras(body(e)):
            if HEAD.fullmatch(p): H[f"{w}{k + 1}"] = p.replace("--", "—"); continue
            k += 1; EN[f"{w}{k}"] = en_tidy(p)
        t = body(f)
        t = re.sub(r"\n *\[Note \d+: .*?\]\s*(?=\n|$)", "\n", t, flags=re.S)
        k = 0
        for p in paras(t):
            if FHEAD.fullmatch(p) and w in "VC": continue
            k += 1; FR[f"{w}{k}"] = p.replace("--", "—")
    # 请愿书的标题、抬头各成一行
    EN["P1"] = ">> PETITION OF THE MANUFACTURERS " + EN["P1"].rstrip()
    EN["P2"] = ">> " + EN["P2"]
    for k, old, new in tsv("fixes.tsv", 3):
        T, q = (FR, k[3:]) if k.startswith("fr:") else (EN, k)
        if T.get(q, "").count(old) != 1: die(f"fixes.tsv {k}：「{old}」出现 {T.get(q, '').count(old)} 次，要恰好 1 次")
        T[q] = T[q].replace(old, new)
    for k in EN:
        for n in re.findall(r"\[(\d+)\]", EN[k]):
            if int(n) in OWN_EN: NOTE[int(n)] = (k, EN[k][:EN[k].index(f"[{n}]")][-24:])
        EN[k] = re.sub(r"\[\d+\]", "", EN[k])
    for k in FR: FR[k] = re.sub(r"\[\d+\]", "", FR[k])
    return EN, FR, H, NOTE


def notes():
    """{英文注号: (英文, 法文)}，只有巴斯夏自己的。"""
    t = "\n".join(lines("pg15962.txt")); t = t[t.index("\nFootnotes\n"):t.index("End of Project Gutenberg's")]
    en = {int(n): flat(x) for n, x in re.findall(r"^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", t, re.S | re.M)}
    fr = {}
    for f in ("pg46625.txt", "pg46626.txt"):
        for n, x in re.findall(r"^\[Note (\d+): (.*?)\]$", "\n".join(lines(f)), re.S | re.M): fr[f, int(n)] = flat(x)
    return {e: (en_tidy(en[e]).replace("slurred ever", "slurred over"), fr[f].replace("--", "—")) for f, e in OWN_FR.items()}


def pieces(T, starts):
    """T {编号: 文字}（保持先后），starts [(编号, 开头几个词或空)] → 每一截的 [自然段（或半段）]。"""
    keys = list(T); pos = []
    for k, s in starts:
        if k not in T: die(f"cuts.tsv：没有自然段 {k}")
        x = T[k]
        if s and x.count(s) != 1: die(f"cuts.tsv {k}：「{s}」出现 {x.count(s)} 次，要恰好 1 次")
        pos.append((keys.index(k), x.index(s) if s else 0))
    if pos != sorted(set(pos)): die("cuts.tsv：先后不对或重复：" + str(next((starts[i] for i in range(1, len(pos)) if pos[i] <= pos[i - 1]), "")))
    out = []
    for i, (a, x) in enumerate(pos):
        b, y = pos[i + 1] if i + 1 < len(pos) else (len(keys), 0)
        got = []
        for q in range(a, min(b + 1, len(keys))):
            s = T[keys[q]][x if q == a else 0:y if q == b else None].strip("¶ ")
            if s: got.append(s)
        out.append((got, keys[a], x))
    if pos[0] != (0, 0): die("cuts.tsv：第一行要从这一篇的第一段开始")
    return out


def curl(s):
    """古腾堡的直双引号换成弯的：段首、空格、破折号、括号后面的是开引号。译者的 // 行、作者的 .loc 照抄这里的。"""
    return re.sub(r'((?:^|[\s(—–\[-])_?)"', r"\1“", s, flags=re.M).replace('"', "”")


def main():
    EN, FR, H, NOTE = load()
    N = notes()
    out, fout = os.path.join(ROOT, "source/text"), os.path.join(ROOT, "source/fr")
    with open(os.path.join(out, "para.txt"), "w", encoding="utf-8") as f:
        for k, x in EN.items(): f.write(f"[{k}] {words(x)} 词\n{x}\n\n")
    with open(os.path.join(fout, "para.txt"), "w", encoding="utf-8") as f:
        for k, x in FR.items(): f.write(f"[{k}] {words(x)} 词\n{x}\n\n")
    gap = tsv("gaps.tsv", 3)
    for k, s, _ in gap:
        if FR.get(k, "").count(s) != 1: die(f"gaps.tsv {k}：「{s}」在法文这一段里出现 {FR.get(k, '').count(s)} 次")
    cuts = tsv("cuts.tsv", 5)
    pages, idx, heads, seen_g = {}, ["page\tsec\twords\tfirst6\tref"], ["sec\thead"], 0
    for w in WORKS:
        rows = [r for r in cuts if r[1][0] == w]
        e = pieces({k: v for k, v in EN.items() if k[0] == w}, [(r[1], r[2]) for r in rows])
        g = pieces({k: v for k, v in FR.items() if k[0] == w}, [(r[3], r[4]) for r in rows])
        for r, (ep, ek, ex), (fp, _, _) in zip(rows, e, g):
            P = pages.setdefault(r[0], {"en": [], "fr": [], "notes": []})
            sec = f"{int(r[0])}.{len(P['en']) + 1}"
            P["en"].append((sec, "\n".join(x.replace("¶", "\n") for x in ep)))
            fx = "\n".join(fp)
            tips = [f"〔!〕{t}" for k, s, t in gap if k[0] == w and s in fx]; seen_g += len(tips)
            P["fr"].append((sec, "\n".join([fx] + tips)))
            for n, (k, before) in NOTE.items():
                if k[0] == w and before in "\n".join(ep): P["notes"] += [f"[{sec}] 〔巴斯夏原注，英文〕 {N[n][0]}", f"[{sec}] 〔巴斯夏原注，法文〕 {N[n][1]}"]
            if ek in H and ex == 0: heads.append(f"{sec}\t{H[ek]}")
            idx.append(f"{int(r[0])}\t{sec}\t{words(P['en'][-1][1])}\t{' '.join(P['en'][-1][1].split()[:6])}\t{NAMES[w]} {ek}")
    if len(heads) - 1 != len(H): die(f"有小标题不在一段的开头：{len(H)} 个小标题，认出 {len(heads) - 1} 个")
    if sum(len(p["notes"]) for p in pages.values()) != 2 * len(OWN_EN): die("巴斯夏的原注没有都落到段上")
    if seen_g != len(gap): die(f"gaps.tsv {len(gap)} 条，落到段上 {seen_g} 条（切点把那几个词切断了？）")
    for p, d in sorted(pages.items()):
        put = lambda path, s: open(path, "w", encoding="utf-8").write(s)
        put(os.path.join(out, f"{p}.txt"), "\n\n".join(f"[{s}]\n{curl(x)}" for s, x in d["en"]) + "\n")
        put(os.path.join(fout, f"{p}.txt"), "\n\n".join(f"[{s}]\n{x}" for s, x in d["fr"]) + "\n")
        put(os.path.join(out, f"notes-{p}.txt"), "".join(curl(x) + "\n" for x in d["notes"]))
        if VERBOSE: ws = [words(x) for _, x in d["en"]]; print(p, len(ws), "段", sum(ws), "词，最长", max(ws))
    open(os.path.join(out, "index.tsv"), "w", encoding="utf-8").write("\n".join(sorted(idx[1:], key=lambda l: [float(x) for x in (l.split("\t")[0], l.split("\t")[1].split(".")[1])])).join([idx[0] + "\n", "\n"]))
    open(os.path.join(out, "heads.tsv"), "w", encoding="utf-8").write("\n".join(heads) + "\n")
    print(f"✓ {len(pages)} 页，{len(idx) - 1} 段，英文 {sum(words(x) for d in pages.values() for _, x in d['en'])} 词，原注 {len(OWN_EN)} 条，提醒 {len(gap)} 条")


if __name__ == "__main__":
    main()
