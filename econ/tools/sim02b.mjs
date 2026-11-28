// 照「试试看」的顺序用 playwright 连着点 02b 的「大家生几个」，打印每步的统计栏和说明，并核对数。用法：node tools/sim02b.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/02b.html", import.meta.url).pathname);
const S = "#sim-02b";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到默认那一组")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await p.textContent(`${S} .narrate`));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const X0 = "起点：社区现在平均每个妇女生几个", D = "从众的拉力弱了多少", SS = "每一轮挪多少";
const F = "2 / 4 / 7";
// 统计栏：交点、第 10 轮、第 40 轮、第 60 轮、从第几轮起停住
// 试试看 1：默认 3.9 → 第 21 轮起停在 2；4.1 → 第 19 轮起停在 7；1 → 2；9 → 7
await show("1a 默认 3.9"); await expect("1a", [F, "3.1", "2", "2", "21"]);
await set(X0, 4.1); await show("1b 4.1"); await expect("1b", [F, "5.19", "7", "7", "19"]);
await set(X0, 1); await show("1c 1"); await expect("1c", [F, "1.99", "2", "2", "6"]);
await set(X0, 9); await show("1d 9"); await expect("1d", [F, "7", "7", "7", "5"]);
// 试试看 2：起点 7，d = 0.25 停在 6.47；0.5 第 10 轮 5.69、第 40 轮 4.55、第 55 轮起 1.83；1 第 14 轮起 1.7
await reset(); await set(X0, 7); await show("2a 7, d=0"); await expect("2a", [F, "7", "7", "7", "一开始"]);
await set(D, 0.25); await show("2b d=0.25"); await expect("2b", ["1.91 / 4.47 / 6.47", "6.48", "6.47", "6.47", "6"]);
await set(D, 0.5); await show("2c d=0.5"); await expect("2c", ["1.83", "5.69", "4.55", "1.83", "55"]);
await set(D, 1); await show("2d d=1"); await expect("2d", ["1.7", "2.33", "1.7", "1.7", "14"]);
// 试试看 3：d 改回 0，起点 1.5 → 第 5 轮起停在 2；s = 0.5 时 3.9 → 第 41 轮、4.1 → 第 37 轮
await set(D, 0); await set(X0, 1.5); await show("3a 1.5"); await expect("3a", [F, "2", "2", "2", "5"]);
await set(SS, 0.5); await set(X0, 3.9); await show("3b s=0.5, 3.9"); await expect("3b", [F, "3.66", "2.05", "2", "41"]);
await set(X0, 4.1); await show("3c s=0.5, 4.1"); await expect("3c", [F, "4.37", "6.98", "7", "37"]);
// 回到默认
await reset(); await expect("reset", [F, "3.1", "2", "2", "21"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
