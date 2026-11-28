// 照「试试看」的顺序用 playwright 连着点 02a 的「守约还是毁约」，打印每步的统计栏和说明，并核对数。用法：node tools/sim02a.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/02a.html", import.meta.url).pathname);
const S = "#sim-02a";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const reset = () => p.click(`${S} button:has-text("回到书里那一组")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const narr = () => p.textContent(`${S} .narrate`);
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", await narr());
const expect = async (lab, want, has) => {
  const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (has) { const t = await narr(); for (const s of has) if (!t.includes(s)) errs.push(`${lab}：说明里没有「${s}」`); }
};
const R = "贴现率 r", G = "守约每年多赚", W = "账怎么算";
// 统计栏：以后每年少拿的折到今天、毁约那年多拿、门槛、第几年越过、结论
// 试试看 1：默认 r=0.2：5000 对 4000，第 9 年越过，守约；r=0.1：10000，第 6 年
await show("1a 默认"); await expect("1a", ["5000", "4000", "1/4", "第 9 年", "守约划算"], ["0.83 块", "第 9 年越过"]);
await set(R, 0.1); await show("1b r=0.1"); await expect("1b", ["10000", "4000", "1/4", "第 6 年", "守约划算"]);
// 试试看 2：r=0.25 持平，40 年累计 3999；r=0.3 毁约
await set(R, 0.25); await show("2a r=0.25"); await expect("2a", ["4000", "4000", "1/4", "到不了", "持平"], ["累计 3999", "0.8 块"]);
await set(R, 0.3); await show("2b r=0.3"); await expect("2b", ["3333", "4000", "1/4", "到不了", "毁约划算"]);
// 试试看 3：细算，横线 3000，r=0.3 守约（第 9 年越过），门槛 1/3；r=1/3 持平；r=0.4 毁约
await set(W, "fine"); await show("3a 细算 r=0.3"); await expect("3a", ["3333", "3000", "1/3", "第 9 年", "守约划算"], ["5000"]);
await set(R, 1 / 3); await show("3b 细算 r=1/3"); await expect("3b", ["3000", "3000", "1/3", "到不了", "持平"]);
await set(R, 0.4); await show("3c 细算 r=0.4"); await expect("3c", ["2500", "3000", "1/3", "到不了", "毁约划算"]);
// 边界：守约每年多赚 1500（书里）r=0.3：5000 对 4000，门槛 3/8，第 7 年；500（细算）r=0.1：5000 对 3500，门槛 1/7，第 13 年；最小的 r 和最大的 g
await reset(); await set(G, 1500); await set(R, 0.3); await show("x1 g=1500"); await expect("x1", ["5000", "4000", "3/8", "第 7 年", "守约划算"]);
await reset(); await set(G, 500); await set(W, "fine"); await set(R, 0.1); await show("x2 g=500 细算"); await expect("x2", ["5000", "3500", "1/7", "第 13 年", "守约划算"]);
await reset(); await set(G, 1500); await set(R, 0.05); await show("x3 r=0.05 g=1500"); await expect("x3", ["30000", "4000", "3/8", "第 3 年", "守约划算"]);
await reset(); await show("x4 回到书里"); await expect("x4", ["5000", "4000", "1/4", "第 9 年", "守约划算"]);
const body = await p.textContent(S); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
