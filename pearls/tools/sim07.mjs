// 第 7 章演示自测：node tools/sim07.mjs
import { open } from "./simlib.mjs";
const t = await open("07");
const end = async (a, s, how, b = 0) => { await t.set("来得多快", a); await t.set("办一个要几分钟", s); await t.set("怎么来", how); await t.set("换一批人", b); await t.end(); return t.state(); };
const long = async () => { await t.page.$eval("#sim-07 details", (e) => { e.open = true; }); await t.page.waitForSelector("#sim-07 details svg.chart"); return t.page.$eval("#sim-07 .longrun", (e) => e.textContent); };
const frames = () => t.page.$eval("#sim-07", (e) => JSON.parse(JSON.stringify(e.pp.frames)));
let s, x;
// 默认设置：前 5 步内有提问，一步步走得到底，共 2–4 问
x = await frames(); t.eq("第一问在第 1 步", x.findIndex((f) => f.ask), 0); t.eq("默认几问", x.filter((f) => f.ask).length, 3);
await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认步数", s.n, 19);
// 「试试看」1：第 4、第 8 分钟来的人要等；两种加法
const rows = (f) => f[f.length - 1].views[1].rows;
t.eq("要等的是哪分钟来的", rows(x).filter((r) => r[3] > 2).map((r) => r[1]), [4, 8]);
t.eq("默认两边相等", s.stats["平均几个人"], s.stats["快慢 × 停留"]); t.eq("忙八成", s.stats["窗口该忙"], "80%");
// 「试试看」2
s = await end(40, 2, "even"); t.eq("匀：没人等", rows(await frames()).every((r) => r[3] <= 2), true); t.eq("匀：忙的比例不变", s.stats["窗口该忙"], "80%");
// 「试试看」3
await end(40, 2, "rand"); t.eq("40：约 1.6", /平均 1\.6 个人.*也是 1\.6/.test(await long()), true);
await end(45, 2, "rand"); t.eq("45：约 2.9", /平均 2\.9 个人.*也是 2\.9/.test(await long()), true);
await end(50, 2, "rand"); t.eq("50：稳不住", (await long()).includes("没有一个稳得住的数"), true);
// 「试试看」4
s = await end(40, 2, "rand", 2); t.eq("第三批：还有人没走", s.note.includes("个人没走"), true); t.eq("第三批两边相等", s.stats["平均几个人"], s.stats["快慢 × 停留"]);
// 每一档都走到底。下面另写一遍模拟，和演示对；「会怎样」那一问拿独立的长跑核
for (const how of ["rand", "even"]) for (const a of [20, 25, 30, 40, 45, 50, 55]) for (const sv of [2, 3, 4]) {
  let U = 0, most = 0, seedv = 12345; const at = []; const rnd = () => { seedv = (seedv * 48271) % 2147483647; return seedv / 2147483647; };
  let acc = 0, sumN = 0, L1 = 0; const N = 400000;
  for (let m = 1; m <= N; m++) { let c; if (how === "even") { c = acc <= 0; acc += c ? 100 - a : -a; } else c = rnd() * 100 < a; if (c) U += sv; const n = Math.ceil(U / sv); most = Math.max(most, n); sumN += n; if (m === N / 10) L1 = sumN / m; if (U) U--; }
  const L = sumN / N, want = most <= 1 ? 2 : a * sv < 100 ? 0 : 1, lab = `${how}/${a}/${sv}`;
  if (want === 1) t.eq(`越来越长 ${lab}`, L > L1 * 1.5, true); if (want === 0) { const p = a / 100, b = p * sv, th = b + (p * p * sv * (sv - 1)) / (2 * (1 - b)); t.eq(`公式 ${lab}`, Math.abs(L / th - 1) < 0.06, true); }
  for (const b of [0, 1, 2, 3]) {
    s = await end(a, sv, how, b); x = await frames(); const r = rows(x), H = x[x.length - 1].views[0].data;
    t.eq(`走到底 ${lab}/${b}`, s.i, s.n); t.eq(`预测 ${lab}/${b}`, x[0].ask.a, want); t.eq(`有人来 ${lab}/${b}`, typeof r[0][1], "number");
    // 从「几分钟来」独立推出谁何时走、每分钟几个人
    let free = 1; const ins = r.map((q) => q[1]), last = ins.map((i) => { const st = Math.max(i, free); free = st + sv; return st + sv - 1; });
    t.eq(`人头 ${lab}/${b}`, H, H.map((_, k) => ins.filter((i, j) => i <= k + 1 && last[j] >= k + 1).length));
    t.eq(`离开 ${lab}/${b}`, r.map((q) => q[2]), last.map((e) => (e <= 16 ? e : "还在")));
    t.eq(`两种加法 ${lab}/${b}`, H.reduce((p, q) => p + q, 0), r.reduce((p, q) => p + q[3], 0)); t.eq(`相等 ${lab}/${b}`, s.stats["平均几个人"], s.stats["快慢 × 停留"]);
    for (const f of x.filter((y) => y.ask)) { t.eq(`选项不重复 ${lab}/${b}`, new Set(f.ask.opts).size, f.ask.opts.length); const m = f.ask.q.match(/^(\d+) 号前面.*一共待几分钟/); if (m) { const j = +m[1] - 1; t.eq(`待多久 ${lab}/${b}`, f.ask.opts[f.ask.a], `${last[j] - ins[j] + 1} 分钟`); } }
  }
}
await t.done();
