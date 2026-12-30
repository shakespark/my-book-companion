#!/bin/sh
# 重新生成全文块并跑这一页的全部检查：sh tools/check_page.sh 1a [2b …]
cd "$(dirname "$0")/.." || exit 1
for p in "$@"; do
  python3 -I tools/gen_text.py "$p"
  python3 -I tools/lint.py "chapters/$p.html"
  python3 -I tools/overlap.py "chapters/$p.html"
  node tools/check.mjs "chapters/$p.html" | tail -1
  if [ -f "tools/sim-$p.mjs" ]; then node "tools/sim-$p.mjs" | tail -1; fi
done
