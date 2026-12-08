// 照「试试看」的顺序用 playwright 连着点 23 的模拟器（一对夫妻能留下几个孩子），打印每步的统计栏和说明，并核对数。用法：node tools/sim23.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e))); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
await p.goto("file://" + new URL("../chapters/23.html", import.meta.url).pathname);
const S = "#sim-23";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const M = "女方几岁结婚", E = "生到几岁为止", B = "两胎隔几年", SV = "孩子几成活到成年", Q = "女人里几成终身不婚", Y = "纵轴";
// 统计栏：胎数、每对留下、每代乘、一代几年、每年增长、几年翻倍、六代以后
// 试试看 1：默认 = §0
await show("1 默认"); await expect("1", ["12", "6", "3", "28", "4.00%", "18", "729"]);
// 试试看 2：只改活到成年 1/3 → 每代乘 2
await set(SV, "1/3"); await show("2 成年 1/3"); await expect("2", ["12", "4", "2", "28", "2.51%", "28", "64"]);
// 试试看 3：回到书里那一组，26 岁、不婚 25%，纵轴只到 50；再改间隔 2.5
await click("回到书里那一组"); await expect("3 回到书里", ["12", "6", "3", "28", "4.00%", "18", "729"]);
await set(M, 26); await set(Q, 25); await set(Y, "50"); await show("3a 英格兰"); await expect("3a", ["7", "3.5", "1.31", "33", "0.83%", "84", "5.11"]);
await set(B, 2.5); await show("3b 间隔 2.5"); await expect("3b", ["6", "3", "1.13", "33.3", "0.35%", "196", "2.03"]);
// 只晚婚、只不婚
await set(B, 2); await set(Q, 0); await show("3c 只晚婚"); await expect("3c", ["7", "3.5", "1.75", "33", "1.71%", "41", "28.72"]);
await set(M, 16); await set(Q, 25); await show("3d 只不婚"); await expect("3d", ["12", "6", "2.25", "28", "2.94%", "24", "130"]);
// 试试看 4：24 岁、到 30、3 年、97%、10%
await set(M, 24); await set(E, 30); await set(B, 3); await set(SV, "97/100"); await set(Q, 10); await show("4 少生");
await expect("4", ["2", "1.94", "0.87", "26.5", "−0.51%", "不会翻倍", "0.44"]);
// 边界：30 岁结婚、30 岁为止 → 0 胎
await set(M, 30); await show("x1 0 胎"); await expect("x1", ["0", "0", "0", "—", "—", "不会翻倍", "0"]);
await click("回到书里那一组"); await expect("x2 回到书里", ["12", "6", "3", "28", "4.00%", "18", "729"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
