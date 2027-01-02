# 导读站总仓库

2026-10-18 起，新书的导读站都放在这里，一本书一个目录，不再为每本书单建 GitHub 仓库、部署密钥和 Secret。
之前的 13 个站仍在各自的仓库里，不搬（见 `~/tutorials-deploy/README.md` 的教程表）。

```
my_book_companion/
  .github/workflows/deploy.yml   推送到 main → 把改动过的书 rsync 到 t.miaowuao.cn/<目录名>/
  _tools/                        仓库自己的工具，不部署
    calibre.py                   在 Calibre 书库里查书、挂软链接（只读）
    new-book.sh                  开一本书的目录骨架
    pack.py                      阅读包：把代理要读的文件切成小份，一轮并行读完
    templates/                   每本书都一样的说明模板：BRIEF-common.md（作者）、REVIEW.md（审读）
  <目录名>/                      一本书一个目录，网址就是 /<目录名>/
    index.html chapters/ assets/ 部署
    AUTHORING.md tools/          不部署
    CLAUDE.md NEXT_STEPS.md      这本书的固定信息 / 进度和待办，不部署
    source/calibre -> /mnt/d/calibre/books/<作者>/<书名 (id)>/   不入库、不部署
```

## 书单

| 书 | 目录 / 网址 | 键前缀 | Calibre id | 状态 |
|---|---|---|---|---|
| Paris to the Moon（Adam Gopnik） | `paris/` · https://t.miaowuao.cn/paris/ | `pm-` | 6412 | 2026-10-19 上线：24 页，核查和词条审读都做过 |
| Flowers for Algernon（Daniel Keyes），附回忆录 Algernon, Charlie, and I | `algernon/` · https://t.miaowuao.cn/algernon/ | `al-` | 2262（回忆录 5575，中译本 6838） | 2026-10-19 上线：小说 18 页＋回忆录 7 页＋开读之前＋中篇和长篇对照，核查和词条审读都做过 |
| On Borrowed Time（Harald Weinrich，Rendall 英译） | `borrowed/` · https://t.miaowuao.cn/borrowed/ | `bt-` | 6053 | 2026-10-19 上线：19 页＋开读之前，审读轮（核查和词条审读合一）做过 |
| Up from the Projects（Walter E. Williams 自传） | `projects/` · https://t.miaowuao.cn/projects/ | `up-` | 5613 | 2026-10-20 上线：12 页＋开读之前，审读轮做过；和 Odyssey、Letters 互链 |
| Darwin's Worms（Adam Phillips），附达尔文 1881 年蚯蚓书专页 | `worms/` · https://t.miaowuao.cn/worms/ | `dw-` | 5612 | 2026-10-20 上线：9 页＋开读之前＋蚯蚓书专页，审读轮做过；页面「原典」整段放达尔文、弗洛伊德的公有领域原文 |
| The Selfish Gene（Richard Dawkins，30 周年版），对照中译本 40 周年增订版 | `selfish/` · https://t.miaowuao.cn/selfish/ | `sg-` | 2218（译本 6839） | 2026-10-21 上线：22 页＋开读之前，审读轮做过；5 个模拟器，每页尾注导读和逐段译本勘误，另有对照今天、译本勘误两个汇总页 |
| 国富论（Adam Smith，Cannan 1904 年版），对照杨敬年中译本 | `wealth/` · https://t.miaowuao.cn/wealth/ | `wn-` | 6844、6845（译本 6840） | 2026-10-21 上线：28 页＋开读之前（9 核心、19 轻量），核心页做过收窄审读；节分先读 / 有空 / 可跳过，全书最短读法；每条论点标今天怎么看；逐段译本勘误；2 个模拟器 |
| Uncontrolled（Jim Manzi，2012） | `uncontrolled/` · https://t.miaowuao.cn/uncontrolled/ | `uc-` | 6452 | 2026-10-22 上线：20 页＋开读之前，样板审读、底稿核对、审读轮都做过；节就是原书小标题，节分先读 / 有空 / 可跳过和全书最短读法；5 个模拟器；对照今天只用出版后的证据 |
| Impro（Keith Johnstone，1979），对照饶昊鹏中译本 | `impro/` · https://t.miaowuao.cn/impro/ | `im-` | 6413（译本 6846） | 2026-10-22 上线：18 页＋开读之前，每页一位审读员全审；游戏卡 73 张（`games.html`），逐段译本勘误 332 条（`zh.html`），2 个模拟器，节分先读 / 有空 / 可跳过和全书最短读法；页头和分节地图以译本为主 |
| The Making of a Manager（Julie Zhuo，2019），对照許恬寧繁体译本 | `manager/` · https://t.miaowuao.cn/manager/ | `mm-` | 6847（译本 6848） | 2026-10-27 上线：11 页＋开读之前，英文纸书为主、对着繁体译本逐段读；情境卡 38 张（`cases.html`）、原创判断题 32 道（`drills.html`）、词条 587 条接词本、逐段译本勘误 84 条（`zh.html`）；节分先读 / 有空 / 可跳过和全书最短读法；6 位审读员两页一人审完 |
| Fooled by Randomness（Nassim Nicholas Taleb，2004 增订第二版），对照羅耀宗繁体译本 | `fooled/` · https://t.miaowuao.cn/fooled/ | `fb-` | 6352（译本 6851） | 2026-10-29 上线：19 页＋开读之前，繁体译本为主、对着英文读；页中间「先停下，去读原书」的分界，线以下默认收起；5 个模拟器（蒙特卡洛、看盘频率、偏态、抛硬币的经理、体检假阳性）；词条 341 条接词本、逐段译本勘误 163 条（`zh.html`，开头有繁简术语对照）；节分先读 / 有空 / 可跳过和全书最短读法；每页一位审读员 |
| Thinking in Systems（Donella H. Meadows，2008），对照邱昭良《系统之美》译本 | `systems/` · https://t.miaowuao.cn/systems/ | `ts-` | 6852（译本 5631） | 2026-11-15 上线：14 页＋开读之前，简体译本电子书为主、对着英文纸书读，页头和分节地图两边都给；不设分界线；5 个模拟器（浴缸、咖啡和存款、恒温器和库存、油田、渔场）；48 道情境题（`drills.html`）；概念 50 个、术语汇总 `terms.html`；词条 235 条接词本；逐段译本勘误 321 条（`zh.html`）；节分先读 / 有空 / 可跳过和最短读法；每页一位审读员，附录是主编写的轻量页 |
| 理想国（Plato, Republic），站上放整本英中对照全文 | `republic/` · https://t.miaowuao.cn/republic/ | `rp-` | 无（书库里没有；底本是 Perseus 的 Shorey 英译和 Burnet 希腊文、古腾堡的 Jowett 英译，都是公版） | 2026-11-16 起逐卷上线，2026-11-17 全书完成：十卷 49 页＋开读之前；每页一段斯特方码的英中对照全文（本站从 Shorey 转译、对过希腊文，Jowett 只在名段对照）＋导读（论证路线、概念、今天怎么看、本站怎么看、精彩回顾）；译名表 `GLOSSARY.md`；每页一位译者、一位译文审读、一位导读作者、一位导读审读 |
| Engineering: A Very Short Introduction（David Blockley，OUP 2012） | `eng/` · https://t.miaowuao.cn/eng/ | `eg-` | 6148 | 2026-11-19 上线：9 页＋开读之前，读英文电子书、不对译本；原书章内无小标题，62 节由底稿代理分、每节给 Kindle 搜的开头词；不设分界线；6 个模拟器（推秋千、卡诺上限、高压送电、蜂窝复用、安全系数、瑞士奶酪）；概念 43 个、书里的人和工程 41 条、词条 163 条接词本；今天怎么看 21 张、看法 25 块；节分先读 / 有空 / 可跳过和最短读法；每页一位审读员，00 是主编页也审读 |
| Economics: A Very Short Introduction（Partha Dasgupta，OUP 2007），对照叶硕、谭静《大众经济学》译本 | `econ/` · https://t.miaowuao.cn/econ/ | `ec-` | 6861（译本 6853） | 2026-11-28 上线：13 页＋开读之前，以简体译本为主、对着英文读；原书章内有小标题、两边一一对应，第 5 章没有、按段分 7 节；不设分界线；6 个模拟器（守约还是毁约、大家生几个、两段关系捆在一起、供给和需求、一百年后的一块钱、选谁）；概念 54 个、词条 230 多条接词本、译本勘误 194 条；今天怎么看 34 张、看法 36 块；后记是七节的轻量页，00 讲林毅夫序言并纠正三处 |
| 乡土中国（费孝通，1948 年上海观察社初版；读北大「未名社科」电子版） | `xiangtu/` · https://t.miaowuao.cn/xiangtu/ | `xt-` | 6512 | 2026-12-02 上线：14 页＋附录＋开读之前，中文原著，没有译本和词条；篇内没有小标题，94 节按段号分、每节给电子书里搜的开头几个字；全书分五段；不设分界线；没有模拟器；概念 52 个、经文块 32 段（附白话）；今天怎么看 31 张、看法 37 块；重复检查按汉字算，编者加的名句和注不当作者的话；附录是轻量页，00 是主编页不审读 |
| 艺术创造学（余秋雨，1987 年初版名《艺术创造工程》；读长江文艺 2013 年电子版） | `artcreate/` · https://t.miaowuao.cn/artcreate/ | `ac-` | 6717 | 2026-12-03 上线：引论＋十一章＋开读之前，中文原著，没有译本和词条；原书有小标题，节就是小节、长的按段拆，每节给电子书里搜的开头几个字；全书分五段；不设分界线；没有模拟器；概念 49 个、照片 60 张、古文块 15 个（附白话）；今天怎么看 27 张、看法 35 块；引论 2005、各章 1987 分开断代；每页一位审读员，00 也审读；作者争议用户看后定了不写 |
| Letters to Lily（Alan Macfarlane，Profile Books 2005），对照管可秾、严潇潇《给莉莉的信》译本（商务 2006） | `lily/` · https://t.miaowuao.cn/lily/ | `ll-` | 5577（译本 6697） | 2026-12-08 上线：30 封信一封一页＋开读之前，以简体译本为主、对着英文读；原书 8 束就是全书的线；信内小标题两边一一对应，第 1 封没有、按分隔花饰切 5 节；译本的 151 条译注提取时从束末挪回各封；不设分界线；2 个模拟器（收益递减、一对夫妻留几个孩子）；概念 117 个、照片 140 张、词条 530 条接词本、译本勘误 316 条；今天怎么看 72 张、看法 76 块；每页一位审读员，00 也审读 |
| The Art of Self-Improvement（Anna Katharina Schaffner，Yale UP 2021） | `selfimp/` · https://t.miaowuao.cn/selfimp/ | `si-` | 6426 | 2026-12-09 上线：十章一章一页＋结语（轻量页）＋开读之前，英文原版、没有中译本；章内没有小标题，106 节按空行和段号分、每节给 Kindle 搜的开头词；不设分界线；没有模拟器；「今天怎么看」换成证据体检（30 张：成立 4、被高估 13、站不住 10、有争议 3），新加「能拿来用」练习 21 个；概念 50 个、照片 50 多张、公版原典块 28 段、词条 210 条接词本、看法 29 块；每页一位审读员，00 也审读；第 10 章西藏一段用户定了中性一句带过 |
| The 13th Hour（Richard Doetsch，Atria 2009），读过舒灵《第13个小时》译本（重庆 2014） | `hour13/` · https://t.miaowuao.cn/hour13/ | `th-` | 6417（译本 6867） | 2026-12-10 上线：13 章倒序＋后记，长章拆页共 18 页＋开读之前；英文 Kindle 版小说，不设分界线；节就是原书场景分隔（110 节），每节给 Kindle 搜的开头词；每页钟带和「Nick 这一轮」，全书时间线汇总；伏笔登记 36 条两头互链、回声卡 57 张；词条 677 条接词本、舒灵译法 130 处、译本删改 72 处（搜索词给前一句）；照片 96 张；没有模拟器；每页一位审读员，00 也审读 |
| Basic Economics 第 5 版（Thomas Sowell，Basic Books 2015），对照吴建新《经济学的思维方式》译本（后浪 / 四川人民） | `basecon/` · https://t.miaowuao.cn/basecon/ | `be-` | 6323（译本 6886） | 2026-12-24 上线：27 章 29 页＋开读之前，以译本为主；完整页 13 张、轻量页 16 张；每页分清「各派都教的」和「他这一派的」，看法块多一行「另一边怎么说」；5 个模拟器；概念 69 个、译本勘误 500 多条（含悄悄删改）、今天怎么看 68 张、看法 53 块；每页一位审读员，00 也审读，共改 196 处、93 处会读歪；维基报忙，15 页还没有照片，待补 |
| The Theory of the Leisure Class（Thorstein Veblen，1899；牛津世界经典版），对照凌复华、彭婧珞《有闲阶级论》译本（上海译文 2019） | `leisure/` · https://t.miaowuao.cn/leisure/ | `lc-` | 6869（译本 6870） | 2026-12-24 上线：14 章 21 页＋开读之前，以译本为主；章内没有小标题，162 节按段号分，节分先读 / 有空 / 可跳过和全书最短读法；2 个模拟器（攀比的跑步机、浪费给谁看）；概念 56 个、公版原典块 58 段、词条 403 条接词本、译本勘误 282 条、今天怎么看 52 张、看法 53 块；每页一位审读员，00 也审读 |
| 苏格拉底之死（Plato, Apology · Crito · Phaedo 首尾），站上放英中对照全文 | `socrates/` · https://t.miaowuao.cn/socrates/ | `sc-` | 无（底本是 Perseus 的 Fowler 英译和 Burnet 希腊文，古腾堡的 Jowett 英译只作翻译对照） | 2026-12-24 上线：8 页＋开读之前，照理想国做；《申辩》四页、《克里同》两页全文，《斐多》57a–64a 和 114d–118a 两页，中间跳过的论证用一节概述；不设分界线，不接词本；注 168 条、论证路线 164 步、概念 19 个、照片 19 张、今天怎么看 26 张、看法 24 块；译者、译文审读、导读作者、导读审读每页各一位，00 也审读；全部并行派，一个会话做完 |
| 会饮（Plato, Symposium），站上放英中对照全文 | `symposium/` · https://t.miaowuao.cn/symposium/ | `sy-` | 无（底本是 Perseus 的 Lamb 英译和 Burnet 希腊文，古腾堡的 Jowett 英译只作翻译对照） | 2026-12-24 上线：全文 9 页＋开读之前，骨架和流程照苏格拉底之死；少年爱照实译，背景卡讲清风俗和今天为什么不能接受；不设分界线，不接词本 |
| 蜡烛的故事（Michael Faraday, The Chemical History of a Candle），站上放英中对照全文 | `candle/` · https://t.miaowuao.cn/candle/ | `cd-` | 无（底本是古腾堡 #14474，插图取自 Wikisource） | 2026-12-25 上线：六讲＋附录《铂》，14 页＋开读之前；每个实验拆成「做了 / 看到 / 说明」，8 个能点的小演示，20 个在家小实验汇总在 `home.html`；不设分界线，不接词本 |
| 蒙田随笔（Michel de Montaigne, Essais）选本，站上放英中对照全文 | `montaigne/` · https://t.miaowuao.cn/montaigne/ | `mt-` | 无（英文底本是古腾堡 #3600 Cotton 译本，法文核对用法文维基文库的「波尔多本」） | 2026-12-25 上线：选十二篇，一篇一页＋开读之前；换话题处插路标，读完有「他是怎么绕过来的」和「他搬来的故事」；不设分界线，不接词本 |
| 塞涅卡（Seneca）选本：《论生命之短暂》全文＋十五封《致路奇利乌斯书信》，站上放英中对照全文 | `seneca/` · https://t.miaowuao.cn/seneca/ | `sn-` | 无（英文底本：短论 Stewart 1889，古腾堡 #64576；书信 Gummere 1917/1920，英文维基文库；拉丁文核对用 The Latin Library） | 2026-12-25 上线：15 篇＋开读之前，一篇一页，带英文词条，接词本 |
| 密尔（J. S. Mill）《论自由》全文＋《自传》第五章（精神危机），站上放英中对照全文 | `mill/` · https://t.miaowuao.cn/mill/ | `ol-` | 无（英文底本：古腾堡 #34901、#10378；书库里两个中译本没有参考） | 2026-12-25 上线：18 页＋开读之前，带英文词条，接词本 |
| 罗素（Bertrand Russell）《幸福之路》（The Conquest of Happiness，1930），站上放英中对照全文 | `happy/` · https://t.miaowuao.cn/happy/ | `hp-` | 无（英文底本：古腾堡 #77894，1930 年伦敦初版） | 2026-12-30 上线：十七章一章一页＋开读之前，带英文词条，接词本；第 6 节换成「能拿来用」（51 个小练习），路线里有「药方」；今天怎么看 66 张，拿今天的心理学研究对 |
| 富兰克林（Benjamin Franklin）《自传》（Autobiography，1771–1790 年写），站上放英中对照全文 | `franklin/` · https://t.miaowuao.cn/franklin/ | `bf-` | 1891（书库里的中译本没有用；英文底本：古腾堡 #20203，Pine 编 1916 年版） | 2026-12-30 上线：全书十九章＋附录两页（《致富之路》节选、风筝的信、《哨子》、给马瑟的信），英中对照、导读、英文词条、小练习、能打点的美德表，21 页＋开读之前 |
| 达尔文（Charles Darwin）《自传》（Autobiography，1876 年写、1881 年补），站上放英中对照全文 | `darwin/` · https://t.miaowuao.cn/darwin/ | `da-` | 无（书库里没有；正文照 Darwin Online 上 1958 年巴洛版的手稿转写，只取达尔文和艾玛的字；1887 年删节本古腾堡 #2010、《生平与书信》#2087 用来标删节和取附录） | 2026-12-31 上线：自传全文 11 页＋附录 7 页（1838 年「结婚还是不结婚」笔记、弗朗西斯《回忆父亲的日常》四页、1858 年华莱士来信前后的信、艾玛的两封信和删节的来龙去脉）＋开读之前；1887 年删的 78 处、挪的 44 处在页面上标出；英中对照、导读、英文词条 284 条接词本、练习 46 个、今天怎么看 71 张（判回忆、判科学两套标签） |
| 巴斯夏（Frédéric Bastiat）《看得见的与看不见的》（1850）＋五篇短文（烛工请愿书、国家、法律、什么是货币、资本与利息），站上放英中对照全文 | `bastiat/` · https://t.miaowuao.cn/bastiat/ | `ba-` | 无（书库里没有；英文底本：古腾堡 #15962，1874 年 Putnam 第三版，请愿书用 #44145 Stirling 1873 年译本；法文核对用古腾堡《全集》第 4、5 卷） | 2026-12-31 上线：正文 8 页＋附录 12 页＋开读之前；中文从英译转译、逐段对法文，英译漏句和译错处照法文并加注；01–08 每节一张「账」（例子、看得见的、看不见的、结论），09–20 用论证路线；今天怎么看 66 张（成立 / 被改写 / 有争议，每张有「另一边怎么说」）；概念 44 个、英文词条 318 条接词本、练习 41 个、照片 39 张 |
| 编程珠玑（Jon Bentley, Programming Pearls, 2nd ed., 2000），只读中译本电子版 | `pearls/` · https://t.miaowuao.cn/pearls/ | `pp-` | 6889（英文 EPUB；译本《编程珠玑（第 2 版·修订版）》黄倩、钱丽艳 译，是用户从纸书识别、校对的电子版） | 2027-01-02 上线：15 章＋跋、附录 B、C、D＋开读之前；14 个单步演示共用 `PP.stepper`，原创题 70 道，今天怎么看 63 条多在本机实测；不做词条和勘误，译文问题另记一张表给用户改电子版 |
| 老 C/C++ 系统改造手册（取材 Fundamentals of Software Architecture 第二版，Mark Richards、Neal Ford，2025） | `legacy/` · https://t.miaowuao.cn/legacy/ | `lg-` | 6914 | 2027-01-02 上线：一页手册，不是整本书的导读；七步，边看边填，附依赖检查等脚本；填的内容只存在浏览器里，没接跨设备同步 |
| The Mezzanine（Nicholson Baker, 1988），读英文电子书 | `mezzanine/` · https://t.miaowuao.cn/mezzanine/ | `mz-` | 6911 | 2027-01-03 上线：9 页＋开读之前；思绪带、脚注地图（50 条标停 / 跳）、长句拆开 41 个、词条 431 条、今天怎么看 48 张；跨设备同步等服务器白名单 |

## 新增一本书

完整流程（问用户什么、样板页、派作者、核查、上线）见 `CLAUDE.md`「新书的流程」。下面只是开目录这一步。

只给决定要做的书开目录，书库里其他书不碰。

1. 查书的 id：`python3 _tools/calibre.py find "Free to Choose"`
2. 开目录：`_tools/new-book.sh ftc2 1288`（目录名不能和线上已有的站重名，脚本会查）。
   得到 `ftc2/tools/`（三个共用检查脚本的小壳）和 `ftc2/source/calibre`（指向书库里这本书的目录）。
   提取的文本照老站的做法放在 `ftc2/source/text/`，同样不入库。
   一本导读要用到第二、三本书（译本、姊妹篇）时，给链接名再挂一次：`python3 _tools/calibre.py link ftc2 <id> calibre-zh`（`algernon/` 就是这样挂了回忆录和译本）。
3. 后面照 `~/tutorials-deploy/README.md`「新增一个教程」的第 0、1、7、8、9 步：定策略、写规范、备案号页脚、localStorage 前缀、
   线上检查、首页卡片、同步白名单。**第 2–5 步（workflow、建仓库、部署密钥、推送设置）不用做了**，提交推送本仓库即可：
   ```sh
   git add ftc2/ && git commit -m "…" && git push
   ```

## 部署怎么走

- 一级目录里名字不以 `_` 或 `.` 开头、含 `index.html` 的算一本书。
- 普通推送只部署这次改动过的书；手动触发（`gh workflow run deploy`）、首次推送、强推或改了 workflow 时全部重推。
- 一本书一本书地 `rsync --delete` 到 `deploy@t.miaowuao.cn:<目录名>/`。**绝不能把仓库根目录 `--delete` 到服务器根目录**，那会删光首页和老站。
- 和老站重名的目录不推（workflow 里的 `reserved`），老站新增时把名字加进去。
- 整个仓库只用一把部署钥匙（服务器 `authorized_keys` 里注释为 `github-actions-deploy@books`）。

## 注意

- **从仓库里删掉一本书，服务器上的目录不会跟着删**，要手动清：`ssh root@t.miaowuao.cn rm -r /var/www/tutorials/<目录名>`（先确认）。
- **几个会话同时写不同的书**：只 `git add <目录名>/`。推送被拒（别的会话先推了）就 `git pull --rebase` 再推。
- `source/calibre` 是软链接：在 Calibre 里改了书名或作者，书的目录会改名，链接就断了，删掉重新 `calibre.py link`。
- **卡片里的长网址会撑出卡片**（2026-11-15，systems 样板发现）：`.today dl` 是两列 grid，`1fr` 的最小宽度等于内容，「依据」里一长串不断行的网址会把文字推出卡片右边框，手机上最明显；`check.mjs` 只查整页横向溢出，查不出。systems 的 `style.css` 已改成 `minmax(0, 1fr)`，`.asof` 加 `overflow-wrap: anywhere`。从 Fooled 复制骨架的书照改（Fooled 本身的样式没动）。
