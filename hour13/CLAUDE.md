# The 13th Hour · 英文伴读（小说）

- 原书：Richard Doetsch, *The 13th Hour: A Thriller*（Atria 2009，ASIN B002ZKKYFY，和用户 Kindle 上的同一版），约 10.4 万词。Calibre id **6417**，`source/calibre`。
  章号倒着排：作者的话 → 12（7 月 28 日晚 9:22）→ 11 … → 1（早上 10 点）→ 13（晚 10 点）→ Epilogue。每章倒退一小时。
- 中译本：《第13个小时》，舒灵译，重庆出版社 2014 年 7 月。Calibre id **6867**，`source/calibre-zh`。章节一一对应，**有删节**（第 12 章少 38 段，别的章少几段；译者另加了 `※※※` 分隔，不跟原书）。
- 不用的：6868（Pocket 版 epub，正文和 6417 一样）；**6812 书库里写 The 13th Hour，其实是 2022 年的另一本 *The 13th Hour: Chaos*（Permuted），情节不同**。
- 网址 https://t.miaowuao.cn/hour13/ ，目录 `hour13/`，localStorage 键前缀 `th-`，共享脚本 `assets/th.js`。
- 骨架照 selfimp（英文 Kindle、节开头词给 Kindle 搜、pack.sh / status / peek / accept、lint 框架），`.zhv` 和「不和译本连续 12 字相同」照 Algernon。

## 用户的回答（2026-12-09，B 步）

- 用户很喜欢这本小说，**中文读过两遍**（就是舒灵译本），现在想读英文版。
- 卡在哪（四样都要）：**语言**（惊悚小说口语、行话、枪械和古董词）、**倒着走的时间线**（这一小时 Nick 知道什么、改了什么，全书时间线）、**伏笔和细节**（重读的乐趣：哪句早埋了线索、重复场景原文的差别）、**美国背景**（纽约郊区、警察和司法程序、物件，配维基照片）。
- 提前知道内容：**没有坏处**，用户知道全部情节。不设读前 / 读后分界，伏笔可以直接点出后面怎么用上。
- 怎么读：**英文 Kindle**。`.loc` 必须一字不差（读者拿它搜索），单个生词不收。
- 译本：**难句附舒灵译本的译法**（`.zhv`），另**标出译本删掉或改了意思的地方**，搜索词给被删那句的前一句（英文、译本各一句，见记忆 anchor-before-deletion）。用户不是逐段对着译本读，不做逐段勘误。
- 原书：商业出版，原书和译本都适用全套版权红线。
- 部署：**到时候直接做，做完告诉用户**（首页卡片、同步白名单、推送上线；只限这本书）。
- 样板：照常，F 步写完给用户看，等认可再铺开。

## 页表、怎么改、怎么验

- 页（`tools/gen_chapters.py` 的 `PAGES`，按阅读顺序）：12 11 10 09 08 07 06 05a 05b 04a 04b 03 02a 02b 02c 01a 01b 13，共 18 页，加主编页 00「开读之前」（作者的话、人物表、钟带怎么读，锚点 `#clock`）。13 含后记（提取时后记接在 13.txt 末尾当 §4）。样板页 `chapters/10.html`。不做模拟器。
- 节就是原书的场景分隔（110 节；书里唯一的插图是信末的怪文字，07、11、13 各一次，不算分隔），不由本站分。`source/SECS.tsv`（章、节、本站节名、谁的场面）由底稿填；开头词 en 由脚本从原文取、保证全书唯一，小型大写还原成普通大小写。改了跑 `python3 -I tools/gen_chapters.py`，它生成 `assets/chapters.js`（不手改；t、d、`TH_READY` 由 `tools/accept.py` 填）和 `source/PAGES.tsv`（各页英文、译本的段号范围，拆页处译本段号是手工对的）。
- 每页八节，见 `AUTHORING.md`：这一小时（钟带、`.gist`、章的第一页有 `.loop`「Nick 这一轮」）、分节地图、书里的人和美国背景（人物卡带舒灵译名）、原文里的词和句（20–40 条，`.zhv` ≤8）、伏笔和回声（`.clue` 埋、`.payoff` 接上，同一个 id，登记在 `source/CLUES.tsv`，落在这一页的每条都要有卡；`.payoff`、`.echo` 用 `data-ch` 引之前读过的章）、译本删改（`.cut`，搜索词给前一句：英文 `.loc`、译本 `.zloc`）、检查一下理解、精彩回顾。
- 汇总页：`recap.html`、`timeline.html`（收 `.loop`）、`clues.html`（收 `.clue`、`.payoff`、`.echo`）、`zh.html`（收 `.cut`）、`people.html`（收人物卡），都由 `th.js` 从已收的页里抓。
- 每页三项检查：`python3 -I tools/lint.py`（和原文比对不分大小写；「？」是嫌疑，作者在报告里逐条答）、`python3 -I tools/overlap.py`（引用上限 3，先洗掉段号和星号，缓存在 `source/ovl/`）、`node tools/check.mjs`。
- 阅读包：`sh tools/pack.sh <页>`（作者）、`sh tools/pack.sh --review <页>`（审读员）。进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`。底稿的任务说明在 `source/LINE-TASK.md`。

## 原文

- `python3 -I tools/extract.py` → `source/text/NN.txt`（NN 是原书章号，`an` 作者的话；尾声接在 `13.txt` 末尾当 §4）和 `source/text/zh/`（同样编号，`{注}` 开头的是译注）。
  `## §k` 是原书的场景分隔（epub 里不印符号，靠下一段开头空一段、前几个词小型大写认出来），节名是原书的时间戳（第 3 章是 NOON）或 `• • •`；段号整章连续。斜体写 `*…*`。

## 上线（2026-12-10）

- 首页卡片在 `~/tutorials-home/index.html`（`data-progress="th-done-:19"`，18 页＋00；标签里的条数是上线时数的）；同步白名单 `th-` 在 `sync.js` 和服务器 `KEY_RE`；词本 `words.html` 的 `BOOKS.th` 和两处前缀正则。
- 改页面：改完跑三项检查，`git add hour13/` 提交推送，`~/tutorials-deploy/scripts/check-site.sh hour13 index.html chapters/<页>.html`。改了某轮的结局，回头看 00 的「全书时间线」表和 `source/LINE.md` 第二节。

## 进度和待办

在 `NEXT_STEPS.md`。
