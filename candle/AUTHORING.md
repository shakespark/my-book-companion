# 蜡烛的故事 · 对照导读：页面编写规范

自足的一份：公共规范里和这本书有关的已经写在这里，不用另读。

## 这本书和它的读者

- 法拉第 1860–61 年圣诞节给孩子讲的六场讲座，边讲边做实验；附 1861 年 2 月给成年听众讲的《铂》。原文公版。
- **读者直接在站上读全文**（本站新译的中文，英文并排）。是好奇的门外汉，**没有化学底子**，为乐趣读，有时用耳朵听。四样都要：看懂每个实验；化学概念从头讲；今天怎么看（附本站评论）；在家能做的小实验。
- 没有分界线，不要英文词条，没有译本勘误。指路就是链到段：`<a class="at" href="#s1.3">1.3</a>`、`<a class="at" href="3b.html#s3.15">3.15–3.17</a>`。

## 参数

- 样板页 `chapters/2a.html`（带小演示 `assets/sim-2a.js`）：结构、组件、语气、密度以它为准。页表 `assets/chapters.js`，分工 `source/LINE.md`，译名 `GLOSSARY.md`。
- 可写的文件：`chapters/<页>.html`（全文块以外）、`text/marks/<页>.txt`、`assets/sim-<页>.js` 和 `tools/sim-<页>.mjs`（有小演示的页）、报告。其余只读。
- 照片只用取图清单 `source/img/<页>.md` 里的；原书插图用 `../assets/img/figNN.png`。**每页至少一张自己画的 SVG**。

## 十节（顺序、标题、id 照页壳，写好一节删掉那句 `p.wip`）

1. `#argue` 读之前：这一页要弄明白什么 —— `<div class="gist"><p>…</p></div>`，≤220 字。这一页要回答的一两个问题，读的时候盯住哪个实验。
2. `#things` 读之前：先认几样东西 —— 2–6 张 `<div class="bg" id="b-英文"><h3>名字 <span class="en">English</span></h3><p>…</p></div>`，每张 ≤200 字：台上的器具、旧名今天叫什么、点名的人。长什么样、干什么用，有图更好。
3. `#fulltext` 全文 —— 脚本生成，不改。你能加的是路标 `text/marks/<页>.txt`：一行 `1.3 | 文字`，≤40 字，只指路不下结论，一页 3–6 条，放在话题转换处。
4. `#exps` 读完：这一页的实验 —— 3–9 张：
   `<div class="exp" id="e-英文"><h3>一句话说这个实验</h3><dl><dt>他做了</dt><dd>…</dd><dt>看到</dt><dd>…</dd><dt>说明</dt><dd>…</dd></dl><p class="see">全文 <a class="at" …></p></div>`，每张 ≤240 字。挑推动论证的，别把每个小动作都列上。「说明」只写他从这个实验得出的，不提前用后面的知识。卡片之间可以放 SVG。
5. `#concepts` 读完：化学概念 —— 1–5 张 `<div class="concept" id="c-英文"><h3>中文 <span class="en">English</span></h3><p>…</p></div>`，≤320 字。**从零讲起**：先用生活里的东西，再给名字；化学式可以出现，出现时说清每个字母和小数字是什么。别的页讲过的链过去。
6. `#play` 动手点一点（只有 LINE.md 标了的页）—— `<p>先猜：……</p>`、`<div class="sim" id="sim-<页>">`（见下）、`<ol class="qs">` 2–3 个「试试看」。
7. `#try` 在家试一试 —— 1–2 张：
   `<div class="try" id="t-英文"><h3>…</h3><p class="need"><b>要什么：</b>…</p><ol><li>…</li></ol><p class="watch"><b>看什么：</b>…</p><p class="safe"><b>当心：</b>…</p></div>`，≤420 字。
   **安全是硬规矩**：只用厨房里有的东西；明火的写明大人在场、头发袖子、旁边备水、不在窗帘下、烧热的金属玻璃会烫；不用酸碱（白醋、小苏打、食用级除外）、不制氢氧、不烧金属粉、不碰市电、不用密闭容器加热或冻玻璃瓶、不吸任何气体。法拉第台上那些危险的（钾、磷、氢气爆鸣、火药、氯酸钾）写明「只看他做，别在家做」，不给做法。写的步骤要真能成：量、时间、常见失败写清。
8. `#today` 今天怎么看 —— 图例照抄页壳，2–4 张 `<div class="today" data-verdict="今天还成立|要补一句|后来改了|有争议"><h4>他说：……</h4><p>…</p><p class="src">依据：……</p></div>`，≤320 字。标题只写他说的一句话，标签判的就是这一句，最后一句回到这一句。挑有意思的：他那时候还不知道什么、后来谁发现的、今天的数是多少。数字、年份、人名要核。
9. `#views` 本站怎么看 —— 1–3 块 `<div class="views"><h4>…</h4><p>…</p></div>`（≤400 字），最后 `<p class="verdict"><b>本站的总体看法：</b>…</p>`（≤160 字）。本站的评论：他讲法的妙处、哪里绕、哪里省了步骤没说、放到今天能带走什么。别吹捧，也别拿今天的课本去压他。
10. `#recap` 精彩回顾 —— `<p class="recall-line"><b>一句话：</b>…</p>`，`<div class="recall">` 里 4–6 张 `<div class="item"><b>标题</b><p>≤100 字</p><a class="at" href="#s1.3">1.3</a></div>`。读者隔几周回来靠它想起来：写场面、比喻、那个「原来如此」。

卡片里都不套 `<div>`。

## 小演示

- `assets/sim-<页>.js` 往 `#sim-<页>` 里填东西，照 `assets/sim-2a.js`：`.sim-head`（`span.tag` 写「小演示」、h3、`p.desc`）、`.sim-body` 里 `.controls` / `.stage`（SVG 画面）/ `.narrate`（一句话说现在发生什么）/ `.stats`。用 `window.CD.h`；SVG 用 `document.createElementNS`，颜色只用 `var(--…)`（写在 style 里）或共享类名。**画布 viewBox 宽不超过 420**（手机上一屏要看全，关键结果别放在画面外），字不小于 14；按钮、滑块都有中文标签，手机 400px 宽能用，键盘能用，尊重 `prefers-reduced-motion`。
- **每个控件、每个数字用大白话说清**。数要算得对，出处写在脚本开头的注释里；是示意不是计算的，在页面上写明「示意」。
- `tools/sim-<页>.mjs` 照 `tools/sim-2a.mjs`：照「试试看」点一遍，用 expect 核对数字和说明，查没有 undefined / NaN / 脚本错误。

## 页面规矩

- 不依赖外部资源；深浅两色都清楚；不写 `style="…"`、`<style>`、内联脚本、写死的颜色（`#fff`、`black`）。正文和属性里不出现英文直双引号（属性定界符除外），引号用「」。
- SVG：`<figure class="fig"><svg class="diagram" viewBox="0 0 640 …" role="img" aria-label="…">…</svg><figcaption>…</figcaption></figure>`。文字 `t-b` `t-m`，线 `ln` `ln-a` `ln-d` `s1`–`s6`，填充 `box` `f-a` `f-soft` `f1`–`f6`。文字不小于 12px、不压线、不出框；一张图不超过二十来个标签；火焰、蜡、水、玻璃、烟、炭粒、金属有现成的填充类 `fl-outer` `fl-mid` `fl-dark` `fl-blue` `fl-pale` `wax` `wick` `water` `glass` `smoke` `soot` `metal`；**自己不另起以 s 开头的类名**（会被去掉填充）；`<marker>` 的 id 全页不重。
- 照片：`<figure class="fig"><img src="../assets/img/1a-xx.jpg" alt="…" loading="lazy"><figcaption>…<span class="src">作者，许可，维基共享资源</span></figcaption></figure>`。
- 中文，句子短，直接说事。术语第一次写「中文（English）」。不用「值得注意的是」「让我们」「总而言之」，不堆破折号，不写相对位置（「上一节」「前面说过」）。不夸书，不夸读者。
- 人称：法拉第用「他」。

## 事实

- **书里的事按书写，今天的说法另说，两边不混。**「法拉第说……」回英文那一段核：方向、范围、条件（「在通常情况下」）别丢。
- 最常见的错是说过头。「第一个、唯一、证明了、总是」回出处核。不编数字，不编引语。
- 查证到「不误导读者」为止。全站统一的数和说法在 `source/LINE.md` 末尾，照用，不另查。
- WebSearch 额度共用，每页不超过 6 次，一条消息里并行发，`mode: "standard"`；不用 grok。凭记忆写的，报告里列进「拿不准」。

## 交稿

```sh
python3 -I tools/lint.py chapters/<页>.html; python3 -I tools/overlap.py chapters/<页>.html; node tools/check.mjs chapters/<页>.html --shots source/shots/<页>; [ -f tools/sim-<页>.mjs ] && node tools/sim-<页>.mjs
```

lint 只剩「全文块过期」（写了路标）就算过；「？」嫌疑在报告里逐条答。截图并行 Read 看一遍 SVG 和小演示。
报告 `source/reports/<页>.md`：动笔时第一行 `状态：写作中`，交稿时改 `状态：已交稿`，第二行三项检查结果，然后：标题（≤10 字）和一句话（≤24 字）建议；各卡 id；今天怎么看每张的出处网址；已核实的事实和网址；拿不准的；译文里看到的问题（段号、怎么写的、应该怎么写）；嫌疑逐条答。最后一条消息只写一两句。
