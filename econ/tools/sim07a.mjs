// 照「试试看」的顺序用 playwright 连着点 07a 的「一百年后的一块钱」，打印每步的统计栏和说明，并核对数。用法：node tools/sim07a.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/07a.html", import.meta.url).pathname);
const S = "#sim-07a";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到书里那一组")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const narr = () => p.textContent(`${S} .narrate`);
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await narr());
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const has = async (lab, s) => { if (!(await narr()).includes(s)) errs.push(`${lab}：说明里没有「${s}」`); };
const R = "固定贴现率（每年）", T = "看多少年以后", G1 = "前 50 年人均消费每年变", G2 = "后 100 年人均消费每年变", ETA = "几倍", D = "不耐（每年）";
// 统计栏：固定 r 第 T 年的值、反过来、情景的两段贴现率、情景第 50 / 100 / 150 年的值
const BOOKSCEN = ["1.5% / −3%", "47 美分", "2.12 美元", "9.49 美元"];
// 试试看 1：默认 4%·100 年 1.83 美分、54.60 美元；3% → 4.98 美分；5% → 0.67 美分（差 7 倍多）
await show("1a 默认"); await expect("1a", ["1.83 美分", "54.60 美元", ...BOOKSCEN]); await has("1a", "大约第 75 年回到 1 美元");
await set(R, 3); await show("1b 3%"); await expect("1b", ["4.98 美分", "20.09 美元", ...BOOKSCEN]);
await set(R, 5); await show("1c 5%"); await expect("1c", ["0.67 美分", "148.41 美元", ...BOOKSCEN]);
// 试试看 2：书里那一组，第 50 年 47 美分、约第 75 年回到 1、第 150 年 9.49；后 100 年改 0 → 47 美分
await reset(); await show("2a 书里"); await expect("2a", ["1.83 美分", "54.60 美元", ...BOOKSCEN]);
await set(G2, 0); await show("2b 后段不降"); await expect("2b", ["1.83 美分", "54.60 美元", "1.5% / 0%", "47 美分", "47 美分", "47 美分"]);
// 试试看 3：几倍 1 → 2.12；几倍 2 → 4.48；几倍 3、不耐 1.5% → 1.00
await reset(); await set(ETA, 1); await show("3a 几倍 1"); await expect("3a", ["1.83 美分", "54.60 美元", "0.5% / −1%", "78 美分", "1.28 美元", "2.12 美元"]);
await set(ETA, 2); await show("3b 几倍 2"); await expect("3b", ["1.83 美分", "54.60 美元", "1% / −2%", "61 美分", "1.65 美元", "4.48 美元"]);
await set(ETA, 3); await set(D, 1.5); await show("3c 不耐 1.5%"); await expect("3c", ["1.83 美分", "54.60 美元", "3% / −1.5%", "22 美分", "47 美分", "1.00 美元"]);
// 本站怎么看里的数：消费一直每年涨 2%、几倍 3 → 贴现率 6%，第 150 年 0.01 美分；对照：150 年按 4% 0.25 美分
await reset(); await set(G1, 2); await set(G2, 2); await show("x1 一直涨 2%"); await expect("x1", ["1.83 美分", "54.60 美元", "6% / 6%", "4.98 美分", "0.25 美分", "0.01 美分"]);
await reset(); await set(T, 150); await show("x2 固定 150 年"); await expect("x2", ["0.25 美分", "403.43 美元", ...BOOKSCEN]); await has("x2", "按固定 4% 只值 0.25 美分");
// 边界：最极端的组合（贴现率 −8%）、7%·200 年
await reset(); await set(G1, -2); await set(G2, -2); await set(ETA, 4); await show("x3 −8%");
await reset(); await set(R, 7); await set(T, 200); await show("x4 7%·200 年"); await expect("x4", ["不到 0.01 美分", "1,202,604 美元", ...BOOKSCEN]);
await set(R, 0); await show("x5 0%"); await expect("x5", ["1.00 美元", "1.00 美元", ...BOOKSCEN]);
const body = await p.textContent(S); if (/undefined|NaN|Infinity/.test(body)) errs.push("页面上出现 undefined / NaN / Infinity");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
