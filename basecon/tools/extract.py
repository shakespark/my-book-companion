#!/usr/bin/env python3
"""从 Calibre 书库里的两份 epub（只读，已解到 source/epub、source/epub-zh）提取文本到 source/text/。
  Thomas Sowell, Basic Economics 第 5 版（Basic Books 2015；epub 由用户从 MOBI 转出）
  《经济学的思维方式》（吴建新译，后浪 / 四川人民出版社）——两册合集里的第一册，读者主要读这个。第二册《现实应用篇》不提取。

产出：
  text/00.txt        Preface + Acknowledgments（译本「前言」「致谢」）
  text/01–27.txt     一章一个文件；q.txt 是书后的 Questions（译本「检验你的经济学知识」）
  text/zh/           同名的译本；zh/post.txt 是「出版后记」（译本独有）
  text/notes.txt     原书书后注，一条一行 `{编号} 出处`；编号全书连续，正文段末用同一个编号
  text/index.tsv     一节一行：章、节、段（起–止）、词、原书小标题、译本小标题、en（这一节开头 8 个词）、字、zs（译本开头 16 字）

格式：`# NN 章名`；`## §k` 大节，`### §k` 小节，k 每章从 1 连续编号，原书和译本一一对应；章开头、第一个小标题之前是 §0。
  没有正文的大标题和它下面第一个小标题共用一个 §。译本标题分不出层级，照原书的。
  英文每行一段，行首 [段号]（每章连续）；译本每行一段，不编段号，两边分段不完全相同。
  {引} 是引文块、题记；*词* 是斜体；{T} 表格行；段末 {注 29 30} 是这一段用到的书后注编号，罗马数字是作者脚注。
  译本段末 {注①} 对应章末 `## 脚注`。译本没有收原书书后注。
"""
import html, os, re, sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source")
OUT = os.path.join(SRC, "text")
_en = [7, 10, 12, 14, 17, 19, 21, 23, 25, 28, 30, 32, 35, 37, 39, 42, 44, 46, 48, 50, 53, 55, 57, 60, 62, 64, 66]
_zh = [8, 10, 11, 12, 14, 15, 16, 17, 18, 20, 21, 22, 24, 25, 26, 28, 29, 30, 31, 32, 34, 35, 36, 38, 39, 40, 41]
EN = {"00": [4, 5], **{f"{i + 1:02d}": [n] for i, n in enumerate(_en)}, "q": [68]}
ZH = {"00": [6, 7], **{f"{i + 1:02d}": [n] for i, n in enumerate(_zh)}, "q": [42], "post": [43]}
BODY = {"calibre6", "p23", "p26", "p19", "p15a", "p22b", "p30", "p37a", "p31", "p8", "p13a"}
# 原书第 21 章的两张表是图片，照图转写
TABLES = {
    "00004.jpeg": ["PRODUCTS | AMERICAN WORKERS | AMERICAN OUTPUT | CANADIAN WORKERS | CANADIAN OUTPUT",
                   "chairs | 200 | 100,000 | 200 | 90,000", "TV sets | 300 | 60,000 | 300 | 30,000"],
    "00003.jpeg": ["PRODUCTS | AMERICAN WORKERS | AMERICAN OUTPUT | CANADIAN WORKERS | CANADIAN OUTPUT",
                   "chairs | 0 | 0 | 500 | 225,000", "TV sets | 500 | 100,000 | 0 | 0"]}
CIRC = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮"


def italics(css):
    t = open(css, encoding="utf-8").read()
    return {c for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", t) if re.search(r"font-style:\s*italic", body)
            for c in re.findall(r"\.([\w-]+)", sel)}


IT = italics(os.path.join(SRC, "epub/stylesheet.css"))


def strip(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " ").split())


def inline(s, zh, it=True):
    s = re.sub(r"<br\b[^>]*>", " ", s)

    def em(m):
        cls = (re.search(r'class="([^"]*)"', m[2]) or ["", ""])[1].split()
        on = "italic" in cls if zh else m[1] == "em" or IT & set(cls)
        core = m[3]
        if not (on and it and strip(core)) or re.fullmatch(r"\{\w+\}", strip(core)):
            return core
        lead = " " if re.match(r"\s|&nbsp;", core) else ""
        tail = " " if re.search(r"\s$", core) else ""
        return f"{lead}*{strip(core)}*{tail}"
    s = re.sub(r"<(span|em|i)\b([^>]*)>((?:(?!<span|<em|<i\b).)*?)</\1>", em, s, flags=re.S)
    s = strip(s)
    return re.sub(r"\*(\s*)\*", r"\1", s)


def body(d, n):
    t = open(os.path.join(SRC, d, "text", f"part{n:04d}.html"), encoding="utf-8").read()
    return t[t.find("<body"):]


def en_blocks(ns):
    for n in ns:
        for m in re.finditer(r'<(h2|p)\b([^>]*)>(.*?)</\1>|<img[^>]*src="[^"]*?([^"/]+)"[^>]*>', body("epub", n), re.S):
            if m[4] or "<img" in (m[3] or ""):
                f = m[4] or re.search(r'src="[^"]*?([^"/]+)"', m[3])[1]
                for r in TABLES[f]:
                    yield "t", r, []
                continue
            cls = (re.search(r'class="([^"]*)"', m[2]) or ["", ""])[1]
            head = m[1] == "h2" or cls in ("p13", "p18", "p29")
            t = inline(m[3], False, not head and cls not in ("p10", "p11"))
            refs = re.findall(r"\{(\w+)\}", t)
            t = " ".join(re.sub(r"\s*\{\w+\}", "", t).split())
            if not t:
                continue
            if m[1] == "h2":
                yield "title", t, refs
            elif head:
                yield ("h3" if cls == "p18" else "h2"), t, refs
            else:
                yield ("p" if cls in BODY else "q"), t, refs


def zh_blocks(ns):
    for n in ns:
        b = body("epub-zh", n)
        b = re.sub(r"<tr\b.*?</tr>", lambda m: "<p class=\"T\">" + " | ".join(
            strip(c) for c in re.findall(r"<td\b.*?</td>", m[0], re.S)) + "</p>", b, flags=re.S)
        for m in re.finditer(r"<(p|blockquote)\b([^>]*)>((?:(?!<p\b|<blockquote\b).)*?)</\1>", b, re.S):
            cls = (re.search(r'class="([^"]*)"', m[2]) or ["", ""])[1]
            t = inline(m[3], True, cls not in ("calibre_28", "calibre_22"))
            if not t:
                continue
            if cls in ("calibre_14", "calibre_35") and t.lstrip("*")[0] in CIRC:
                yield "fn", t, []
                continue
            refs = re.findall(f"[{CIRC}]", t)
            t = " ".join(re.sub(f"\\s*[{CIRC}]\\s*", "", t).split())
            if cls == "T":
                yield "t", t, []
            elif cls == "calibre_22":
                yield "title", t, []
            elif cls == "calibre_28":
                yield "h", t, refs
            else:
                yield ("q" if m[1] == "blockquote" and cls != "calibre_16" else "p"), t, refs


def build(key, zh):
    title, secs, cur, fns, k = [], [], [[], [], []], [], 0  # cur = 小标题、正文行、段号
    for kind, t, refs in (zh_blocks if zh else en_blocks)((ZH if zh else EN)[key]):
        note = f" {{注{'' if zh else ' '}{('' if zh else ' ').join(refs)}}}" if refs else ""
        if kind == "title":
            title.append(t)
            if len(title) > 1:  # 00：前言之后的致谢另起一节
                secs.append(cur)
                cur = [[("h2", t)], [], []]
        elif kind == "fn":
            fns.append(t)
        elif kind[0] == "h":
            if cur[1]:
                secs.append(cur)
                cur = [[], [], []]
            cur[0].append((kind, t))
        elif kind == "t":
            cur[1].append("{T} " + t)
        else:
            t = ("{引} " if kind == "q" else "") + t + note
            if not zh:
                k += 1
                cur[2].append(k)
                t = f"[{k}] {t}"
            cur[1].append(t)
    secs.append(cur)
    return title, secs, fns


def clean(l):
    return re.sub(r"\s*\{注[^}]*\}|^\[\d+\] |\{引\} |\*", "", l)


def main():
    os.makedirs(os.path.join(OUT, "zh"), exist_ok=True)
    idx, bad = ["章\t节\t段\t词\t原书小标题\t译本小标题\ten\t字\tzs"], []
    for key in ZH:
        zt, zs, fns = build(key, True)
        et, es, _ = build(key, False) if key in EN else ([], None, None)
        if es is not None and [len(s[0]) for s in es] != [len(s[0]) for s in zs]:
            bad.append(f"{key}: 小标题对不上 原书 {[s[0] for s in es]}\n   译本 {[s[0] for s in zs]}")
        for zh, tt, ss in ((False, et, es), (True, zt, zs)):
            if ss is None:
                continue
            L = [f"# {key} {' / '.join(tt)}"]
            n = 0
            for i, s in enumerate(ss):
                n += bool(s[0])
                lev = es[i][0] if es and i < len(es) and len(es[i][0]) == len(s[0]) else s[0]
                L += [f"{'###' if a[0] == 'h3' else '##'} §{n} {h}" for a, (_, h) in zip(lev, s[0])]
                L += ["## §0 （开头）"] if not s[0] else []
                L += s[1]
            if zh and fns:
                L += ["## 脚注"] + fns
            open(os.path.join(OUT, "zh" if zh else "", key + ".txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
        if es is None or key == "q" or len(es) != len(zs):
            continue
        n = 0
        for e, z in zip(es, zs):
            n += bool(e[0])
            ew = [l for l in e[1] if l[0] == "["]
            first = clean(next((l for l in ew if "{引}" not in l), ew[0] if ew else ""))
            zl = [clean(l) for l in z[1] if not l.startswith("{T}")]
            zf = clean(next((l for l in z[1] if l[0] != "{"), ""))
            head = lambda s: " / ".join(h for _, h in s[0]) or "（开头）"
            idx.append("\t".join([key, str(n), f"{e[2][0]}-{e[2][-1]}" if e[2] else "", str(sum(len(clean(l).split()) for l in ew)),
                                  head(e), head(z), " ".join(first.split()[:8]), str(sum(len(re.sub(r"\s", "", l)) for l in zl)), zf[:16]]))
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("\n".join(idx) + "\n")
    t = "".join(open(os.path.join(SRC, "epub/text", f"part0069_split_{i:03d}.html"), encoding="utf-8").read() for i in (0, 1))
    t = strip(re.sub(r"</(p|h2|div)>", " ", re.sub(r"<head.*?</head>", "", t, flags=re.S)))
    notes = re.split(r"(?=\{\w+\})", t)[1:]
    open(os.path.join(OUT, "notes.txt"), "w", encoding="utf-8").write("\n".join(x.strip() for x in notes) + "\n")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print(f"extract: {len(idx) - 1} 节，{len(notes)} 条注，写到 source/text/")


if __name__ == "__main__":
    main()
