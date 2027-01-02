// 第 3 章演示自测：node tools/sim03.mjs
import { open } from "./simlib.mjs";
const t = await open("03");
const get = () => t.page.$eval("#sim-03", (e) => { const F = e.pp.frames, z = F[F.length - 1], v = z.views, s = (p) => p.map((x) => (Array.isArray(x) ? x[0] : x)).join("");
  return { letter: s(v[2].parts), line: z.line, asks: F.filter((f) => f.ask).length, first: F.findIndex((f) => f.ask) + 1, n: F.length, code: [...e.querySelectorAll(".codeview .cl")].map((x) => x.textContent).join("\n"),
    pred: F[0].ask ? F[0].ask.a : -1, uniq: F.filter((f) => f.ask).every((f) => new Set(f.ask.opts).size === f.ask.opts.length) }; });
const end = async (tpl, rec, miss) => { await t.set("模板", tpl); await t.set("收件人", rec); await t.set("缺字段时", miss); await t.end(); return { ...(await t.state()), ...(await get()) }; };
let s;
// 默认设置一步步走到底
await t.step(40); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 「试试看」1：代码一行不变，都查 5 次
const a = await end("notice", "full", "stop"), b = await end("urge", "full", "stop");
t.eq("取件通知", a.letter, "小满，你好！\n台灯到了，放在东门 6 号柜。\n取件码 4071，请在周五前取走。");
t.eq("催取通知", b.letter, "小满，台灯还在东门 6 号柜等你。\n周五以后就退回了，取件码 4071。");
t.eq("代码没变", a.code, b.code); t.eq("查 5 次", [a.stats["查了几次记录"], b.stats["查了几次记录"]], ["5", "5"]); t.eq("默认步数", a.n >= 10 && a.n <= 40, true); t.eq("默认 2–4 问", a.asks >= 2 && a.asks <= 4, true);
// 「试试看」2：缺一栏，三种办法
s = await end("notice", "short", "stop"); t.eq("停下", s.note.includes("报错停下"), true);
s = await end("notice", "short", "blank"); t.eq("空白", s.letter.endsWith("请在前取走。"), true);
s = await end("notice", "short", "raw"); t.eq("原样印记号", s.letter.endsWith("请在$4前取走。"), true);
// 「试试看」3：称呼里的 $3 原样印出；$$3 印成 $3
s = await end("notice", "odd", "stop"); t.eq("$3 原样", s.letter.startsWith("$3，你好！"), true);
s = await end("money", "full", "stop"); t.eq("$$3", s.letter, "小满，台灯到了，要补运费 $3。\n取件码 4071。");
// 每一档走到底：和直接替换的结果一致；预测和结局一致；每种设置前 5 步内有一问
const T = { notice: "$0，你好！\n$1到了，放在$2。\n取件码 $3，请在$4前取走。", urge: "$0，$1还在$2等你。\n$4以后就退回了，取件码 $3。", money: "$0，$1到了，要补运费 $$3。\n取件码 $3。" };
const R = { full: ["小满", "台灯", "东门 6 号柜", "4071", "周五"], short: ["阿木", "雨伞", "西门 2 号柜", "5530"], odd: ["$3", "键盘", "南门 1 号柜", "2968", "周日"] };
for (const p of ["notice", "urge", "money", "bad"]) for (const r of ["full", "short", "odd"]) for (const m of ["stop", "blank", "raw"]) {
  s = await end(p, r, m); const at = `${p}/${r}/${m}`, err = s.note.includes("报错停下");
  if (!err) { t.eq(`信 ${at}`, s.letter, T[p].replace(/\$([$0-9])/g, (_, d) => (d === "$" ? "$" : d in R[r] ? R[r][d] : m === "raw" ? "$" + d : ""))); t.eq(`剩 0 ${at}`, s.stats["模板还剩几个字"], "0"); }
  t.eq(`该不该报错 ${at}`, err, p === "bad" || (r === "short" && p !== "money" && m === "stop"));
  if (s.pred >= 0) t.eq(`预测和结局 ${at}`, s.pred, err ? 1 : s.note.includes("是错的") ? 2 : 0);
  t.eq(`提问 ${at}`, s.asks >= 1 && s.first <= 5 && s.uniq, true);
  await t.set("缺字段时", m === "stop" ? "blank" : "stop"); await t.set("缺字段时", m); await t.step(40); s = await t.state(); t.eq(`一步步走到底 ${at}`, s.i, s.n);
}
await t.done();
