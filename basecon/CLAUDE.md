# Basic Economics · 导读

- 书：Thomas Sowell, *Basic Economics: A Common Sense Guide to the Economy*，**第 5 版**（Basic Books 2015）。Calibre id **6323**（EPUB 是用户 2026-12-23 从 MOBI 转的），`source/calibre`。
  书库里还有第 4 版（id 2209），不用。
- **译本（读者读的）**：《经济学的思维方式》，**吴建新 译**，后浪 / 四川人民出版社（ISBN 978-7-220-10830-3），也是第 5 版。Calibre id **6886**（EPUB），`source/calibre-zh`。
  **这份电子书是两本书的合集**：第一册才是这本；第二册《现实应用篇》（张莹译，8 章）是另一本书 *Applied Economics*，书库里没有英文版，**这次不做**，只在相关的章提一句「想接着读看第二册哪章」。
  另有海恩等人的同名书《经济学的思维方式》（id 1935、6493），和这本无关，页面里要说清是索维尔这本。
- 网址 https://t.miaowuao.cn/basecon/ ，目录 `basecon/`，localStorage 键前缀 `be-`，共享脚本 `assets/be.js`。
  骨架照 econ（译本为主、逐段勘误、概念块、模拟器、今天怎么看 / 本站怎么看），「核心页 + 轻量页」和最短读法照 wealth。
- 原书结构：前言、致谢、27 章分七部分（第 1 章在七部分之前）、书后思考题、1032 条书后注。正文约 22 万词，译本约 39 万字。
  章内有大节、小节两级小标题，和译本一一对应（235 节）。全书没有图，只有第 21 章两张表。

## 用户的回答（2026-12-23）

- 范围：只做第一册。
- 卡在哪（四样都要）：
  - **经济学概念和机制**：先用中文讲一遍概念，加几个能改参数的模拟器。用户对经济学了解不多（记忆 user-econ-novice）。
  - **主线和例子的背景**：这一章在全书论证里的位置；书里的美国制度、苏联旧事、人物和研究。
  - **另一边怎么说**：索维尔是自由市场派，立场鲜明。有争议处讲主流看法、反方证据，加本站评论（记忆 views-with-commentary、reader-for-joy）。
  - **今天怎么看**：2015 年以后的变化。
- 怎么读：**中译本为主**。用译本小标题和开头几个字指路，不写页码。每页一节译本勘误，全站汇总（记忆 translation-errata），**译本悄悄删改的地方也收**。
- **不要英文词条**（B 步列了选项，用户没选），不接跨书词本。
- 篇幅：**核心约 10–12 章做完整页，其余每章一张轻量页**，给全书最短读法。
- 提前知道内容：没坏处，不设分界线；只有模拟器和题目先猜，答案折叠。
- 原书和译本都是商业出版物，全套版权红线。
- 部署：**到 I 步直接做，做完告诉用户**（首页卡片、同步白名单、推送；只管这一本书）。
- 样板：**不看**。F 步写完照样审读，不停下等用户。

## 文件

- `tools/extract.py` → `source/text/`：`00.txt`（前言、致谢）、`01–27.txt`、`q.txt`（思考题）、`notes.txt`（书后注）、`index.tsv`（一节一行）；`zh/` 下是同名的译本，外加 `zh/post.txt`（出版后记）。
  格式写在脚本开头：`## §k` 大节、`### §k` 小节，`§0` 是章开头；英文 `[k]` 段号；`{引}` 引文；段末 `{注 29}` 对应 `notes.txt`。两边分段不完全相同，只按节对齐。
- `source/epub/`、`source/epub-zh/` 是解开的两份 epub。
- 译本没有收原书的书后注，也没加译注；它的「脚注」是原书作者自己的脚注。

## 页表、怎么改、怎么验

- 29 页＋`00` 开读之前。**完整页 13 张**：02 03 06 08 10 11 13a[§0–7] 13b[§8–11] 17 18 21 23a[§0–5] 23b[§6–14]；**轻量页 16 张**：01 04 05 07 09 12 14 15 16 19 20 22 24 25 26 27。
  页表在 `tools/gen_chapters.py`（`CHAPTERS` `SPLIT` `FULL` `SIM`）。「全书七个部分」就是原书的七部分，第 1 章单算。
- 模拟器 5 个：03 管住房租的十年、10 收入换位、11 最低工资（样板）、17 银行变钱和挤兑、21 比较优势。
- 样板页：完整页 `11`，轻量页 `07`。规范 `AUTHORING.md`（两种页的小节和数量在表里）。
- 节名、档、line、可选的 zs 在 `source/SECS.tsv`，改了跑 `python3 -I tools/gen_chapters.py`。`assets/chapters.js` 是生成的，不手改（标题、一句话、`BE_READY` 由 `tools/accept.py` 填）。
- `00` 是主编页，lint 不查它；页间链接 `python3 -I tools/link_chapters.py`（默认试跑，`--write` 写入）。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`、`node tools/check.mjs chapters/<页>.html`；模拟器页加 `node tools/sim<页>.mjs`。
- 阅读包 `sh tools/pack.sh [--review] <页>`；进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`；验收记录 `source/ACCEPTANCE.md`。

2026-12-24 上线。改完推 `basecon/` 就自动部署。进度和待办（补照片）在 `NEXT_STEPS.md`。
