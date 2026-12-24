// 照「试试看」的顺序用 playwright 连着点 04b 的模拟器（闲着给谁看，花钱给谁看），打印每步的统计栏和说明，并核对数。用法：node tools/sim04b.mjs（别的模拟器页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e))); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
await p.goto("file://" + new URL("../chapters/04b.html", import.meta.url).pathname);
const S = "#sim-04b";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const slide = (v) => p.$eval(`${S} input[type=range]`, (e, v) => { e.value = String(v); e.dispatchEvent(new Event("input", { bubbles: true })); }, v);
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const PLACE = "住在哪", MOVE = "每年新来的人";
// 统计栏：看得见你的人、其中知道底细的、名声分、这里最划算闲几份
// 试试看 1：默认 村子 / 没人搬来 / 50 → 200 200 100 50；拖到 0、100 都是 71
await show("1a 默认"); await expect("1a", ["200", "200", "100", "50"]);
await slide(0); await show("1b 村子 0"); await expect("1b", ["200", "200", "71", "50"]);
await slide(100); await show("1c 村子 100"); await expect("1c", ["200", "200", "71", "50"]);
// 试试看 2：城市、闲 50 → 83，最划算 4；拖到 0 → 98
await slide(50); await set(PLACE, "city"); await show("2a 城市 50"); await expect("2a", ["2000", "400", "83", "4"]);
await slide(0); await show("2b 城市 0"); await expect("2b", ["2000", "400", "98", "4"]);
// 试试看 3：小镇、0，最划算 26；新来的一半 → 8
await set(PLACE, "town"); await show("3a 小镇 0"); await expect("3a", ["800", "480", "86", "26"]);
await set(MOVE, 0.5); await show("3b 小镇 0 流动一半"); await expect("3b", ["800", "240", "96", "8"]);
// 边界：大城市、流动一半，调到最划算；回到默认
await set(PLACE, "metro"); await click("调到这里最划算的分法"); await show("x1 大城市 流动一半 最划算"); await expect("x1", ["5000", "200", "100", "0"]);
await click("回到默认那一组"); await expect("x2 回到默认", ["200", "200", "100", "50"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
