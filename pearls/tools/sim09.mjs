// 第 9 章演示自测：node tools/sim09.mjs
import { open } from "./simlib.mjs";
const t = await open("09"), D = [4, 9, 15, 22, 28, 35, 35, 35, 42, 50, 57, 63, 70, 78, 86];
const V = ["plain", "one", "half", "flat", "scan", "guard"], T = [57, 35, 4, 70, 40, 99];
// 停在倒数第二步（结果那一帧）；最后一帧是对照表
const end = async (v, x, n = 13) => { await t.set("数组大小", n); await t.set("要找的数", x); await t.set("版本", v); await t.end(); const s = await t.state(); s.res = await t.page.$eval("#sim-09", (e) => e.pp.frames[e.pp.frames.length - 2].note); s.rows = await t.page.$eval("#sim-09", (e) => e.pp.frames[e.pp.frames.length - 1].views[0].rows); return s; };
const st = (s) => [s.stats["和数组里的数比"], s.stats["判断下标"], s.stats["合计"], s.stats["循环转了几圈"]].map(Number);
// 独立重算一遍（不借页面里的 count）：把 x 换成会计数的数组
function brute(v, n, x) {
  const a = D.slice(0, n); let e = 0, k = 0, r = 0; const X = (i, f) => { if (i < 0 || i > n || (i === n && v !== "guard")) throw new Error("越界"); e++; return f(i === n ? x : a[i]); }, lt = (z) => z < x, eq = (z) => z === x, C = (b) => { k++; return b; };
  const ret = (p) => ({ e, k, r, p });
  if (v === "plain") { let l = 0, u = n - 1; while (C(l <= u)) { r++; const m = Math.floor((l + u) / 2); if (X(m, lt)) l = m + 1; else if (X(m, eq)) return ret(m); else u = m - 1; } return ret(-1); }
  if (v === "one") { let l = -1, u = n; while (C(l + 1 < u)) { r++; const m = Math.floor((l + u) / 2); if (X(m, lt)) l = m; else u = m; } return ret(C(u < n) && X(u, eq) ? u : -1); }
  if (v === "scan") { for (let i = 0; C(i < n); i++) { r++; if (X(i, eq)) return ret(i); } return ret(-1); }
  if (v === "guard") { let i = 0; while (!X(i, eq)) { i++; r++; } return ret(C(i < n) ? i : -1); }
  let i = 2 ** Math.floor(Math.log2(n)), l = X(i - 1, lt) ? n - i : -1; while (v === "half" ? C(i > 1) : i > 1) { if (v === "half") r++; i /= 2; if (X(l + i, lt)) l += i; } return ret(C(l + 1 < n) && X(l + 1, eq) ? l + 1 : -1);
}
let s = await t.state(); await t.step(3); s = await t.state(); t.eq("前几步能走", s.i, 4); await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认 10–40 步", s.n >= 10 && s.n <= 40, true);
// 「试试看」1
s = await end("plain", 57); t.eq("原来 57", st(s), [6, 4, 10, 4]); const rows = s.rows; t.eq("表：原来 13 个数比每圈一次少", +rows[0][1] < +rows[1][1], true); t.eq("表：1000", [rows[0][3], rows[1][3]], ["13.9", "11.0"]);
s = await end("one", 57); t.eq("每圈一次 57", st(s), [5, 6, 11, 4]); s = await end("flat", 57); t.eq("展开 57 合计", st(s)[2], 6);
// 「试试看」2
s = await end("plain", 35); t.eq("原来 35 一圈、返回 6", [st(s)[3], s.res.includes("返回 6。")], [1, true]); s = await end("one", 35); t.eq("改版返回 5", s.res.includes("返回 5。"), true);
t.eq("改版第一眼也是 35", await t.page.$eval("#sim-09", (e) => e.pp.frames[1].note), "第 1 圈：正中间是 x[6]，等于 35。");
// 「试试看」3
for (const x of T) for (const n of [8, 10, 13, 15]) { s = await end("half", x, n); t.eq(`步长减半 ${x}/${n} 圈数`, st(s)[3], 3); }
// 「试试看」4
s = await end("scan", 40); t.eq("顺序 40 合计", st(s)[2], 27); s = await end("guard", 40); t.eq("哨兵 40 合计", st(s)[2], 15);
// 每一档走到底：计数、返回值和独立重算的一致；返回第一次出现；提问的答案对得上
for (const v of V) for (const x of T) for (let n = 4; n <= 15; n++) {
  s = await end(v, x, n); const b = brute(v, n, x), a = D.slice(0, n), lab = `${v}/${x}/${n}`;
  t.eq(`计数 ${lab}`, st(s), [b.e, b.k, b.e + b.k, b.r]); t.eq(`返回 ${lab}`, s.res.includes(b.p < 0 ? "返回 -1" : `返回 ${b.p}。`), true);
  t.eq(`答案对 ${lab}`, v === "plain" ? (b.p < 0 ? !a.includes(x) : a[b.p] === x) : b.p === a.indexOf(x), true);
  const q = await t.page.$eval("#sim-09", (e) => e.pp.frames.filter((f) => f.ask).map((f) => [f.ask.q, f.ask.opts, f.ask.a])); t.eq(`有提问、选项不重复 ${lab}`, q.length >= 1 && q.every(([, o, k]) => new Set(o).size === o.length && k >= 0), true);
  for (const [qq, o, k] of q) { const A = o[k];
    if (qq.startsWith("换成「每圈")) { const w = brute("one", n, x).e; t.eq(`问更少更多 ${lab}`, A, w < b.e ? "更少" : w === b.e ? "一样" : "更多"); }
    if (qq.includes("最多转几圈")) t.eq(`问最多几圈 ${lab}`, parseInt(A), Math.max(...[...a, -1, 41, 999].map((z) => brute("one", n, z).r)));
    if (qq.startsWith("接下来循环")) t.eq(`问几圈 ${lab}`, parseInt(A), b.r);
    if (qq.startsWith("没有循环")) t.eq(`问展开 ${lab}`, b.e, brute("half", n, x).e);
    if (qq.startsWith("找 ")) t.eq(`问顺序几次 ${lab}`, parseInt(A), b.e); }
  const len = await t.page.$$eval("#sim-09 .codeview .cl", (z) => [z.length, Math.max(...z.map((y) => y.textContent.length))]); t.eq(`代码长度 ${lab}`, len[0] <= 22 && len[1] <= 60, true);
}
await t.done();
