// 第 1 章演示自测：node tools/sim01.mjs。位图排序：输入三种 × 分 1、2、4 趟 × 检查开关，每一档走到底
import { open } from "./simlib.mjs";
const t = await open("01");
const IN = { ok: [11, 3, 14, 6, 0, 9, 5], dup: [11, 3, 14, 6, 3, 9, 5], big: [11, 3, 14, 6, 20, 9, 5] };
const end = async (d, k, chk = false) => { await t.set("输入", d); await t.set("分几趟", k); await t.set("先检查再置位", chk); await t.end(); return t.state(); };
const frames = () => t.page.$eval("#sim-01", (e) => JSON.parse(JSON.stringify(e.pp.frames)));
let s, f;
// 默认设置：前 5 步内有第一问，一步步走（答对提问）能走到底
f = await frames(); t.eq("默认提问数", f.filter((x) => x.ask).length, 3); t.eq("前 5 步有提问", f.slice(0, 5).some((x) => x.ask), true); t.eq("默认步数", f.length >= 10 && f.length <= 40, true);
await t.step(60); s = await t.state(); t.eq("默认走得到底", s.i, s.n);
// 「试试看」1
s = await end("ok", 1); t.eq("1 趟", s.stats, { "位图几位": "16", "读了几次数": "7", "看了几格": "16", "输出 / 输入": "7 / 7" });
s = await end("ok", 4); t.eq("4 趟", s.stats, { "位图几位": "4", "读了几次数": "28", "看了几格": "16", "输出 / 输入": "7 / 7" });
// 「试试看」2
s = await end("dup", 1); t.eq("重复：少一个", s.stats["输出 / 输入"], "6 / 7"); t.eq("重复：没报错", s.note.includes("少的是第二个 3。程序没有报错"), true);
s = await end("dup", 1, true); t.eq("重复：读到第 5 个停", s.stats["读了几次数"], "5"); t.eq("重复：报错", s.note.includes("又读到 3") && s.note.includes("报错，停下"), true);
// 「试试看」3
s = await end("big", 1); t.eq("20：少一个", s.stats["输出 / 输入"], "6 / 7"); t.eq("20：没报错", s.note.includes("少的是 20。程序没有报错"), true);
s = await end("big", 1, true); t.eq("20：报错", s.note.includes("读到 20") && s.note.includes("报错，停下"), true);
// 每一档：输出和直接排序的结果一致；高亮的代码行和说明对得上；预测和结局一致
for (const d of ["ok", "dup", "big"]) for (const k of [1, 2, 4]) for (const chk of [false, true]) {
  const lab = `${d}/${k}/${chk}`; s = await end(d, k, chk); f = await frames();
  const stop = s.note.includes("报错，停下"), z = f[f.length - 1], out = z.views[2].data.filter((x) => x !== "");
  const want = [...new Set(IN[d])].filter((v) => v < 16).sort((a, b) => a - b);
  t.eq(`${lab} 该不该停`, stop, chk && d !== "ok");
  if (!stop) { t.eq(`${lab} 输出`, out, want); t.eq(`${lab} 读`, s.stats["读了几次数"], String(7 * k)); t.eq(`${lab} 看`, s.stats["看了几格"], "16"); }
  if (d !== "ok") t.eq(`${lab} 预测和结局`, f[0].ask.a, stop ? 2 : out.length < 7 ? 1 : 0);
  const code = await t.page.$$eval("#sim-01 .codeview > *", (e) => e.map((x) => x.textContent));
  const has = (x, w) => t.eq(`${lab} 第 ${x.line} 行 ${w}`, (code[x.line - 1] || "").includes(w), true);
  for (const x of f) {
    if (/把第 \d+ 位置成 1|再写一次/.test(x.note)) has(x, "] = 1;");
    else if (/跳过/.test(x.note)) has(x, "continue");
    else if (/比 15 大/.test(x.note)) has(x, "太大");
    else if (/说明它来过/.test(x.note)) has(x, "重复");
    else if (/^第 \d+ 位是/.test(x.note)) has(x, "output.push");
    if (x.ask) t.eq(`${lab} 选项不重复`, new Set(x.ask.opts).size === x.ask.opts.length && x.ask.opts.length > 1 && x.ask.a >= 0, true);
  }
  const q = f.find((x) => x.ask && x.ask.q.startsWith("最先输出")); if (q && !stop) t.eq(`${lab} 最先输出`, q.ask.opts[q.ask.a], String(out[0]));
  t.eq(`${lab} 提问 1–4 处`, f.filter((x) => x.ask).length >= 1 && f.filter((x) => x.ask).length <= 4, true);
}
await t.done();
