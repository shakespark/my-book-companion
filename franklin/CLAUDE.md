# 富兰克林《自传》（Benjamin Franklin, Autobiography）· 全文对照＋导读

- 内容：全书十九章，一章一页（01–19），外加附录两页（20《致富之路》节选，21 风筝的信、《哨子》、给马瑟的信；用户中途定了四篇都加），英中对照＋导读＋英文词条。英文底本是古腾堡 #20203（Frank Woodworth Pine 编，纽约 Henry Holt 1916 年，E. Boyd Smith 插图），在 `source/raw/`；章是 Pine 分的。中文是本站新译，译者、作者、审读员都不看有版权的译本（书库里有一本，id 1891，用户定了不用）。Pine 的导言没有收。他为学生删掉的两句（2.25、8.11）照手稿本（古腾堡 #148）补回了。
- 网址 https://t.miaowuao.cn/franklin/ ，目录 `franklin/`，localStorage 键前缀 `bf-`，共享脚本 `assets/bf.js`。骨架、流程照 `happy/`。

## 用户的回答（2026-12-30，B 步）

- 要什么（四样都选）：理清故事线（在哪、几岁、谁是谁）；今天怎么看（他没写的和写得好看的，史家怎么看，附本站评论）；能拿来用的练习；十八世纪背景。
- 全文 19 章。站上英中并排读，加英文词条，接词本。
- **多派子代理，做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书），样板不停下等。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js`：`BF_PAGES` 21 页，`BF_BOOKS` 章名，`BF_PARTS` 本站按人生分的五段；`00` 开读之前是主编页。没有剧透线。第 09 页有一张能打点的美德表（`bf.js` 里的 `virtues`，存在 `bf-virtues`）。
- 段号 `6.3`＝第 6 页第 3 段，锚点 `#s6.3`；由 `tools/extract.py` 定（长段的切点在 `tools/splits.tsv`，`mk_splits.py` 是当初生成它的一次性脚本），改了切分要重跑全部、译文也要跟着改。
- **全文块**由 `python3 -I tools/gen_text.py <页|--all>` 从 `text/zh/`、`text/marks/`（路标）、`text/heads.txt` 和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`。
- 底本的印刷错误在 `tools/fixes.tsv` 改，再跑 `extract.py` 和 `gen_text.py --all`。
- 规范 `AUTHORING.md`，样板 `chapters/02.html`，译名 `GLOSSARY.md`，全站口径、年表、每页「书外面的事」的分派 `source/LINE.md`。
- 十一节里和罗素那本不同的：`#argue` 开头有一行 `p.when`（年份 · 岁数 · 地方）；路线是七类（起头、经过、转弯、办法、失误、感想、落脚）；`#life` 是「书外面的事」；今天怎么看的标签是对得上 / 要补一句 / 对不上 / 有争议。
- 每页检查：`sh tools/check_page.sh <页>`（gen、lint、overlap、check.mjs）；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 加了照片跑 `python3 -I tools/imgsize.py chapters/*.html index.html`。取图用 `../republic/source/.venv/bin/python tools/fetch_img.py`；1916 年版插图在 `source/raw/pg-h/images/`。

## 改页面时留意

- 三层分开：他做过的、他的说法、后人查出来的。1776 年以前不写「美国」。
- 「失误」只标他自己叫 errata 的五处。「第一」「最早」写软。
- 年份照 `source/LINE.md` 的年表；他自己记的年份常错。

进度和待办在 `NEXT_STEPS.md`。
