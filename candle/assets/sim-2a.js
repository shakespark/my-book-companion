// 2a 小演示：把弯玻璃管的一头伸进火焰的不同位置，看另一头出来什么、点不点得着。
// 依据：2.1–2.3（暗处引出蜡的蒸气，会往下沉，点得着；火焰上部引出来的已经烧过，点不着）。
// 「亮处冒黑烟、点不着、还把火弄灭」依据 2.7。没点火时照图 7（管口伸进瓶子），点火时照图 8（管口露在空中）。画面是示意，不是计算出来的。
(() => {
  const box = document.getElementById("sim-2a"); if (!box) return;
  const { h, s } = window.CD;
  const POS = {
    dark: { name: "灯芯旁的暗处", y: 178, out: "白色的浓雾，往下沉", what: "蜡的蒸气（还没烧）", burn: "点着了",
      say: "管口慢慢淌出一股白雾，沉到瓶底：这是蜡变成的蒸气，从火焰中间引出来，碰到冷的玻璃和空气就凝成了细小的颗粒。", fire: "管口烧起了一朵小火苗。蜡烛在这头，火焰在那头：蒸气在哪里碰到空气和火，就在哪里烧。" },
    bright: { name: "发亮的地方", y: 128, out: "一缕黑烟", what: "黑色的炭粒", burn: "点不着，火还灭了",
      say: "管口冒出黑烟：火焰最亮的地方有许多细小的炭粒。它们为什么发亮，是第二讲后半（2.7 起）的事。", fire: "点不着，连拿来点火的细烛也被它弄灭了。法拉第在第二讲后半（2.7）就这样试过。" },
    top: { name: "火焰上部", y: 78, out: "看不见的热气", what: "已经烧完的东西", burn: "点不着",
      say: "管口出来的是一股看不见的热气。蜡的蒸气在下面已经和空气作用完了。", fire: "点不着。法拉第说，这里引出来的「已经烧过了」。它是什么，第三讲和第五讲再揭晓。" },
  };
  let cur = "dark", lit = false;
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const btns = Object.entries(POS).map(([k, p]) => h("button", { type: "button", "data-k": k, onclick() { cur = k; lit = false; draw(); } }, p.name));
  const fire = h("button", { type: "button", class: "fire", onclick() { lit = true; draw(); } }, "拿细烛去点管口");
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  function draw() {
    const p = POS[cur];
    for (const b of btns) b.setAttribute("aria-pressed", String(b.dataset.k === cur));
    const y = p.y, tube = `M150 ${y} L150 40 Q150 28 162 28 L420 28 Q432 28 432 40 L432 120`, open = `M150 ${y} L150 60 Q150 48 162 48 L400 48`;
    const out = cur === "dark"
      ? [[432, 140, 9], [424, 158, 12], [440, 172, 13], [428, 192, 16], [446, 204, 14], [410, 208, 15], [432, 216, 18]].map(([cx, cy, r]) => s("circle", { cx, cy, r, class: "fog" }))
      : cur === "bright" ? [[432, 134, 4], [436, 146, 5], [430, 158, 5], [438, 170, 6], [428, 182, 6], [440, 194, 6]].map(([cx, cy, r]) => s("circle", { cx, cy, r, class: "soot" }))
      : [0, 1, 2].map((i) => s("path", { d: `M${424 + i * 8} 130 q6 10 0 20 q-6 10 0 20`, class: "ln-d" }));
    const end = cur === "dark"
      ? [s("path", { d: "M405 8 C388 24 391 42 405 50 C419 42 422 24 405 8 Z", class: "fl-outer" }), s("path", { d: "M405 20 C397 30 399 40 405 45 C411 40 413 30 405 20 Z", class: "fl-mid" })]
      : cur === "bright" ? [[408, 40, 4], [414, 30, 4], [408, 20, 5], [416, 10, 5]].map(([cx, cy, r]) => s("circle", { cx, cy, r, class: "soot" }))
      : [0, 1, 2].map((i) => s("path", { d: `M${406 + i * 8} 44 q6 -9 0 -18 q-6 -9 0 -18`, class: "ln-d" }));
    const right = lit
      ? [...end, s("text", { x: 405, y: 82, "text-anchor": "middle", class: "t-m" }, `管口：${p.burn}`)]
      : [s("path", { d: "M414 104 L414 140 C372 170 372 236 398 244 L468 244 C494 236 494 170 452 140 L452 104", class: "glass" }), ...out,
         s("text", { x: 420, y: 272, "text-anchor": "middle", class: "t-m" }, p.out)];
    const pipe = lit ? open : tube;
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "100 0 420 300", role: "img", "aria-label": `玻璃管一头在火焰的${p.name}，另一头出来${p.out}${lit ? "，" + p.burn : ""}` },
      s("rect", { x: 126, y: 216, width: 48, height: 76, rx: 3, class: "wax" }),
      s("path", { d: "M150 46 C108 116 108 180 128 206 Q150 222 172 206 C192 180 192 116 150 46 Z", class: "fl-outer" }),
      s("path", { d: "M150 84 C122 130 122 178 136 200 Q150 210 164 200 C178 178 178 130 150 84 Z", class: "fl-mid" }),
      s("path", { d: "M150 144 C136 164 136 188 142 202 Q150 208 158 202 C164 188 164 164 150 144 Z", class: "fl-dark" }),
      s("path", { d: "M150 218 L150 196", class: "wick" }),
      s("path", { d: pipe, class: "ln", "stroke-linejoin": "round" }), s("path", { d: pipe, class: "ln-a" }),
      s("circle", { cx: 150, cy: y, r: 5, class: "f-a" }),
      ...right,
      s("text", { x: 204, y: 184, class: "t-m" }, "暗处"), s("text", { x: 204, y: 134, class: "t-m" }, "亮处"), s("text", { x: 204, y: 84, class: "t-m" }, "上部"),
      ...[180, 130, 80].map((yy) => s("path", { d: `M200 ${yy} L${yy === 180 ? 162 : yy === 130 ? 178 : 160} ${yy}`, class: "ln-d" })),
      s("text", { x: 290, y: 20, "text-anchor": "middle", class: "t-m" }, "弯玻璃管")));
    say.textContent = lit ? p.fire : p.say;
    stats.replaceChildren(stat(p.what, "管子引出来的是"), stat(lit ? p.burn : "还没点", "拿火去点管口"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "把玻璃管伸进火焰"), h("p", { class: "desc" }, "先选管子那一头放在火焰的哪里，再拿火去点另一头；点火时瓶子拿开，让管口露在空中。画面是示意。")),
    h("div", { class: "sim-body" }, h("div", { class: "controls", role: "group", "aria-label": "管子放在哪里" }, h("span", {}, "管子放在："), ...btns, h("span", { class: "sep" }), fire), stage, say, stats));
  draw();
})();
