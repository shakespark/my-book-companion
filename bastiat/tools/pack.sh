#!/bin/sh
# 阅读包：把一位代理要读的东西切成小份，放进 source/pack/<页>/（不入库），打印清单。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
#   sh tools/pack.sh <页>            导读作者的
#   sh tools/pack.sh --review <页>   审读员的
# 还不存在的文件自动跳过。样板页 chapters/01.html。
cd "$(dirname "$0")/.." || exit 1
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
src=source/pack/.src/$id
python3 -I tools/gen_text.py --slice "$id" "$src" || exit 1
have() { [ -f "$1" ] && printf '%s\n' "${2:-$1}"; }
page() { [ -f "chapters/$1.html" ] || return 0
  echo "chapters/$1.html@^<!doctype..^<!-- TEXT:BEGIN$2"; echo "chapters/$1.html@^<!-- TEXT:END$2"; }
# 底稿：01–08 在 line/1.md，09–14 在 line/2.md，15–20 在 line/3.md；开头的共用一节 + 这一页那一节
n=$(echo "$id" | sed 's/^0//'); lf=source/line/3.md; [ "$n" -le 14 ] && lf=source/line/2.md; [ "$n" -le 8 ] && lf=source/line/1.md; nx=$(printf '%02d' $((n + 1)))
line() { [ -f "$lf" ] || return 0; echo "$lf@^# ..^# (0[1-9]|1[0-9]|20)"; if grep -q "^# $nx" "$lf"; then echo "$lf@^# $id..^# $nx"; else echo "$lf@^# $id"; fi; }
# 样板：01 是这本书的样板页（正文、记账的写法）；09 起另加《论自由》那站的一段论证路线，看步子怎么写。01 的作者自己看达尔文那站的样板
sample() { if [ "$id" = 01 ]; then echo "../darwin/chapters/04.html@^<!doctype..^<!-- TEXT:BEGIN#html"; echo "../darwin/chapters/04.html@^<!-- TEXT:END#html"; else page 01 "#html"; have text/marks/01.txt; [ "$n" -ge 9 ] && echo "../mill/chapters/03.html@^<h2 id=\"route\"..^<h2 #html"; fi; true; }
if [ $mode = author ]; then
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; line; sample
            have source/img/$id.md; echo "$src/en-$id.txt"; have text/zh/$id.txt; echo "$src/notes-$id.txt"; have source/reports/tr-$id.md; } )
  out=source/pack/$id
else
  list=$( { echo AUTHORING.md; echo GLOSSARY.md; have source/LINE.md; have source/reports/$id.md; page $id; have text/marks/$id.txt
            echo "$src/en-$id.txt"; echo "$src/fr-$id.txt"; have text/zh/$id.txt; } )
  out=source/pack/review-$id
fi
rm -rf "$out"
printf '%s\n' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
