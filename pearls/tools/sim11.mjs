// 第 11 章演示自测：node tools/sim11.mjs
import { open } from "./simlib.mjs";
const t = await open("11");
const L = { ins: "插入排序", one: "单向划分", two: "双向划分", pick: "双向划分，随机挑" };
const end = async (v, inp, n = 8) => { await t.set("几个数", n); await t.set("算法", v); await t.set("输入", inp); await t.end(); return t.state(); };
const st = (s) => [s.stats["和数比较"], s.stats["挪动或交换"], s.stats["套了几层"]];
let s;
await t.step(4); s = await t.state(); t.eq("第一问答得过去", s.i, 5); await t.step(99); s = await t.state(); t.eq("默认走得到底", s.i, s.n); t.eq("默认步数 10–40", s.n >= 10 && s.n <= 40, true);
// 「试试看」
t.eq("单向 随机 8", st(await end("one", "rand")), ["16", "5", "4"]);
t.eq("单向 全相同 8", st(await end("one", "same")), ["28", "0", "7"]);
t.eq("单向 全相同 12", st(await end("one", "same", 12)).slice(0, 1), ["66"]);
t.eq("双向 全相同 8", st(await end("two", "same")), ["18", "9", "3"]);
t.eq("双向 有序 8", st(await end("two", "up")).filter((_, k) => k !== 1), ["42", "7"]);
t.eq("随机挑 有序 8", st(await end("pick", "up")).filter((_, k) => k !== 1), ["25", "4"]);
t.eq("双向 随机 8", st(await end("two", "rand"))[0], "26");
t.eq("插入 随机、有序、相同", [st(await end("ins", "rand"))[0], st(await end("ins", "up"))[0], st(await end("ins", "same"))[0]], ["20", "7", "7"]);
// 1000 个数那张表
const big = await t.page.$eval("#sim-11", (e) => e.pp.frames.at(-1).views[1].rows); t.eq("1000 全相同", [big[1][3], big[2][3], big[1][2], big[3][3] < 9000], [499500, 8898, 499500, true]);
// 每一档走到底：步骤里数的和悄悄数的一致，数组排好，每步画面里的数一个不少，提问的答案和后面真发生的一致
for (const v of Object.keys(L)) for (const inp of ["rand", "up", "same"]) for (let n = 5; n <= 12; n++) {
  s = await end(v, inp, n); const who = `${v}/${inp}/${n}`;
  const g = await t.page.$eval("#sim-11", (e) => {
    const F = e.pp.frames, last = F.at(-1), pre = F.at(-2), D = (f) => f.views[0].data, out = { asks: F.filter((f) => f.ask).length, n: F.length };
    const key = (a) => a.slice().sort((p, q) => p - q).join();
    out.keep = F.slice(0, -1).every((f) => key(D(f)) === key(D(F[0])));
    out.sorted = D(pre).every((y, k, a) => !k || a[k - 1] <= y);
    out.opts = F.filter((f) => f.ask).every((f) => new Set(f.ask.opts).size === f.ask.opts.length && f.ask.opts.length >= 2);
    out.hit = last.views[0].rows.flat().length === 16;
    const at = (k) => Object.keys(last.views[0].cls)[0].split(",").map(Number)[k]; out.cell = last.views[0].rows[at(0)][at(1)];
    // 划分那一问：答案里的左右个数，和第一次归位时说的一致
    const q = F.find((f) => f.ask && f.ask.q.startsWith("这一趟划分完")); if (q) { const a = q.ask.opts[q.ask.a].match(/\d+/g).join(), b = F.find((f) => /左边剩 \d+ 个/.test(f.note)).note.match(/左边剩 (\d+) 个，右边剩 (\d+) 个/); out.split = a === `${b[1]},${b[2]}`; } else out.split = true;
    // 换哪一格那一问
    const i = F.findIndex((f) => f.ask && f.ask.q.startsWith("m 现在是")); if (i >= 0) { const A = D(F[i]), B = D(F[i + 1]), ii = F[i].vars.i, to = B.findIndex((y, k) => y === A[ii]); out.swap = F[i].ask.opts[F[i].ask.a] === `x[${to}]`; } else out.swap = true;
    // 插入排序：挪几格
    out.ins = F.every((f, k) => { if (!f.ask || !/要往左挪几格/.test(f.ask.q)) return true; let m = k + 1; while (F[m].line !== 8) m++; const d = F[k].vars.i - F[m].vars.j; return (f.ask.opts[f.ask.a] === "不用挪" ? 0 : parseInt(f.ask.opts[f.ask.a])) === d; });
    return out;
  });
  t.eq(`${who} 计数一致`, String(g.cell), s.stats["和数比较"]);
  t.eq(`${who} 都对`, [g.keep, g.sorted, g.opts, g.hit, g.split, g.swap, g.ins, g.asks >= 2], Array(8).fill(true));
}
// 高亮的代码行对得上说明
for (const v of ["two", "pick"]) { await end(v, "rand", 12); t.eq(`${v} 高亮行`, await t.page.$eval("#sim-11", (e) => { const s = [...e.querySelectorAll("*")].find((z) => z.children.length > 5 && z.children[0].textContent.startsWith("function sort(")); const L = (f) => s.children[f.line - 1].textContent; return e.pp.frames.every((f) => (/^随机挑/.test(f.note) ? /pick/ : /当划分元素/.test(f.note) ? /const t/ : /^i /.test(f.note) ? /i\+\+;/ : /^j /.test(f.note) ? /x\[j\] > t/ : /^\d+ 和 \d+ 交换/.test(f.note) ? /swap\(i/ : /以后不再动/.test(f.note) ? /swap\(l, j/ : /./).test(L(f))); }), true); }
await t.done();
