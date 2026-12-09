# The Art of Self-Improvement · 导读

- 书：Anna Katharina Schaffner, *The Art of Self-Improvement: Ten Timeless Truths*（Yale University Press, 2021）。Calibre id **6426**（出版社原版 EPUB），`source/calibre`。
  作者是 Kent 大学文化史教授。没查到中译本（2026-12-09 搜了两次，用户也说没有）。有 Audible 有声书（约 11 小时），用户不听。
- 网址 https://t.miaowuao.cn/selfimp/ ，目录 `selfimp/`，localStorage 键前缀 `si-`，共享脚本 `assets/si.js`（E 步建）。
  骨架照 eng（英文电子书、不对译本、章内无小标题由本站分节、英文词条、本站怎么看、pack.sh；「今天怎么看」换成「证据体检」）；「书里的人和作品」照 lily / econ，配维基照片。
- 原书结构：Preface、Introduction、十章、Conclusion，正文约 8.6 万词；每章 6.5k–9.3k 词。
  **章内没有小标题**，只有空行分隔（epub 的 `p.linespace`），每章 6–9 段，每段 400–2500 词。本站分节以空行为界，太长的再按段号拆。
  书后注 467 条，几乎都是出处。印本页码在 epub 里有（`source/text/pages.tsv`），页面不写。

## 用户的回答（2026-12-09）

- 卡在哪：**人和原典背景、证据体检、概念和主线、能拿来用，四样都要**。
  - 人和原典：每章十几个人和书（盖伦、Ficino、Smiles、Carnegie、孔子、老子、斯多葛……）：是谁、原典到底怎么说，配维基照片。作者对东方思想的读法有简化的地方，要补。
  - 证据体检：书里转述的心理学说法（坚毅、成长型思维、意志力、Big Five 和类型测试、正念、积极心理学）证据站不站得住，标结论；书是 2021 年的，「今天怎么看」窗口短，重点放在证据，不是「后来发生了什么」。外加「本站怎么看」（记忆 views-with-commentary、reader-for-joy）。
    作者对文化和政治有批评（The Secret、正念商业化），对实证研究多半照单全收（第 8 章坚毅、成长型思维写成定论；第 1 章说 Big Five「方法上有缺陷」却夸 Insights Discovery「准得吓人」）。
  - 概念和主线：体液说、斯多葛的控制二分、无为、CBT 等先用中文讲清；十个主题怎么串、引论里「五种基本需求」的框架，每页标出所在位置。
  - 五种需求（2026-12-09 用户定）：**保留本站的归类**，每页「读之前」标这一章关乎哪几种，写明「本站的读法」，链回 00 页；书里零星明说过五处（01 [66]、02 [16]、04 [5]、05 [55]、09 [7]），没有系统对应。
  - 能拿来用：每章挑一两个能试的练习，标证据强弱。原书不是方法书，这块由本站补。
  - 英文：**要英文词条**，照 Fooled / Lily，「记下」接跨书词本。
- 怎么读：**英文 Kindle / 电子书**，不对译本，不做译本勘误。`.loc` 和分节开头词要和原文一字不差（读者会拿它搜）；词条只收词典帮不上忙的。
- 提前知道内容：**没坏处，不设分界线**；只有题目先猜、答案折叠。
- 原书是商业出版物，全套版权红线。
- 页数：**一章一页**，不拆。
- 部署：**到 I 步直接做，做完告诉用户**（首页卡片、同步白名单、接词本、推送；授权只管这一本书）。
- 样板：**不看**（记忆 skip-sample-review）。F 步样板照样审读，不停下等用户。额度照仓库默认：G＋H 一批 3–6 页，一批一个会话。

## 页表、怎么改、怎么验

- 页（`tools/gen_chapters.py` 的 `PAGES`）：`01`–`10` 一章一页；`11` 结语是轻量页（`need: ["light"]`）；`00` 开读之前（Preface＋Introduction，主编页，要有 `#map` 全书地图和 `#needs` 五种需求两个锚点，`si.js` 链过去）。
- **不做模拟器**（E 步定的，这本书机制少）。样板页 `chapters/08.html`（第 8 章 Persevere，主编写）。小节十二个，见 `AUTHORING.md`；和 eng 不同的三处：「证据体检：书里的说法站得住吗」（`.today` 卡，书里 / 证据 / 另一边，结论 成立 / 被高估 / 站不住 / 有争议）、「能拿来用：可以试的练习」（`.try` 卡，证据 强 / 中 / 弱，带「试过之后」笔记框）、「书里的人和作品」里的原典块（`.pd`）。
- 原典块的原文只认 `source/pd/*.txt`（公有领域：英文原著或公版英译、古文；底稿或主编放，文件第一行写来源网址）。lint 英文逐词比、中文只比汉字并繁转简（`source/.venv` 里装了 opencc）。
- 节是本站分的：`source/SECS.tsv`（章 节 段 节名 档 line en）。E 步按原书空行生成了骨架（77 节，节名、档、en 都空，5 节超过 1800 词待拆），底稿填；`gen_chapters.py` 查每个空行都落在节界上、en 不跨注号。改了跑 `python3 -I tools/gen_chapters.py`。`assets/chapters.js` 是生成的，不手改（t、d、`SI_READY` 由 `tools/accept.py` 填；每章的 `needs` 写在 `gen_chapters.py` 的 `CHAPTERS` 里，是本站对五种需求的读法）。
- 每页三项检查：`python3 -I tools/lint.py`、`python3 -I tools/overlap.py`（引用上限 2；先把原文的注号、段号、`{Q}` 洗掉，缓存在 `source/ovl/`）、`node tools/check.mjs`。lint 的「？」是嫌疑，作者在报告里逐条答。
- 阅读包：`sh tools/pack.sh <页>`（作者）、`sh tools/pack.sh --review <页>`（审读员），整章原文加书后注那一组，输出在 `source/pack/`。进度：`sh tools/status.sh`；验收看节：`python3 -I tools/peek.py chapters/<页>.html`。
- 汇总页：`recap.html`、`terms.html`（概念）、`evidence.html`（证据体检卡）、`practice.html`（练习卡），都由 `si.js` 从已收的页里抓。
- 原文：`python3 -I tools/extract.py` 生成 `source/text/`（格式见脚本开头）。`00.txt` [29] 的 `socie-ties` 是原书 epub 里就有的断字，不是提取错。
- 00 页的节：`SI_EXTRA` 的 00 带 `sch: 0, secs`（`gen_chapters.py` 第 102 行附近），引论的节进最短读法、00 的分节地图能打勾。00 不进 evidence / practice 汇总（只抓 `SI_PAGES`）。

## 上线（2026-12-09）

- 首页卡片在 `~/tutorials-home/index.html`（`data-progress="si-done-:12"`，标签里的条数是上线时数的）；同步白名单 `si-` 在 `sync.js` 和服务器 `KEY_RE`；词本 `words.html` 的 `BOOKS.si` 和两处前缀正则。
- 改页面：改完跑三项检查，`git add selfimp/` 提交推送，`~/tutorials-deploy/scripts/check-site.sh selfimp index.html chapters/<页>.html`。增删卡片、练习、概念时，00 的证据统计（30 张：4/13/10/3）和首页卡片标签跟着改。
- 进度和待办在 `NEXT_STEPS.md`。
