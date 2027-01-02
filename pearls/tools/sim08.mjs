// 第 8 章演示自测：node tools/sim08.mjs。先核「试试看」里的每个数，再把 5 种算法 × 4 组数都走到底，和硬算的答案比
import { open } from "./simlib.mjs";
const t = await open("08");
const end = async (alg, set) => { await t.set("算法", alg); await t.set("哪组数", set); await t.end(); return t.state(); };
const frames = () => t.page.$eval("#sim-08", (e) => e.pp.frames.map((f) => ({ note: f.note, ask: f.ask, vars: f.vars, adds: f.adds, best: f.best, views: f.views })));
const SETS = { mix: [4, -6, 5, -2, 7, -9, 3, 4], pit: [6, 3, -12, 2, -1, 8, -3, 4], neg: [-3, -8, -1, -6, -4, -2, -7, -5], pos: [2, 5, 1, 4, 3, 6, 2, 1] };
const ADDS = { a1: 120, a2: 36, a2b: 44, a3: 31, a4: 8 }, BIG = { a1: "167,167,000", a2: "500,500", a2b: "501,500", a3: "10,975", a4: "1,000" };
const sum = (x, a, b) => x.slice(a, b + 1).reduce((p, q) => p + q, 0);
const brute = (x) => { let b = 0; for (let i = 0; i < x.length; i++) for (let j = i; j < x.length; j++) b = Math.max(b, sum(x, i, j)); return b; };
let s, f;
// 默认设置：前 5 步之内有提问，一步步走能走到底，10–40 步
s = await t.state(); t.eq("默认步数 10–40", s.n >= 10 && s.n <= 40, true); f = await frames(); t.eq("前 5 步有提问", f.slice(0, 5).some((q) => q.ask), true); t.eq("默认 3 问", f.filter((q) => q.ask).length, 3);
await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认加 8 次", s.stats["加减了几次"], "8"); t.eq("默认答案", s.note.includes("最大和是 10，就是 x[2..4]"), true);
// 「试试看」1：x[5] 是 -9，here 从 10 到 1，没有清零
t.eq("x[5] 那步", f.some((q) => q.note.startsWith("10 加 -9 是 1。")), true);
for (const set in SETS) for (const alg in ADDS) {
  const x = SETS[set], lab = `${alg}/${set}`, want = brute(x); s = await end(alg, set); f = await frames();
  t.eq(`${lab} 次数`, [s.stats["加减了几次"], s.stats["n 是 1000 时要几次"]], [String(ADDS[alg]), BIG[alg]]);
  t.eq(`${lab} 答案`, [s.stats["目前最大和"], want ? s.note.includes(`最大和是 ${want}`) : s.note.includes("答案是 0")], [String(want), true]);
  const m = s.note.match(/就是 x\[(\d+)(?:\.\.(\d+))?\]/); if (want) t.eq(`${lab} 标出的那段加起来对`, sum(x, +m[1], +(m[2] ?? m[1])), want);
  t.eq(`${lab} 至少 1 问`, f.filter((q) => q.ask).length >= 1, true);
  t.eq(`${lab} 选项不重复`, f.filter((q) => q.ask).every((q) => new Set(q.ask.opts).size === q.ask.opts.length), true);
  f.forEach((q, k) => { if (!q.ask) return; const nx = f[k + 1];
    if (q.ask.q.startsWith("here 接下来") || q.ask.q.startsWith("碰到负数")) t.eq(`${lab} 第 ${k + 1} 步 here 的预测`, q.ask.opts[q.ask.a], String(nx.vars.here));
    if (q.ask.q.startsWith("here 掉到")) t.eq(`${lab} best 不变`, nx.best, q.best);
    if (q.ask.q.startsWith("先看一眼")) t.eq(`${lab} 开头那问`, q.ask.opts[q.ask.a], String(want));
    if (q.ask.q.includes("做几次加法")) t.eq(`${lab} 下一段加几次`, q.ask.opts[q.ask.a], `${nx.adds - q.adds} 次`);
    if (q.ask.q.includes("哪两个相减")) { const c = q.views[1].data, [p, r] = q.ask.opts[q.ask.a].match(/\d+/g).map(Number); t.eq(`${lab} 相减`, c[p] - c[r], sum(x, 2, 4)); } });
  if (alg === "a4") f.forEach((q) => { if (q.vars && q.vars.i !== undefined && q.note.includes("结尾")) { const i = q.vars.i; let b = 0; for (let a = 0; a <= i; a++) b = Math.max(b, sum(x, a, i)); t.eq(`${lab} 以 x[${i}] 结尾`, q.vars.here, b); } });
}
s = await end("a4", "neg"); f = await frames(); t.eq("全负：here 一直是 0", f.every((q) => !q.vars || q.vars.here === 0), true);
await t.done();
