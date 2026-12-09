#!/usr/bin/env python3
"""从 source/calibre 的 EPUB 提取原文，从 source/calibre-zh 的 EPUB 提取舒灵译本。

用法（在 hour13/ 下）：python3 -I tools/extract.py
产出：
  source/text/NN.txt      英文，一章一个文件，NN 是原书章号（12 最先读，01 之后是 13），尾声接在 13 后面当最后一节，an 是作者的话
  source/text/zh/NN.txt   译本，同样编号
格式（译本的译注是 {注} 开头的段）：# NN 标题 / ## §k 小节名（原书的时间戳，或场景分隔 • • •）/ [n] 段落（整章连续编号）。
英文斜体写成 *…*；首字下沉后的小型大写照原样保留（Kindle 里看到的就是大写）。
正常时只打印一行。
"""
import html, os, re, sys, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "source")
OUT = os.path.join(SRC, "text")
NUMS = {"十二": 12, "十一": 11, "十三": 13, "十": 10, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
TIME = re.compile(r"^(?:[A-Z][A-Za-z]+\.? \d+,? )?(?:\d{1,2}(?::\d{2})? ?[AP]\.?M\.?|NOON|MIDNIGHT)$", re.I)


def epub(d):
    f = [x for x in os.listdir(d) if x.endswith(".epub")]
    return zipfile.ZipFile(os.path.join(d, f[0]))


def clean(s, italic=True):
    s = re.sub(r"<br[^>]*>", " ", s)
    if italic:
        s = re.sub(r'<span class="class_30">(.*?)</span>', lambda m: "*" + m.group(1).strip() + "*" if m.group(1).strip() else m.group(1), s)
        s = re.sub(r"<(i|em)\b[^>]*>(.*?)</\1>", lambda m: "*" + m.group(2).strip() + "*", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def write(name, title, secs):
    lines, n = [f"# {name} {title}"], 0
    for k, (head, paras) in enumerate(secs, 1):
        lines.append(f"\n## §{k} {head}".rstrip())
        for p in paras:
            n += 1
            lines.append(f"[{n}] {p}")
    with open(os.path.join(OUT if not name.startswith("zh/") else OUT, name + ".txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return n


def english():
    z = epub(os.path.join(SRC, "calibre"))
    files = sorted(x for x in z.namelist() if re.search(r"part\d+\.xhtml$", x))
    out = {}
    for fn in files:
        h = z.read(fn).decode("utf8")
        divs = re.findall(r"<div\b([^>]*)>(.*?)</div>", h, re.S)
        if not divs:
            continue
        head = clean(divs[0][1], False)
        m = re.match(r"CHAPTER (\d+)$", head)
        if m:
            name, title = f"{int(m.group(1)):02d}", f"Chapter {m.group(1)}"
        elif head == "EPILOGUE":
            name, title = "ep", "Epilogue"
        elif head == "AUTHOR’S NOTE":
            name, title = "an", "Author’s Note"
        else:
            continue
        secs = [["", []]]
        for attrs, body in divs[1:]:
            if "<img" in body:
                continue  # 书里唯一的图是信末的怪文字（07、11、13 各一次），不是场景分隔；真的分隔靠下一段的首字下沉认
            if re.fullmatch(r"[•\s]+", clean(body)):
                secs.append(["• • •", []])
                continue
            t = clean(body)
            if not t:
                continue
            # 原书的场景分隔不印符号，只在下一段用首字下沉 + 小型大写（J<span class="class_3">ULIA SAT</span>）
            if re.match(r'\s*[“"‘]?[A-Z0-9]<span class="class_3">', body) and secs[-1][1]:
                secs.append(["• • •", []])
            if TIME.match(t) and len(t) < 30:
                if secs[-1][1]:
                    secs.append([t, []])
                else:
                    secs[-1][0] = (secs[-1][0] + " " + t).strip()
                continue
            if re.search(r'class="class_(36|57)"', attrs) and not t.startswith("*"):
                t = "*" + t.replace("*", "") + "*"  # 整段斜体：信、回忆里的话
            secs[-1][1].append(t)
        secs = [s for s in secs if s[1]]
        out[name] = (title, secs)
    return finish(out, lambda p: len(p.split()))


def finish(out, size):
    # 尾声接在 13 章后面当最后一节（段号接着数），13 和尾声做成一页，data-p 不撞
    k13 = next(k for k in out if k.endswith("13"))
    kep = k13.replace("13", "ep")
    if kep in out:
        t, secs = out.pop(kep)
        secs[0][0] = ("EPILOGUE " + secs[0][0]).strip() if not kep.startswith("zh/") else ("后记 " + secs[0][0]).strip()
        out[k13][1].extend(secs)
    return {name: (write(name, title, secs), len(secs), sum(size(p) for s in secs for p in s[1])) for name, (title, secs) in out.items()}


def chinese():
    z = epub(os.path.join(SRC, "calibre-zh"))
    os.makedirs(os.path.join(OUT, "zh"), exist_ok=True)
    files = sorted(x for x in z.namelist() if re.search(r"\.x?html?$", x))
    out = {}
    for fn in files:
        h = z.read(fn).decode("utf8")
        body = re.sub(r"(?s).*?<body[^>]*>", "", h, count=1)
        blocks = [clean(b, False) for b in re.findall(r"<(?:p|h\d|div)\b[^>]*>(.*?)</(?:p|h\d|div)>", body, re.S)]
        blocks = [b for b in blocks if b]
        if not blocks:
            continue
        m = re.match(r"第([一二三四五六七八九十]+)章$", blocks[0])
        if m:
            w = m.group(1)
            num = NUMS.get(w) or (10 + NUMS[w[1:]] if w.startswith("十") else None)
            name, title = f"zh/{num:02d}", blocks[0]
        elif blocks[0] in ("后记", "尾声"):
            name, title = "zh/ep", blocks[0]
        elif blocks[0] == "作者的话":
            name, title = "zh/an", blocks[0]
        else:
            continue
        if name in out:  # 同一章拆在几个文件里
            prev = out[name][3]
        else:
            prev = [["", []]]
        secs = prev
        for t in blocks[1:]:
            if re.fullmatch(r"[•·＊*※\s]+", t):
                secs.append(["• • •", []])
            elif re.fullmatch(r"【[^】]{1,20}】", t):
                t = t[1:-1]
                if secs[-1][1]:
                    secs.append([t, []])
                else:
                    secs[-1][0] = (secs[-1][0] + " " + t).strip()
            elif t.startswith("『"):
                secs[-1][1].append("{注} " + t.strip("『』"))  # 译注混在正文里
            else:
                secs[-1][1].append(t)
        out[name] = (0, 0, 0, secs, title)
    return finish({name: (title, [s for s in secs if s[1]]) for name, (_, _, _, secs, title) in out.items()}, len)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    en, zh = english(), chinese()
    order = ["an"] + [f"{i:02d}" for i in range(12, 0, -1)] + ["13"]
    bad = [k for k in order if k not in en or "zh/" + k not in zh]
    if bad or "-v" in sys.argv:
        for k in order:
            print(k, "en 段/节/词", en.get(k), "zh 段/节/字", zh.get("zh/" + k))
        if bad:
            sys.exit(f"缺章：{bad}")
    print(f"提取完：英文 {len(en)} 个文件 {sum(v[2] for v in en.values())} 词，译本 {len(zh)} 个文件 {sum(v[2] for v in zh.values())} 字")
