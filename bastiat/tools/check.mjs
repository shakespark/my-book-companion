// 站点质检：node tools/check.mjs [页面路径…] [--shots 目录] [--quick]
// 实现在 ~/tutorials-deploy/scripts/check.mjs（所有教程站共用），这里转调。它把正文里的 undefined 当成脚本出错；
// 第 12 页英文里真有这个词（12.3、12.5），所以把下面这处原文放过，别的可疑文本照报。
import { spawnSync } from "node:child_process";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const OK = ["is taken, in a vague, undefined, relative, or metaph"];
const r = spawnSync("node", [join(homedir(), "tutorials-deploy/scripts/check.mjs"), ...process.argv.slice(2)],
  { env: { ...process.env, SITE_ROOT: join(dirname(fileURLToPath(import.meta.url)), "..") }, encoding: "utf8", maxBuffer: 1 << 26 });
const L = r.stdout.split("\n").filter((l) => !(l.includes("可疑文本") && OK.some((s) => l.includes(s))));
let bad = 0;
L.forEach((l, i) => { if (l.startsWith("✗ ")) { if (/^\s+\[/.test(L[i + 1] || "")) bad++; else L[i] = l.replace("✗", "✓"); } });
const out = L.map((l) => (/^\d+ 个页面有问题$/.test(l) ? (bad ? `${bad} 个页面有问题` : "全部通过") : l)).join("\n");
process.stdout.write(out); process.stderr.write(r.stderr);
process.exit(r.status && (bad || !/全部通过|个页面有问题/.test(out)) ? 1 : 0);
