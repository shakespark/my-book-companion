#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者的：公共规范、AUTHORING.md、样板页（去图和脚本）、LINE.md、伏笔登记表 CLUES.tsv、
#                                    这一章的底稿（`# 共用` 和自己那页的一级标题下）、这一页的取图清单、这一页的原文和译本
#   sh tools/pack.sh --review <页>   审读员的：AUTHORING.md、LINE.md、CLUES.tsv、作者报告、这一页（整页）、这一页的原文和译本
# 页的段号范围从 source/PAGES.tsv 读（tools/gen_chapters.py 生成；译本有删节，段号和英文对不上，拆页处是手工对过的）。
# 底稿 source/line/NN.md（NN 是原书章号）：一级标题 `# 共用` 下是全章共用的，`# <页id>`（如 `# 05a`）下是那一页的；一章一页的书，`# <页id>` 就是 `# 10`。
# 还不存在的文件跳过并在最后提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。切分用的是 ../_tools/pack.py（用法见它开头）。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=10            # 样板页的页 id（E 步定）
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
row=$(awk -F'\t' -v p="$id" '$1==p' source/PAGES.tsv)
[ -n "$row" ] || { echo "source/PAGES.tsv 里没有页 $id（00 是主编页）"; exit 1; }
set -- $row; ch=$(printf %02d "$2"); a=$3; b=$4; za=$5; zb=$6
miss=""; list=""
have() { if [ -e "$1" ]; then list="$list
${2:-$1}"; else miss="$miss $1"; fi; }
if [ $mode = author ]; then
  have "$HOME/tutorials-deploy/AUTHORING-COMMON.md"; have AUTHORING.md
  [ "$id" != $SAMPLE ] && have chapters/$SAMPLE.html "chapters/$SAMPLE.html#html"
  have source/LINE.md; have source/CLUES.tsv
  if [ ! -e source/line/$ch.md ]; then miss="$miss source/line/$ch.md"
  elif grep -q "^# $id\$" source/line/$ch.md; then   # 拆页的章：共用一节加自己那页
    grep -q '^# 共用' source/line/$ch.md && list="$list
source/line/$ch.md@^# 共用..^# "
    list="$list
source/line/$ch.md@^# $id\$..^# "
  else list="$list
source/line/$ch.md"; fi                              # 一章一页：整份
  have source/img/$id.md
else
  have AUTHORING.md; have source/LINE.md; have source/CLUES.tsv; have source/reports/$id.md; have chapters/$id.html
fi
# 原文和译本：从这一页第一段（连同它前面的节头 `## §k`；第一页从章首）到下一页第一段之前，按行号切
rng() {  # 文件 起段 止段 → 文件:起行-止行
  n=$(wc -l < "$1"); s=1; e=$n
  [ "$2" != 1 ] && { s=$(grep -n "^\[$2\] " "$1" | cut -d: -f1); sed -n "$((s - 1))p" "$1" | grep -q '^## ' && s=$((s - 1)); }
  nx=$(grep -n "^\[$(($3 + 1))\] " "$1" | cut -d: -f1); [ -n "$nx" ] && e=$((nx - 1))
  echo "$1:$s-$e"
}
list="$list
$(rng source/text/$ch.txt $a $b)
$(rng source/text/zh/$ch.txt $za $zb)"
for f in $miss; do echo "跳过（还没有）：$f" >&2; done
out=source/pack/$id; [ $mode = review ] && out=source/pack/review-$id
rm -rf "$out"
printf '%s\n' "$list" | sed '/^$/d' | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
