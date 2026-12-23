// 照「试试看」的顺序用 playwright 连着点 11 的最低工资模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim11.mjs（别的模拟器页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/11.html", import.meta.url).pathname);
const S = "#sim-11";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到开头")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const step = async (lab, want) => {
  const v = await stats(), t = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "\n   ", t);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (/undefined|NaN/.test(await p.textContent(S))) errs.push(`${lab}：出现 undefined / NaN`);
};
const WHO = "镇上谁在招人", M = "最低工资（元/小时）";
// 统计栏：实际时薪、有活干的人、想干没找到的人、岗位比不设时多（少）
await step("1a 很多雇主，不设", ["20", "100", "0", "0"]);
await set(M, 16); await step("1b 16 元，管不着", ["20", "100", "0", "0"]);
await set(M, 22); await step("1c 22 元", ["22", "90", "30", "-10"]);
await reset(); await set(WHO, "one"); await step("2a 一个大雇主，不设", ["17.5", "75", "0", "0"]);
await set(M, 18); await step("2b 18 元", ["18", "80", "0", "+5"]);
await set(M, 20); await step("2c 20 元", ["20", "100", "0", "+25"]);
await set(M, 22); await step("3a 22 元", ["22", "90", "30", "+15"]);
await set(M, 26); await step("3b 26 元", ["26", "70", "90", "-5"]);
await set(M, 30); await step("3c 30 元", ["30", "50", "150", "-25"]);
// 边界：最高一档，两种局面走到一起
await set(WHO, "many"); await step("x1 很多雇主 30 元", ["30", "50", "150", "-50"]);
await set(M, 24); await step("x2 很多雇主 24 元", ["24", "80", "60", "-20"]);
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
