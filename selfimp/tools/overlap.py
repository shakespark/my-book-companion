#!/usr/bin/env python3
"""与原书的英文长片段重合检查：python3 -I tools/overlap.py 文件… [--n 12]
实现在 ~/tutorials-deploy/scripts/overlap.py（所有伴读站共用），这里转调。本书每页至多 2 处引用。
这本书的原文带注号 [^n]、段号 [k]、标记 {Q} {E}：共用脚本会把它们分成「词」，页面上跨注号的一段话就比不出来。
所以先把 source/text/*.txt 清洗一份到 source/ovl/source/text/（去掉这些记号和 ---，原文改了会重做），再在 source/ovl 下比对。
<blockquote class="pd-orig">（公有领域原典：Smiles、斯多葛、孔子老子……）不参与比对，出处由 tools/lint.py 对 source/pd/ 核对。"""
import glob, os, re, runpy, sys
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if "--max-quotes" not in sys.argv: sys.argv += ["--max-quotes", "2"]
sys.argv += ["--skip-class", "pd-orig"]
sys.argv[1:] = [os.path.abspath(a) if os.path.exists(a) else a for a in sys.argv[1:]]
ovl = os.path.join(root, "source/ovl")
os.makedirs(os.path.join(ovl, "source/text"), exist_ok=True)
for f in glob.glob(os.path.join(root, "source/text/*.txt")):
    g = os.path.join(ovl, "source/text", os.path.basename(f))
    if os.path.exists(g) and os.path.getmtime(g) >= os.path.getmtime(f): continue
    s = open(f, encoding="utf-8").read()
    s = re.sub(r"\[\^\d+\]", "", s)
    s = re.sub(r"(?m)^(?:\[\d+\] )?(?:\{[QE]\} )?", "", s)
    s = re.sub(r"(?m)^---$", "", s)
    open(g, "w", encoding="utf-8").write(s)
os.chdir(ovl)
runpy.run_path(os.path.expanduser("~/tutorials-deploy/scripts/overlap.py"), run_name="__main__")
