# 塞涅卡选本（Seneca）· 全文对照＋导读

- 内容：《论生命之短暂》全文（01–03 页）＋《致路奇利乌斯书信》十五封（04–15 页），英中对照＋导读＋英文词条。**书库里没有**，没有 `source/calibre`。英文底本：短论 Stewart 1889（古腾堡 #64576），书信 Gummere 1917/1920（英文维基文库）；拉丁文核对用 The Latin Library，都在 `source/raw/`，都是公版。中文是本站新译，译者、作者、审读员都不看有版权的译本（Campbell、Costa、Graver & Long、Basore、中文各家）。
- 网址 https://t.miaowuao.cn/seneca/ ，目录 `seneca/`，localStorage 键前缀 `sn-`，共享脚本 `assets/sn.js`。骨架、流程照 `montaigne/`，英文词条照 `lily/`。

## 用户的回答（2026-12-25，B 步）

- 篇目：「短论＋约 15 封信」，约 3 万英文词。
- 要什么（四样都选）：说清他到底在劝什么；塞涅卡这个人的故事；罗马人的日子和典故；今天怎么看（附本站评论）。
- 站上读中文全文，英文并排，**加英文词条**，接词本。
- **做完直接上线，一个会话做完**（首页卡片、同步白名单、推送都不用问；授权只管这本书），样板不停下等。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js`：`SN_PAGES` 15 页，`SN_BOOKS` 是篇名和原书位置（篇号＝页号），`SN_PARTS` 分四组；`00` 开读之前是主编页。没有小演示、没有剧透线。
- 段号 `10.3`＝第 10 页第 3 段，锚点 `#s10.3`；由 `tools/extract.py` 定（书信照原书小节，短论的切点在 `SPLITS`），改了切分要重跑全部。段号对应原书哪一节，查 `source/text/index.tsv`。
- **全文块**由 `python3 -I tools/gen_text.py <页>` 从 `text/zh/<页>.txt`、`text/marks/<页>.txt`、`text/heads.txt`（两封信的分界、15 页开头的提醒）和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`。
- 底本的印刷错误在 `tools/fixes.tsv` 改，再跑 `extract.py` 和 `gen_text.py --all`。
- 规范 `AUTHORING.md`（自足），样板 `chapters/10.html`，译名 `GLOSSARY.md`，分工和全站统一的史实 `source/LINE.md`。
- 每页检查：`sh tools/check_page.sh <页>`（lint 会核词条的原句是不是照抄）；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 加了照片跑 `python3 -I tools/imgsize.py chapters/*.html index.html`。
- 14、15 页谈到自杀：不写方法，不美化，求助电话 12356 留着（2025 年 5 月起全国统一，各地每天至少 18 小时）。

进度和待办在 `NEXT_STEPS.md`。
