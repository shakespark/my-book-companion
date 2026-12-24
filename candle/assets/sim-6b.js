// 6b 小演示：一天的碳账。几个人、几支蜡烛、一头奶牛、一匹马，一天送进空气多少碳，折成多少糖、二氧化碳、干木头。
// 依据：6.18 一个人一天 7 盎司碳，奶牛 70，马 79；1 盎司 = 28.35 克。6.16 糖 171 份里碳 72 份。
// 碳变二氧化碳：重量乘 44/12。干木头按一半是碳算（约数）。
// 蜡烛是本站定的：照当时英国的标准鲸蜡烛，每小时烧 120 格令（7.8 克），蜡里八成是碳，烧 6 小时，合约 37 克碳。
(() => {
  const box = document.getElementById("sim-6b"); if (!box) return;
  const { h, s } = window.CD;
  const OZ = 28.35, CANDLE = 120 * 0.0648 * 6 * 0.8;
  const KINDS = [
    { k: "man", name: "人", unit: "个", max: 5, n: 1, c: 7 * OZ },
    { k: "candle", name: "蜡烛", unit: "支", max: 10, n: 1, c: CANDLE },
    { k: "cow", name: "奶牛", unit: "头", max: 1, n: 0, c: 70 * OZ },
    { k: "horse", name: "马", unit: "匹", max: 1, n: 0, c: 79 * OZ },
  ];
  const PX = 226 / (79 * OZ); // 一匹马的碳画成 226 宽，刻度固定不变
  const r2 = (g) => { const d = Math.pow(10, Math.max(0, Math.floor(Math.log10(g)) - 1)); return Math.round(g / d) * d; }; // 留两位有效数字
  const fmt = (g) => { if (g <= 0) return "0"; const v = r2(g); return v >= 1000 ? `${(v / 1000).toFixed(v < 10000 ? 1 : 0)} 千克` : `${v} 克`; };
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const step = (o, d) => { o.n = Math.min(o.max, Math.max(0, o.n + d)); draw(); };
  for (const o of KINDS) {
    o.less = h("button", { type: "button", "aria-label": `${o.name}减一${o.unit}`, "data-k": o.k + "-", onclick() { step(o, -1); } }, "−");
    o.more = h("button", { type: "button", "aria-label": `${o.name}加一${o.unit}`, "data-k": o.k + "+", onclick() { step(o, 1); } }, "+");
    o.out = h("output", { id: "sim-6b-" + o.k }, "");
    o.row = h("label", { for: "sim-6b-" + o.k }, `${o.name}`, o.less, o.out, o.more);
  }
  const total = () => KINDS.reduce((t, o) => t + o.n * o.c, 0);
  function words(t) {
    if (!t) return "一样也没有，这一天的账是空的。加一个人试试。";
    const [m, c, w, hs] = KINDS.map((o) => o.n);
    if (m === 1 && !c && !w && !hs) return "一个人光靠呼吸，一天就送走约 200 克碳。这些碳原本都是吃下去的东西。";
    if (c === 1 && !m && !w && !hs) return "一支蜡烛烧 6 小时，送走约 37 克碳，还不到一个人一天的五分之一。";
    if (m === 1 && c === 5 && !w && !hs) return "两条横杠几乎一样长：一个人呼吸一天，差不多顶五支蜡烛各烧 6 小时。";
    if (hs && !m && !c && !w) return "一匹马一天送走约 2.2 千克碳，顶得上十一个人，或者六十支蜡烛。";
    return `合起来约 ${fmt(t)}碳，差不多是 ${Math.max(1, Math.round(t / CANDLE))} 支蜡烛各烧 6 小时的量。变成二氧化碳就更重了，因为加上了从空气里拿来的氧。`;
  }
  function draw() {
    const t = total();
    for (const o of KINDS) { o.out.textContent = `${o.n} ${o.unit}`; o.less.disabled = o.n === 0; o.more.disabled = o.n === o.max; }
    const kids = [s("text", { x: 14, y: 26, class: "t-b" }, "一天送进空气里的碳（横杠越长越多）")];
    KINDS.forEach((o, i) => {
      const y = 48 + i * 46, w = o.c * PX;
      kids.push(s("text", { x: 14, y: y + 19, class: "t-b" }, `${o.name} ${o.n}`), s("path", { d: `M92 ${y - 4} L92 ${y + 32}`, class: "ln" }));
      for (let j = 0; j < o.n; j++) kids.push(s("rect", { x: 94 + j * w, y, width: Math.max(2, w - 1.5), height: 28, class: "soot" }));
      kids.push(s("text", { x: 102 + o.n * w, y: y + 19, class: "t-m" }, o.n ? fmt(o.n * o.c) : "没有"));
    });
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 420 236", role: "img", "aria-label": "四条横杠，比较一天送进空气里的碳：" + KINDS.map((o) => `${o.name} ${o.n} ${o.unit}，${o.n ? fmt(o.n * o.c) : "没有"}`).join("；") }, ...kids));
    say.textContent = words(t);
    stats.replaceChildren(stat(fmt(t), "总共送走的碳"), stat(fmt(t * 171 / 72), "这些碳要是全从糖里来，得有这么多糖"), stat(fmt(t * 44 / 12), "碳变成二氧化碳以后的重量"), stat(fmt(t * 2), "植物全收回去，够长出这么多干木头"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "一天的碳账"), h("p", { class: "desc" }, "用加号、减号改数目。人、奶牛、马用的是法拉第给的数，算的是二十四小时；蜡烛是本站定的：每支烧 6 小时，照当时英国的标准蜡烛算。数字都取了整。")),
    h("div", { class: "sim-body" }, h("div", { class: "controls", role: "group", "aria-label": "这一天有谁" }, ...KINDS.map((o) => o.row)), stage, say, stats));
  draw();
})();
