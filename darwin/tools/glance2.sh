#!/bin/sh
# 主编验收：只看一页的「说了什么」、今天卡的标签和标题、看法块的标题和总体看法。sh tools/glance2.sh <页>
cd "$(dirname "$0")/.." && python3 -I tools/peek.py chapters/$1.html | grep -v '^ 判\|对得上 信\|站得住 今天\|有争议 两套\|结论判的' | awk '/^=====/{print;next} /总体看法/{i=index($0,"本站的总体看法");print substr($0,i);next} {print substr($0,1,150)}'
