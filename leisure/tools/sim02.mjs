// 照「试试看」的顺序用 playwright 连着点 02 的模拟器（攀比的跑步机），打印每步的统计栏和说明，并核对数（和 source/line/sim02.py 一致）。用法：node tools/sim02.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e))); p.on("console", (m) => { if (m.type() === "error") errs.push(m.text()); });
await p.goto("file://" + new URL("../chapters/02.html", import.meta.url).pathname);
const S = "#sim-02";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const slide = (v) => p.$eval(`${S} input[type=range]`, (e, v) => { e.value = String(v); e.dispatchEvent(new Event("input", { bubbles: true })); }, v);
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { await show(lab); const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
// 统计栏：财产倍数、心安 前十年 → 后十年、得意 30 年平均、名次变了的户数
await expect("0 默认", ["×4.2", "5.9 → 6.0", "2.0", "6"]);
// 试试看 1：只拖涨速
await slide(0); await expect("1a 涨速 0%", ["×1.0", "5.9 → 6.0", "2.2", "7"]);
await slide(10); await expect("1b 涨速 10%", ["×17.0", "6.0 → 6.0", "1.9", "6"]);
// 试试看 2：回到默认，一样多、一样快
await click("回到默认那一组"); await set("起点", "equal"); await set("涨得匀不匀", "none"); await expect("2a 一样多 一样快 5%", ["×4.3", "12.0 → 12.0", "0.0", "0"]);
await slide(10); await expect("2b 一样多 一样快 10%", ["×17.4", "12.0 → 12.0", "0.0", "0"]);
await set("涨得匀不匀", "some"); await expect("2c 一样多 有快有慢 10%", ["×17.1", "5.9 → 6.4", "1.2", "11"]);
// 试试看 3：回到默认，只跟过日子的需要比
await click("回到默认那一组"); await set("和谁比", "need"); await expect("3 只跟需要比", ["×4.2", "8.7 → 12.0", "8.0", "6"]);
// 别的控件（数见 source/line/02.md）
await set("和谁比", "avg"); await expect("x1 全镇平均", ["×4.2", "5.7 → 6.0", "1.5", "6"]);
await set("和谁比", "top"); await expect("x2 最富三家", ["×4.2", "2.1 → 2.0", "0.4", "6"]);
await set("和谁比", "tier"); await set("多快习惯", "year"); await expect("x3 一年就习惯", ["×4.2", "5.9 → 6.0", "0.6", "6"]);
await set("多快习惯", "never"); await expect("x4 从不习惯", ["×4.2", "5.9 → 6.0", "3.0", "6"]);
await set("多快习惯", "fewyears"); await set("涨得匀不匀", "big"); await expect("x5 起落很大", ["×3.9", "5.1 → 5.8", "3.2", "10"]);
await click("回到默认那一组"); await expect("x6 回到默认", ["×4.2", "5.9 → 6.0", "2.0", "6"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
