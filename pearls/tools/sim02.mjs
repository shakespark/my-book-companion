// 第 2 章演示自测：node tools/sim02.mjs。三种做法 × n 8–16 × i 1–7 全走到底，和直接切开再接的结果比
import { open } from "./simlib.mjs";
const t = await open("02");
const go = async (how, n, i) => { await t.set("数组大小 n", n); await t.set("左移几格 i", i); await t.set("做法", how); await t.end(); return t.state(); };
const gcd = (a, b) => (b ? gcd(b, a % b) : a), RW = "读写数组的次数";
let s;
await t.step(2); s = await t.state(); t.eq("走两步", s.i, 3); await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 「试试看」1
for (const [h, w, v] of [["rev", "40", "4.0"], ["jug", "20", "2.0"], ["blk", "32", "3.2"]]) { s = await go(h, 10, 4); t.eq(`${h} 读写`, s.stats[RW], w); t.eq(`${h} 平均`, s.stats["平均每格"], v); }
// 「试试看」2
for (const [n, i, w] of [[10, 3, "1"], [10, 4, "2"], [12, 4, "4"]]) { s = await go("jug", n, i); t.eq(`杂技 ${n}/${i} 圈数`, s.stats["走完几圈"], w); }
// 「试试看」3
await go("blk", 10, 4);
t.eq("块交换每轮两段", await t.page.$eval("#sim-02", (e) => e.pp.frames.map((f) => /第 \d+ 轮：.*前段 (\d+) 个，后段 (\d+) 个/.exec(f.note)).filter(Boolean).map((m) => [+m[1], +m[2]])), [[4, 6], [4, 2], [2, 2]]);
// 每一档
let most = 0;
for (const h of ["rev", "jug", "blk"]) for (let n = 8; n <= 16; n++) for (let i = 1; i <= 7; i++) {
  s = await go(h, n, i); most = Math.max(most, s.n); const g = gcd(i, n), f = Math.floor;
  const d = await t.page.$eval("#sim-02", (e) => { const F = e.pp.frames, z = F[F.length - 1]; return { x: z.views[0].data, sw: z.sw, laps: z.laps, asks: F.filter((q) => q.ask).map((q) => ({ q: q.ask.q, o: q.ask.opts, a: q.ask.a })) }; });
  const x = Array.from({ length: n }, (_, k) => 21 + k);
  t.eq(`${h} ${n}/${i} 结果`, d.x, [...x.slice(i), ...x.slice(0, i)]); t.eq(`${h} ${n}/${i} 结尾的话`, s.note.includes("和要的一样"), true);
  t.eq(`${h} ${n}/${i} 读写`, +s.stats[RW], h === "jug" ? 2 * n : h === "blk" ? 4 * (n - g) : 4 * (f(i / 2) + f((n - i) / 2) + f(n / 2)));
  t.eq(`${h} ${n}/${i} 有提问、选项不重复`, d.asks.length > 0 && d.asks.every((q) => new Set(q.o).size === q.o.length && q.a >= 0), true);
  const a0 = d.asks[0].o[d.asks[0].a];
  if (h === "rev") { t.eq(`预测对数 ${n}/${i}`, a0, `${d.sw} 对`); t.eq(`最前面 ${n}/${i}`, d.asks[1].o[d.asks[1].a], String(d.x[0])); }
  if (h === "jug") { t.eq(`预测圈数 ${n}/${i}`, a0, `${d.laps} 圈`); t.eq(`x[0] 填谁 ${n}/${i}`, d.asks[1].o[d.asks[1].a], String(d.x[0])); }
}
console.log("最长", most, "步"); await t.done();
