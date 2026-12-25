# 苏格拉底之死（Plato, Apology · Crito · Phaedo 首尾）· 全文对照＋导读

- 内容：柏拉图《申辩》全文（17a–42a）、《克里同》全文（43a–54e）、《斐多》开头（57a–64a 前半）和结尾（114d–118a）。**书库里没有**（只有一本有版权的《斐多》中译本 id 5819，不看不用），没有 `source/calibre`；底本是网上取的公版文本，在 `source/raw/`。
- 网址 https://t.miaowuao.cn/socrates/ ，目录 `socrates/`，localStorage 键前缀 `sc-`，共享脚本 `assets/sc.js`。骨架和工具照 `republic/`（理想国）改。
- **站上放英中对照全文**（公版），导读穿插在旁边。

## 版权

- 能整本放：希腊文（Burnet）；Harold North Fowler 英译（Loeb 1914，译者 1955 年去世）；Jowett 英译（古腾堡 #1656–1658，只作翻译对照，不上页面）。许可原话和核实经过见 `source/reports/extract.md`；Perseus 电子版按 CC BY-SA 署名（全文块末尾、页脚、首页「关于底本」）。
- 中文全文是本站新译，写明「从英译转译、对过希腊文，不是学术译本」。
- 译者、作者、审读员都不看有版权的译本（中文王太庆、严群、杨绛、吴飞等；英文 Grube、Tredennick、West、Gallop 等）。

## 用户的回答（2026-12-24，B 步）

- 卡在哪（四样都选）：论证路线；雅典背景；概念和难点；今天怎么看（附本站评论，记忆 views-with-commentary、reader-for-joy）。
- 《斐多》收开头＋结尾，中间的灵魂不朽论证在 03b 用一节概述。
- 直接在站上读新译全文，手上没有中译本；不要英文词条，不接词本。提前知道内容没坏处（主编定的），不设分界线。
- **不看样板，全做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书）。额度充足，子代理可以并行多派。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js` 的 `SC_PAGES`：`01a` 17a–24a 开场和神谕、`01b` 24b–28a 盘问美勒托斯、`01c` 28b–35d 为什么不停、`01d` 35e–42a 量刑和临别；`02a` 43a–49e 劝逃、`02b` 50a–54e 法律开口；`03a` 57a–64a 最后一天早上、`03b` 114d–118a 喝下毒药。`00` 开读之前是主编页。没有模拟器、没有揭晓页。分工表 `source/LINE.md`。
- 一页九节（03b 多一节「中间跳过的部分」）：读之前三节 → 全文 → 论证路线、概念 → 今天怎么看 → 本站怎么看 → 精彩回顾。规范 `AUTHORING.md`，样板 `chapters/01a.html`。
- **全文块**由 `python3 -I tools/gen_text.py <页>` 从 `text/zh/<页>.txt`、`text/marks/<页>.txt` 和 `source/text/` 生成，不手改；改了译文或路标就重跑（会改 `assets/chapters.js`，只由主编跑）。原文文件名 `ap` / `cr` / `ph`，篇号对应写在脚本的 `FILE`；《斐多》64a 在 `CUT` 里截断。
- 译文流程：`tools/TRANSLATE.md` → `tools/TR-REVIEW.md`，译名表 `GLOSSARY.md`。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`、`node tools/check.mjs chapters/<页>.html`。进度 `sh tools/status.sh`，看节 `python3 -I tools/peek.py`。
- 页面里的图片都要写宽高（懒加载时先占住地方，点段号才跳得准）：加了图就跑 `python3 -I tools/imgsize.py chapters/*.html`。
- `source/text/` 全部由 `python3 -I tools/extract.py` 从 `source/raw/` 生成，不手改；底本笔误改在它的 FIXES 表。

进度和待办在 `NEXT_STEPS.md`。
