# Programming Pearls, Second Edition（编程珠玑，第 2 版）

- 作者 Jon Bentley。Calibre id **6889**（EPUB），`source/calibre`。商业出版物，全套版权红线（原书和译本都是）。
- **译本（用户读的就是这份）**：《编程珠玑（第2版·修订版）》，黄倩、钱丽艳 译，刘田 审校，`source/zh/编程珠玑.epub`。
  从纸书扫描 PDF 识别，另一个 AI 校对过两轮，主编复查过；纸书印错也已在里面改正。同目录有扫描 PDF（280 页，没有文字层，PDF 页 = 书页 + 15），
  全书识别文字在 `source/ocr-zh/<PDF 页>.json`，可以 grep 找页。
- 目录 `pearls/`，网址 https://t.miaowuao.cn/pearls/ 。localStorage 键前缀 `pp-`（同步白名单见 `NEXT_STEPS.md`），共享脚本 `assets/pp.js`。
- 进度和待办在 `NEXT_STEPS.md`。

## 用户在 B 步的回答（2027-01-02）

- **重点三样**：算法演示（能单步执行，先猜再看）、练判断力的原创题（找错、估算、选方案，先想后看答案）、今天怎么看（哪些建议过时、哪些还成立，附本站评论）。
  没选「主线、人物背景和英文词条」：不做词条、不接词本，人物背景只在看懂正文需要时一句带过。
- **怎么读：只读中译本电子版**。指路用译本的节号、小标题和开头几个字；不写页码，不给英文地标。术语用译本的译法。
- **页面上不写译文勘误，也不提译本哪里错了**，只按正确的意思写。写作中发现的译文问题记进 `source/zh/写作中发现的译文问题.md`，
  网站上线后用户让另一个 AI 照它更新电子版。作者在报告里列「译文问题」一节，主编核过再并进去。
- **范围**：前言、15 章、两篇跋；习题、提示和答案并进各章（挑值得做的讲思路，不照抄答案）；附录 B 估算测试（做成原创互动测验，配第 7 章）；
  附录 C 时空开销、附录 D 调优法则（速查页，对照今天的机器）。附录 A、E 不做。
- **上线**：已授权做完直接上线（首页卡片、同步白名单、推送部署），只管这本书。**样板页不用给用户看**，照常审读，结果写进 `BRIEF.md`。

## 原文

- `python3 -I tools/extract.py` 生成 `source/text/`（英文）和 `source/text/zh/`（译本），文件和节号一一对应，说明在脚本开头。不手改。
  01–15 = 各章，`## §k` 就是原书的 n.k 节，§0 是章首；00 前言和各部分引言，16 跋，17 附录，18 提示，19 答案（§k = 第 k 章）。`index.tsv` 一节一行。
- 英文 EPUB 的代码把 `l` 和 `1` 认混了很多，提取时照译本改了 46 块；改不了的列在 `source/code_diff.txt`。代码以译本为准，有疑问看扫描。
- 译本的更新版拷进来后，重跑一遍提取。

## 页表、怎么改、怎么验（E 步定，2027-01-02）

- 页（`tools/gen_chapters.py` 的 `PAGES`）：`01`–`15` 一章一页，不拆；主编写的轻量页 `ep` 两篇跋、`qz` 附录 B 估算测验、`ct` 附录 C、`rl` 附录 D、`00` 开读之前。
  汇总页 `recap` `terms` `drills`（可按找错 / 估算 / 选方案筛）`today`，自动收各页的块。骨架照 `systems/`，去掉了英文词条、译本勘误、检查题。
- 样板页 `chapters/04.html`。十一节，见 `AUTHORING.md`；概念归哪页、术语、各页线索在 `source/LINE.md`。
- **单步演示**：除 06 外每章一个，共用 `assets/pp.js` 的 `PP.stepper`（用法在它的注释里），作者只写算法。自测 `tools/sim<页>.mjs`，工具在 `tools/simlib.mjs`。
- `source/SECS.tsv`（档、一句话）改了就跑 `python3 -I tools/gen_chapters.py`；`assets/chapters.js` 是生成的，不手改（标题、一句话、`PP_READY` 用 `tools/accept.py` 填）。
- 每页四项检查一条命令并行跑：`sh tools/checks.sh <页> [<页>…]`；分开跑是 `python3 -I tools/lint.py`、`python3 -I tools/overlap.py`、`node tools/check.mjs`、`node tools/sim<页>.mjs`。改了共享脚本、样式，先跑 `source/demo.html`（各种画面）和 `source/fixture/chapters/04.html`（整页假页），`node source/simdemo.mjs <输出目录>`。
- 阅读包 `sh tools/pack.sh [--review] <页>`；进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`。报告里的译文问题并进总表：`python3 -I tools/merge_errata.py <页>`。
