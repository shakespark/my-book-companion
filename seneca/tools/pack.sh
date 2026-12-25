#!/bin/sh
# 阅读包：把一位代理要读的东西切成小份，放进 source/pack/<页>/（不入库），打印清单。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
#   sh tools/pack.sh <页>            导读作者的
#   sh tools/pack.sh --review <页>   审读员的
# 还不存在的文件自动跳过。样板页 chapters/10.html（主编写）。
cd "$(dirname "$0")/.." || exit 1
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
src=source/pack/.src/$id
python3 -I tools/gen_text.py --slice "$id" "$src" || exit 1
have() { [ -f "$1" ] && printf '%s\n' "${2:-$1}"; }
page() { [ -f "chapters/$1.html" ] || return 0
  echo "chapters/$1.html@^<!doctype..^<!-- TEXT:BEGIN$2"; echo "chapters/$1.html@^<!-- TEXT:END$2"; }
if [ $mode = author ]; then
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; [ "$id" = 10 ] || { page 10; have text/marks/10.txt; }
            have source/img/$id.md; echo "$src/en-$id.txt"; have source/text/la-$id.txt; have text/zh/$id.txt; have source/reports/tr-$id.md; } )
  out=source/pack/$id
else
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; have source/reports/$id.md; page $id; have text/marks/$id.txt
            echo "$src/en-$id.txt"; have source/text/la-$id.txt; have text/zh/$id.txt; } )
  out=source/pack/review-$id
fi
rm -rf "$out"
printf '%s\n' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
