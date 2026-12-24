// 5b 小演示：往有三级台阶的盒子里倒气体，看哪根蜡烛先灭，肥皂泡停在哪。
// 依据：5.27 的重量表（1 品脱：碳酸气 16 1/3 格令，空气 10 7/10，氢气 3/4），除以空气得 1.53 / 1 / 0.07；
// 5.28 倒气、桶和井；5.29–5.30 肥皂泡浮在碳酸气上。5.25 碳酸气不助燃。
// 「第 2、4、6 杯各灭一根」是按盒子高六杯、火苗高度画的示意：真倒的时候气会和空气混，界面没这么齐。
(() => {
  const box = document.getElementById("sim-5b"); if (!box) return;
  const { h, s } = window.CD;
  const PINT = { co2: 16 + 1 / 3, air: 10.7, h2: 0.75 };
  const NAME = { co2: "碳酸气", air: "空气", h2: "氢气" };
  const CUP = 35, FLOOR = 312, MAX = 6;
  // x：蜡烛的位置；base：火苗底离盒底多高
  const CANDLES = [{ x: 118, base: 50, n: "最矮的" }, { x: 184, base: 115, n: "中间的" }, { x: 250, base: 180, n: "最高的" }];
  let gas = "co2", cups = 0, bubble = false;
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const btns = Object.keys(NAME).map((k) => h("button", { type: "button", "data-k": k, onclick() { gas = k; cups = 0; draw(); } }, NAME[k]));
  const pour = h("button", { type: "button", onclick() { if (cups < MAX) cups++; draw(); } }, "倒一杯");
  const reset = h("button", { type: "button", onclick() { cups = 0; draw(); } }, "清空重来");
  const bub = h("button", { type: "button", onclick() { bubble = !bubble; draw(); } }, "放一个肥皂泡");
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const level = () => (gas === "co2" ? cups * CUP : 0);
  const lit = (c) => level() < c.base;
  function words() {
    let t;
    if (!cups) t = `三根蜡烛都亮着，盒子里全是空气。点「倒一杯」，把${NAME[gas]}往盒子里倒。`;
    else if (gas === "air") t = `倒了 ${cups} 杯空气，三根照样亮着。空气倒进空气里，什么也没变：能灭火的不是「倒」这个动作。`;
    else if (gas === "h2") t = `倒了 ${cups} 杯氢气，一点也没留在盒子里，出了杯口就往上跑。这一样只在屏幕上倒：真的氢气碰到火苗会着火，还会爆。`;
    else {
      const out = CANDLES.filter((c) => !lit(c)).length;
      t = `碳酸气沉在盒底，积了 ${cups} 杯深。` + ["还没够到最矮的那根，三根都亮着。", "它没过了最矮的那根，那根灭了，上面两根不知道出了什么事。", "它涨到中间那根，又灭了一根。", "它涨到盒口，最高的也灭了。"][out];
    }
    if (bubble) t += level() ? "肥皂泡里装的是空气，比碳酸气轻，就浮在它的面上。" : "肥皂泡慢慢落到盒底：盒里是空气，托不住它。";
    return t;
  }
  function draw() {
    for (const b of btns) b.setAttribute("aria-pressed", String(b.dataset.k === gas));
    bub.setAttribute("aria-pressed", String(bubble)); pour.disabled = cups >= MAX;
    const lv = level(), n = CANDLES.filter(lit).length, by = lv ? FLOOR - lv : FLOOR - 15;
    const flame = (x, y) => [s("path", { d: `M${x} ${y - 32} C${x - 13} ${y - 14} ${x - 10} ${y - 2} ${x} ${y} C${x + 10} ${y - 2} ${x + 13} ${y - 14} ${x} ${y - 32} Z`, class: "fl-outer" }), s("path", { d: `M${x} ${y - 20} C${x - 6} ${y - 10} ${x - 5} ${y - 3} ${x} ${y - 2} C${x + 5} ${y - 3} ${x + 6} ${y - 10} ${x} ${y - 20} Z`, class: "fl-mid" })];
    const stream = !cups ? [] : gas === "h2"
      ? [0, 1, 2].map((i) => s("path", { d: `M${84 + i * 11} 60 q7 -9 0 -18 q-7 -9 0 -18`, class: "ln-a" }))
      : [s("path", { d: `M84 72 C90 84 88 100 78 ${gas === "co2" ? Math.max(116, FLOOR - lv) : 170}`, class: gas === "co2" ? "ln" : "ln-d" })];
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 420 340", role: "img", "aria-label": `盒子里有三级台阶，各站一根蜡烛。倒了 ${cups} 杯${NAME[gas]}，还亮着 ${n} 根${bubble ? (lv ? "，肥皂泡浮在碳酸气面上" : "，肥皂泡落在盒底") : ""}` },
      ...(lv ? [s("rect", { x: 60, y: FLOOR - lv, width: 320, height: lv, class: "smoke" })] : []),
      ...CANDLES.map((c) => s("rect", { x: c.x - 33, y: FLOOR - c.base + 36, width: 66, height: c.base - 36, class: "box" })),
      ...CANDLES.flatMap((c) => { const y = FLOOR - c.base; return [
        s("rect", { x: c.x - 9, y: y + 7, width: 18, height: 29, rx: 2, class: "wax" }), s("path", { d: `M${c.x} ${y + 7} L${c.x} ${y - 1}`, class: "wick" }),
        ...(lit(c) ? flame(c.x, y) : [])]; }),
      s("path", { d: "M60 96 L60 312 L380 312 L380 96", class: "ln" }),
      s("path", { d: "M20 28 L58 8 L88 62 L50 82 Z", class: "glass" }), ...stream,
      ...(bubble ? [s("circle", { cx: 332, cy: by, r: 14, class: "glass" }), s("path", { d: `M324 ${by - 4} q3 -6 9 -6`, class: "ln-a" })] : []),
      s("text", { x: 128, y: 30, class: "t-m" }, `杯里是${NAME[gas]}`),
      s("text", { x: 220, y: 332, "text-anchor": "middle", class: "t-m" }, lv ? "灰色是碳酸气（真的看不见）" : "盒子里全是空气")));
    say.textContent = words();
    stats.replaceChildren(stat((PINT[gas] / PINT.air).toFixed(gas === "air" ? 0 : 2) + " 倍", "同样一杯，重量是空气的"), stat(n + " 根", "还亮着的蜡烛"), stat((gas === "co2" ? cups : 0) + " 杯深", "盒底积了多少碳酸气"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "往蜡烛盒子里倒气"), h("p", { class: "desc" }, "先选杯子里装哪种气，再一杯一杯往下倒。盒子正好六杯深。画面是示意：真倒的时候，气会和空气混在一起，分界没有这么整齐。")),
    h("div", { class: "sim-body" }, h("div", { class: "controls", role: "group", "aria-label": "选气体，往盒子里倒" }, h("span", {}, "杯里装："), ...btns, h("span", { class: "sep" }), pour, bub, reset), stage, say, stats));
  draw();
})();
