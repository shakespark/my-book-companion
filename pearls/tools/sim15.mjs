// 第 15 章演示自测：node tools/sim15.mjs
import { open } from "./simlib.mjs";
const t = await open("15");
const W = "小猫 追 小狗 ， 小狗 追 皮球 ， 皮球 滚 到 河边 。 小狗 追 到 河边 ， 小猫 追 到 门口 。 门口 有 皮球 ， 小猫 抱 着 皮球 睡 着 了 。".split(" ");
const has = (ws) => (" " + W.join(" ") + " ").includes(" " + ws.join(" ") + " ");
const gen = async (k, seed) => { await t.set("做法", "gen"); await t.set("往前看几个词", k); await t.set("抽签的种子", seed); await t.end(); return t.state(); };
const dup = async (str) => { await t.set("做法", "dup"); await t.set("排序用的串", str); await t.end(); return t.state(); };
const words = (s) => s.note.match(/整句是「(.*)」，/)[1].split(" ");
let s;
await t.step(1); s = await t.state(); t.eq("走一步", s.i, 2); await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 试试看 1
t.eq("默认第一句", words(s).slice(0, 5).join(" "), "小猫 追 到 河边 。"); t.eq("原文没有", has("小猫 追 到 河边".split(" ")), false);
t.eq("原文有这两句", has("小猫 追 到 门口".split(" ")) && has("小狗 追 到 河边".split(" ")), true);
// 试试看 2
s = await gen(1, 2); t.eq("k=1 种子 2 打转", words(s).slice(0, 7).join(""), "小猫追小狗追小狗追小狗");
// 试试看 3
s = await dup("tarantara"); t.eq("tarantara", [s.stats["对上的字符"], s.stats["目前最长"], s.note.includes("「tara」")], ["11", "4", true]);
s = await dup("aaaaaaaaa"); t.eq("九个 a", [s.stats["对上的字符"], s.stats["目前最长"]], ["36", "8"]);
s = await dup("planet"); t.eq("planet", [s.stats["目前最长"], s.note.includes("没有重复")], ["0", true]);
// 每一档：每 k+1 个连着的词都在原文里有；照抄长度自己再算一遍；有得选的步数重算；提问的答案重算
for (const k of [1, 2, 3]) for (let seed = 1; seed <= 6; seed++) {
  s = await gen(k, seed); const o = words(s), id = `k=${k} 种子 ${seed}`;
  t.eq(`${id} 衔接`, o.slice(k).every((_, i) => has(o.slice(i, i + k + 1))), true);
  let L = 0; for (let i = 0; i < o.length; i++) for (let j = i + 1; j <= o.length; j++) if (has(o.slice(i, j))) L = Math.max(L, j - i);
  t.eq(`${id} 照抄`, s.stats["照抄最长一段"], String(L));
  if (k === 3) t.eq(`${id} 全抄`, [s.stats["有得选的步数"], L], ["0", o.length]);
  const kinds = (h) => { const r = new Set(); for (let p = 0; p + k < W.length; p++) if (W.slice(p, p + k).join(" ") === h) r.add(W[p + k]); return [...r]; };
  const qs = await t.page.$eval("#sim-15", (e) => e.pp.frames.filter((f) => f.ask).map((f) => ({ note: f.note, ...f.ask })));
  t.eq(`${id} 提问数`, qs.length >= 1 && qs.length <= 4 && (k !== 2 || seed !== 1 || qs.length >= 2), true);
  for (const q of qs) { const h = q.note.match(/手上是「(.*?)」/)[1], K = kinds(h); t.eq(`${id} 「${h}」`, [new Set(q.opts).size === q.opts.length, q.q.includes("几种") ? q.opts[q.a] === `${K.length} 种` : K.length === 1 && q.opts[q.a] === K[0]], [true, true]); }
  const fr = await t.page.$eval("#sim-15", (e) => e.pp.frames.length); t.eq(`${id} 步数`, fr <= 40, true);
  console.log(id, fr, "步", JSON.stringify(s.stats), o.join(""));
}
for (const x of ["tarantara", "aaaaaaaaa", "planet"]) { s = await dup(x); let b = 0; for (let i = 0; i < x.length; i++) for (let j = i + 1; j < x.length; j++) { let n = 0; while (j + n < x.length && x[i + n] === x[j + n]) n++; b = Math.max(b, n); } t.eq(`${x} 最长`, s.stats["目前最长"], String(b)); const qs = await t.page.$eval("#sim-15", (e) => e.pp.frames.filter((f) => f.ask).map((f) => f.ask)); t.eq(`${x} 提问`, qs.length === 2 && qs.every((q) => new Set(q.opts).size === q.opts.length) && qs[1].opts[qs[1].a] === `${b} 个`, true); }
await t.done();
