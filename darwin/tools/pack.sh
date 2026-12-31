#!/bin/sh
# 阅读包：把一位代理要读的东西切成小份，放进 source/pack/<页>/（不入库），打印清单。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
#   sh tools/pack.sh <页>            导读作者的
#   sh tools/pack.sh --review <页>   审读员的
# 还不存在的文件自动跳过。样板页 chapters/04.html。
cd "$(dirname "$0")/.." || exit 1
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
src=source/pack/.src/$id
python3 -I tools/gen_text.py --slice "$id" "$src" || exit 1
have() { [ -f "$1" ] && printf '%s\n' "${2:-$1}"; }
page() { [ -f "chapters/$1.html" ] || return 0
  echo "chapters/$1.html@^<!doctype..^<!-- TEXT:BEGIN$2"; echo "chapters/$1.html@^<!-- TEXT:END$2"; }
# 底稿：01–06 在 line/1.md，07–12 在 line/2.md，13–18 在 line/3.md；开头的共用一节 + 这一页那一节
n=$(echo "$id" | sed 's/^0//'); lf=source/line/3.md; [ "$n" -le 12 ] && lf=source/line/2.md; [ "$n" -le 6 ] && lf=source/line/1.md; nx=$(printf '%02d' $((n + 1)))
line() { [ -f "$lf" ] || return 0; echo "$lf@^# ..^# (0[1-9]|1[0-9])"; if grep -q "^# $nx" "$lf"; then echo "$lf@^# $id..^# $nx"; else echo "$lf@^# $id"; fi; }
if [ $mode = author ]; then
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; line; if [ "$id" = 04 ]; then echo "../franklin/chapters/02.html@^<!doctype..^<!-- TEXT:BEGIN#html"; echo "../franklin/chapters/02.html@^<!-- TEXT:END#html"; else page 04 "#html"; have text/marks/04.txt; fi
            have source/img/$id.md; echo "$src/en-$id.txt"; echo "$src/omit-$id.txt"; have text/zh/$id.txt; have source/reports/tr-$id.md; } )
  out=source/pack/$id
else
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; have source/reports/$id.md; page $id; have text/marks/$id.txt
            echo "$src/en-$id.txt"; echo "$src/omit-$id.txt"; have text/zh/$id.txt; } )
  out=source/pack/review-$id
fi
rm -rf "$out"
printf '%s\n' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
