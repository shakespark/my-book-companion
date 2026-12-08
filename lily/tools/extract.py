#!/usr/bin/env python3
"""从 Calibre 书库里的两份 epub（只读，用户在 Calibre 里从 MOBI、AZW3 转的）提取文本到 source/text/。
  source/calibre/*.epub      Alan Macfarlane, Letters to Lily: On How the World Works（Profile 2005，2006 平装本）
  source/calibre-zh/*.epub   《给莉莉的信：关于世界之道》（管可秾、严潇潇 译，商务印书馆 2006，简体）。读者主要读这个。
先把两份 epub 解到 source/epub/、source/epub-zh/（unzip）。

产出：
  text/01–30.txt     一封信一个文件（原书 30 封，分 8 束，束名见 PARTS；束页只有标题，没有正文）。
  text/zh/01–30.txt  译本，信号、节号和英文一一对应。
  text/zh/cn.txt     译本独有的作者「致中国读者」；text/zh/after.txt 译本独有的「译后记」。
  text/index.tsv     一节一行：信、束、节、段（起–止）、词、原书小标题、译本小标题、en（开头 8 词）、字（译本字数）、zs（译本开头 16 字）。

格式：`# NN 信名`；`## §k 小标题`（原书信里只有一级小标题）；第一个小标题之前的正文是 §0（`## §0 （开头）`）。
  英文每行一段，行首 [段号]（每封信连续编号）；译本每行一段，不编段号。
  `> ` 是整段引文（原书 blockquote，译本 normaltext10）；{※} 是段落间的分隔花饰（原书小图 00005.jpg，译本「*　*　*」）。
  *词* 是斜体（译本用下划线强调的也写成 *词*）。<br>（诗行）换成空格。
  第 01 封信通篇没有小标题：在 {※} 处切成 §0–§4，小标题写「〔本站分节〕k」（SEP_SPLIT）。
  {图：文件名} 译本每封信开头的一张小插图（原书没有，不复刻）。
  译本的注全是译注：正文里写 {注k}，信末 `## 译者注` 收 `[nk] …`。译本把一束的注都放在这一束最后一封信末尾、注号一束之内连续编；
  提取时挪回引用它的那封信（注号不改，所以一封信的注可能从 9 号起）。
"""
import html, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")

PARTS = [("What are these letters?", "这是些什么信？", 1, 2), ("Love and friendship", "爱与友谊", 3, 6),
         ("Violence and fear", "暴力与恐惧", 7, 10), ("Belief and knowledge", "信仰与知识", 11, 14),
         ("Power and order", "权力与秩序", 15, 18), ("Self and others", "自我与他人", 19, 22),
         ("Life and death", "生与死", 23, 26), ("Body and mind", "身体与头脑", 27, 30)]
EN, ZH, PART_OF = {}, {}, {}
n, f = 1, 7
for pi, (_, _, a, b) in enumerate(PARTS):
    for j, L in enumerate(range(a, b + 1)):
        EN[f"{L:02d}"] = f"index_split_{f:03d}.html"
        ZH[f"{L:02d}"] = f"part{pi + 8:04d}_split_{j + 1:03d}.html"
        PART_OF[f"{L:02d}"] = pi + 1
        f += 1
    f += 1  # 下一束的束页
SEP_SPLIT = {"01"}  # 通篇没有小标题的信：在分隔花饰处切节，节名「〔本站分节〕k」（两边花饰位置相同）
EXTRA = {"cn": ("part0006.html", "致中国读者"), "after": ("part0016.html", "译后记")}
BLOCK = re.compile(r"<(p|blockquote)\b([^>]*)>(.*?)</\1>", re.S)


def strip(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    return " ".join(s.split())


def inline(s, zh):
    s = re.sub(r"<br\b[^>]*/?>", " ", s)
    s = re.sub(r'<sup\b[^>]*>.*?【(\d+)】.*?</sup>', r"{注\1}", s, flags=re.S)
    pat = r'<span class="underline">(.*?)</span>' if zh else r'<span class="italic">(.*?)</span>'
    def em(m):  # 保留斜体两端的空格：相邻两段斜体（引文按行拆成多个 span）合并时不粘词
        g = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).replace("\xa0", " ")
        return (" " if g[:1].isspace() else "") + "*" + strip(g) + "*" + (" " if g[-1:].isspace() else "")
    s = re.sub(pat, em, s, flags=re.S)
    s = strip(s)
    s = re.sub(r"\*(\s*)\*", r"\1", s)  # 相邻两段斜体合并
    return s


def blocks(path, zh):
    """依次给出 (kind, text)：kind 是 title、h、p、q（整段引文）、sep、img、note、skip。"""
    t = open(path, encoding="utf-8").read()
    t = t[t.find("<body"):]
    if not zh:  # blockquote 里套着 p：先把整块标成引文
        t = re.sub(r"<blockquote\b[^>]*>(.*?)</blockquote>",
                   lambda m: re.sub(r'<p class="', '<p data-q="1" class="', m.group(1)), t, flags=re.S)
    for m in BLOCK.finditer(t):
        _, attrs, body = m.groups()
        cls = (re.search(r'class="([^"]*)"', attrs) or [None, ""])[1]
        img = re.search(r'<img[^>]*src="([^"]+)"', body)
        txt = inline(body, zh)
        if zh:
            if cls == "title3":
                yield "title", txt
            elif cls == "picture" and img:
                yield "img", os.path.basename(img.group(1))
            elif cls in ("title4", "normaltext6"):  # normaltext6：第 30 封末尾的诗题「为爱女恳请」
                yield "h", txt
            elif cls == "note1":
                yield "note", txt
            elif cls == "note" or not txt:
                continue
            elif cls == "normaltext2" and txt.replace("*", "").strip() == "":
                yield "sep", ""
            elif cls == "normaltext10":
                yield "q", txt
            else:
                yield "p", txt
        else:
            if img and "00005" in img.group(1):
                yield "sep", ""
            elif cls in ("calibre_1", "calibre_4"):
                yield "title", txt
            elif not txt:
                continue
            elif cls == "calibre_9":
                yield "h", txt
            elif "data-q" in attrs:
                yield "q", txt
            else:
                yield "p", txt


def build(key, zh, path, title):
    lines = [f"# {key} {title}"]
    secs = [[0, None, None, None, []]]  # [§, 小标题, 段起, 段止, 正文]
    notes, k = [], 0
    for kind, txt in blocks(path, zh):
        if kind in ("title", "skip"):
            continue
        cur = secs[-1]
        if kind == "h":
            secs.append([len(secs), txt.replace("*", ""), None, None, []])
        elif kind == "note":
            mm = re.match(r"^【(\d+)】\s*(.*)$", txt)
            notes.append(f"[n{mm.group(1)}] {mm.group(2)}" if mm else txt)
        elif kind == "sep" and key in SEP_SPLIT:
            secs.append([len(secs), f"〔本站分节〕{len(secs)}", None, None, []])
        elif kind == "sep":
            cur[4].append("{※}")
        elif kind == "img":
            cur[4].append(f"{{图：{txt}}}")
        else:
            body = ("> " if kind == "q" else "") + txt
            if zh:
                cur[4].append(body)
            else:
                k += 1
                cur[2] = cur[2] or k
                cur[3] = k
                cur[4].append(f"[{k}] {body}")
    for s in secs:
        if s[0] == 0 and not s[4]:
            continue
        lines.append(f"## §{s[0]} {s[1] or '（开头）'}")
        lines += s[4]
    if notes:
        lines.append("## 译者注")
        lines += notes
    return lines, [s for s in secs if s[0] or s[4]]


def zh_title(path):
    t = [txt for kind, txt in blocks(path, True) if kind == "title"]
    return t[-1] if t else ""


def main():
    os.makedirs(os.path.join(OUT, "zh"), exist_ok=True)
    idx = ["信\t束\t节\t段\t词\t原书小标题\t译本小标题\ten\t字\tzs"]
    problems = []
    ZH_OUT = {}
    for key in EN:
        ep = os.path.join(SRC, "epub", EN[key])
        zp = os.path.join(SRC, "epub-zh/text", ZH[key])
        et = [txt for kind, txt in blocks(ep, False) if kind == "title"]
        en_lines, en_secs = build(key, False, ep, et[-1] if et else "")
        zh_lines, zh_secs = build(key, True, zp, zh_title(zp))
        open(os.path.join(OUT, f"{key}.txt"), "w", encoding="utf-8").write("\n".join(en_lines) + "\n")
        ZH_OUT[key] = zh_lines
        if len(en_secs) != len(zh_secs):
            problems.append(f"{key}: 原书 {len(en_secs)} 节 {[s[1] for s in en_secs]}，译本 {len(zh_secs)} 节 {[s[1] for s in zh_secs]}")
            continue
        for e, z in zip(en_secs, zh_secs):
            body = [re.sub(r"^\[\d+\] (> )?", "", l) for l in e[4] if l.startswith("[")]
            words = sum(len(l.split()) for l in body)
            body1 = [l for l in body if l.strip() != "Dear Lily,"]   # 信首都是这一行，搜它没用
            first = body1[0].replace("*", "") if body1 else ""
            zt = "".join(re.sub(r"^> ", "", l) for l in z[4] if not l.startswith("{"))
            zt = re.sub(r"\{注\d+\}", "", zt).replace("*", "")
            idx.append("\t".join([key, str(PART_OF[key]), str(e[0]), f"{e[2]}-{e[3]}", str(words),
                                  e[1] or "（开头）", z[1] or "（开头）", " ".join(first.split()[:8]),
                                  str(len(re.sub(r"\s", "", zt))), zt[:16]]))
    # 译本把一束的译注都放在这一束最后一封信末尾，注号一束之内连续编。挪回引用它的那封信，注号不改
    for pi, (_, _, a, b) in enumerate(PARTS):
        keys = [f"{L:02d}" for L in range(a, b + 1)]
        pool = {}
        for k in keys:
            ls = ZH_OUT[k]
            if "## 译者注" in ls:
                i = ls.index("## 译者注")
                for l in ls[i + 1:]:
                    m = re.match(r"^\[n(\d+)\]", l)
                    if m and int(m.group(1)) in pool: problems.append(f"{k}: 第 {pi + 1} 束的注 {m.group(1)} 重号")
                    if m: pool[int(m.group(1))] = l
                    else: problems.append(f"{k}: 译者注里有一行不是 [nk]：{l[:30]}")
                ZH_OUT[k] = ls[:i]
        used = set()
        for k in keys:
            refs = [int(x) for x in re.findall(r"\{注(\d+)\}", "\n".join(ZH_OUT[k]))]
            miss = [r for r in refs if r not in pool]
            if miss: problems.append(f"{k}: 注 {miss} 在这一束的译者注里找不到")
            if refs: ZH_OUT[k] = ZH_OUT[k] + ["## 译者注"] + [pool[r] for r in refs if r in pool]
            used |= set(refs)
        if set(pool) - used: problems.append(f"第 {pi + 1} 束：注 {sorted(set(pool) - used)} 没有被引用")
    for key, ls in ZH_OUT.items():
        open(os.path.join(OUT, "zh", f"{key}.txt"), "w", encoding="utf-8").write("\n".join(ls) + "\n")
    for key, (p, name) in EXTRA.items():
        zp = os.path.join(SRC, "epub-zh/text", p)
        lines = [f"# {key} {name}"] + [
            ("> " if k == "q" else "") + t for k, t in blocks(zp, True) if k in ("p", "q") and t != name]
        open(os.path.join(OUT, "zh", f"{key}.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(OUT, "index.tsv"), "w", encoding="utf-8").write("\n".join(idx) + "\n")
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"extract: {len(EN)} 封信，{len(idx) - 1} 节，写到 source/text/")


if __name__ == "__main__":
    main()
