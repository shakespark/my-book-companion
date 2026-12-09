#!/bin/sh
# 阅读包：把一位代理动笔前要读的东西切成小份，放进 source/pack/<页>/（source/ 不入库），打印清单。
#   sh tools/pack.sh <页>            作者的：公共规范、AUTHORING.md、样板页（去图和脚本）、LINE.md、这一章的底稿、取图清单、
#                                    SECS.tsv 里这一章的节表、这一章的原文（整份 NN.txt，一章一页）、书后注里这一章那一组
#   sh tools/pack.sh --review <页>   审读员的：AUTHORING.md、LINE.md、作者报告、这一页（整页，含 SVG）、节表、这一章的原文、书后注里这一章那一组
# 还不存在的文件（LINE.md、底稿、取图清单、样板页、报告）跳过并在最后提示。代理第一轮跑它，第二轮一条消息并行 Read 清单上全部文件。
# source/pd/ 里的公有领域原典不进包（有的是整本书）：底稿写明用哪个文件哪一段，作者 grep -n 去看。
# 切分用的是 ../_tools/pack.py（用法见它开头）。
cd "$(dirname "$0")/.." || exit 1
SAMPLE=08            # 样板页的页 id（E 步定）
mode=author; [ "$1" = "--review" ] && { mode=review; shift; }
id=$1; [ -n "$id" ] || { echo "用法：sh tools/pack.sh [--review] <页>"; exit 1; }
case "$id" in 0[1-9]|1[01]) ;; *) echo "页 id 是 01–11（00 是主编页）"; exit 1;; esac
miss=""
have() { if [ -e "$1" ]; then list="$list
${2:-$1}"; else miss="$miss $1"; fi; }
notes="source/text/notes.txt@^## $id\$..^## "
[ "$id" = 11 ] && notes="source/text/notes.txt@^## 11\$"
list=""
if [ $mode = author ]; then
  have "$HOME/tutorials-deploy/AUTHORING-COMMON.md"; have AUTHORING.md
  [ "$id" != $SAMPLE ] && have chapters/$SAMPLE.html "chapters/$SAMPLE.html#html"
  have source/LINE.md; have source/line/$id.md; have source/img/$id.md
else
  have AUTHORING.md; have source/LINE.md; have source/reports/$id.md; have chapters/$id.html
fi
# 节表：SECS.tsv 里这一章那几行（§k 对应哪几段）；一章的行是连着的
n=$(expr "$id" + 0)
secs=$(awk -F'\t' -v c="$n" 'NR>1 && $1==c {if(!a)a=NR; b=NR} END{if(a) print a"-"b}' source/SECS.tsv 2>/dev/null)
[ -n "$secs" ] && list="$list
source/SECS.tsv:1-1
source/SECS.tsv:$secs"
have source/text/$id.txt; list="$list
$notes"
for f in $miss; do echo "跳过（还没有）：$f" >&2; done
out=source/pack/$id; [ $mode = review ] && out=source/pack/review-$id
rm -rf "$out"
printf '%s\n' "$list" | sed '/^$/d' | tr '\n' '\0' | xargs -0 python3 -I ../_tools/pack.py --out "$out"
