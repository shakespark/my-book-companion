// 第 13 章演示自测：node tools/sim13.mjs
import { open } from "./simlib.mjs";
const t = await open("13");
const ORD = { rnd: [19, 6, 27, 11, 30, 3, 22, 14], asc: [3, 6, 11, 14, 19, 22, 27, 30], low: [0, 1, 2, 3, 4, 5, 6, 7], dup: [19, 6, 27, 6, 11, 19, 3, 14] };
const C = "和已有的数比了几次", M = "挪了几个数", O = "输出时走过几格";
const end = async (s, o) => { await t.set("结构", s); await t.set("插入顺序", o); await t.end(); return t.state(); };
// 另写一遍，数比较、挪动、输出、层数
function count(s, a) {
  let cmp = 0, mov = 0, depth = 0; const have = new Set(), T = new Map(); let root = null;
  for (const v of a) {
    const dup = have.has(v), cur = [...have].sort((x, y) => x - y);
    if (s === "arr" || s === "list" || s === "bins") {
      const pool = s === "bins" ? cur.filter((x) => Math.floor(x / 5) === Math.floor(v / 5)) : cur;
      for (const x of pool) { cmp++; if (x >= v) break; }
      if (s === "arr" && !dup) mov += cur.filter((x) => x > v).length;
    } else if (s === "bst") {
      if (root === null) { root = v; T.set(v, [null, null]); depth = 1; } else { let p = root, d = 1; for (;;) { cmp++; if (p === v) break; const side = v < p ? 0 : 1, q = T.get(p)[side]; d++; if (q === null) { T.get(p)[side] = v; T.set(v, [null, null]); depth = Math.max(depth, d); break; } p = q; } }
    }
    have.add(v);
  }
  const n = have.size; return { cmp, mov, walk: s === "bits" ? 32 : s === "bins" ? 8 + n : n, depth, out: [...have].sort((x, y) => x - y) };
}
let s = await t.state();
await t.step(3); s = await t.state(); t.eq("走三步", s.i, 4);
t.eq("前 5 步之内碰到第一问", await t.page.$eval("#sim-13", (e) => e.pp.frames.findIndex((f) => f.ask) < 5), true);
await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 页面上写的数：表格和「试试看」
const TAB = { arr: [[19, 14], [28, 0], [28, 0]], list: [[19, 0], [28, 0], [28, 0]], bst: [[13, 0], [28, 0], [28, 0]], bins: [[1, 0], [1, 0], [13, 0]], bits: [[0, 0], [0, 0], [0, 0]] };
for (const k in TAB) for (const [i, o] of ["rnd", "asc", "low"].entries()) { s = await end(k, o); t.eq(`表 ${k}/${o}`, [+s.stats[C], +s.stats[M]], TAB[k][i]); }
t.eq("树 随机 4 层", count("bst", ORD.rnd).depth, 4); t.eq("树 升序 8 层", count("bst", ORD.asc).depth, 8);
const boxes = (a) => new Set(a.map((v) => Math.floor(v / 5))).size; t.eq("散在 7 个箱", boxes(ORD.asc), 7); t.eq("挤在 2 个箱", boxes(ORD.low), 2);
// 每一档走到底，和另写的算法对；提问的答案也对
for (const k of ["arr", "list", "bst", "bins", "bits"]) for (const o in ORD) {
  s = await end(k, o); const w = count(k, ORD[o]);
  t.eq(`${k}/${o}`, [+s.stats[C], +s.stats[M], +s.stats[O]], [w.cmp, w.mov, w.walk]);
  const F = await t.page.$eval("#sim-13", (e) => e.pp.frames.map((f) => ({ ask: f.ask, cmp: f.cmp, mov: f.mov, walk: f.walk, line: [].concat(f.line), note: f.note, views: f.views })));
  t.eq(`${k}/${o} 输出`, F.at(-1).views.at(-1).data, w.out);
  t.eq(`${k}/${o} 步数`, F.length >= 10 && F.length <= 40, true);
  const asks = F.map((f, i) => [f, i]).filter(([f]) => f.ask); t.eq(`${k}/${o} 有提问`, asks.length >= 1 && asks.length <= 5, true);
  for (const [f, i] of asks) {
    t.eq(`${k}/${o} 选项不重复`, new Set(f.ask.opts).size, f.ask.opts.length);
    const got = +f.ask.opts[f.ask.a];
    if (f.ask.q.includes("要和几个")) t.eq(`${k}/${o} 第 ${i + 1} 步 比几次`, F[i + 1].cmp - f.cmp, got);
    if (f.ask.q.includes("挪动几个")) t.eq(`${k}/${o} 第 ${i + 1} 步 挪几个`, F[i + 1].mov - f.mov, got);
    if (f.ask.q.includes("几层")) t.eq(`${k}/${o} 层数`, got, w.depth);
    if (f.ask.q.includes("看几位")) t.eq(`${k}/${o} 看几位`, got, F.at(-1).walk);
  }
}
await t.done();
