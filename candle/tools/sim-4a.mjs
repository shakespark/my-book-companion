// 照「试试看」点一遍 4a 的小演示，核对统计栏和说明。用法：node tools/sim-4a.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1000, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/4a.html", import.meta.url).pathname);
const S = "#sim-4a", click = (t) => p.click(`${S} button:has-text("${t}")`);
const take = (n, v) => p.$$eval(`${S} input[type=range]`, (e, [n, v]) => { e[n].value = v; e[n].dispatchEvent(new Event("input", { bubbles: true })); }, [n, v]);
const mix = async (h, o) => { await take(0, h); await take(1, o); };
const expect = async (lab, want, word) => {
  const v = await p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText)), n = await p.textContent(`${S} .narrate`);
  console.log(lab, "|", v.join(" | "), "|", n);
  if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：${v.join(" / ")}，应为 ${want.join(" / ")}`);
  if (!n.includes(word)) errs.push(`${lab}：说明里没有「${word}」`);
  if (/undefined|NaN/.test(await p.innerHTML(S))) errs.push(`${lab}：出现 undefined / NaN`);
};
await expect("开头", ["0 毫升", "0 毫升", "0 毫克", "0 毫克"], "灌满了水");
await click("打一个电火花"); await expect("空容器", ["0 毫升", "0 毫升", "0 毫克", "0 毫克"], "容器是空的");
for (let i = 0; i < 3; i++) await click("通电一会儿");
await expect("通电三次", ["60 毫升", "30 毫升", "44 毫克", "0 毫克"], "快一倍");
await mix(20, 10); await expect("取 20 和 10", ["40 毫升", "20 毫升", "44 毫克", "0 毫克"], "可以打火花了");
await click("打一个电火花"); await expect("2 比 1", ["40 毫升", "20 毫升", "44 毫克", "15 毫克"], "容器空了出来");
await mix(20, 20); await click("打一个电火花"); await expect("各 20", ["20 毫升", "0 毫升", "44 毫克", "29 毫克"], "左筒的气剩下 10 毫升");
await mix(20, 0); await click("打一个电火花"); await expect("只放 H", ["0 毫升", "0 毫升", "44 毫克", "29 毫克"], "只有一样气体");
await click("从头来"); for (let i = 0; i < 6; i++) await click("通电一会儿");
await expect("通满", ["120 毫升", "60 毫升", "88 毫克", "0 毫克"], "右筒满了");
if (!(await p.isDisabled(`${S} button:has-text("通电一会儿")`))) errs.push("满了还能通电");
if (process.argv[2]) { await mix(120, 60); await p.locator(S).screenshot({ path: process.argv[2] + "/full.png" }); await click("打一个电火花"); await p.locator(S).screenshot({ path: process.argv[2] + "/spark.png" }); }
else { await mix(120, 60); await click("打一个电火花"); }
await expect("全部合回去", ["0 毫升", "0 毫升", "88 毫克", "88 毫克"], "两样气体都用完了");
// 每一种取法都打一次火花：不报错，剩下的加上变成水的对得上
for (let H = 20; H <= 120; H += 20) for (let O = 10; O <= 60; O += 10) {
  await click("从头来"); for (let i = 0; i < 6; i++) await click("通电一会儿");
  await mix(H, O); await click("打一个电火花");
  const x = Math.min(H / 2, O), a = H - 2 * x, o = O - x, n = await p.textContent(`${S} .narrate`);
  if (!n.includes(a ? `右筒的气剩下 ${a} 毫升` : o ? `左筒的气剩下 ${o} 毫升` : "都用完了")) errs.push(`H ${H} O ${O}：${n}`);
}
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 小演示和说明对得上"); await b.close(); process.exit(errs.length ? 1 : 0);
