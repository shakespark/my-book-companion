// 照「试试看」点一遍 6b 的小演示，核对统计栏和说明。用法：node tools/sim-6b.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/6b.html", import.meta.url).pathname);
const S = "#sim-6b", click = async (k, n = 1) => { for (let i = 0; i < n; i++) await p.click(`${S} button[data-k="${k}"]`); };
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
};
// 手算：人 7×28.35=198.45 克碳；×171/72=471；×44/12=728；×2=397。蜡烛 120×0.0648×6×0.8=37.3 克。马 79×28.35=2240 克。
await expect("默认：一人一烛", ["240 克", "560 克", "860 克", "470 克"], "6 支蜡烛");
await click("man-"); await expect("只有一支蜡烛", ["37 克", "89 克", "140 克", "75 克"], "五分之一");
await click("man+"); await click("candle-"); await expect("只有一个人", ["200 克", "470 克", "730 克", "400 克"], "光靠呼吸");
await click("candle+", 5); await expect("一人五烛", ["390 克", "910 克", "1.4 千克", "770 克"], "几乎一样长");
await click("candle-", 5); await click("man-"); await expect("空账", ["0", "0", "0", "0"], "账是空的");
await click("horse+"); await expect("只有一匹马", ["2.2 千克", "5.3 千克", "8.2 千克", "4.5 千克"], "十一个人");
await click("cow+"); await click("man+", 5); await click("candle+", 10); await expect("全满", ["5.6 千克", "13 千克", "20 千克", "11 千克"], "支蜡烛");
for (const k of ["man+", "candle+", "cow+", "horse+"]) if (!(await p.isDisabled(`${S} button[data-k="${k}"]`))) errs.push(`${k} 到顶了应当按不动`);
if (/undefined|NaN/.test(await p.textContent(S))) errs.push("出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
