# 蒙田随笔（Montaigne, Essais）选本 · 全文对照＋导读

- 内容：《随笔集》选 12 篇，一篇一页，英中对照＋导读。**书库里没有**，没有 `source/calibre`；英文底本是古腾堡 #3600（Cotton 译，Hazlitt 编，1877），法文核对用法文维基文库的「波尔多本」，都在 `source/raw/`，都是公版。中文是本站新译，译者、作者、审读员都不看有版权的译本（Frame、Screech、中文各家）。
- 网址 https://t.miaowuao.cn/montaigne/ ，目录 `montaigne/`，localStorage 键前缀 `mt-`，共享脚本 `assets/mt.js`。骨架、流程照 `candle/`（蜡烛的故事），路线图照 `symposium/`。

## 用户的回答（2026-12-25，B 步）

- 篇目：「精选 12 篇」：9 篇整篇，《论儿童教育》《雷蒙·塞邦赞》（谈动物）《论经验》（肾结石＋结尾）节选。
- 要什么（四样都选）：帮我抓主线；人物和典故；蒙田这个人的故事；今天怎么看（附本站评论）。
- 站上读中文全文，英文并排；不要英文词条，不接词本。
- **做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书），样板不停下等，一个会话做完。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js`：`MT_PAGES` 12 页（`01`–`12`，一篇一页），`MT_PARTS` 分四组，`MT_BOOKS` 是篇名和卷章；`00` 开读之前是主编页。没有小演示、没有剧透线。
- 段号 `4.3`＝第 4 篇第 3 段，本站编的，锚点 `#s4.3`；由 `tools/extract.py` 定（选哪几段在 `ESSAYS`），改了切分要重跑全部。节选略去了什么写在 `text/cuts.txt`。
- **全文块**由 `python3 -I tools/gen_text.py <页>` 从 `text/zh/<页>.txt`、`text/marks/<页>.txt`、`text/cuts.txt` 和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`（`// 英文开头` 切对齐小块，`>> 诗 —— 出处` 是引文）。
- 规范 `AUTHORING.md`（自足，不用读公共规范），样板 `chapters/05.html`，译名 `GLOSSARY.md`，分工和全站统一的史实 `source/LINE.md`。
- 每页检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`、`node tools/check.mjs chapters/<页>.html`；合起来 `sh tools/check_page.sh <页>`；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 加了照片跑 `python3 -I tools/imgsize.py chapters/*.html`。

进度和待办在 `NEXT_STEPS.md`。
