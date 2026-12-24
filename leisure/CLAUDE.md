# The Theory of the Leisure Class · 有闲阶级论 · 导读

- 书：Thorstein Veblen, *The Theory of the Leisure Class*（1899）。英文用 Oxford World's Classics 版（Martha Banta 编，2007），Calibre id **6869**，`source/calibre`。
  译本：《有闲阶级论》，凌复华、彭婧珞译，上海译文出版社 2019（Calibre id **6870**，`source/calibre-zh`，有译注、译后记）。**读者读这个。**
  2026-12-10 F 步换的：原定的人大 2017 本（id 6800）在第 4 章后半有七八处把意思译反（「浪费」的定义、炫耀性有闲错成炫耀性消费、准和平漏了「准」），上海译文本这几处都对；蔡受百本（商务，id 1234）也比人大本好，但术语是旧的「明显有闲 / 明显消费」。用户选了上海译文本。
- 网址 https://t.miaowuao.cn/leisure/ ，目录 `leisure/`，localStorage 键前缀 `lc-`，共享脚本 `assets/lc.js`。
- 骨架照 lily（简体译本为主、对着英文、逐段译本勘误、英文词条、本站怎么看、pack.sh）；按段号分节照 selfimp / eng；原典块（`.pd`）照 selfimp / wealth，lint 直接核对 `source/text/`。
- 原书结构：作者序、十四章，正文约 10.6 万词；每章 3.3k–14.2k 词（06 最长，12、14 过万）。**章内没有小标题**，只有九处空行分隔（`{※}`：01 [19] [25]、03 [24]、04 [35]、08 [14]、10 [2]、12 [3] [32] [47]、14 [30]）。节由本站按段号分。
- 版权：**英文正文 1899 年，公版**；牛津版的导言、版本说明、书目、年表、编者注（36 条）有版权，只供查背景。译本（含译注、译后记）有版权。

## 用户的回答（2026-12-10）

- 卡在哪：**概念和术语、主线和结构、背景（1899 年美国镀金时代、书里过时的人种学「野蛮时代」「掠夺文化」、提到的人和事）、英文语言，四样都要**。「今天怎么看」「本站怎么看」每页都做（记忆 views-with-commentary、user-econ-novice、reader-for-joy）。
- 英文：**要英文词条**，照 Fooled / Systems，「记下」接跨书词本。
- 怎么读：**上海译文译本电子书为主**，对着英文读。页头、分节地图给译本的章名和开头几个字，也给英文开头词；逐段译本勘误（记忆 translation-errata、anchor-before-deletion）。
- 提前知道内容：**没坏处，不设分界线**；只有题目和模拟器先猜、答案折叠。
- 公版：**公版原文可整段引用**（同国富论：名段整段放英文配本站译文）。牛津版正文照 1899 年纽约初版重排，所以 lint 直接核对 `source/text/`，不另取古腾堡本（B 里选项写的是古腾堡，D 步看了牛津版的版本说明后改的）；译本句子只在 `.zhv` 里，牛津版的东西不引不转述。
- 部署：**到 I 步直接做，做完告诉用户**（首页卡片、同步白名单、接词本、推送；授权只管这一本书）。
- 样板：**不看**（记忆 skip-sample-review）。F 步样板照样审读，不停下等用户。额度照仓库默认：G＋H 一批 3–6 页，一批一个会话。

## 原文

- 原文：`python3 -I tools/extract.py` 生成 `source/text/`（格式见脚本开头）：`00`–`14.txt` 英文，`zh/` 译本（段号是对应的英文段号；06 有两处译本把两段并成一段，标 `[5-6]`、`[42-43]`，见 `ZH_MERGE`；06 [10] 是牛津版 epub 跨页拆成两段的，已接回，见 `EN_JOIN`；译注在章末 `## 译注`，正文里是 `{注k}`），`zh/after.txt` 译后记，`oup/` 牛津版材料，`index.tsv` 一章一行。
  原文里的 `{编注k}` 是牛津版编者注的位置，原书没有这些注，页面不能说「作者注」。

## 页表、怎么改、怎么验

- 页（`tools/gen_chapters.py` 的 `SPLIT`）：一章一页，8k 词以上、找得到干净话题转折的章拆页，共 21 页＋00：
  01 02 03a[1–23] 03b[24–] 04a[1–19] 04b[20–] 05 06a[1–23] 06b[24–46] 06c[47–] 07 08 09a[1–24] 09b[25–] 10 11 12a[1–31] 12b[32–] 13 14a[1–19] 14b[20–]。
  页界都定了（04 是样板章；其余 E 步暂定，G 准备时九位底稿代理读完全章都没提议挪）。10（8.0k）、13（8.2k）没找到干净的缝，不拆。03 [24]、12 [32] 落在原书空行上。
- 全书五段（`LC_PARTS`，本站分的）：1–2 有闲阶级和金钱竞赛、3–5 两种炫耀、6–7 品味和服装、8–11 掠夺时代的残存、12–14 宗教公益和高等学问。
- 样板页 `04b`（主编写，拆页章的最后一页、带模拟器）。模拟器 2 个：02 攀比的跑步机（02 [16]–[17]：比的是财产名次，财富涨多少都满足不了）、04b 闲着给谁看花钱给谁看（04 [21]–[22]：陌生人多了花钱压过闲着）。
- 页面十四节，比 lily 多一节「原典：凡勃伦的原话」（1–3 块整段英文 ≤220 词＋本站全译）；「书里的人和事」；「今天」从 1945 年算起，「当时」是 1899 年到两次大战之间。
- 节：`source/SECS.tsv`（章 节 段 本站节名 档 line en zs；en、zs 空着由脚本取）由底稿填；改了跑 `python3 -I tools/gen_chapters.py`。页界和原书空行必须落在节首，节要把一章的段分完。`assets/chapters.js` 是生成的，不手改（t、d、`LC_READY` 由 `tools/accept.py` 填）。
- 每页三项检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`（引用上限 2，原典块 `.pd-orig` 自动跳过）、`node tools/check.mjs chapters/<页>.html`；模拟器页加 `node tools/sim<页>.mjs`。
- 阅读包：`sh tools/pack.sh <页>`、`sh tools/pack.sh --review <页>`（按页的段号范围切原文和译本，作者的带这一章的牛津版编者注），输出在 `source/pack/`。进度 `sh tools/status.sh`；验收看节 `python3 -I tools/peek.py chapters/<页>.html`；验收记录 `source/ACCEPTANCE.md`。

改了页面：三项检查都过再 `git add leisure/` 提交推送，`gh run watch` 看部署，最后 `~/tutorials-deploy/scripts/check-site.sh leisure index.html chapters/<页>.html`。

进度和待办在 `NEXT_STEPS.md`。
