# 蜡烛的故事（Michael Faraday, The Chemical History of a Candle）· 全文对照＋导读

- 内容：六讲全文＋附录《铂》，英中对照＋导读。**书库里没有**，没有 `source/calibre`；底本是古腾堡 #14474（Chatto & Windus 1908，Crookes 编），在 `source/raw/`。原书 38 幅插图取自 Wikisource。都是公版。中文是本站新译，译者、作者、审读员都不看现成中译本。
- 网址 https://t.miaowuao.cn/candle/ ，目录 `candle/`，localStorage 键前缀 `cd-`，共享脚本 `assets/cd.js`。骨架、流程照 `symposium/`（会饮），把「人物 / 论证路线」换成了「先认几样东西 / 这一页的实验」，加了小演示和「在家试一试」（汇总页 `home.html`）。

## 用户的回答（2026-12-25，B 步）

- 要什么（四样都选）：看懂每个实验；化学概念从头讲；今天怎么看（附本站评论）；在家能做的小实验。
- 站上读中文全文（英文并排）；不要英文词条，不接词本；连《铂》也收。
- **做完直接上线**（首页卡片、同步白名单、推送都不用问；授权只管这本书）。额度充足，一个会话做完；取不到的图先跳过，以后另开会话补。

## 页表、怎么改、怎么验

- 页表在 `assets/chapters.js` 的 `CD_PAGES`：14 页，一讲两页（`1a`–`6b`），附录 `7a` `7b`；`00` 开读之前是主编页。有小演示的 8 页：2a 2b 3a 4a 5a 5b 6b 7b（`assets/sim-<页>.js`，测试 `tools/sim-<页>.mjs`）。
- 段号 `1.3`＝第 1 讲第 3 段，本站编的，锚点 `#s1.3`；由 `tools/extract.py` 定，改了切分要重跑全部。
- **全文块**由 `python3 -I tools/gen_text.py <页>` 从 `text/zh/<页>.txt`、`text/marks/<页>.txt` 和 `source/text/` 生成，不手改；译文格式见 `tools/TRANSLATE.md`（`// 英文开头` 切对齐小块，`{fig n}` 放图）。
- 规范 `AUTHORING.md`（自足，不用读公共规范），样板 `chapters/2a.html`，译名 `GLOSSARY.md`，分工和全站统一的数 `source/LINE.md`。
- 每页检查：`python3 -I tools/lint.py chapters/<页>.html`、`python3 -I tools/overlap.py chapters/<页>.html`、`node tools/check.mjs chapters/<页>.html`，有小演示的加 `node tools/sim-<页>.mjs`；看图用 `node tools/crop.mjs <页>`。进度 `sh tools/status.sh`。
- 在家的实验改动要先过安全：规矩在 `AUTHORING.md` 第 7 节。

进度和待办在 `NEXT_STEPS.md`。
