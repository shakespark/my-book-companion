// 照「试试看」的顺序用 playwright 连着点 21 的模拟器（多一双手，多收多少），打印每步的统计栏和说明，并核对数。用法：node tools/sim21.mjs（别的模拟器页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e))); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
await p.goto("file://" + new URL("../chapters/21.html", import.meta.url).pathname);
const S = "#sim-21";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const CROP = "种什么", N = "地里有几个人干活";
// 统计栏：总收成、第 n 个人多收的、人均、最多养几人
// 试试看 1：默认 麦 4 人 57 / 9 / 14.3 / 9；一个一个加到 8 人、10 人
await show("1a 默认"); await expect("1a", ["57", "9", "14.3", "9"]);
await click("再加一个人"); await expect("1a+1", ["64", "7", "12.8", "9"]);
await set(N, 8); await show("1b 麦 8"); await expect("1b", ["76", "3", "9.5", "9"]);
await set(N, 10); await show("1c 麦 10"); await expect("1c", ["79", "1", "7.9", "9"]);
// 试试看 2：调回 8 人，换成稻
await set(N, 8); await set(CROP, "rice"); await show("2 稻 8"); await expect("2", ["84", "7", "10.5", "13"]);
// 试试看 3：麦 9 人、稻 13 人，比养到最多时的人均
await set(CROP, "wheat"); await set(N, 9); await show("3a 麦 9"); await expect("3a", ["78", "2", "8.7", "9"]);
await set(CROP, "rice"); await set(N, 13); await show("3b 稻 13"); await expect("3b", ["104", "2", "8", "13"]);
// 边界：稻 16 人（上限，「再加一个人」变灰）；回到默认
await set(N, 16); await show("x1 稻 16"); await expect("x1", ["108", "1", "6.8", "13"]);
if (!(await p.isDisabled(`${S} button:has-text("再加一个人")`))) errs.push("16 人时「再加一个人」没变灰");
await click("回到默认那一组"); await expect("x2 回到默认", ["57", "9", "14.3", "9"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
