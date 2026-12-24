// 照「试试看」点一遍 5b 的小演示，核对统计栏和说明。用法：node tools/sim-5b.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/5b.html", import.meta.url).pathname);
const S = "#sim-5b", click = async (t, n = 1) => { for (let i = 0; i < n; i++) await p.click(`${S} button:text-is("${t}")`); };
const expect = async (lab, want, ...words) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  for (const w of words) if (!n.includes(w)) errs.push(`${lab}：说明里没有「${w}」`);
  if (/undefined|NaN/.test(await p.innerHTML(S))) errs.push(`${lab}：出现 undefined / NaN`);
};
await expect("开场", ["1.53 倍", "3 根", "0 杯深"], "三根蜡烛都亮着");
for (const [n, left, w] of [[1, 3, "还没够到"], [2, 2, "最矮"], [3, 2, "最矮"], [4, 1, "中间"], [5, 1, "中间"], [6, 0, "最高"]]) { await click("倒一杯"); await expect(`碳酸气 ${n} 杯`, ["1.53 倍", `${left} 根`, `${n} 杯深`], w); }
if (!(await p.isDisabled(`${S} button:text-is("倒一杯")`))) errs.push("倒满了还能倒");
await click("空气"); await click("倒一杯", 6); await expect("空气 6 杯", ["1 倍", "3 根", "0 杯深"], "照样亮着");
await click("氢气"); await click("倒一杯", 3); await expect("氢气 3 杯", ["0.07 倍", "3 根", "0 杯深"], "往上跑", "会爆");
await click("碳酸气"); await click("放一个肥皂泡"); await expect("泡，没倒", ["1.53 倍", "3 根", "0 杯深"], "落到盒底");
const cy = () => p.getAttribute(`${S} circle`, "cy").then(Number), y0 = await cy();
await click("倒一杯", 3); await expect("泡，3 杯", ["1.53 倍", "2 根", "3 杯深"], "浮在它的面上"); const y3 = await cy();
await click("倒一杯"); const y4 = await cy(); if (!(y0 > y3 && y3 > y4)) errs.push(`泡没有升高：${y0} ${y3} ${y4}`);
await click("清空重来"); await expect("清空", ["1.53 倍", "3 根", "0 杯深"], "三根蜡烛都亮着");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
