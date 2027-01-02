// 演示的自测：各页 tools/sim<页>.mjs 用它（照 tools/sim04.mjs 写）。用法：node tools/sim04.mjs
//   const t = await open("04");              打开 chapters/04.html 的 #sim-04（一页两个演示时 open("04", "#sim-04b")）
//   await t.set("要找的数", 41);              改控件（按标签）；改完自动回到第 1 步
//   await t.step(3); await t.end();          走几步（碰到提问自动答对）/ 走到底
//   const s = await t.state();               { i, n, note, vars: {l: "0"}, stats: {"比较次数": "4"} }
//   t.eq("说明", 实际, 应为);                  对不上就记一条错
//   await t.done();                          打印结果，有错退出码 1；顺带查 undefined / NaN、脚本错误、每个提问都有答案
import { createRequire } from "node:module";
import { homedir } from "node:os";
const require = createRequire(import.meta.url);
const { chromium } = require(homedir() + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
export async function open(id, sel = `#sim-${id}`, url = new URL(`../chapters/${id}.html`, import.meta.url).href) {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1100, height: 900 } }), errs = [];
  p.on("pageerror", (e) => errs.push(String(e)));
  await p.goto(url); if (!(await p.$(`${sel} .stepnav`))) { errs.push(`${sel} 没画出来（PP.stepper 没跑成）`); }
  let checks = 0;
  const t = {
    page: p, errs,
    async set(label, v) { const q = `${sel} [aria-label="${label}"]`, k = await p.$eval(q, (e) => (e.tagName === "SELECT" ? "s" : e.type)); if (k === "s") await p.selectOption(q, String(v)); else if (k === "checkbox") await p.setChecked(q, !!v); else await p.$eval(q, (e, x) => { e.value = x; e.dispatchEvent(new Event("input", { bubbles: true })); }, String(v)); },
    async step(n = 1) { for (let j = 0; j < n; j++) { const a = await p.$eval(sel, (e) => { const f = e.pp.frames[e.pp.i]; return f.ask ? f.ask.a : -1; }); const bt = (await p.$$(`${sel} .askopts button:not([disabled])`))[a]; if (a >= 0 && bt) await bt.click(); if (await p.$eval(`${sel} .stepnav .go`, (e) => e.disabled)) return; await p.click(`${sel} .stepnav .go`, { timeout: 3000 }); } },   // 到底了就停
    async end() { await p.$eval(sel, (e) => e.pp.end()); },
    state: () => p.$eval(sel, (e) => ({ i: e.pp.i + 1, n: e.pp.frames.length, note: e.querySelector(".narrate").textContent, vars: Object.fromEntries([...e.querySelectorAll(".var")].map((x) => x.textContent.split(" = "))), stats: Object.fromEntries([...e.querySelectorAll(".stat")].map((x) => [x.querySelector(".l").textContent, x.querySelector(".v").textContent])) })),
    eq(lab, got, want) { checks++; if (JSON.stringify(got) !== JSON.stringify(want)) errs.push(`${lab}：是 ${JSON.stringify(got)}，应为 ${JSON.stringify(want)}`); },
    async done() {
      const bad = await p.$eval(sel, (e) => { const out = []; e.pp.frames.forEach((f, k) => { if (/undefined|NaN/.test(JSON.stringify(f.note || "") + JSON.stringify(f.vars || {}))) out.push(`第 ${k + 1} 帧有 undefined / NaN：${f.note}`); if (!f.note) out.push(`第 ${k + 1} 帧没有 note`); if (f.ask && !(f.ask.a >= 0 && f.ask.a < f.ask.opts.length && f.ask.why)) out.push(`第 ${k + 1} 帧的提问缺答案或 why`); }); return out.slice(0, 5); });
      errs.push(...bad); await b.close();
      console.log(errs.length ? "✗ " + errs.join("\n  ") : `✓ ${sel}：${checks} 项核对都对上，没有脚本错误`); if (errs.length) process.exit(1);
    },
  };
  return t;
}
