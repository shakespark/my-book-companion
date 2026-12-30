// BF_PARTS：本站按他的人生分的五段（手稿自己只分四部分，见 00 页）。BF_BOOKS：十九章一章一页，另有附录两页（20、21）；章是 1916 年版的编者 Pine 分的，章名也是他起的。
// BF_PAGES：页。id 页 id，book 章号，from / to 第一段和最后一段，n 段数，w 英文词数，zw 中文译文字数（0＝译文还没到），
//   t 本站副题（不超过 10 个字），d 一句话（不超过 24 个字）。n、w、zw 由 tools/gen_text.py 填。
// BF_EXTRA：00 开读之前，主编写。BF_READY：已验收、目录里能点开的页。
window.BF_PARTS = [
  { zh: "一　波士顿的学徒", d: "1706–1723：肥皂匠的儿子，哥哥印刷铺里的学徒", books: [1, 2] },
  { zh: "二　闯费城，闯伦敦", d: "1723–1726：十七岁离家，信了总督的许诺，在伦敦做工", books: [3, 4, 5, 6] },
  { zh: "三　开铺子，管自己", d: "1726–1740 年代：印刷铺、读书会、图书馆、十三项美德", books: [7, 8, 9, 10] },
  { zh: "四　费城的公共事业", d: "1736–1753：救火队、民兵、学校、医院、路灯", books: [11, 12, 13] },
  { zh: "五　战争、电和出使", d: "1754–1757：联合计划、布拉多克远征、电学出名、去伦敦", books: [14, 15, 16, 17, 18, 19] },
  { zh: "附录　书外的四篇短文", d: "1916 年版附在书后的：《致富之路》、风筝的信、《哨子》、给马瑟的信", books: [20, 21] },
];
window.BF_BOOKS = [
  { n: 1, t: "家世和波士顿的童年", ref: "第一章　Ancestry and Early Youth in Boston" },
  { n: 2, t: "学做印刷工", ref: "第二章　Beginning Life as a Printer" },
  { n: 3, t: "到费城", ref: "第三章　Arrival in Philadelphia" },
  { n: 4, t: "第一次回波士顿", ref: "第四章　First Visit to Boston" },
  { n: 5, t: "费城的早年朋友", ref: "第五章　Early Friends in Philadelphia" },
  { n: 6, t: "第一次去伦敦", ref: "第六章　First Visit to London" },
  { n: 7, t: "在费城开业", ref: "第七章　Beginning Business in Philadelphia" },
  { n: 8, t: "生意兴隆和头一件公共事业", ref: "第八章　Business Success and First Public Service" },
  { n: 9, t: "修身计划", ref: "第九章　Plan for Attaining Moral Perfection" },
  { n: 10, t: "《穷理查年鉴》和别的事", ref: "第十章　Poor Richard's Almanac and Other Activities" },
  { n: 11, t: "关心公共事务", ref: "第十一章　Interest in Public Affairs" },
  { n: 12, t: "保卫本省", ref: "第十二章　Defense of the Province" },
  { n: 13, t: "公共服务和职务", ref: "第十三章　Public Services and Duties" },
  { n: 14, t: "奥尔巴尼联合计划", ref: "第十四章　Albany Plan of Union" },
  { n: 15, t: "和业主派总督争吵", ref: "第十五章　Quarrels with the Proprietary Governors" },
  { n: 16, t: "布拉多克远征", ref: "第十六章　Braddock's Expedition" },
  { n: 17, t: "富兰克林守边", ref: "第十七章　Franklin's Defense of the Frontier" },
  { n: 18, t: "科学实验", ref: "第十八章　Scientific Experiments" },
  { n: 19, t: "宾夕法尼亚驻伦敦代表", ref: "第十九章　Agent of Pennsylvania in London" },
  { n: 20, t: "致富之路", ref: "附录　The Way to Wealth（1758 年《穷理查年鉴》的序，节选）" },
  { n: 21, t: "风筝、哨子和一封信", ref: "附录　Electrical Kite · The Whistle · A Letter to Samuel Mather" },
];
window.BF_PAGES = [
  { id: "01", book: 1, from: "1.1", to: "1.23", n: 23, w: 3426, zw: 4873, t: "蜡烛匠的小儿子", d: "从藏《圣经》的祖上讲起，十二岁还没定下行当" },
  { id: "02", book: 2, from: "2.1", to: "2.25", n: 25, w: 3607, zw: 5006, t: "哥哥的学徒", d: "偷着学写文章，匿名投稿，最后逃出波士顿" },
  { id: "03", book: 3, from: "3.1", to: "3.17", n: 17, w: 2788, zw: 3913, t: "三个面包卷", d: "坐船走路到费城，几天里找到活和住处" },
  { id: "04", book: 4, from: "4.1", to: "4.20", n: 20, w: 2926, zw: 3957, t: "总督的许诺", d: "总督许他开铺子，他回家问父亲肯不肯出钱" },
  { id: "05", book: 5, from: "5.1", to: "5.9", n: 9, w: 1435, zw: 1983, t: "河边念书的朋友", d: "拉老板吃素，和朋友换名字作诗" },
  { id: "06", book: 6, from: "6.1", to: "6.32", n: 32, w: 4480, zw: 6706, t: "伦敦的印刷铺", d: "带着总督的许诺上船，在伦敦做了十八个月工" },
  { id: "07", book: 7, from: "7.1", to: "7.46", n: 46, w: 5451, zw: 8270, t: "自己开铺子", d: "朋友出钱，半夜亮灯，开起印刷铺" },
  { id: "08", book: 8, from: "8.1", to: "8.28", n: 28, w: 3969, zw: 5939, t: "借书的图书馆", d: "生意稳了，结了婚，办起会员图书馆" },
  { id: "09", book: 9, from: "9.1", to: "9.78", n: 78, w: 4222, zw: 6166, t: "十三项美德", d: "一张打点的小表，和一把花花点点的斧子" },
  { id: "10", book: 10, from: "10.1", to: "10.19", n: 19, w: 2925, zw: 4317, t: "穷理查", d: "年鉴、下棋学外语、丧子、借书化敌为友" },
  { id: "11", book: 11, from: "11.1", to: "11.17", n: 17, w: 2520, zw: 3634, t: "守夜、救火和布道家", d: "议会书记、怀特菲尔德布道、救火会" },
  { id: "12", book: 12, from: "12.1", to: "12.21", n: 21, w: 3119, zw: 4594, t: "贵格会不打仗", d: "组织民兵，议会拨钱买「其他谷粒」" },
  { id: "13", book: 13, from: "13.1", to: "13.38", n: 38, w: 4839, zw: 6483, t: "学校、医院、扫街", d: "怎么让别人掏钱、点头，把城里的事办成" },
  { id: "14", book: 14, from: "14.1", to: "14.6", n: 6, w: 784, zw: 1167, t: "联合，或者死", d: "1754 年的联合计划，两头都不要" },
  { id: "15", book: 15, from: "15.1", to: "15.9", n: 9, w: 1150, zw: 1722, t: "和总督吵架", d: "业主不肯交税，总督夹在中间" },
  { id: "16", book: 16, from: "16.1", to: "16.35", n: 35, w: 4099, zw: 5669, t: "布拉多克的马车", d: "替英军筹来一百五十辆车，自己差点赔光" },
  { id: "17", book: 17, from: "17.1", to: "17.19", n: 19, w: 3062, zw: 4356, t: "冬天去修堡垒", d: "冒雨修堡垒，回来当了几天上校" },
  { id: "18", book: 18, from: "18.1", to: "18.8", n: 8, w: 1308, zw: 1919, t: "电和风筝", d: "一根玻璃管，让他在欧洲出了名" },
  { id: "19", book: 19, from: "19.1", to: "19.37", n: 37, w: 5491, zw: 7921, t: "到伦敦去告状", d: "等船、过海、见业主，书到这里停了" },
  { id: "20", book: 20, from: "20.1", to: "20.22", n: 22, w: 876, zw: 1267, t: "拍卖会上的老人", d: "编出来的老人，用穷理查的格言劝人勤快省钱" },
  { id: "21", book: 21, from: "21.1", to: "21.28", n: 28, w: 1345, zw: 1933, t: "三篇短的", d: "放风筝的做法，七岁买哨子，低头过横梁" },
];
window.BF_EXTRA = { "00": { t: "开读之前", d: "富兰克林是谁，这本书怎么读，先读哪几章" } };
window.BF_READY = ["00", "01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20", "21"];
