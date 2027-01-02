#!/bin/sh
# 铺开进度：每页的稿子、报告状态、审读（报告里有「## 审读」就是审完）、验收。新会话第一条命令跑它。
cd "$(dirname "$0")/.." || exit 1
printf '%-4s %-5s %-10s %-6s %s\n' 页 稿子 报告 审读 验收
for id in 00 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 ep qz ct rl; do
  page=—; [ -f "chapters/$id.html" ] && page=有
  rep=—; [ -f "source/reports/$id.md" ] && { l=$(head -1 "source/reports/$id.md"); case "$l" in 状态：*) rep=${l#状态：};; *) rep=有;; esac; }
  rev=—; grep -q "^| $id |.*派出" source/ACCEPTANCE.md 2>/dev/null && rev=派出; grep -q "^## 审读" "source/reports/$id.md" 2>/dev/null && rev=审完
  acc=—; grep -q "PP_READY = .*\"$id\"" assets/chapters.js && acc=收了
  printf '%-4s %-5s %-10s %-6s %s\n' "$id" "$page" "$rep" "$rev" "$acc"
done
