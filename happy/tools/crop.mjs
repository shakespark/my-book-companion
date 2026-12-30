// 把一页里的几块单独截图，好看清 SVG 和小演示。用法：node tools/crop.mjs 页 [选择器…]
// 默认截带 SVG 的图和小演示；存 source/shots/页/crop-N.png（浅色 1000 宽）和 crop-N-m.png（手机、深色）
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.HOME + "/.npm/_npx/e41f203b7505f1fb/node_modules/playwright");
const [id, ...sel] = process.argv.slice(2);
const S = sel.length ? sel.join(",") : "figure.fig:has(svg), .sim";
const dir = new URL("../source/shots/" + id + "/", import.meta.url).pathname;
mkdirSync(dir, { recursive: true });
const b = await chromium.launch();
for (const [w, scheme, suf] of [[1000, "light", ""], [400, "dark", "-m"]]) {
  const p = await b.newPage({ viewport: { width: w, height: 900 }, colorScheme: scheme });
  await p.goto("file://" + new URL("../chapters/" + id + ".html", import.meta.url).pathname);
  await p.$$eval("img[loading=lazy]", (a) => a.forEach((i) => { i.loading = "eager"; })); await p.waitForTimeout(300);
  const els = await p.$$(S);
  let i = 0;
  for (const e of els) { i++; await e.scrollIntoViewIfNeeded(); await p.waitForTimeout(80); await e.screenshot({ path: dir + "crop-" + i + suf + ".png" }); }
  if (!suf) console.log(els.length + " 块 → " + dir + "crop-1…" + els.length + ".png 和 -m.png");
}
await b.close();
