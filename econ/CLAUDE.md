# Economics: A Very Short Introduction · 导读

- 书：Partha Dasgupta, *Economics: A Very Short Introduction*（Oxford University Press, 2007）。Calibre id **6861**（EPUB），`source/calibre`。
- 译本：《牛津通识读本：大众经济学》，叶硕、谭静译，译林出版社 2013（ISBN 9787544729697，书前有林毅夫的序言）。Calibre id **6853**（EPUB），`source/calibre-zh`。
- 网址 https://t.miaowuao.cn/econ/ ，目录 `econ/`，localStorage 键前缀 `ec-`，共享脚本 `assets/ec.js`（E 步建）。骨架照 Systems（译本为主、英文词条、逐段勘误、今天怎么看 / 本站怎么看、pack.sh），「书里的人和研究」照 eng。
- 原书结构：Preface、Prologue（贝基和德丝塔两个孩子）、8 章、Epilogue、Further reading，约 4.8 万词。**章内有小标题**（h3/h4/h5，译本一一对应），第 5 章没有小标题。
  12 张图：10 张照片（图 1–4 在 Prologue，图 5、7、9–12 在第 2–6 章），图 6、图 8 是示意图；3 张表（原书和译本都是图片，已转写）。

## 用户的回答（2026-11-26）

- 卡在哪：**经济学概念和机制、主线和背景、今天怎么看、英文词条，四样都要**。
  - 概念：「先用中文过一遍」的概念块，加几个能改参数的模拟器（全书定好数量）。用户对经济学了解不多（记忆 user-econ-novice）：讲清概念、标出过时的说法、给最短读法。
  - 主线和背景：全书靠贝基和德丝塔串起来，讲各章在论证里的位置；书里的人和研究也要讲。
  - 今天怎么看：书是 2007 年写的，在金融危机之前。讲之后的变化，另加「本站怎么看」（记忆 views-with-commentary、reader-for-joy）。
  - 英文：要英文词条，「记下」接跨书词本。
- 怎么读：**简体译本电子书为主，对着英文原版读**。页头和分节地图给译本小标题（也给原书的），不写页码；每页一节逐段做译本勘误，全站汇总（记忆 translation-errata）。
- 提前知道内容：**没坏处，不设分界线**；只有模拟器和题目要先猜，答案折叠。
- 原书和译本都是商业出版物，全套版权红线。
- 部署：**到 I 步直接做，做完告诉用户**（首页卡片、同步白名单、接词本、推送；这个授权只管这一本书）。
- 样板：**不看**（记忆 skip-sample-review）。F 步写完样板照样审读，不停下来等用户。额度照仓库默认：G＋H 一批 3–6 页，一批一个会话。

## 页表、怎么改、怎么验

- 页（`tools/gen_chapters.py` 的 `PAGES`）：`in`（引言）、`01`、`02a`（§0–5）`02b`（§6–12）、`03`、`04`、`05`、`06`、`07a`（§0–5）`07b`（§6–10）、`08a`（§0–6）`08b`（§7–12）；
  `00` 开读之前（主编页：Preface、林毅夫序言、最短读法）、`ep` 后记（主编写的轻量页，七节）。样板页 `04`（主编写）。
- 模拟器 6 个：02a 守约还是毁约、02b 大家生几个、03 两段关系捆在一起、04 供给和需求、07a 一百年后的一块钱、08b 选谁（默认要复现的数见 `AUTHORING.md`）。小节十三个。
- 第 5 章原书没有小标题：`tools/extract.py` 的 `SPLIT` 按段分了 7 节（两边各 24 段，按序号对齐），节名前标「〔本站分节〕」。
- 节：`source/SECS.tsv`（章 节 本站节名 档 line zs）由底稿填；改了跑 `python3 -I tools/gen_chapters.py`。`assets/chapters.js` 是生成的，不手改（t、d、`EC_READY` 由 `tools/accept.py` 填）。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`（引用上限 2）、`node tools/check.mjs chapters/<页>.html`；模拟器页加 `node tools/sim<页>.mjs`。lint 的「？」是嫌疑，作者在报告里逐条答。
- 阅读包：`sh tools/pack.sh <页>`、`sh tools/pack.sh --review <页>`，输出在 `source/pack/`。进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`。

## 文件

- `tools/extract.py` → `source/text/`：`front.txt`（Preface）、`00.txt`（Prologue）、`01–08.txt`、`09.txt`（Epilogue）、`back.txt`（Further reading）；
  `zh/` 下同号的译本，外加 `zh/lin.txt`（林毅夫序言，译本独有）；`index.tsv` 一节一行（74 节，含第 5 章本站分的 6 节；原书和译本的节号一一对应）。
  格式写在脚本开头：`## §k` 小标题（`###`、`####` 是下级），`§0` 是章开头；英文 `[k]` 段号；`{图：}`、`{F}` 图注、`{T}` 表格；`*斜体*`、`^上标`、`_下标`。
- `source/imgtext/` 是 6 张表格图片的转写（en-、zh-），提取时并进去。表下的注、出处、表 3 的「各规则下的当选人」，译本排成图片下面的文字，没有漏。
- `source/epub/`、`source/epub-zh/` 是解开的两份 epub。原书第 3 章的分数 2/7 是小图片 `images/00009.jpg`，已换成文字。

- 底稿 `source/line/00–09.md`（`source/LINE-TASK.md` 派的，按页分一级标题，模拟器的算数脚本 `source/line/sim<页>.py`）；`source/LINE.md` 是全站分工（概念归哪页、术语、模拟器的裁定）。
  作者说明 `source/BRIEF.md`，审读说明 `source/REVIEW.md`，取图说明 `source/IMG-TASK.md`，照片清单 `source/img/<页>.md`。

## 上线

- 2026-11-28 上线，14 页（13 页＋00）。首页卡片 `data-progress="ec-done-:14"`；同步白名单（`sync.js` 的 `PREFIXES`、`sync_server.py` 的 `KEY_RE`）已加 `ec-`；词本 `words.html` 的 `BOOKS` 加了 `ec`，两处正则加了 `ec`，词本的页 id 正则加了 `ep`。
- 改页面以后：三项检查 → `git add econ/` 提交推送 → `~/tutorials-deploy/scripts/check-site.sh econ index.html chapters/<页>.html`。改了词条、概念、今天怎么看，汇总页自动跟着变，不用另改。

进度和待办在 `NEXT_STEPS.md`。
