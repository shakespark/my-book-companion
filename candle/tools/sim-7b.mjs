// 照「试试看」点一遍 7b 的小演示，核对统计栏和说明。用法：node tools/sim-7b.mjs（别的页照它改）
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/7b.html", import.meta.url).pathname);
const S = "#sim-7b", click = (t) => p.click(`${S} button:has-text("${t}")`);
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
};
await expect("默认蜡烛", ["约 1400°C", "4 / 8 种", "还差约 368°"], "金和铁之间");
await click("煤气加空气"); await expect("煤气加空气", ["约 1950°C", "6 / 8 种", "多出约 182°"], "大块的铂还是熔不了");
await click("煤气加氧气"); await expect("煤气加氧气", ["约 2700°C", "7 / 8 种", "多出约 932°"], "九百多度");
await click("氢气加氧气"); await expect("氢气加氧气", ["约 2800°C", "7 / 8 种", "多出约 1032°"], "锇还是够不着");
await click("看他的锑块"); await expect("锑块", ["约 1400°C", "4 / 8 种", "还差约 368°"], "就是熔不掉");
if (!(await p.textContent(`${S} svg`)).includes("整块举着：没熔")) errs.push("锑块没有标注");
await click("看他的细铂丝"); await expect("细铂丝", ["约 1400°C", "4 / 8 种", "还差约 368°"], "极细的铂丝");
await click("煤气加氧气"); if ((await p.textContent(`${S} svg`)).includes("极细的丝")) errs.push("换火以后标注没收起来");
if (/undefined|NaN/.test(await p.textContent(S))) errs.push("出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
