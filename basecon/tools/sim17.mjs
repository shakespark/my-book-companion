// 照「试试看」的顺序用 playwright 连着点 17 的部分准备金模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim17.mjs（数对着 source/line/sim17.py）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/17.html", import.meta.url).pathname);
const S = "#sim-17";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到开头")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const step = async (lab, want, say) => {
  const v = await stats(), t = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "\n   ", t);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (say && !t.includes(say)) errs.push(`${lab}：说明里应有「${say}」`);
  if (/undefined|NaN|Infinity/.test(await p.textContent(S))) errs.push(`${lab}：出现 undefined / NaN / Infinity`);
};
const R = "银行每收 100 元，留多少在库里", N = "存、贷、再存，走几轮", F = "同一天有多少存款来取", CB = "现金不够时";
// 统计栏：存款总额、库里现金、今天要取多少、银行怎么样了、钱的总量（取完之后）
await step("1a 打开页面，1 轮", ["100", "33.3", "0", "没人来挤", "166.7"]);
await set(N, 2); await step("1b 2 轮", ["166.7", "55.6", "0", "没人来挤", "211.1"]);
await set(N, 3); await step("1c 3 轮", ["211.1", "70.4", "0", "没人来挤", "240.7"]);
await set(N, 999); await step("1d 走到底", ["300", "100", "0", "没人来挤", "300"]);
await set(F, "half"); await step("2a 一半来取（书里的数）", ["300", "100", "150", "倒了", "100"], "库里差 50 万元");
await set(R, "half"); await step("2b 留一半", ["200", "100", "100", "撑住了", "200"], "刚好够");
await set(R, "0.1"); await set(F, "0.2"); await step("3a 留 10%，来取 20%", ["1000", "100", "200", "倒了", "100"], "从 1000 万元缩到 100 万元");
await set(CB, "yes"); await step("3b 央行借钱救急", ["1000", "100", "200", "救过来了", "1000"], "借给它 100 万元");
// 边界
await set(CB, "no"); await set(F, "0.05"); await step("x1 留 10%，来取 5%", ["1000", "100", "50", "撑住了", "1000"]);
await reset(); await set(N, 999); await set(F, "third"); await step("x2 留三分之一，来取三分之一", ["300", "100", "100", "撑住了", "300"], "刚好够");
await set(R, "1"); await set(F, "0.8"); await step("x3 全留着，来取 80%", ["100", "100", "80", "撑住了", "100"]);
await set(R, "0.2"); await set(F, "0.2"); await step("x4 留 20%，来取 20%", ["500", "100", "100", "撑住了", "500"], "刚好够");
await reset(); await set(F, "half"); await step("x5 1 轮，一半来取", ["100", "33.3", "50", "倒了", "100"]);
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
