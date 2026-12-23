// 照「试试看」的顺序用 playwright 连着点 03 的房租管制模拟器，打印每步的统计栏和说明，并核对数（照 source/line/sim03.py 算的）。用法：node tools/sim03.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/03.html", import.meta.url).pathname);
const S = "#sim-03";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const years = async (n) => { for (let i = 0; i < n; i++) await click("过一年"); };
const step = async (lab, want, say) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), t = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "\n   ", t);
  if (JSON.stringify(v) !== JSON.stringify(want.map(String))) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (say && !t.includes(say)) errs.push(`${lab}：说明里没有「${say}」`);
  if (/undefined|NaN/.test(await p.innerHTML(S))) errs.push(`${lab}：出现 undefined / NaN`);
};
const C = "月租压低多少", K = "管几年", X = "新盖的房子";
// 统计栏：想租的户数、能租的房子、找不到房的户数、月租
await step("1a 默认，第 0 年", [1100, 1000, 100, 2400], "房子一套还没少");
await years(1); await step("1a' 第 1 年", [1100, 985, 115, 2400]);
await click("走到第 10 年"); await step("1b 默认，第 10 年", [1100, 860, 240, 2400], "140 户是因为房子比原来少了");
await set(K, 5); await years(4); await step("2a 第 5 年放开，第 4 年", [1100, 941, 159, 2400]);
await years(1); await step("2b 放开那年", [927, 927, 0, 3437], "贵 437 元");
await click("走到第 10 年"); await step("2c 放开后第 10 年", [959, 959, 0, 3244]);
await click("回到开头"); await set(X, 1); await click("走到第 10 年"); await step("3 新房不管，第 10 年", [1100, 955, 145, 2400]);
// 边界
await click("回到开头"); await years(8); await step("x0 默认，第 8 年（对华盛顿）", [1100, 886, 214, 2400]);
await click("回到开头"); await set(C, 0); await click("走到第 10 年"); await step("x1 不压", [1000, 1000, 0, 3000]);
await set(C, 40); await click("走到第 10 年"); await step("x2 压 40%", [1200, 817, 383, 1800]);
await set(C, 10); await click("走到第 10 年"); await step("x3 压 10%", [1050, 929, 121, 2700]);
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
