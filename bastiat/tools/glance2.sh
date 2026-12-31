#!/bin/sh
# 主编验收：只看一页的「作者到底说了什么」、今天卡的标签和标题、看法块的标题和总体看法。sh tools/glance2.sh <页>
cd "$(dirname "$0")/.." && python3 -I tools/peek.py chapters/$1.html | grep -v '每张卡只判\|成立 今天多数\|^ 被改写\|^ 有争议' | awk '/^=====/{print;next} /总体看法/{i=index($0,"本站的总体看法");print substr($0,i);next} {print substr($0,1,150)}'
