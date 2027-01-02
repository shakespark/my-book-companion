#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者：公共规范、AUTHORING.md、样板页（去图和脚本）、LINE.md、这一页各章的底稿、取图清单、错字表、这一页的原文
#   sh tools/pack.sh --review <页>   审读员：AUTHORING.md、LINE.md、作者报告、这一页（整页）、错字表、这一页的原文
# 一页含一到三整章（source/PAGES.tsv，tools/gen_chapters.py 生成），原文和底稿都按章取整份：source/text/NN.txt、source/line/NN.md。
# 还不存在的文件跳过并提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。切分用 ../_tools/pack.py。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=01            # 样板页
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
chs=$(awk -F'\t' -v p="$id" '$1==p{print $2}' source/PAGES.tsv)
[ -n "$chs" ] || { echo "source/PAGES.tsv 里没有页 $id（00 是主编页）"; exit 1; }
list=""
have() { if [ -e "$1" ]; then list="$list
${2:-$1}"; else echo "跳过（还没有）：$1" >&2; fi; }
if [ $mode = author ]; then
  have "$HOME/tutorials-deploy/AUTHORING-COMMON.md"; have AUTHORING.md
  [ "$id" != $SAMPLE ] && have chapters/$SAMPLE.html "chapters/$SAMPLE.html#html"
  have source/LINE.md
  for c in $chs; do have "source/line/$(printf %02d "$c").md"; done
  have source/img/$id.md
else
  have AUTHORING.md; have source/LINE.md; have source/reports/$id.md; have chapters/$id.html
fi
have source/ERRATA.md
for c in $chs; do have "source/text/$(printf %02d "$c").txt"; done
out=source/pack/$id; [ $mode = review ] && out=source/pack/review-$id
rm -rf "$out"
printf '%s\n' "$list" | sed '/^$/d' | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
