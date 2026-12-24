#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者的：公共规范、AUTHORING.md、样板页（去图和脚本）、LINE.md、这一页的底稿（`# 共用` 和自己那页的一级标题下）、这一页的取图清单、
#                                    这一页那几段的原文和译本、这一章的牛津版编者注（有版权，只供查背景）；模拟器页加样板的模拟器脚本、sim<样板>.mjs 和底稿的算数脚本
#   sh tools/pack.sh --review <页>   审读员的：AUTHORING.md、LINE.md、作者报告、这一页（整页，含 SVG 和模拟器脚本）、原文和译本那几段；模拟器页加底稿的算数脚本
# 还不存在的文件（LINE.md、底稿、取图清单、样板页、报告）跳过并在最后提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
# 照 lily 导读的 pack.sh 改：原书和译本都没有小标题，按 LC_PAGES 的段号范围 p 切（两份文本每行一段，行首 [段号]，译本的段号就是对应的英文段号）。
# 底稿 source/line/NN.md：一级标题 `# 共用` 下是全章共用的，`# <页id>`（如 `# 06b`）下是那一页的；只给作者自己那页和别的非页 id 的一级标题（含开头）。
# 切分用的是 ../_tools/pack.py（用法见它开头）。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=04b           # 样板页的页 id
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
list=$(python3 -I - "$id" "$mode" "$SAMPLE" <<'PY'
import json, os, re, sys
pid, mode, sample = sys.argv[1:4]
js = open("assets/chapters.js", encoding="utf-8").read()
pages = {m.group(1): (int(m.group(2)), json.loads(m.group(5)), json.loads(m.group(6)), int(m.group(3)), int(m.group(4)))
         for m in re.finditer(r'\{ id: "(\w+)", ch: (\d+), p: \[(\d+), (\d+)\], secs: (\[[^\]]*\]), need: (\[[^\]]*\])', js[js.index("window.LC_PAGES"):])}
if pid not in pages: sys.exit("chapters.js 里没有页 " + pid)
ch, secs, need, a, b = pages[pid]
if not secs: sys.exit(f"页 {pid} 还没有节（先在 source/SECS.tsv 分好这一章的节，跑 tools/gen_chapters.py）")
out, miss = [], []
def have(f, spec=None):
    if os.path.exists(f): out.append(spec or f)
    else: miss.append(f)

def cut(path):
    """path 里这一页的段（[a] 到 [b] 那几行，夹在中间的 {※} 照带）；章的第一页从第 1 行起（带上章名行）。返回 `路径:起-止`。"""
    lines = open(path, encoding="utf-8").read().split("\n")
    row = lambda k: next((i for i, l in enumerate(lines, 1) if re.match(r"^\[%d(?:-\d+)?\] " % k, l)), None)
    lo, hi = row(a), row(b)
    if lo is None or hi is None: sys.exit(f"{path}：找不到第 {a} 段或第 {b} 段")
    return f"{path}:{1 if a == 1 else lo}-{hi}"

en, zh = f"source/text/{ch:02d}.txt", f"source/text/zh/{ch:02d}.txt"
src = [cut(en), cut(zh)]
el = open(en, encoding="utf-8").read().split("\n")
on = next((i for i, l in enumerate(el, 1) if l.startswith("## 牛津版编者注")), None)
if on and mode == "author": src.append(f"{en}:{on}-{len(el)}")     # 牛津版编者注（有版权）：只供查背景，不引不转述
zl = open(zh, encoding="utf-8").read().split("\n")
zn = next((i for i, l in enumerate(zl, 1) if l.startswith("## 译注")), None)
if zn: src.append(f"{zh}:{zn}-{len(zl)}")     # 译本这一章的译注（作者、审读都要：译注错了也收进勘误）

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
