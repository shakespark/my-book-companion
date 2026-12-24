#!/usr/bin/env python3
"""提取《蜡烛的故事》底本：古腾堡 #14474（Chatto & Windus 1908，Crookes 编）→ 按自然段编号的正文。

用法：python3 -I tools/extract.py      读 source/raw/pg14474.txt，写下面几个文件；自己核对，正常只打印几行。

产出：
  source/text/NN.txt        一讲一个文件：01–06 六讲，07《铂》。每段前面独占一行 [讲.段]，如 [1.3]；段号从 1 起，不含讲题。
                            斜体 _x_ 保留；[^n] 是编者（Crookes）注的记号；{fig 7} 独占一行，是图的位置；
                            表格的行以「|| 」开头，列用「 | 」隔开，跟在引出它的那一段后面，不另编号。
  source/text/notes.txt     编者注，一行一条：[^n] (讲.段) 注文
  source/text/preface.txt   Crookes 序
  source/text/index.tsv     讲、段号、所在页、英文词数、图、开头六个词
页的切分在 PAGES，改了要重跑。
"""
import os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "source/text")

# 页 → (讲, 第一段, 最后一段)；最后一段 None = 到这一讲结束。
PAGES = {
    "1a": (1, 1, 11), "1b": (1, 12, None),
    "2a": (2, 1, 6), "2b": (2, 7, None),
    "3a": (3, 1, 13), "3b": (3, 14, None),
    "4a": (4, 1, 9), "4b": (4, 10, None),
    "5a": (5, 1, None), "5b": (5, None, None),   # 5 的分界按开头的字找，见 SPLIT5
    "6a": (6, 1, 8), "6b": (6, 9, None),
    "7a": (7, 1, None), "7b": (7, None, None),
}
SPLIT = {5: "We will now turn to another very important part of our subject",
         7: "Now, you ought to know that these metals"}

# 底本的错：（原样, 改成）。每条必须恰好出现一次。
FIXES = [
    ("this other substance[14]", "this other substance[16]"),   # 第五讲验氧气的注，编号印重了，注文是第 16 条
    ("generates water. [Footnote: [greek: hudos],\n“water,” and [greek: gennao], “I generate.”]",
     "generates water.[^g]"),
]
GREEK = "ὕδωρ (hudōr), “water,” and γεννάω (gennaō), “I generate.”"

# 表格：（第一行里认得出的字, 最后一行里认得出的字, 整理后的行）
TABLES = [
    ("  _____________________", " |___________|", [
        "By weight | In 100 parts", "Hydrogen 1 | 11.1", "Oxygen 8 | 88.9", "Water 9 | 100.0"]),
    ("                  Bulk.  Weight.", "                   100   100.0", [
        " | Bulk | Weight", "Oxygen | 20 | 22.3", "Nitrogen | 80 | 77.7", "Total | 100 | 100.0"]),
    ("SUGAR.", " Oxygen, . . . . 88_|", [
        "Sugar | Parts", "Carbon | 72", "Hydrogen | 11", "Oxygen | 88", "Hydrogen + Oxygen | 99"]),
    ("                       Pint.           Cubic Foot.", "16 1/3   „        1 9/10  „", [
        " | Pint | Cubic foot", "Hydrogen | 3/4 grain | 1/12 ounce", "Oxygen | 11 9/10 grains | 1 1/3 ounces",
        "Nitrogen | 10 4/10 grains | 1 1/6 ounces", "Air | 10 7/10 grains | 1 1/5 ounces", "Carbonic acid | 16 1/3 grains | 1 9/10 ounces"]),
    ("Platinum, . . . . . 76.4", "                   100.5", [
        "Uralian ore | Parts", "Platinum | 76.4", "Iridium | 4.3", "Rhodium | 0.3", "Palladium | 1.4", "Gold | 0.4", "Copper | 4.1",
        "Iron | 11.7", "Osmide of iridium | 0.5", "Sand | 1.4", "Total | 100.5"]),
]


def main():
    t = open(os.path.join(ROOT, "source/raw/pg14474.txt"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    a = t.index("*** START OF THE PROJECT GUTENBERG"); b = t.index("*** END OF THE PROJECT GUTENBERG")
    t = t[t.index("\n", a):b]
    for x, y in FIXES:
        if t.count(x) != 1: sys.exit(f"FIXES 对不上（{t.count(x)} 次）：{x[:50]!r}")
        t = t.replace(x, y)

    pre = t[t.index("PREFACE") + 7:t.index("CONTENTS.")]
    body = t[t.index("THE CHEMICAL HISTORY OF A CANDLE\n\nLECTURE I."):]
    body, notes = body.split("\nNOTES.\n", 1)
    parts = re.split(r"\n(LECTURE (?:I|II|III|IV|V|VI)\.|LECTURE ON PLATINUM\.)\n", body)
    lect = parts[2::2]
    if len(lect) != 7: sys.exit(f"应有 7 讲，切出 {len(lect)}")

    note = {}
    for m in re.finditer(r"\[Footnote (\d+): Page \d+\. (.*?)\](?=\n\n|\s*$)", notes, re.S):
        note[m.group(1)] = " ".join(m.group(2).split())
    if sorted(map(int, note)) != list(range(1, 20)): sys.exit(f"编者注不是 1–19：{sorted(note)}")
    note["g"] = GREEK

    os.makedirs(OUT, exist_ok=True)
    rows, where, figs, words = [], {}, [], {}
    for n, raw in enumerate(lect, 1):
        raw = tables(raw, n)
        paras = [p for p in re.split(r"\n\s*\n", raw) if p.strip()]
        head = " ".join(paras.pop(0).split())            # 讲题（《铂》是「Delivered before…」一行）
        out, k = [f"# {head}"], 0
        for p in paras:
            if p.lstrip().startswith("|| "):
                out.append(p.strip()); continue
            m = re.fullmatch(r"\s*\[Illustration: Fig\. (\d+)\.?\]\s*", p)
            if m:
                figs.append(int(m.group(1))); out.append(f"{{fig {m.group(1)}}}"); rows[-1][4].append(m.group(1)); continue
            k += 1
            s = re.sub(r"\[(\d+)\]", r"[^\1]", " ".join(p.split()))
            for f in re.findall(r"\[\^(\w+)\]", s):
                if f in where: sys.exit(f"注 {f} 的记号出现两次")
                where[f] = f"{n}.{k}"
            out.append(f"[{n}.{k}]\n{s}")
            rows.append([n, k, "", len(re.sub(r"\[\^\w+\]", "", s).split()), [], " ".join(s.split()[:6]), s])
        open(os.path.join(OUT, f"{n:02}.txt"), "w", encoding="utf-8").write("\n\n".join(out) + "\n")

    if figs != list(range(1, 39)): sys.exit(f"图不是 1–38 顺着来：{figs}")
    if set(where) != set(note): sys.exit(f"注的记号和注文对不上：{set(where) ^ set(note)}")

    last = {n: max(r[1] for r in rows if r[0] == n) for n in range(1, 8)}
    for n, s in SPLIT.items():
        hit = [r[1] for r in rows if r[0] == n and r[6].startswith(s)]
        if len(hit) != 1: sys.exit(f"第 {n} 讲的分界找不到：{s}")
        PAGES[f"{n}a"] = (n, 1, hit[0] - 1); PAGES[f"{n}b"] = (n, hit[0], None)
    for pid, (n, x, y) in PAGES.items():
        for r in rows:
            if r[0] == n and x <= r[1] <= (y or last[n]):
                if r[2]: sys.exit(f"段 {n}.{r[1]} 落进两页")
                r[2] = pid; words[pid] = words.get(pid, 0) + r[3]
    if any(not r[2] for r in rows): sys.exit("有段没分到页")

    with open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8") as f:
        f.write("lecture\tpara\tpage\twords\tfigs\tfirst6\n")
        for r in rows: f.write(f"{r[0]}\t{r[0]}.{r[1]}\t{r[2]}\t{r[3]}\t{','.join(r[4])}\t{r[5]}\n")
    with open(os.path.join(OUT, "notes.txt"), "w", encoding="utf-8") as f:
        for k in sorted(note, key=lambda k: (k == "g", int(k) if k.isdigit() else 0)):
            f.write(f"[^{k}] ({where[k]}) {note[k]}\n")
    open(os.path.join(OUT, "preface.txt"), "w", encoding="utf-8").write(
        "\n\n".join(" ".join(p.split()) for p in re.split(r"\n\s*\n", pre) if p.strip()) + "\n")
    print(f"7 讲 {len(rows)} 段，图 {len(figs)}，注 {len(note)}，共 {sum(words.values())} 词")
    print("  ".join(f"{p} {PAGES[p][0]}.{PAGES[p][1]}–{PAGES[p][2] or last[PAGES[p][0]]} {w}词" for p, w in words.items()))


def tables(raw, n):
    """把古腾堡用空格和竖线排的五张表换成「|| 」开头的行；对不上 index 会报错。"""
    want = {4: [0], 5: [1, 3], 6: [2], 7: [4]}.get(n, [])
    for i in want:
        a, z, rows = TABLES[i]
        s = raw.index(a); e = raw.index(z, s) + len(z)
        raw = raw[:s] + "\n\n" + "\n".join("|| " + r for r in rows) + "\n\n" + raw[e:]
    return raw


if __name__ == "__main__":
    main()
