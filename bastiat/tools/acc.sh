#!/bin/sh
# 主编验收一页：sh tools/acc.sh <页> <副题> <一句话> <审读改了几处> <几处会读歪> <主编定的>
cd "$(dirname "$0")/.." || exit 1
sh tools/check_page.sh "$1" | grep -v "^✓\|全部通过" | cut -c1-300
python3 -I tools/accept.py "$1" "$2" "$3" >/dev/null || exit 1
[ -f source/ACCEPTANCE.md ] || printf '# 验收记录\n\n| 页 | 审读改了 | 会读歪 | 主编定的 |\n|---|---|---|---|\n' > source/ACCEPTANCE.md
printf '| %s | %s | %s | %s |\n' "$1" "$4" "$5" "$6" >> source/ACCEPTANCE.md
echo "收了 $1"
