# 密尔《论自由》（J. S. Mill, On Liberty）＋《自传》精神危机一章 · 全文对照＋导读

- 内容：《论自由》全文（01–15 页）＋《自传》第五章全文（16–18 页），英中对照＋导读＋英文词条。英文底本都是公版，在 `source/raw/`（`auto.txt` 是《自传》全书，查生平用）。中文是本站新译，译者、作者、审读员都不看有版权的译本；书库里那两个中译本（id 5951、1802）没有打开过。
- 网址 https://t.miaowuao.cn/mill/ ，目录 `mill/`，localStorage 键前缀 `ol-`，共享脚本 `assets/ol.js`。骨架、流程照 `seneca/`。

## 用户的回答（2026-12-25，B 步）

- 内容：《论自由》全文＋《自传》精神危机一章。
- 要什么（四样都选）：理清论证；密尔这个人的故事；当时的人和事；今天怎么看（附本站评论）。
- 站上中英并排，加英文词条，接词本。
- **做完直接上线，一个会话做完**（首页卡片、同步白名单、推送都不用问；授权只管这本书），样板不停下等。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js`：`OL_PAGES` 18 页，`OL_BOOKS` 页名和原书位置，`OL_PARTS` 分组；`00` 开读之前是主编页。没有小演示、没有剧透线。
- 段号 `9.3`＝第 9 页第 3 段，锚点 `#s9.3`；由 `tools/extract.py` 定（切点在 `tools/splits-1.tsv`、`splits-2.tsv`），改了切分要重跑全部。
- **全文块**由 `python3 -I tools/gen_text.py <页|--all>` 从 `text/zh/`、`text/marks/`（路标）、`text/heads.txt`（献辞、长注的说明）和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`。
- 底本的印刷错误在 `tools/fixes.tsv` 改，再跑 `extract.py` 和 `gen_text.py --all`。
- 规范 `AUTHORING.md`，样板 `chapters/09.html`，译名 `GLOSSARY.md`，分工和全站统一的史实 `source/LINE.md`。
- 每页检查：`sh tools/check_page.sh <页>`（gen、lint、overlap、check.mjs）；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 加了照片跑 `python3 -I tools/imgsize.py chapters/*.html index.html`。

## 改页面时留意

- 术语用「不伤害原则」；2.2 那句照译文引。
- 8.12 那句所谓《古兰经》格言，真正出处没查实，不写。17.6 的德语引文不当歌德原话引。1823 年发避孕传单被捕，史料有争论，写「据说」。孔德那处不说密尔记错了。
- 「野蛮人」「中国停住了」这些话：照译，导读里说清是他那个时代的偏见。
- 16 页讲情绪低落：平实、不渲染，求助电话 12356 留着。13 页讲毒药只讲法律和登记。

进度和待办在 `NEXT_STEPS.md`。
