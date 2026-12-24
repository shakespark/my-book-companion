// 照「试试看」点一遍 3a 的小演示，核对统计栏和说明。用法：node tools/sim-3a.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/3a.html", import.meta.url).pathname);
const S = "#sim-3a", click = (k) => p.click(`${S} button[data-k="${k}"]`);
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), t = await p.textContent(S), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
  if (/undefined|NaN/.test(t)) errs.push(`${lab}：出现 undefined / NaN`);
};
await expect("默认一杯水", ["200 毫升", "1 倍", "200 克"], "一杯水");
await click("inch"); await click("steam"); await expect("一立方英寸变水蒸气", ["约 27 升", "约 1670 倍", "16 克"], "只差一点");
await click("cup"); await click("ice"); await expect("一杯变冰", ["约 218 毫升", "约 1.09 倍", "200 克"], "约 18 毫升");
await click("steam"); await expect("一杯变水蒸气", ["约 330 升", "约 1670 倍", "200 克"], "大冰箱");
await click("spoon"); await expect("一勺变水蒸气", ["约 8.4 升", "约 1670 倍", "5 克"], "水桶");
await click("ice"); await expect("一勺变冰", ["约 5.5 毫升", "约 1.09 倍", "5 克"], "0.5 毫升");
await click("inch"); await expect("一立方英寸变冰", ["约 18 毫升", "约 1.09 倍", "16 克"], "1.5 毫升");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
