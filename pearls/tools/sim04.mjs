// 第 4 章演示自测：node tools/sim04.mjs。别的页照这个写：先核「试试看」里的每个数，再把每个控件的每一档走到底
import { open } from "./simlib.mjs";
const t = await open("04");
const end = async (x, ver, n = 12) => { await t.set("数组大小", n); await t.set("要找的数", x); await t.set("版本", ver); await t.end(); return t.state(); };
const A = [4, 9, 13, 18, 26, 31, 37, 44, 52, 58, 63, 71, 79, 86, 92, 99];
let s;
// 默认设置：第一问在第 1 步；一步步走（答对提问）能走到底
await t.step(2); s = await t.state(); t.eq("走两步", s.i, 3); await t.step(30); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 「试试看」1
s = await end(58, "ok"); t.eq("58 看几个", s.stats["看了几个数"], "4"); t.eq("58 结果", s.note, "x[9] 就是 58。返回 9，结束。");
s = await end(40, "ok"); t.eq("40 看几个", s.stats["看了几个数"], "4"); t.eq("40 结果", s.note, "范围空了，循环结束。返回 -1，40 确实不在。");
// 「试试看」2
s = await end(58, "stuck"); t.eq("l=m 找 58 答对", s.note.startsWith("x[9] 就是 58"), true);
s = await end(71, "stuck"); t.eq("l=m 找 71 打转", s.note.includes("范围还是 x[10..11]"), true); t.eq("不变式没坏", s.stats["不变式坏在第几步"], "没坏"); t.eq("第几圈", s.stats["看了几个数"], "5");
// 「试试看」3
s = await end(58, "early"); t.eq("l<u 找 58 答错", s.note.includes("答错了"), true); t.eq("不变式没坏", s.stats["不变式坏在第几步"], "没坏"); t.eq("还剩一个", s.stats["范围里还剩"], "1");
// 习题 10 里说的：各断在哪
s = await end(4, "first"); t.eq("l 从 1：一开始就坏", s.stats["不变式坏在第几步"], "2");
s = await end(58, "eq"); t.eq("<=：坏在保持", s.note.includes("答错了") && +s.stats["不变式坏在第几步"] > 1, true);
s = await end(58, "unsorted"); t.eq("没排好：答错", s.note.includes("答错了"), true);
// 每一档都走到底；对的版本和直接查的结果一致，看的个数不超过 floor(log2 n)+1
for (const x of [58, 4, 18, 71, 40, 100]) for (const v of ["ok", "first", "eq", "stuck", "early", "unsorted"]) for (const n of [4, 5, 7, 8, 12, 16]) {
  s = await end(x, v, n);
  if (v === "ok") { const at = A.slice(0, n).indexOf(x); t.eq(`对的 ${x}/${n}`, s.note.includes(at < 0 ? "确实不在" : `返回 ${at}，`) && s.stats["不变式坏在第几步"] === "没坏" && +s.stats["看了几个数"] <= Math.floor(Math.log2(n)) + 1, true); }
  // 「会怎样」那一问的答案，要和真走到底的结局一致
  if (v !== "ok") { const g = await t.page.$eval("#sim-04", (e) => e.pp.frames[0].ask.a), r = s.note.includes("停") && s.note.includes("一模一样") ? 2 : s.note.includes("答错了") ? 1 : 0; t.eq(`预测和结局 ${x}/${v}/${n}`, g, r); }
  const q = await t.page.$eval("#sim-04", (e) => e.pp.frames.filter((f) => f.ask).every((f) => new Set(f.ask.opts).size === f.ask.opts.length && f.ask.a >= 0)); t.eq(`提问选项不重复 ${x}/${v}/${n}`, q, true);
}
await t.done();
