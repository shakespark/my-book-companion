// 照「试试看」点一遍 2b 的小演示，核对统计栏和说明；五档 × 三样东西全走一遍查 undefined。用法：node tools/sim-2b.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/2b.html", import.meta.url).pathname);
const S = "#sim-2b", click = (t) => p.click(`${S} button:has-text("${t}")`);
const air = (v) => p.$eval(`${S} input[type=range]`, (e, v) => { e.value = v; e.dispatchEvent(new Event("input", { bubbles: true })); }, v);
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
};
await expect("默认：不掺", ["明黄", "很多", "很亮", "没放"], "炭粒烤得发光");
await air(4); await expect("掺足", ["淡蓝", "没有", "很暗", "没放"], "又短又蓝");
await click("一根铂丝"); await expect("掺足＋铂丝", ["淡蓝", "没有", "很暗", "铂丝比火焰亮"], "缺的不是热");
await click("一只白瓷勺"); await expect("掺足＋瓷勺", ["淡蓝", "没有", "很暗", "还是白的"], "没有炭粒可接");
await air(0); await expect("不掺＋瓷勺", ["明黄", "很多", "很亮", "熏得很黑"], "接住了");
// 键盘：滑块聚焦后按右键，往上走一档
await p.focus(`${S} input[type=range]`); await p.keyboard.press("ArrowRight");
await expect("键盘右移一档", ["黄，根部发蓝", "少了", "暗了一些", "熏黑一块"], "根部露出一圈蓝");
for (const t of ["什么都不放", "一根铂丝", "一只白瓷勺"]) { await click(t); for (let i = 0; i < 5; i++) { await air(i); if (/undefined|NaN/.test(await p.innerHTML(S))) errs.push(`${t} 第 ${i} 档出现 undefined / NaN`); } }
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
