// 照「试试看」的顺序用 playwright 连着点 03 的「两段关系捆在一起」，打印每步的统计栏和说明，并核对数。用法：node tools/sim03.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/03.html", import.meta.url).pathname);
const S = "#sim-03";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到书里那一组")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const narr = () => p.textContent(`${S} .narrate`);
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await narr());
const expect = async (lab, want, has = []) => {
  const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  const t = await narr(); for (const x of has) if (!t.includes(x)) errs.push(`${lab}：说明里没有「${x}」`);
};
const R = "贴现率 r", T = "两段关系", A = "账怎么算";
const BK = "1/4 · 1/3 · 2/7", SC = "1/3 · 1/2 · 2/5";
// 统计栏：A–B 这段、A–C 这段、守约的好处折到今天、门槛
// 试试看 1：书里那一组 r=0.26 分开：B 不成（3846 < 4000）、C 成（第 7 年超过 3000）；捆在一起 7692 > 7000，第 11 年超过，两段都成
await show("1a 默认"); await expect("1a", ["不成", "成", "3846", BK], ["3846", "不到毁约多拿的 4000", "第 7 年"]);
await set(T, 1); await show("1b 捆"); await expect("1b", ["成", "成", "7692", BK], ["第 11 年", "A–B 也成了"]);
// 试试看 2：r=0.30 分开 B 不成 C 成；捆在一起 6667 < 7000 两段都不成；r=0.20 捆在一起两段都成，分开也都成
await reset(); await set(R, 0.3); await show("2a 0.30 分开"); await expect("2a", ["不成", "成", "3333", BK]);
await set(T, 1); await show("2b 0.30 捆"); await expect("2b", ["不成", "不成", "6667", BK], ["拖垮"]);
await set(R, 0.2); await show("2c 0.20 捆"); await expect("2c", ["成", "成", "10000", BK], ["捆不捆一样"]);
await set(T, 0); await show("2d 0.20 分开"); await expect("2d", ["成", "成", "5000", BK]);
// 试试看 3：细算，门槛 1/3 1/2 2/5；r=0.35 分开 B 不成（2857 < 3000）C 成；捆在一起 5714 > 5000 两段都成
await reset(); await set(A, 1); await show("3a 细算 默认"); await expect("3a", ["成", "成", "3846", SC]);
await set(R, 0.35); await show("3b 细算 0.35 分开"); await expect("3b", ["不成", "成", "2857", SC], ["B 段是 3000"]);
await set(T, 1); await show("3c 细算 0.35 捆"); await expect("3c", ["成", "成", "5714", SC], ["A–B 也成了"]);
// 边界：细算 r=0.45 捆起来反而拖垮；书里 r=0.55 全不成；r=0.10 分开都成
await set(R, 0.45); await show("x1 细算 0.45 捆"); await expect("x1", ["不成", "不成", "4444", SC], ["拖垮"]);
await reset(); await set(R, 0.55); await set(T, 1); await show("x2 0.55 捆"); await expect("x2", ["不成", "不成", "3636", BK], ["救不了"]);
await reset(); await set(R, 0.1); await show("x3 0.10 分开"); await expect("x3", ["成", "成", "10000", BK]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，书里那一组和「试试看」的数都对上");
await b.close();
