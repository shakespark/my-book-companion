#!/bin/sh
# 一页的四项检查并行跑，各打印末尾几行和退出码：sh tools/checks.sh <页> [<页>…]
cd "$(dirname "$0")/.." || exit 1
t=$(mktemp -d) || exit 1
trap 'rm -rf "$t"' EXIT
for id in "$@"; do
  f=chapters/$id.html
  (python3 -I tools/lint.py "$f" >"$t/$id.1lint" 2>&1; echo "退出码 $?" >>"$t/$id.1lint") &
  (python3 -I tools/overlap.py "$f" >"$t/$id.2overlap" 2>&1; echo "退出码 $?" >>"$t/$id.2overlap") &
  (node tools/check.mjs "$f" >"$t/$id.3check" 2>&1; echo "退出码 $?" >>"$t/$id.3check") &
  [ -f "tools/sim$id.mjs" ] && (node "tools/sim$id.mjs" >"$t/$id.4sim" 2>&1; echo "退出码 $?" >>"$t/$id.4sim") &
done
wait
for o in "$t"/*; do echo "== ${o##*/}"; tail -n 5 "$o" | cut -c1-240; done
