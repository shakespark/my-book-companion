// 照「试试看」的顺序用 playwright 连着点 21 的椅子和电视机模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim21.mjs。应有的数来自 source/line/sim21.py
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/21.html", import.meta.url).pathname);
const S = "#sim-21";
const slide = (label, v) => p.$eval(`${S} input[aria-label="${label}"]`, (e, v) => { e.value = String(v); e.dispatchEvent(new Event("input", { bubbles: true })); }, v);
const tv = (v) => p.selectOption(`${S} select`, String(v));
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const step = async (lab, want, say) => {
  const v = await stats(), t = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "\n   ", t);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (say && !t.includes(say)) errs.push(`${lab}：说明里没有「${say}」`);
  if (/undefined|NaN/.test(await p.innerHTML(`${S} .sim-body`))) errs.push(`${lab}：出现 undefined / NaN`);
};
const U = "美国做椅子的人", C = "加拿大做椅子的人";
// 统计栏：椅子总数、电视总数、椅子差、电视差
await step("0 默认：各做各的", ["190,000", "90,000", "0", "0"], "拿它当尺子");
await click("书里的分工"); await step("1a 书里的分工", ["225,000", "100,000", "+35,000", "+10,000"], "都多了");
await click("反着分"); await step("1b 反着分", ["250,000", "50,000", "+60,000", "-40,000"], "椅子多了，电视少了");
await click("回到开头"); await slide(U, 100); await slide(C, 350); await step("2a 100 / 350", ["207,500", "95,000", "+17,500", "+5,000"], "都多了");
await slide(C, 300); await step("2b 100 / 300", ["185,000", "100,000", "-5,000", "+10,000"], "电视多了，椅子少了");
await click("回到开头"); await tv(180); await step("3a 180，各做各的", ["190,000", "114,000", "0", "0"], "没有好处可分");
await click("书里的分工"); await step("3b 180，书里的分工", ["225,000", "100,000", "+35,000", "-14,000"], "椅子多了，电视少了");
// 180 时扫一遍步长 10 的格子：没有一格两样都多（在页面外照同一公式算）
let both = 0; for (let u = 0; u <= 500; u += 10) for (let c = 0; c <= 500; c += 10) if (500 * u + 450 * c > 190000 && 200 * (500 - u) + 180 * (500 - c) > 114000) both++;
if (both) errs.push(`180 时有 ${both} 格两样都多`);
await tv(200); await click("反着分"); await step("3c 200，反着分", ["250,000", "100,000", "+60,000", "-20,000"], "椅子该归美国");
await slide(U, 380); await step("3d 200，美国 380", ["190,000", "124,000", "0", "+4,000"], "椅子一样多，电视多了");
// 边界
await click("回到开头"); await step("x0 回到开头", ["190,000", "90,000", "0", "0"]);
await slide(U, 0); await slide(C, 0); await step("x1 都做电视", ["0", "150,000", "-190,000", "+60,000"]);
await slide(U, 500); await slide(C, 500); await tv(220); await step("x2 都做椅子、220", ["475,000", "0", "+285,000", "-126,000"]);
await tv(50); await step("x3 都做椅子、50", ["475,000", "0", "+285,000", "-75,000"]);
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
