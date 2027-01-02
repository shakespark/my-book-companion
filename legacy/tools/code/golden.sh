#!/bin/sh
# 用法：golden.sh record|check 程序 用例目录
# 用例目录里放 *.in，record 生成 *.out，check 拿新结果和 *.out 比
mode=$1; prog=$2; dir=$3; fail=0
tmp=$(mktemp) || exit 2
trap 'rm -f "$tmp"' EXIT
clean() {  # 抹掉每次都会变的东西：时间、指针地址。按你的输出增减
  sed -E 's/[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9:.]+/<TIME>/g; s/0x[0-9a-fA-F]+/<PTR>/g'
}
for in in "$dir"/*.in; do
  { "$prog" < "$in" 2>&1; echo "exit=$?"; } | clean > "$tmp"
  out="${in%.in}.out"
  if [ "$mode" = record ]; then cp "$tmp" "$out"; echo "录下 $out"
  elif diff -u "$out" "$tmp"; then echo "一致 $in"
  else echo "不一致 $in"; fail=1; fi
done
exit $fail
