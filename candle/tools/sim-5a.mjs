// 照「试试看」点一遍 5a 的小演示，核对统计栏和说明。用法：node tools/sim-5a.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/5a.html", import.meta.url).pathname);
const S = "#sim-5a", click = (t) => p.click(`${S} button:has-text("${t}")`);
const set = (id, v) => p.$eval(`#sim-5a-${id}`, (el, v) => { el.value = v; el.dispatchEvent(new Event("input", { bubbles: true })); }, String(v));
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
  if (/undefined|NaN/.test(await p.innerHTML(S))) errs.push(lab + "：出现 undefined / NaN");
};
await expect("默认", ["79 平方厘米", "0 公斤", "0 袋"], "一拿就分开");
await click("一口气抽光"); await expect("10 厘米抽光", ["79 平方厘米", "81 公斤", "3.2 袋"], "两个孩子");
await set("d", 20); await expect("20 厘米抽光", ["314 平方厘米", "325 公斤", "13 袋"], "好几个大人");
await set("d", 40); await expect("40 厘米抽光", ["1257 平方厘米", "1298 公斤", "52 袋"], "牵马");
await set("d", 50); await expect("50 厘米抽光", ["1963 平方厘米", "2029 公斤", "81 袋"], "一堵墙");
await set("d", 4); await set("e", 10); await expect("4 厘米 1 成", ["13 平方厘米", "1.3 公斤", "0.1 袋"], "轻轻一拽");
await click("手按在筒口上"); await set("e", 0); await expect("手，没抽", ["38 平方厘米", "0 公斤", "0 袋"], "抵消");
await set("e", 50); await expect("手，5 成", ["38 平方厘米", "20 公斤", "0.8 袋"], "拿不下来");
await click("一口气抽光"); await expect("手，抽光", ["38 平方厘米", "40 公斤", "1.6 袋"], "拿不下来");
await click("放空气回去"); await expect("放回空气", ["38 平方厘米", "0 公斤", "0 袋"], "抵消");
// 键盘能用
await p.focus("#sim-5a-e"); await p.keyboard.press("ArrowRight");
if (await p.$eval("#sim-5a-e", (x) => x.value) !== "10") errs.push("键盘拖不动滑块");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
