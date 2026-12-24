// 照「试试看」点一遍 2a 的小演示，核对统计栏和说明。用法：node tools/sim-2a.mjs（别的页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/2a.html", import.meta.url).pathname);
const S = "#sim-2a", click = (t) => p.click(`${S} button:has-text("${t}")`);
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
};
await expect("默认暗处", ["蜡的蒸气（还没烧）", "还没点"], "沉到瓶底");
await click("拿细烛去点管口"); await expect("暗处点火", ["蜡的蒸气（还没烧）", "点着了"], "小火苗");
await click("火焰上部"); await expect("上部", ["已经烧完的东西", "还没点"], "看不见的热气");
await click("拿细烛去点管口"); await expect("上部点火", ["已经烧完的东西", "点不着"], "已经烧过了");
await click("发亮的地方"); await expect("亮处", ["黑色的炭粒", "还没点"], "黑烟");
await click("拿细烛去点管口"); await expect("亮处点火", ["黑色的炭粒", "点不着，火还灭了"], "细烛也被它弄灭了");
if (/undefined|NaN/.test(await p.textContent(S))) errs.push("出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
