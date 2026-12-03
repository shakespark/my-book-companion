#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者的：公共规范、AUTHORING.md、样板页（去图）、LINE.md、这一章的底稿、取图清单、这一章的原文（一页就是一整章）
#   sh tools/pack.sh --review <页>   审读员的：AUTHORING.md、LINE.md、作者报告、这一页（整页，含 SVG）、这一章的原文
# 页 yl（引论）的原文是 00.txt；引论和第九章各约 1.4 万字，pack.py 会按大小切成几份。
# 还不存在的文件（LINE.md、底稿、取图清单、样板页、报告）跳过并在最后提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
# 照乡土中国导读的 pack.sh 改：这本书一页一章，不按节切。切分用的是 ../_tools/pack.py（用法见它开头）。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=06            # 样板页的页 id
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
grep -q "{ id: \"$id\"" assets/chapters.js || { echo "chapters.js 里没有页 $id"; exit 1; }
n=$id; [ "$id" = yl ] && n=00
list=""; miss=""
add() { if [ -e "${1%%#*}" ]; then list="$list$1
"; else miss="$miss ${1%%#*}"; fi; }
if [ $mode = author ]; then
  add "$HOME/tutorials-deploy/AUTHORING-COMMON.md"; add AUTHORING.md
  [ "$id" != $SAMPLE ] && add "chapters/$SAMPLE.html#html"
  add source/LINE.md; add "source/line/$n.md"; add "source/img/$id.md"; add "source/text/$n.txt"
else
  add AUTHORING.md; add source/LINE.md; add "source/reports/$id.md"; add "chapters/$id.html"; add "source/text/$n.txt"
fi
for f in $miss; do echo "跳过（还没有）：$f" >&2; done
out=source/pack/$id; [ $mode = review ] && out=source/pack/review-$id
rm -rf "$out"
printf '%s' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
