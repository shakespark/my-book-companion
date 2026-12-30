# 罗素《幸福之路》（Bertrand Russell, The Conquest of Happiness, 1930）· 全文对照＋导读

- 内容：全书十七章，一章一页（01–17），英中对照＋导读＋英文词条；01 页开头是卷首的惠特曼诗和序。英文底本是古腾堡 #77894（1930 年伦敦初版），在 `source/raw/`；书库里没有这本书。中文是本站新译，译者、作者、审读员都不看有版权的译本。
- 网址 https://t.miaowuao.cn/happy/ ，目录 `happy/`，localStorage 键前缀 `hp-`，共享脚本 `assets/hp.js`。骨架、流程照 `mill/`。

## 用户的回答（2026-12-30，B 步）

- 要什么（四样都选）：理清每章在说什么；今天怎么看（拿今天的心理学证据对，附本站评论）；能拿来用的练习；罗素这个人和 1930 年。
- 站上英中并排读，加英文词条，接词本。手上没有中译本。
- **一个会话做完，做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书），样板不停下等。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js`：`HP_PAGES` 17 页，`HP_BOOKS` 章名，`HP_PARTS` 上下两编；`00` 开读之前是主编页。没有小演示、没有剧透线。
- 段号 `6.3`＝第 6 页第 3 段，锚点 `#s6.3`；由 `tools/extract.py` 定（长段的切点在 `tools/splits.tsv`，`mk_splits.py` 是当初生成它的一次性脚本），改了切分要重跑全部、译文也要跟着改。
- **全文块**由 `python3 -I tools/gen_text.py <页|--all>` 从 `text/zh/`、`text/marks/`（路标）、`text/heads.txt` 和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`。
- 底本的印刷错误在 `tools/fixes.tsv` 改，再跑 `extract.py` 和 `gen_text.py --all`。
- 规范 `AUTHORING.md`，样板 `chapters/06.html`，译名 `GLOSSARY.md`，分工、全站口径和罗素生平 `source/LINE.md`。
- 十一节里和密尔那本不同的：第 6 节是「能拿来用」（`#use`，练习卡），路线的种类里有「药方」。
- 每页检查：`sh tools/check_page.sh <页>`（gen、lint、overlap、check.mjs）；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 加了照片跑 `python3 -I tools/imgsize.py chapters/*.html index.html`。取图用 `../republic/source/.venv/bin/python tools/fetch_img.py`。

## 改页面时留意

- happy 一律「快乐」，书名《幸福之路》；objective interests 译「朝外的兴趣」。
- 不做医疗建议；求助电话 12356 只在 00、01、07、08 页。
- 写作时间和 1929 年股灾的先后不清楚，不写「股灾以后」。
- 罗素本人的照片很多还有版权，只用来源页写明公有领域或 CC 的。

进度和待办在 `NEXT_STEPS.md`。
