// 第 14 章演示自测：node tools/sim14.mjs
import { open } from "./simlib.mjs";
const t = await open("14");
const end = async (act, n, x = 10, inp = "mix") => { await t.set("动作", act); await t.set("几个数", n); await t.set("要放进去的数", x); await t.set("排序前的样子", inp); await t.end(); return t.state(); };
const frames = () => t.page.$eval("#sim-14", (e) => e.pp.frames.map((f) => ({ note: f.note, ask: f.ask, sw: f.sw, built: f.built, bad: f.bad, data: f.views[0].data })));
const H = [4, 9, 7, 15, 12, 20, 11, 31, 18, 26, 14, 23];
const IN = { mix: [17, 5, 28, 11, 40, 8, 33, 21, 3, 36, 14, 25], up: [3, 5, 8, 11, 14, 17, 21, 25, 28, 33, 36, 40], down: [40, 36, 33, 28, 25, 21, 17, 14, 11, 8, 5, 3], same: Array(12).fill(16) };
let s, f;
// 默认设置：一步步走（自动答对提问）能走到底，10–40 步，提问 2–4 处，头一问在前 5 步
await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认步数 10–40", s.n >= 10 && s.n <= 40, true);
f = await frames(); t.eq("默认提问数", f.filter((z) => z.ask).length, 3); t.eq("头一问靠前", f.findIndex((z) => z.ask) < 5, true);
// 「试试看」1：30、10、2 各往上挪 0、1、3 层（取之前换的次数）
for (const [x, k] of [[30, 0], [10, 1], [2, 3]]) { await end("put", 10, x); f = await frames(); t.eq(`放 ${x} 挪几层`, f.find((z) => z.note.startsWith("接着取")).sw, k); }
// 「试试看」2：12 补到顶上，挪 2 层停在 x[7]
await end("put", 10, 10); f = await frames(); t.eq("补上来的是 12", f.some((z) => z.note.includes("最后一格的 12 搬到顶上")), true); t.eq("停在 x[7]", f.some((z) => z.note === "x[7] 下面没有子结点了，12 停在这里。"), true); t.eq("往下换 2 次", f[f.length - 1].sw, 3);
// 「试试看」3：12 个数，从小到大建堆 25 / 9 次，从大到小都是 0
for (const [act, inp, k] of [["up", "up", 25], ["down", "up", 9], ["up", "down", 0], ["down", "down", 0]]) { s = await end(act, 12, 10, inp); t.eq(`建堆 ${act}/${inp}`, s.stats["其中建堆时换的"], String(k)); }
// 每一档走到底：结果对、提问的答案和真走到的结局一致
const sorted = (a) => a.every((v, i) => !i || a[i - 1] <= v), heap = (a) => a.every((v, i) => !i || a[((i + 1) >> 1) - 1] <= v);
for (let n = 4; n <= 12; n++) {
  for (const x of [10, 2, 30]) {
    s = await end("put", n, x); f = await frames(); const last = f[f.length - 1], all = [...H.slice(0, n), x].sort((a, b) => a - b);
    t.eq(`放取 ${n}/${x}`, heap(last.data) && JSON.stringify(last.data.slice().sort((a, b) => a - b)) === JSON.stringify(all.slice(1)) && last.note.startsWith(`交出 ${all[0]}。`) && last.bad === 0, true);
    const q = f[0].ask, k = f.findIndex((z) => z.note.startsWith("接着取")), at = f[k].data.indexOf(x) + 1; t.eq(`停在哪 ${n}/${x}`, q.opts[q.a], `x[${at}]`);
    const j = f.findIndex((z) => z.note.startsWith("最后一格的")), w = f[j].ask, top = last.data[0], v = f[j].data[0]; t.eq(`谁换上来 ${n}/${x}`, w.a === 2 ? v : +w.opts[w.a].slice(4), top);
  }
  for (const act of ["up", "down"]) for (const inp of ["mix", "up", "down", "same"]) {
    s = await end(act, n, 10, inp); f = await frames(); const last = f[f.length - 1];
    t.eq(`排好 ${act}/${n}/${inp}`, sorted(last.data) && JSON.stringify(last.data) === JSON.stringify(IN[inp].slice(0, n).sort((a, b) => a - b)), true);
    t.eq(`建堆猜几次 ${act}/${n}/${inp}`, f[0].ask.opts[f[0].ask.a], `${last.built} 次`);
    const j = f.findIndex((z) => z.ask && z.ask.q.includes("谁换上来")); if (j > 0) { const w = f[j].ask, m = f.findIndex((z, i) => i > j && z.note.startsWith("顶上的")), top = f[m - 1].data[0]; t.eq(`排序谁换上来 ${act}/${n}/${inp}`, w.a === 2 ? f[j].data[0] : +w.opts[w.a].slice(4), top); }
  }
  const q = await t.page.$eval("#sim-14", (e) => e.pp.frames.filter((z) => z.ask).every((z) => new Set(z.ask.opts).size === z.ask.opts.length)); t.eq(`选项不重复 ${n}`, q, true);
}
await t.done();
