#!/usr/bin/env python3
"""与原书的英文长片段重合检查：python3 -I tools/overlap.py 文件… [--n 12]
实现在 ~/tutorials-deploy/scripts/overlap.py（所有伴读站共用），这里转调。本书每页至多 3 处引用。
原文带段号 [k]、[fk.2]、脚注记号 {k} 和斜体星号，先洗一份到 source/ovl/source/text/（原文改了会重做），再在 source/ovl 下比对全书。"""
import glob, os, re, runpy, sys
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if "--max-quotes" not in sys.argv: sys.argv += ["--max-quotes", "3"]
sys.argv[1:] = [os.path.abspath(a) if os.path.exists(a) else a for a in sys.argv[1:]]
ovl = os.path.join(root, "source/ovl")
os.makedirs(os.path.join(ovl, "source/text"), exist_ok=True)
for f in glob.glob(os.path.join(root, "source/text/*.txt")):
    g = os.path.join(ovl, "source/text", os.path.basename(f))
    if os.path.exists(g) and os.path.getmtime(g) >= os.path.getmtime(f): continue
    s = open(f, encoding="utf-8").read().replace("*", "")
    s = re.sub(r"(?m)^#.*$|^\[f?[\d.]+\] |\{\d+\}", "", s)
    open(g, "w", encoding="utf-8").write(s)
os.chdir(ovl)
runpy.run_path(os.path.expanduser("~/tutorials-deploy/scripts/overlap.py"), run_name="__main__")
