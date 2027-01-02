// 第 5 章演示自测：node tools/sim05.mjs。期望值和 C 版（source/run/05/bugs.c 的输出）一致
import { open } from "./simlib.mjs";
const t = await open("05");
const end = async (ver, size, miss, dup) => { await t.set("被测的版本", ver); await t.set("数组大小", size); await t.set("找哪些数", miss); await t.set("也测全相同的数组", dup); await t.end(); return t.state(); };
const frames = () => t.page.$eval("#sim-05", (e) => e.pp.frames.map((f) => ({ note: f.note, ask: f.ask, calls: f.calls, got: f.got })));
let s, f;
// 默认设置：第 1 步就有提问，一步步走能走到底
await t.step(1); s = await t.state(); t.eq("走一步", s.i, 2); await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认 10–40 步", s.n >= 10 && s.n <= 40, true);
// 「试试看」四问
s = await end("um", "all", "in", false); t.eq("默认 55 次", [s.stats["调用了几次"], s.stats["抓到错了吗"]], ["55", "漏掉了"]);
s = await end("um", "all", "both", false); t.eq("u=m 第 4 次", [s.stats["调用了几次"], s.stats["测到 n ="], s.stats["抓到错了吗"]], ["4", "1", "抓到了"]); f = await frames(); t.eq("找 -5", f.some((z) => z.note.includes("找 -5，没通过")), true);
s = await end("dw", "ten", "both", false); t.eq("do-while 只测 10", [s.stats["调用了几次"], s.stats["抓到错了吗"]], ["22", "漏掉了"]);
s = await end("dw", "small", "both", false); t.eq("do-while 0–2", [s.stats["调用了几次"], s.stats["测到 n ="], s.stats["抓到错了吗"]], ["2", "0", "抓到了"]);
s = await end("r3", "small", "both", false); t.eq("3 圈 0–2", s.stats["抓到错了吗"], "漏掉了");
s = await end("r3", "ten", "both", false); t.eq("3 圈 只测 10", s.stats["抓到错了吗"], "抓到了");
s = await end("r3", "all", "both", false); t.eq("3 圈 0–10 到 8 才抓到", [s.stats["调用了几次"], s.stats["测到 n ="]], ["80", "8"]);
s = await end("ip", "all", "both", false); t.eq("插值 132 次全过", [s.stats["调用了几次"], s.stats["抓到错了吗"]], ["132", "漏掉了"]);
s = await end("ip", "all", "both", true); t.eq("插值加全相同", [s.stats["测到 n ="], s.stats["抓到错了吗"]], ["2", "抓到了"]);
// C 里跑出来的：每种设置第几次抓到；0 是全过
const C = { um: { small: [0, 0, 4, 4], ten: [0, 0, 11, 11], all: [0, 0, 4, 4] }, dw: { small: [0, 0, 2, 2], ten: [0, 0, 0, 0], all: [0, 0, 2, 2] }, r3: { small: [0, 0, 0, 0], ten: [4, 4, 4, 4], all: [36, 43, 80, 101] }, ip: { small: [0, 5, 0, 16], ten: [0, 11, 0, 23], all: [0, 5, 0, 16] }, ok: { small: [0, 0, 0, 0], ten: [0, 0, 0, 0], all: [0, 0, 0, 0] } };
const ALL = { small: [3, 5, 12, 18], ten: [10, 11, 22, 25], all: [55, 65, 132, 162] };
for (const v in C) for (const z in C[v]) for (let k = 0; k < 4; k++) {
  s = await end(v, z, k > 1 ? "both" : "in", k % 2 === 1); f = await frames(); const w = C[v][z][k], lab = `${v}/${z}/${k}`;
  t.eq(`${lab} 结局`, [s.stats["抓到错了吗"], +s.stats["调用了几次"]], w ? ["抓到了", w] : [v === "ok" ? "没有错可抓" : "漏掉了", ALL[z][k]]);
  t.eq(`${lab} 第一问和结局一致`, f[0].ask.a, w ? 1 : 0);
  t.eq(`${lab} 第一问之前没漏答案`, [f[0].calls, f[0].got], [0, "还没"]);
  t.eq(`${lab} 提问数`, f.filter((q) => q.ask).length, 2);
  if (w) { const a = f.find((q, i) => i && q.ask).ask.a, e = s.note; t.eq(`${lab} 第二问和结局一致`, a, e.includes("一直转下去") ? 1 : e.includes("崩掉") ? 2 : 0); }
  t.eq(`${lab} 步数`, f.length <= 40, true);
}
await t.done();
