// 第 10 章演示自测：node tools/sim10.mjs
import { open } from "./simlib.mjs";
const t = await open("10");
const P = [[3, 3], [0, 2], [6, 1], [3, 0], [1, 6], [3, 7], [6, 4], [0, 5], [5, 3], [3, 5], [1, 1], [7, 6], [4, 2], [6, 7], [4, 5], [7, 0]];
const end = async (how, q = "3,5", n = 12, w = 2, p = 8) => { await t.set("存法", how); await t.set("查哪一格", q); await t.set("有几个点", n); await t.set("整数占几字节", w); await t.set("指针占几字节", p); await t.end(); return t.state(); };
const B = "占多少字节", F = "整张表要多少字节", L = "查的时候看了几个";
let s;
// 默认：能一步步走到底，提问 3 处，前 5 步内有第一问
s = await t.state(); t.eq("默认步数", s.n, 14);
t.eq("提问在哪几步", await t.page.$eval("#sim-10", (e) => e.pp.frames.map((f, k) => (f.ask ? k + 1 : 0)).filter(Boolean)), [1, 4, 11]);
t.eq("建好前不漏字节数", s.stats[B], "还没建好");
await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 试试看 1
s = await end("arrays"); t.eq("三个数组", [s.stats[B], s.stats[F], s.stats[L]], ["66", "128", "3"]); t.eq("找到 9 号", s.note.includes("是 9 号"), true);
s = await end("list"); t.eq("链表", [s.stats[B], s.stats[L]], ["256", "3"]);
s = await end("full"); t.eq("整张表", [s.stats[B], s.stats[L]], ["128", "1"]);
// 试试看 2
s = await end("list", "3,5", 12, 4, 4); t.eq("4/4 链表", [s.stats[B], s.stats[F]], ["176", "256"]);
s = await end("arrays", "3,5", 12, 4, 4); t.eq("4/4 三个数组", s.stats[B], "132");
// 试试看 3
s = await end("none"); t.eq("什么都不建", [s.stats[B], s.stats[L]], ["0", "10"]);
// 试试看 4
s = await end("arrays", "2,4"); t.eq("空列", s.stats[L], "0");
t.eq("firstincol", await t.page.$eval("#sim-10", (e) => e.pp.frames.at(-1).views[0].data), [0, 2, 4, 4, 8, 8, 9, 11, 12]);
// 静态图：默认宽度下，链表 4 个点追平，三个数组 27 个点还小、28 个点超过
t.eq("追平点", [64 + 16 * 4, (9 + 2 * 27) * 2 < 128, (9 + 2 * 28) * 2 > 128], [128, true, true]);
s = await end("list", "3,5", 4); t.eq("4 个点链表等于整张表", s.stats[B], "128");
// 每一档都走到底：结果、看的个数、字节数都和另写的直接算法一致
for (const how of ["full", "list", "arrays", "none"]) for (const q of ["3,5", "3,6", "2,4", "6,4", "1,3"]) for (let n = 4; n <= 16; n++) for (const [w, p] of n % 4 ? [[2, 8]] : [[1, 4], [1, 8], [2, 4], [2, 8], [4, 4], [4, 8]]) {
  s = await end(how, q, n, w, p); const tag = `${how}/${q}/${n}/${w}/${p}`, [i, j] = q.split(",").map(Number), pts = P.slice(0, n);
  const hit = pts.findIndex((z) => z[0] === i && z[1] === j), col = pts.filter((z) => z[0] === i).map((z) => z[1]).sort((a, b) => a - b);
  const look = how === "full" ? 1 : how === "none" ? (hit < 0 ? n : hit + 1) : hit < 0 ? col.length : col.indexOf(j) + 1;
  const rec = p === 8 ? 16 : w === 4 ? 12 : 8, by = { full: 64 * w, list: 8 * p + n * rec, arrays: (9 + 2 * n) * w, none: 0 }[how];
  t.eq(`看了几个 ${tag}`, +s.stats[L], look); t.eq(`字节 ${tag}`, +s.stats[B], by);
  t.eq(`结果 ${tag}`, hit < 0 ? /-1/.test(s.note) : s.note.includes(`${hit} 号`), true);
  const fr = await t.page.$eval("#sim-10", (e) => e.pp.frames.filter((f) => f.ask).map((f) => f.ask)); t.eq(`有提问、选项不重复 ${tag}`, fr.length > 0 && fr.every((a) => new Set(a.opts).size === a.opts.length && a.opts.length > 1 && a.a >= 0), true);
  if (how === "list") t.eq(`链表那一问 ${tag}`, fr[0].a, by < 64 * w ? 0 : by === 64 * w ? 1 : 2);
}
await t.done();
