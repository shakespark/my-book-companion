#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者的：公共规范、AUTHORING.md、样板页（完整页给 11，轻量页给 07；去图和脚本）、LINE.md、这一页的底稿（`# 共用` 和自己那页的一级标题下）、
#                                    这一页的取图清单、这一页那几节的原文和译本、译本这一章的脚注、原文引到的书后注；模拟器页加样板的模拟器脚本、sim<样板>.mjs 和底稿的算数脚本
#   sh tools/pack.sh --review <页>   审读员的：AUTHORING.md、LINE.md、作者报告、这一页（整页，含 SVG 和模拟器脚本）、原文、译本、脚注、书后注；模拟器页加底稿的算数脚本
# 还不存在的文件（LINE.md、底稿、取图清单、样板页、报告）跳过并在最后提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
# 照 Economics: A Very Short Introduction 导读的 pack.sh 改：节从 assets/chapters.js 读（BE_PAGES 的 secs），两份文本按小标题行切（`## §k`、`### §k`，§0 是章首那一行 `## §0 （开头）`）；
#   切到下一页第一节的小标题之前，章的最后一页切到章末（译本停在 `## 脚注` 之前）。书后注按这一页引到的编号切：数字的取最小到最大一段，罗马数字（作者脚注）另取一段。
# 底稿 source/line/NN.md：一级标题 `# 共用` 下是全章共用的，`# <页id>`（如 `# 13a`）下是那一页的；只给作者自己那页和别的非页 id 的一级标题（含开头）。
# 切分用的是 ../_tools/pack.py（用法见它开头）。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=11            # 完整页的样板
LIGHT=07             # 轻量页的样板
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
list=$(python3 -I - "$id" "$mode" "$SAMPLE" "$LIGHT" <<'PY'
import json, os, re, sys
pid, mode, sample, lsample = sys.argv[1:5]
js = open("assets/chapters.js", encoding="utf-8").read()
pages = {m.group(1): (int(m.group(2)), json.loads(m.group(3)), json.loads(m.group(4)))
         for m in re.finditer(r'\{ id: "(\w+)", ch: (\d+), secs: (\[[^\]]*\]), need: (\[[^\]]*\])', js[js.index("window.BE_PAGES"):])}
if pid not in pages: sys.exit("chapters.js 里没有页 " + pid)
ch, secs, need = pages[pid]
if "light" in need: sample = lsample
if not secs: sys.exit(f"页 {pid} 还没有节（先跑 tools/gen_chapters.py）")
secs = [int(k) for k in secs]                     # 节号是整数；§0 是 0，别拿它当真假值判断
first, last = secs[0], secs[-1]
out, miss = [], []
def have(f, spec=None):
    if os.path.exists(f): out.append(spec or f)
    else: miss.append(f)

def cut(path, stop_extra=None):
    """path 里从 §first 的小标题行到 §(last+1) 的小标题行之前；没有 §(last+1) 就到 stop_extra（如 `## 脚注`）之前或文件末尾。
    第一节是这一章的第一个 § 时从第 1 行起（带上章名行）。返回 `路径:起-止`。"""
    lines = open(path, encoding="utf-8").read().split("\n")
    head = lambda k: next((i for i, l in enumerate(lines, 1) if re.match(r"^#+ §%d " % k, l)), None)
    lo = head(first)
    if lo is None: sys.exit(f"{path}：找不到 §{first} 的小标题行")
    if not any(re.match(r"^#+ §\d+ ", l) for l in lines[:lo - 1]): lo = 1
    hi = head(last + 1)
    if hi is None and stop_extra: hi = next((i for i, l in enumerate(lines, 1) if re.match(stop_extra, l)), None)
    hi = (hi - 1) if hi else len(lines)
    while hi > lo and not lines[hi - 1].strip(): hi -= 1
    return f"{path}:{lo}-{hi}"

en, zh = f"source/text/{ch:02d}.txt", f"source/text/zh/{ch:02d}.txt"
src = [cut(en), cut(zh, r"^## 脚注")]
zl = open(zh, encoding="utf-8").read().split("\n")
zn = next((i for i, l in enumerate(zl, 1) if l.startswith("## 脚注")), None)
if zn: src.append(f"{zh}:{zn}-{len(zl)}")        # 译本这一章的脚注（原书作者自己的脚注，译者没加注）
lo, hi = map(int, src[0].rsplit(":", 1)[1].split("-"))
refs = {x for m in re.findall(r"\{注 ([^}]*)\}", "\n".join(open(en, encoding="utf-8").read().split("\n")[lo - 1:hi])) for x in m.split()}
nl = open("source/text/notes.txt", encoding="utf-8").read().split("\n")
at = {m.group(1): i for i, l in enumerate(nl, 1) if (m := re.match(r"\{(\w+)\}", l))}
for grp in ([x for x in refs if x.isdigit()], [x for x in refs if not x.isdigit()]):
    ls = [at[x] for x in grp if x in at]
    if ls: src.append(f"source/text/notes.txt:{min(ls)}-{max(ls)}")

# 底稿：一级标题是页 id 的，只给自己那页；`# 共用` 和别的一级标题下（含开头）都给
line = f"source/line/{ch:02d}.md"
draft = []
if mode == "author" and os.path.exists(line):
    ll = open(line, encoding="utf-8").read().split("\n")
    h1 = [i for i, l in enumerate(ll, 1) if re.match(r"# ", l)]
    bounds = [1] + [i for i in h1 if i > 1] + [len(ll) + 1]
    keep = []
    for s, e in zip(bounds, bounds[1:]):
        pm = re.match(r"# (\S+)\s*$", ll[s - 1])
        if pm and pm.group(1) in pages and pm.group(1) != pid: continue
        if keep and keep[-1][1] == s - 1: keep[-1][1] = e - 1
        else: keep.append([s, e - 1])
    draft = [line] if keep == [[1, len(ll)]] else [f"{line}:{s}-{e}" for s, e in keep]
    if sum(1 for p in pages.values() if p[0] == ch) > 1 and not any(re.match(r"# %s\s*$" % re.escape(pid), l) for l in ll):
        print(f"注意：{line} 里没有「# {pid}」一级标题，只给了共用的部分", file=sys.stderr)
elif mode == "author": miss.append(line)

sim = "sim" in need
calc = [f for f in dict.fromkeys((f"source/line/sim{pid}.py", f"source/line/sim{ch:02d}.py")) if os.path.exists(f)]
if mode == "author":
    out += [os.path.expanduser("~/tutorials-deploy/AUTHORING-COMMON.md"), "AUTHORING.md"]
    if pid != sample: have(f"chapters/{sample}.html", f"chapters/{sample}.html#html")
    have("source/LINE.md"); out += draft; have(f"source/img/{pid}.md"); out += src
    if sim and pid != sample and os.path.exists(f"chapters/{sample}.html") and re.search(r"^<script>$", open(f"chapters/{sample}.html", encoding="utf-8").read(), re.M):
        out.append(f"chapters/{sample}.html@^<script>$..^</script>$"); have(f"tools/sim{sample}.mjs")
    if sim: out += calc
else:
    out.append("AUTHORING.md"); have("source/LINE.md"); have(f"source/reports/{pid}.md"); have(f"chapters/{pid}.html"); out += src
    if sim: out += calc
for f in miss: print(f"跳过（还没有）：{f}", file=sys.stderr)
print("\n".join(out))
PY
) || exit 1
out=source/pack/$id; [ $mode = review ] && out=source/pack/review-$id
rm -rf "$out"
printf '%s\n' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
