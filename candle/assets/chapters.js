// CD_BOOKS：七讲（6 讲＋《铂》）。CD_PAGES：页（一讲分前后两页，导读和这一半的全文在同一页）。
//   id 页 id，book 讲，from / to 第一段和最后一段（含两端），n 段数，w 英文词数，zw 中文译文字数（0＝译文还没到），
//   t 本站标题（不超过 10 个字），d 一句话（不超过 24 个字）。n、w、zw 由 tools/gen_text.py 填。
// CD_EXTRA：00 开读之前，主编写。CD_READY：已验收、目录里能点开的页。
window.CD_BOOKS = [
  { n: 1, zh: "第一讲", t: "蜡烛和它的火焰", ogg: "The Chemical History of a Candle, Lecture 1.ogg", min: 37 },
  { n: 2, zh: "第二讲", t: "火焰为什么亮", ogg: "The Chemical History of a Candle, Lecture 2.ogg", min: 32 },
  { n: 3, zh: "第三讲", t: "蜡烛烧出了水", ogg: "The Chemical History of a Candle, Lecture 3.ogg", min: 39 },
  { n: 4, zh: "第四讲", t: "水的另一半：氧", ogg: "The Chemical History of a Candle, Lecture 4.ogg", min: 35 },
  { n: 5, zh: "第五讲", t: "空气和碳酸气", ogg: "The Chemical History of a Candle, Lecture 5.ogg", min: 40 },
  { n: 6, zh: "第六讲", t: "碳，和呼吸", ogg: "The Chemical History of a Candle, Lecture 6.ogg", min: 42 },
  { n: 7, zh: "附：铂", t: "一场给大人的讲座", ogg: "The Chemical History of a Candle, Lecture on Platinum.ogg", min: 45 },
];
window.CD_PAGES = [
  { id: "1a", book: 1, from: "1.1", to: "1.11", n: 11, w: 2873, zw: 4053, t: "蜡烛自己做的杯子", d: "蜡烛怎么造，火焰底下为什么有一只小杯" },
  { id: "1b", book: 1, from: "1.12", to: "1.24", n: 13, w: 2827, zw: 3680, t: "灯芯吸，火苗往上", d: "蜡油怎么爬上灯芯，火苗为什么是这个形状" },
  { id: "2a", book: 2, from: "2.1", to: "2.6", n: 6, w: 2349, zw: 3185, t: "火焰里面是空的", d: "从火焰中心引出一缕气，在管口点着它" },
  { id: "2b", book: 2, from: "2.7", to: "2.15", n: 9, w: 2499, zw: 3431, t: "光来自烧红的炭粒", d: "黑乎乎的烟，正是火焰发亮的原因" },
  { id: "3a", book: 3, from: "3.1", to: "3.13", n: 13, w: 2522, zw: 3381, t: "火里滴下水来", d: "水、冰、汽是同一样东西，体积差得惊人" },
  { id: "3b", book: 3, from: "3.14", to: "3.26", n: 13, w: 3128, zw: 4253, t: "从水里拿出氢", d: "让铁抢走水的一部分，剩下一种极轻的气" },
  { id: "4a", book: 4, from: "4.1", to: "4.9", n: 9, w: 2689, zw: 3471, t: "用电把水拆开", d: "两根电极，两样气体，合起来又是水" },
  { id: "4b", book: 4, from: "4.10", to: "4.23", n: 14, w: 2515, zw: 3382, t: "铁丝也能烧", d: "认识氧：蜡烛、铁丝和磷在里面猛烧" },
  { id: "5a", book: 5, from: "5.1", to: "5.19", n: 19, w: 3817, zw: 4878, t: "空气有多重", d: "空气里不只有氧，它有分量，还压着我们" },
  { id: "5b", book: 5, from: "5.20", to: "5.30", n: 11, w: 2158, zw: 2841, t: "藏在大理石里的气", d: "蜡烛的另一样产物，能倒、能沉底、能灭火" },
  { id: "6a", book: 6, from: "6.1", to: "6.8", n: 8, w: 2928, zw: 3870, t: "炭烧完去了哪里", d: "碳变成气体飞走，不留灰，也能再拿回来" },
  { id: "6b", book: 6, from: "6.9", to: "6.20", n: 12, w: 3096, zw: 4223, t: "我们也是蜡烛", d: "呼吸和燃烧是一类事，植物再把碳收回去" },
  { id: "7a", book: 7, from: "7.1", to: "7.10", n: 10, w: 3100, zw: 3926, t: "一块倔强的金属", d: "铂不生锈、难熔，从前只能锤出来" },
  { id: "7b", book: 7, from: "7.11", to: "7.20", n: 10, w: 3308, zw: 4144, t: "用石灰装住烈火", d: "把铂熔成一锅，台上的老人说起该退场了" },
];
window.CD_EXTRA = { "00": { t: "开读之前", d: "法拉第是谁，这几场讲座怎么来的，怎么读" } };
window.CD_READY = ["00", "1a", "1b", "2a", "2b", "3a", "3b", "4a", "4b", "5a", "5b", "6a", "6b", "7a", "7b"];
