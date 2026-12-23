// 照「试试看」的顺序用 playwright 连着点 10 的收入换位模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim10.mjs。应有的数来自 source/line/sim10.py
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/10.html", import.meta.url).pathname);
const S = "#sim-10";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到开头")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const step = async (lab, want) => {
  const v = await stats(), t = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "\n   ", t);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (/undefined|NaN/.test(await p.textContent(S))) errs.push(`${lab}：出现 undefined / NaN`);
};
const K = "每年几个人换位", R = "四五十岁挣的是二十出头的几倍", T = "过几年再看";
// 统计栏：还在干活、仍在最穷、到了最富、进过前两档、这批人的收入、最穷那一档的收入、一年几倍、一辈子几倍
await step("1 默认：5 个、3 倍、16 年", ["16", "1", "2", "8", "+289%", "-1%", "9.3", "4.7"]);
await set(K, 0); await step("2 换位 0", ["16", "5", "0", "0", "+111%", "-2%", "9.3", "7.1"]);
await set(K, 2); await step("3a 换位 2", ["16", "5", "1", "2", "+147%", "+1%", "9.3", "5.6"]);
await set(K, 5); await step("3b 换位 5", ["16", "1", "2", "8", "+289%", "-1%", "9.3", "4.7"]);
await set(K, 10); await step("3c 换位 10", ["16", "0", "3", "9", "+365%", "-9%", "9.3", "3.7"]);
await set(K, 30); await step("3d 换位 30", ["16", "2", "4", "13", "+410%", "+3%", "9.3", "2.2"]);
// 边界：年纪倍数最小、年数最短
await reset(); await set(K, 0); await set(R, 1.6); await step("x1 换位 0、1.6 倍", ["15", "8", "0", "0", "+31%", "0%", "7.5", "7.1"]);
await set(T, 5); await step("x2 换位 0、1.6 倍、5 年", ["18", "15", "0", "0", "+9%", "+1%", "7.5", "7.1"]);
await reset(); await set(R, 2); await set(T, 10); await step("x3 2 倍、10 年", ["17", "7", "2", "4", "+134%", "+4%", "8.0", "4.6"]);
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
