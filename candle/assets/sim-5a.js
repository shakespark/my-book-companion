// 5a 小演示：两个半球合成的球（5.13），或一只按在筒口上的手（5.11）。调大小和抽掉多少空气，算大气压住它的劲。
// 算法：劲 = 一个大气压 × 圆的面积 × 抽掉的比例。一个大气压 101325 Pa ＝ 每平方厘米 1.0332 千克力（法拉第说每平方英寸约 15 磅，今天是 14.7 磅）。
// 球按「从正中切开的那个圆」算面积，和法拉第说的 area 一致。一袋米 25 公斤、「谁拉得开」的几档是本站估的，页面上写明。画面是示意。
(() => {
  const box = document.getElementById("sim-5a"); if (!box) return;
  const { h, s } = window.CD;
  const P0 = 1.0332, BAG = 25;
  const MODE = { ball: { name: "两个半球", min: 4, max: 50, d: 10, lab: "球有多宽" }, hand: { name: "手按在筒口上", min: 3, max: 9, d: 7, lab: "筒口多宽" } };
  let mode = "ball", d = 10, e = 0;
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const modes = Object.entries(MODE).map(([k, m]) => h("button", { type: "button", "data-k": k, onclick() { mode = k; d = m.d; draw(); } }, m.name));
  const dIn = h("input", { type: "range", step: "1", id: "sim-5a-d", oninput() { d = +dIn.value; draw(); } }), dOut = h("output", { for: "sim-5a-d" }), dLab = h("span", {});
  const eIn = h("input", { type: "range", min: "0", max: "100", step: "10", id: "sim-5a-e", oninput() { e = +eIn.value; draw(); } }), eOut = h("output", { for: "sim-5a-e" });
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const DOTS = [[0, 0], [.45, .1], [-.42, -.16], [.1, -.5], [-.12, .5], [.6, -.35], [-.6, .3], [.35, .6], [-.4, -.62], [.75, .2]];
  // 一支箭：从 (x1,y1) 指向 (x2,y2)，太短就不画
  const arrow = (x1, y1, x2, y2, cls) => {
    const L = Math.hypot(x2 - x1, y2 - y1); if (L < 3) return null;
    const ux = (x2 - x1) / L, uy = (y2 - y1) / L, a = Math.min(6, L * .6), r = (n) => n.toFixed(1);
    return s("path", { class: cls, d: `M${r(x1)} ${r(y1)} L${r(x2)} ${r(y2)} M${r(x2 - a * ux + a * uy * .7)} ${r(y2 - a * uy - a * ux * .7)} L${r(x2)} ${r(y2)} L${r(x2 - a * ux - a * uy * .7)} ${r(y2 - a * uy + a * ux * .7)}` });
  };
  const dots = (cx, cy, rx, ry) => DOTS.slice(0, Math.round((100 - e) / 10)).map(([x, y]) => s("circle", { cx: cx + x * rx, cy: cy + y * ry, r: 2.6, class: "f6" }));
  function ball() {
    const cx = 210, cy = 122, r = 28 + 1.24 * d, out = [];
    for (const deg of [28, 62, 118, 152, 208, 242, 298, 332]) {
      const c = Math.cos(deg * Math.PI / 180), n = Math.sin(deg * Math.PI / 180), L = 20 * (100 - e) / 100;
      out.push(arrow(cx + c * (r + 26), cy + n * (r + 26), cx + c * (r + 6), cy + n * (r + 6), "ln s2"), arrow(cx + c * (r - 5 - L), cy + n * (r - 5 - L), cx + c * (r - 5), cy + n * (r - 5), "ln s6"));
    }
    return [
      s("path", { d: `M${cx - 1.5} ${cy - r} A${r} ${r} 0 0 0 ${cx - 1.5} ${cy + r} Z`, class: "glass" }), s("path", { d: `M${cx + 1.5} ${cy - r} A${r} ${r} 0 0 1 ${cx + 1.5} ${cy + r} Z`, class: "glass" }),
      s("path", { d: `M${cx - r} ${cy} L34 ${cy} M${cx + r} ${cy} L386 ${cy}`, class: "ln" }), s("circle", { cx: 26, cy, r: 8, class: "ln" }), s("circle", { cx: 394, cy, r: 8, class: "ln" }),
      s("text", { x: 8, y: cy + 28, class: "t-m" }, "往左拉"), s("text", { x: 412, y: cy + 28, "text-anchor": "end", class: "t-m" }, "往右拉"),
      ...dots(cx, cy, r * .5, r * .5), ...out];
  }
  function hand() {
    const w = 16 * d, x0 = 210 - w / 2, x1 = 210 + w / 2, out = [];
    for (const f of [.18, .5, .82]) { const x = x0 + w * f; out.push(arrow(x, 62, x, 92, "ln s2"), arrow(x, 136 + 26 * (100 - e) / 100, x, 136, "ln s6")); }
    return [
      s("path", { d: `M${x0} 130 L${x0} 226 L${x1} 226 L${x1} 130`, class: "glass" }), s("rect", { x: 90, y: 226, width: 240, height: 8, rx: 2, class: "metal" }),
      s("path", { d: `M96 88 L150 98 L${x1 + 12} 100 Q${x1 + 34} 102 ${x1 + 34} 114 Q${x1 + 34} 126 ${x1 + 14} 126 L150 126 Q120 126 96 120 Z`, class: "wax" }), s("rect", { x: 40, y: 80, width: 58, height: 48, rx: 4, class: "metal" }),
      ...dots(210, 194, w * .42, 24), ...out];
  }
  function bags(n) {
    const out = [];
    for (let i = 0; i < Math.ceil(n - 1e-6); i++) out.push(s("rect", { x: 30 + (i % 30) * 12, y: 278 + Math.floor(i / 30) * 15, width: (9 * Math.min(1, n - i)).toFixed(1), height: 11, rx: 1.5, class: "f5" }));
    return out;
  }
  const round = (v) => (v < 10 ? v.toFixed(1).replace(/\.0$/, "") : String(Math.round(v)));
  function talk(kg) {
    if (mode === "hand") {
      if (e === 0) return "手底下和手背上都是空气，一样使劲，正好抵消。手随便就能拿开，好像什么也没压着。";
      if (kg < 15) return "手被轻轻吸住了。其实没有东西在吸它：底下往上顶的空气少了，上面的就把手按了下去。";
      return "手拿不下来了，一拽，整个抽气机都跟着走。法拉第问大家：这是为什么？压着它的，是上面空气的重量。";
    }
    if (e === 0) return "里面的空气往外顶，外面的往里压，一样大，正好抵消。两半一拿就分开。";
    if (kg < 10) return "里面的空气少了一些，外面占了上风。轻轻一拽还是能开。";
    if (kg < 40) return "一个人得使足了劲，才能把它拽开。";
    if (kg < 100) return "两个孩子对着拉，多半拉不开。法拉第台上那一对就是这样，不过他没说球有多大。";
    if (kg < 600) return "要好几个大人一起拽才行。";
    return "该牵马来了。两队马对着拉，和一队马对着一堵墙拉，劲是一样大的，只是看着更热闹。";
  }
  function draw() {
    const m = MODE[mode], area = Math.PI * d * d / 4, kg = P0 * area * e / 100, n = kg / BAG;
    for (const b of modes) b.setAttribute("aria-pressed", String(b.dataset.k === mode));
    dIn.min = m.min; dIn.max = m.max; dIn.value = d; eIn.value = e; dLab.textContent = m.lab; dOut.textContent = `${d} 厘米`; eOut.textContent = e === 100 ? "抽光" : e === 0 ? "没抽" : `${e / 10} 成`;
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 420 326", role: "img", "aria-label": `${m.name}，宽 ${d} 厘米，空气${e === 0 ? "没抽" : "抽掉 " + e / 10 + " 成"}，压住它的劲约 ${round(kg)} 公斤` },
      ...(mode === "ball" ? ball() : hand()).filter(Boolean),
      s("text", { x: 8, y: 20, class: "t-m" }, "外面往里压"), arrow(8, 32, 36, 32, "ln s2"), s("text", { x: 412, y: 20, "text-anchor": "end", class: "t-m" }, "里面往外顶"), arrow(384, 32, 412, 32, "ln s6"),
      s("text", { x: 210, y: 268, "text-anchor": "middle", class: "t-m" }, kg ? "这股劲，等于这么多袋米的重量：" : "两边抵消，一袋米的劲也没有"), ...bags(n)));
    say.textContent = talk(kg);
    stats.replaceChildren(stat(`${Math.round(area)} 平方厘米`, mode === "ball" ? "从正中切开，那个圆的面积" : "筒口的面积"), stat(`${round(kg)} 公斤`, mode === "ball" ? "要拉开，得使多大的劲" : "手被压住的劲"), stat(`${round(n)} 袋`, "折成大米（一袋 25 公斤）"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "空气压得有多重"), h("p", { class: "desc" }, "先选一样东西，再拖两个滑块：它有多宽，里面的空气抽掉几成。画面是示意，数字是照海平面的气压算的。真的抽气机抽不到一点不剩；谁拉得开，是本站估的。")),
    h("div", { class: "sim-body" },
      h("div", { class: "controls", role: "group", "aria-label": "选一样东西" }, ...modes),
      h("div", { class: "controls" }, h("label", {}, dLab, dIn, dOut), h("label", {}, "抽掉多少空气", eIn, eOut)),
      h("div", { class: "controls" }, h("button", { type: "button", onclick() { e = 100; draw(); } }, "一口气抽光"), h("button", { type: "button", onclick() { e = 0; draw(); } }, "放空气回去")),
      stage, say, stats));
  draw();
})();
