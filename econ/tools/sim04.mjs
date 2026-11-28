// 照「试试看」的顺序用 playwright 连着点 04 的供求模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim04.mjs（别的模拟器页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/04.html", import.meta.url).pathname);
const S = "#sim-04";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到默认那一组")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const A = "买家手头（需求线）", C = "种草莓的成本（供给线）", PC = "限价（元/斤）";
// 统计栏：均衡价格、均衡时卖出、实际卖出、短缺
// 试试看 1：默认 14 元 160 斤；手头宽裕 16 元 200 斤；手头紧 12 元 120 斤
await show("1a 默认"); await expect("1a", ["14", "160", "160", "0"]);
await set(A, 36); await show("1b 宽裕"); await expect("1b", ["16", "200", "200", "0"]);
await set(A, 24); await show("1c 紧"); await expect("1c", ["12", "120", "120", "0"]);
// 试试看 2：成本高 18 元 120 斤（价涨量跌）
await reset(); await set(C, 12); await show("2 成本高"); await expect("2", ["18", "120", "120", "0"]);
// 试试看 3：限价 10 → 想买 200 肯卖 80 短缺 120；12 → 短缺 60；16 → 不起作用
await reset(); await set(PC, 10); await show("3a 限价 10"); await expect("3a", ["14", "160", "80", "120"]);
await set(PC, 12); await show("3b 限价 12"); await expect("3b", ["14", "160", "120", "60"]);
await set(PC, 16); await show("3c 限价 16"); await expect("3c", ["14", "160", "160", "0"]);
// 边界：限价低于成本起点（卖家一斤不卖）；需求最高、成本最低（交点在最右）
await reset(); await set(A, 24); await set(C, 12); await set(PC, 8); await show("x1 限价低于成本"); await expect("x1", ["16", "80", "0", "160"]);
await reset(); await set(A, 36); await set(C, 0); await set(PC, 8); await show("x2 交点最右"); await expect("x2", ["12", "240", "160", "120"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
