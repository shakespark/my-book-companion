# 会饮（Plato, Symposium）· 全文对照＋导读

- 内容：柏拉图《会饮》全文 172a–223d，英中对照＋导读。**书库里没有**，没有 `source/calibre`；底本是网上取的公版文本，在 `source/raw/`。
- 网址 https://t.miaowuao.cn/symposium/ ，目录 `symposium/`，localStorage 键前缀 `sy-`，共享脚本 `assets/sy.js`。骨架、工具、流程照 `socrates/`（苏格拉底之死）。

## 版权

- 能整本放：希腊文（Burnet）；W. R. M. Lamb 英译（Loeb 1925，译者 1961 年去世；终身加 70 年的地区 2031 年底才到期）；Jowett 英译（古腾堡 #1600，只作翻译对照，不上页面）。许可原话见 `source/reports/extract.md`；Perseus 电子版按 CC BY-SA 署名（全文块末尾、页脚、首页「关于底本」）。
- 中文全文是本站新译。译者、作者、审读员都不看有版权的译本（中文王太庆、朱光潜、刘小枫等；英文 Nehamas/Woodruff、Gill、Waterfield、Benardete 等）。

## 用户的回答（2026-12-24，B 步）

- 卡在哪（四样都选）：每篇讲辞在说什么；雅典背景；概念和难点；今天怎么看（附本站评论）。
- 收全文。直接在站上读新译，不要英文词条，不接词本，不设分界线（「照样」，沿用苏格拉底之死的答案）。
- 少年爱：译文照实、不遮掩；一张背景卡讲清风俗、年龄和今天为什么不能接受，评论直说。
- **做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书）。多派子代理并行。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js` 的 `SY_PAGES`，九页 `01`–`09`（三组：席间五篇 01–05、苏格拉底 06–07、阿尔喀比亚德 08–09），`00` 开读之前是主编页。没有模拟器、没有揭晓页。分工和全站口径 `source/LINE.md`。
- 一页九节，规范 `AUTHORING.md`，样板用姊妹站 `../socrates/chapters/01a.html`。
- **全文块**由 `python3 -I tools/gen_text.py <页>` 从 `text/zh/<页>.txt`、`text/marks/<页>.txt` 和 `source/text/` 生成，不手改；改了译文或路标就重跑（会改 `assets/chapters.js`，只由主编跑）。
- 译文流程：`tools/TRANSLATE.md` → `tools/TR-REVIEW.md`，译名表 `GLOSSARY.md`，英译委婉处和底本不同处 `source/tables/<页>.txt`。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`、`node tools/check.mjs chapters/<页>.html`。进度 `sh tools/status.sh`，看节 `python3 -I tools/peek.py`。
- 页面里的图片都要写宽高（懒加载时先占住地方，点段号才跳得准）：加了图就跑 `python3 -I tools/imgsize.py chapters/*.html`。

进度和待办在 `NEXT_STEPS.md`。
