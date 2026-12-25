#!/usr/bin/env python3
"""提取《蒙田随笔》选篇：古腾堡 #3600（Cotton 译，Hazlitt 编，1877）→ 按段编号的正文。

用法：python3 -I tools/extract.py      读 source/raw/pg3600.txt，写下面几个文件；自己核对，正常只打印几行。

产出：
  source/text/NN.txt     一篇一个文件（01–12）。每段前独占一行 [篇.段]，如 [4.3]。段里一行一块：
                           没有记号的是蒙田的正文；「>> 」是他引的诗文（原文，多是拉丁文，换行处写成 / ）；
                           「>= 」是引文的英译和出处；「>n 」是 Hazlitt 的注。正文里的 [Cicero, …] 也是 Hazlitt 注的出处。
  source/text/index.tsv  篇、段号、英文词数、开头六个词
  source/text/cuts.tsv   节选的篇：段号（略去的在它前面；end 10.28 表示在它后面、篇末）、略去的英文词数
底本的印刷错误在 tools/fixes.tsv 改（篇、原样、改成；原样在这一篇里恰好出现一次）。
选哪些篇、节选哪几段在 ESSAYS，改了要重跑，段号会变。
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "source/text")

# 篇号 → (第几卷, 第几章, [(从这几个字开始, 到这几个字之前)])；None = 篇首 / 篇末。0 卷 = 《致读者》，并进第 1 篇。
ESSAYS = {
    1: (1, "VIII", None),
    2: (1, "IX", None),
    3: (1, "XX", None),
    4: (1, "XIX", None),
    5: (2, "VI", None),
    6: (1, "XXVII", None),
    7: (1, "XXXVIII", None),
    8: (1, "XXV", [("The charge of the tutor you shall provide", "A boy is to be broken in to the toil"),
                   ("Human understanding is marvellously enlightened", "To examples may fitly be applied"),
                   ("The soul that lodges philosophy", "If this pupil shall happen to be"),
                   ("I would not have his spirit cowed", "By this method of instruction, my young pupil"),
                   ("As to the rest, this method of education", "All singularity in our manners"),
                   ("No doubt but Greek and Latin are very great", None)]),
    9: (1, "XXX", None),
    10: (2, "XII", [("Presumption is our natural and original disease", "And if we will make an advantage even of this"),
                    ("Why should we say that it is only for man", "I will not omit this other example of a dog"),
                    ("As to fidelity, there is no animal", "As some nations have their wives in common")]),
    11: (3, "XI", None),
    12: (3, "XIII", [("We must learn to suffer what we cannot evade", "There is nothing that ought so much to be recommended to youth"),
                     ("I, who boast that I so curiously", None)]),
}


def norm(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(?<![\w’])‘(?=(?:tis|Tis|twas|Twas|twere|Twere|twill|Twill|twixt|em|Cause)\b)", "’", s)
    s = re.sub(r"(?<=\w)‘(?=\w)", "’", s)
    return re.sub(r"\s*---*\s*", "—", s)


def words(s):
    s = re.sub(r"\[[^\]]*\]|^>[=n].*$", " ", s, flags=re.M)
    return len(re.sub(r"—|/|>>", " ", s).split())


def main():
    t = open(os.path.join(ROOT, "source/raw/pg3600.txt"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    L = t.split("\n")
    # 章的起止：每遇到 CHAPTER I 换一卷；第二卷第十二章在这个底本里写成 Chapter XII.
    marks, vol = [], 0
    for i, l in enumerate(L):
        m = re.match(r"^\s*(?:CHAPTER ([IVXLC]+)\.?|Chapter (XII)\.\s+Apology.*)\s*$", l)
        if m:
            r = m.group(1) or m.group(2)
            if r == "I": vol += 1
            marks.append((vol, r, i + 1))
    chap = {}
    for k, (v, r, i) in enumerate(marks):
        e = marks[k + 1][2] - 1 if k + 1 < len(marks) else len(L)
        if (v, r) in chap: sys.exit(f"章重复：{v} {r}")
        chap[(v, r)] = "\n".join(L[i:e])
    last = chap[(3, "XIII")]
    chap[(3, "XIII")] = last[:re.search(r"\n\s*APOLOGY:", last).start()]
    for k in chap: chap[k] = chap[k].split("\nESSAYS OF MICHEL DE MONTAIGNE\n")[0].split("ETEXT EDITOR’S BOOKMARKS")[0].rstrip()      # 卷末带进来的下一卷书名页
    a = t.index("READER, thou hast here"); b = t.index("so frivolous and vain a subject.", a)
    reader = t[a:t.index("\n", b)]

    os.makedirs(OUT, exist_ok=True)
    fixes = {}
    for l in open(os.path.join(ROOT, "tools/fixes.tsv"), encoding="utf-8").read().splitlines():
        if l.strip() and not l.startswith("#"):
            a, b, c = l.split("\t"); fixes.setdefault(int(a), []).append((b, c))
    rows, cuts, total = [], [], 0
    for n, (v, r, rng) in ESSAYS.items():
        raw = chap[(v, r)]
        # 掐掉篇名（篇首到第一段正文之间的大写行）
        raw = re.sub(r"\A(?:\s*\n|\s*[A-Z][^a-z\n]*\n)+", "", raw)
        pieces = []
        if rng is None: pieces = [(raw, 0)]
        else:
            pos = 0
            for s, e in rng:
                for x in (s, e):
                    if x and raw.count(x) != 1: sys.exit(f"第 {n} 篇的边界要恰好出现一次（{raw.count(x)} 次）：{x}")
                i = raw.index(s); j = raw.index(e) if e else len(raw)
                if i < pos: sys.exit(f"第 {n} 篇的边界没有往后走：{s}")
                pieces.append((raw[i:j], words(raw[pos:i]))); pos = j
            if words(raw[pos:]) > 30: pieces.append(("", words(raw[pos:])))
        secs = [[norm(reader)]] if n == 1 else []
        for piece, skipped in pieces:
            if skipped: cuts.append((n, len(secs) + 1, skipped))
            prev, first = None, True
            for blk in re.split(r"\n\s*\n", piece):
                if not blk.strip(): continue
                ls = [x for x in blk.split("\n") if x.strip()]
                ind = min(len(x) - len(x.lstrip()) for x in ls)
                txt = norm(blk)
                if ind >= 3 or (ls[0].startswith("   ") and txt[0] in "[“"):
                    kind = "note" if txt.startswith(("[", "—[")) else "verse"
                    if txt.lower() == "or:": continue
                    if kind == "verse":
                        body = " / ".join(norm(x) for x in ls)
                        line = (">= " if prev == "verse" and n == 10 else ">> ") + body
                    else: line = (">= " if prev in ("verse",) else ">n ") + txt.lstrip("—")
                    if first or not secs: secs.append([line])
                    else: secs[-1].append(line)
                    prev = kind if line[:2] != ">=" else "note"
                else:
                    joins = prev in ("verse", "note") and (re.match(r"[a-z—(,;:]|’tis", txt) or txt == "Or:")
                    if joins and not first: secs[-1].append(txt)
                    else: secs.append([txt])
                    prev = "prose"
                first = False
        out = []
        secs = [[l for l in x if l.strip().lower() not in ("or:", ">> or:")] for x in secs]
        for old, new in fixes.pop(n, []):
            hit = [(k, i) for k, x in enumerate(secs) for i, l in enumerate(x) for _ in range(l.count(old))]
            if len(hit) != 1: sys.exit(f"tools/fixes.tsv 第 {n} 篇这一条要恰好出现一次（{len(hit)} 次）：{old}")
            k, i = hit[0]; secs[k][i] = secs[k][i].replace(old, new)
        for k, s in enumerate(secs, 1):
            body = "\n".join(s); w = words(body)
            rows.append((n, f"{n}.{k}", w, " ".join(re.sub(r"^>[>=n] ", "", body, flags=re.M).split()[:6]))); total += w
            out.append(f"[{n}.{k}]\n{body}")
        open(os.path.join(OUT, f"{n:02}.txt"), "w", encoding="utf-8").write("\n\n".join(out) + "\n")
        big = max(words("\n".join(s)) for s in secs)
        print(f"{n:02} {len(secs)} 段 {sum(x[2] for x in rows if x[0] == n)} 词，最长一段 {big} 词，引文 {sum(l.startswith('>> ') for s in secs for l in s)} 处")
    with open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8") as f:
        f.write("essay\tsec\twords\tfirst6\n" + "".join("\t".join(map(str, x)) + "\n" for x in rows))
    have = {r[1] for r in rows}
    with open(os.path.join(OUT, "cuts.tsv"), "w", encoding="utf-8") as f:
        f.write("".join((f"{n}.{k}" if f"{n}.{k}" in have else f"end {n}.{k - 1}") + f"\t{w}\n" for n, k, w in cuts))
    print(f"共 {len(rows)} 段 {total} 词；略去的地方：" + "  ".join(f"{n}.{k} 前 {w} 词" for n, k, w in cuts))


if __name__ == "__main__":
    main()
