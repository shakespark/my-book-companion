// 第 12 章演示自测：node tools/sim12.mjs。先核「试试看」和页面上写的每个数，再把每种做法的每一档走到底
import { open } from "./simlib.mjs";
const t = await open("12");
const end = async (algo, m = 3, n = 10, seed = 3, w = t) => { await w.set("做法", algo); await w.set("选几个 m", m); await w.set("一共几个 n", n); await w.set("换一组随机数", seed); await w.end(); return w.state(); };
const long = () => t.page.$eval("#sim-12 .after details", (e) => { e.open = true; return new Promise((r) => setTimeout(() => r(e.querySelector("p").textContent), 50)); });
const used = (s) => +s.stats["用了几个随机数"], got = (s) => +s.stats["选中了几个"];
const frames = (w = t) => w.page.$eval("#sim-12", (e) => e.pp.frames);
let s, f;
// 默认设置：一步步走、答对提问，能走到底；前 5 步有提问，一共 3 问
await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n); f = await frames(); t.eq("默认提问在哪几步", f.map((z, i) => (z.ask ? i + 1 : 0)).filter(Boolean).slice(0, 2), [1, 3]); t.eq("默认 3 问", f.filter((z) => z.ask).length, 3);
// 「试试看」1
s = await end("seq"); t.eq("默认选出", s.note, "走完了。选出 0、4、5，正好 3 个，而且天生排好了序。");
f = await frames(); t.eq("从 6 开始机会是 0", f.filter((z) => z.note.includes("机会是 0/")).map((z) => +z.vars.i), [6, 7, 7, 8, 8, 9, 9]);
// 「试试看」2
const k = []; for (let d = 1; d <= 6; d++) k.push(got(await end("fixed", 3, 10, d))); t.eq("各选出几个", k, [1, 1, 3, 4, 5, 4]);
s = await long(); t.eq("第 6 组连跑", ["最少 852 次", "最多 931 次", "正好选出 3 个的有 755 次"].every((z) => s.includes(z)), true);
// 「试试看」3
const u = []; for (let d = 1; d <= 6; d++) { u.push(used(await end("set", 6, 6, d))); const a = +(await long()).match(/平均每次用 ([\d.]+)/)[1]; t.eq(`平均将近 15（${d}）`, a >= 14.5 && a < 15, true); t.eq(`Floyd 6 个（${d}）`, used(await end("floyd", 6, 6, d)), 6); } t.eq("塞集合各用几个", u, [11, 15, 15, 12, 13, 11]);
// 每一档走到底；机会、个数、提问都对。五种做法、m 的单双数各开一个浏览器，十个同时跑，对不上的都记到 t 上
const val = (x) => { const [a, b] = x.split("/"); return a / b; };
await Promise.all(["seq", "fixed", "set", "shuf", "floyd"].flatMap((algo) => [1, 2].map((m0) => [algo, m0])).map(async ([algo, m0]) => { const w = await open("12"); let s, f; for (let m = m0; m <= 6; m += 2) for (const n of [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]) for (const seed of n === 10 || n === 6 || n === 16 ? [1, 2, 3, 4, 5, 6] : [1, 4]) {
  const nm = `${algo} ${m}/${n}/${seed}`; s = await end(algo, m, n, seed, w); f = await frames(w);
  if (algo !== "fixed") t.eq(`${nm} 正好 m 个`, got(s), m);
  t.eq(`${nm} 随机数`, algo === "seq" || algo === "fixed" ? used(s) === n : algo === "set" ? used(s) >= m : used(s) === m, true);
  const q = f.filter((z) => z.ask); t.eq(`${nm} 有提问、选项不重复`, q.length >= 1 && q.every((z) => new Set(z.ask.opts).size === z.ask.opts.length && z.ask.opts.length > 1), true);
  t.eq(`${nm} 分数选项不等值`, q.filter((z) => z.ask.opts.every((o) => /^\d+\/\d+$/.test(o))).every((z) => new Set(z.ask.opts.map(val)).size === z.ask.opts.length), true);
  t.eq(`${nm} 步数`, f.length <= 40, true);
  if (algo === "seq") for (const z of q) if (z.line === 3 && /选中/.test(z.ask.q) && /机会该/.test(z.ask.q)) { const i = z.vars.i, before = f.filter((y) => y.line !== 3 && y.line !== 8 && y.vars.i < i); t.eq(`${nm} 第 ${i} 问的答案`, val(z.ask.opts[z.ask.a]), (m - (before.length ? before[before.length - 1].got : 0)) / (n - i)); }
  if (algo === "fixed" && m === n) { const z = f.find((y) => y.ask && y.ask.opts.includes("一定正好")); t.eq(`${nm} m = n 时一定正好`, z ? z.ask.opts[z.ask.a] : "没有这一问", "一定正好"); t.eq(`${nm} 选满`, got(s), m); }
  if (algo === "set" && m > 1) t.eq(`${nm} 至少 m 次`, f[0].ask.a, 1);
} t.errs.push(...w.errs); await w.page.context().browser().close(); }));
// 连跑 3000 次：每个数都在应有次数上下 12% 以内（五种做法）
for (const algo of ["seq", "fixed", "set", "shuf", "floyd"]) { await end(algo, 3, 10, 2); const z = (await long()).match(/约 (\d+) 次，实际最少 (\d+) 次，最多 (\d+) 次/).slice(1).map(Number); t.eq(`${algo} 每个数差不多`, z[1] > z[0] * 0.88 && z[2] < z[0] * 1.12, true); }
await t.done();
