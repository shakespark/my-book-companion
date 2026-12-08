# Letters to Lily · 导读

- 书：Alan Macfarlane, *Letters to Lily: On How the World Works*（Profile Books, 2005）。Calibre id **5577**（MOBI，用户 2026-12-08 在 Calibre 里转了 EPUB），`source/calibre`。
- 译本：《给莉莉的信：关于世界之道》，管可秾、严潇潇译，商务印书馆 2006，简体（据 2005 年英文版译出）。Calibre id **6697**（AZW3，已转 EPUB），`source/calibre-zh`。
  译本独有：作者「致中国读者」、严潇潇「译后记」；151 条译注（全是译注，原书没有注；译本放在每束末尾，提取时挪回各封信）；每封信开头一张小插图（原书没有）。
- 原书结构：30 封信分 8 束（束页只有标题），约 8.4 万词、译本 15.4 万字；每封 1700–4300 词，信内有小标题（共 180 个，两边一一对应），§0 是第一个小标题之前的正文。
- 网址 https://t.miaowuao.cn/lily/ ，目录 `lily/`，localStorage 键前缀 `ll-`，共享脚本 `assets/ll.js`（E 步建）。骨架照 econ（译本为主、英文词条、逐段勘误、今天怎么看 / 本站怎么看、pack.sh）；econ 的「书里的人和研究」这里叫「书里的人、地方和事」。

## 用户的回答（2026-12-08）

- 卡在哪：**概念和机制、书里的人和事和背景、今天怎么看、主线和结构，四样都要**。
  - 概念：人类学、社会学的概念（亲属、信任、市场、宗教、国家……）先用中文过一遍，配「主流看法 / 作者的看法 / 本站的评论」看法块（记忆 views-with-commentary）。
  - 背景：书里举的各地民族、历史事件、英国 / 日本 / 中国的例子，配维基照片。
  - 今天怎么看：书是 2005 年写的，讲之后的变化，另加「本站怎么看」（记忆 reader-for-joy）。
  - 主线：几十封短信串成什么论证，全书分几段，每页标出所在的位置。
  - 英文：**要英文词条**，「记下」接跨书词本。
- 怎么读：**中译本为主，对着英文原版读**。页头和分节地图给两边的标题，不写页码；每页一节逐段译本勘误，全站汇总（记忆 translation-errata）。
- 提前知道内容：**没坏处，不设分界线**；只有模拟器和题目先猜，答案折叠。
- 原书和译本都是商业出版物，全套版权红线。
- 部署：**到 I 步直接做，做完告诉用户**（首页卡片、同步白名单、接词本、推送；授权只管这一本书）。
- 样板：**不看**（记忆 skip-sample-review）。F 步样板照样审读，不停下等用户。额度照仓库默认：G＋H 一批 3–6 页，一批一个会话。

## 页表、怎么改、怎么验

- 页：**一封信一页**，页 id `01`–`30`（`tools/gen_chapters.py` 的 `PAGES`，章就是信）；`00` 开读之前（主编页：作者、致中国读者、译后记、全书地图、最短读法）。全书的线就是原书 8 束（`LL_PARTS`）。
  30 页都是完整页，不做轻量页（用户 2026-12-08 定的：书短，额度不用省）。
- 样板页 `21`（人们为什么辛勤劳作？，主编写）。模拟器 2 个：21 多一双手多收多少（收益递减，麦和稻）、23 一对夫妻能留下几个孩子（默认复现 §0 的 12 胎、6 个；英格兰晚婚、四分之一不婚）。
- 01 通篇没有小标题：`extract.py` 的 `SEP_SPLIT` 在分隔花饰处切成 §0–§4，节名「（没有小标题·本站分节 k）」，底稿起本站节名。
- 节：`source/SECS.tsv`（章 节 本站节名 档 line zs）由底稿填；改了跑 `python3 -I tools/gen_chapters.py`。`assets/chapters.js` 是生成的，不手改（t、d、`LL_READY` 由 `tools/accept.py` 填）。§0 的 zs 去掉了「亲爱的莉莉：」（每封都这样开头）。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`（引用上限 2）、`node tools/check.mjs chapters/<页>.html`；模拟器页加 `node tools/sim<页>.mjs`。lint 的「？」是嫌疑，作者在报告里逐条答。
- 阅读包：`sh tools/pack.sh <页>`、`sh tools/pack.sh --review <页>`，输出在 `source/pack/`。进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`；验收记录 `source/ACCEPTANCE.md`。

## 文件

- `tools/extract.py` → `source/text/01–30.txt`、`zh/01–30.txt`、`zh/cn.txt`（致中国读者）、`zh/after.txt`（译后记）、`index.tsv`（214 节，一节一行）。格式写在脚本开头。
- 译注：译本把一束的注放在这一束最后一封信后面、一束之内连续编号，`extract.py` 挪回引用它的那封信（注号照译本）。勘误多一类「译注」。
- `source/epub/`、`source/epub-zh/` 是解开的两份 epub。`source/.venv`（Pillow）给 `fetch_img.py` 用。

## 上线（2026-12-08）

- 31 页（00＋01–30）全部上线，`LL_READY` 齐。首页卡片 `ll-done-:31`；同步白名单 `ll-`（`sync.js`、`sync_server.py`）；词本 `words.html` 的 `BOOKS.ll`（页名「第 N 封」）和两处前缀正则。
- 改页面以后：三项检查（00 只跑 overlap、check），汇总页 `check.mjs`，提交 `git add lily/` 后推送，`~/tutorials-deploy/scripts/check-site.sh lily index.html chapters/21.html`。
- 00 是主编页，`pack.sh` 不认 00；审读员读的清单在 `source/reports/00.md` 开头。

进度和待办在 `NEXT_STEPS.md`。
