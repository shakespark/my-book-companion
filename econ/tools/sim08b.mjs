// 照「试试看」的顺序用 playwright 连着点 08b 的「选谁」模拟器，打印每步的统计栏和说明，并核对数。用法：node tools/sim08b.mjs
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1100, height: 900 } });
const errs = []; p.on("pageerror", (e) => errs.push(String(e)));
await p.goto("file://" + new URL("../chapters/08b.html", import.meta.url).pathname);
const S = "#sim-08b";
const set = (label, v) => p.selectOption(`${S} select[aria-label="${label}"]`, String(v));
const num = (label, v) => p.fill(`${S} input[aria-label="${label}"]`, String(v));
const click = (t) => p.click(`${S} button:has-text("${t}")`);
const stats = () => p.$$eval(`${S} .stat .v`, (e) => e.map((x) => x.innerText));
const text = () => p.textContent(S);
const show = async (lab) => console.log(lab, "|", (await stats()).join(" | "), "\n   ", (await p.$$eval(`${S} .narrate`, (e) => e.map((x) => x.innerText))).join("\n    "));
const expect = async (lab, want) => { const v = await stats(); if (JSON.stringify(v) !== JSON.stringify(want)) errs.push(`${lab}：统计栏 ${v.join(" / ")}，应为 ${want.join(" / ")}`); };
const has = async (lab, ...subs) => { const t = await text(); for (const s of subs) if (!t.includes(s)) errs.push(`${lab}：页面上没有「${s}」`); };
const R1 = "第 1 组心里的先后", R2 = "第 2 组心里的先后", R3 = "第 3 组心里的先后", N1 = "第 1 组人数", N2 = "第 2 组人数", K = "第 2 组里改了主意的人数";
const RESET = "回到表 3 那一组";
// 统计栏：两轮决选、两两多数、排名计分、作者的折中 | 图那一块：排名计分、两两多数
// 试试看 1：默认表 3 → B、A、A；A 胜 B 64:36、A 胜 C 66:34；B 对 C 决选 66 比 34
await show("1 默认"); await expect("1", ["B", "A", "A", "A", "A", "A"]);
await has("1", "A 胜 B 64:36", "A 胜 C 66:34", "B 和 C 决选，66 比 34", "总分 A 230、B 202、C 168", "首选 A 30、B 36、C 34");
// 试试看 2：第 2 组改成 B>C>A → 转圈 64、66、70；计分 C 204、B 202、A 194；议程三种顺序选出 C、B、A；两轮决选还是 B
await set(R2, "BCA"); await show("2a 第 2 组改主意"); await expect("2a", ["B", "转圈", "C", "C", "A", "A"]);
await has("2a", "A 胜 B 64:36", "C 胜 A 70:30", "B 胜 C 66:34", "总分 A 194、B 202、C 204",
  "先比 A 和 B、胜者再对 C：选出 C", "先比 A 和 C、胜者再对 B：选出 B", "先比 B 和 C、胜者再对 A：选出 A");
await click(RESET); await click("§12：第 2 组改成"); await expect("2a'", ["B", "转圈", "C", "C", "A", "A"]);
// 图：16 打平没有赢家；17 起转圈；28 计分 A、B 并列；29 起 B；34 B、C 并列；35 起 C；B 一直 202
for (const [k, w] of [[16, ["A", "没有赢家"]], [17, ["A", "转圈"]], [28, ["A、B 并列", "转圈"]], [29, ["B", "转圈"]], [34, ["B、C 并列", "转圈"]], [35, ["C", "转圈"]], [36, ["C", "转圈"]]]) {
  await set(K, k); await show(`2b k=${k}`); await expect(`2b k=${k}`, ["B", "转圈", "C", "C", ...w]);
  await has(`2b k=${k}`, `总分 A ${230 - k}、B 202、C ${168 + k}`);
}
// 试试看 3：回到表 3，第 3 组改成 C>B>A → 三种规则都选 B，计分 B 236
await click(RESET); await set(R3, "CBA"); await show("3 第 3 组改成 C>B>A"); await expect("3", ["B", "B", "B", "B", "A", "A"]);
await has("3", "总分 A 196、B 236、C 168");
// 边界：前两组人数对调 → 都选 A；人数超过 100 时第 2 组自动压到 40；第二名并列 → 两轮决选定不下
await click(RESET); await num(N1, 36); await num(N2, 30); await show("x1 对调"); await expect("x1", ["A", "A", "A", "A", "A", "A"]);
await click(RESET); await num(N1, 60); await num(N2, 50); await show("x2 超过 100"); await expect("x2", ["A", "A", "A", "A", "A", "A"]);
if ((await p.inputValue(`${S} input[aria-label="${N2}"]`)) !== "40") errs.push("x2：第 2 组人数没有压到 40");
await has("x2", "人数 0（100 减去前两组）");
await click(RESET); await num(N1, 40); await num(N2, 30); await show("x3 第二名并列"); await expect("x3", ["定不下", "A", "A", "A", "A", "A"]);
await click(RESET); await set(R1, "ABC"); await set(R2, "ABC"); await set(R3, "ABC"); await show("x4 全一样"); await expect("x4", ["A", "A", "A", "A", "A", "A"]);
const body = await text(); if (/undefined|NaN/.test(body)) errs.push("页面上出现 undefined / NaN");
console.log(errs.length ? "✗ " + errs.join("; ") : "✓ 没有脚本错误，默认那一组和「试试看」的数都对上");
await b.close();
