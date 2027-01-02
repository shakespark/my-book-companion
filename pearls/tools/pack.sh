#!/bin/sh
# 阅读包：把一位代理动笔前要读的切成小份，放进 source/pack/<页>/，打印清单。
#   sh tools/pack.sh <页>            作者：公共规范、AUTHORING.md、样板页（去图和脚本）和它的演示脚本、LINE.md、PP.stepper 的用法、这一章的译本和原文、提示和答案
#   sh tools/pack.sh --review <页>   审读员：AUTHORING.md、LINE.md、作者报告、这一页、这一章的译本和原文、提示和答案
# 代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。切分用 ../_tools/pack.py。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=04
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1
case "$id" in
  0[1-9]|1[0-5]) ch=$id; n=${id#0}; src="source/text/zh/$ch.txt
source/text/$ch.txt
source/text/zh/18.txt@^## §$n ..^## §$((n+1)) |^## 译者注
source/text/zh/19.txt@^## §$n ..^## §$((n+1)) |^## 译者注
source/text/19.txt@^## §$n ..^## §$((n+1)) " ;;
  ep) src="source/text/zh/16.txt
source/text/16.txt" ;;
  qz) src="source/text/zh/17.txt@^## §2 ..^## §3 
source/text/17.txt@^## §2 ..^## §3 " ;;
  ct) src="source/text/zh/17.txt@^## §3 ..^## §4 
source/text/17.txt@^## §3 ..^## §4 " ;;
  rl) src="source/text/zh/17.txt@^## §4 ..^## §5 
source/text/17.txt@^## §4 ..^## §5 " ;;
  *) echo "用法：sh tools/pack.sh [--review] <页>"; exit 1 ;;
esac
have() { [ -f "$1" ] && printf '%s\n' "$2"; }
if [ $mode = author ]; then
  out=source/pack/$id
  list=$( echo "$HOME/tutorials-deploy/AUTHORING-COMMON.md"; echo AUTHORING.md; have source/LINE.md source/LINE.md
          [ "$id" != $SAMPLE ] && { have chapters/$SAMPLE.html "chapters/$SAMPLE.html#html"; have chapters/$SAMPLE.html "chapters/$SAMPLE.html@^<script>\$..^</script>\$"; have tools/sim$SAMPLE.mjs tools/sim$SAMPLE.mjs; }
          echo "assets/pp.js@———— 单步演示..^  function stepper"; printf '%s\n' "$src" )
else
  out=source/pack/review-$id
  list=$( echo AUTHORING.md; have source/LINE.md source/LINE.md; have source/reports/$id.md source/reports/$id.md; have chapters/$id.html chapters/$id.html; printf '%s\n' "$src" )
fi
rm -rf "$out"
printf '%s\n' "$list" | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
