// 3a 小演示：同一份水，变成冰、变成水蒸气，体积变多少。
// 依据：1 克水约 1.00 毫升（4°C）；0°C 的冰密度 0.917 克/毫升，约 1.09 毫升；100°C、一个大气压的水蒸气约 1673 毫升（饱和水蒸气比容 1.673 立方米/千克）。
// 一立方英寸 = 16.387 毫升，一立方英尺 = 28.3 升（法拉第台上的两个方块，3.11）。水蒸气的升数只取两位有效数字。
// 量筒里冰面高出 9%、两个方块的边长（体积的立方根）都按真实比例画。
(() => {
  const box = document.getElementById("sim-3a"); if (!box) return;
  const { h, s } = window.CD, ICE = 1.09, STEAM = 1673;
  const AMT = {
    spoon: { name: "一小勺", ml: 5, show: "5", kg: "5 克", like: "差不多大半个水桶" },
    inch: { name: "一立方英寸", ml: 16.387, show: "16", kg: "16 克", like: "离法拉第那个一立方英尺（28 升）的大方块只差一点" },
    cup: { name: "一杯", ml: 200, show: "200", kg: "200 克", like: "差不多一台大冰箱的肚子" },
  };
  const ST = { ice: "冰", water: "水", steam: "水蒸气" };
  let amt = "cup", st = "water";
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const row = (map, cur) => Object.entries(map).map(([k, v]) => h("button", { type: "button", "data-k": k, onclick() { cur(k); draw(); } }, v.name || v));
  const ab = row(AMT, (k) => { amt = k; }), sb = row(ST, (k) => { st = k; });
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const two = (x) => String(Number(x.toPrecision(2))), cm = (ml) => Math.cbrt(ml);
  const T = (x, y, t, c = "t-m", a = "middle") => s("text", { x, y, "text-anchor": a, class: c }, t);
  function cylinder(a) {
    const B = 270, H = 190, top = B - (st === "ice" ? H * ICE : H), line = B - H;
    return [
      s("rect", { x: 111, y: top, width: 98, height: B - top, class: st === "ice" ? "fl-pale" : "water" }),
      s("path", { d: `M110 40 L110 ${B} L210 ${B} L210 40`, class: "glass" }),
      s("path", { d: `M96 ${line} L250 ${line}`, class: "ln-d" }), T(256, line + 5, "原来的水面", "t-m", "start"),
      ...(st === "ice" ? [s("path", { d: `M222 ${top} L222 ${line} M216 ${top} L228 ${top}`, class: "ln-a" }), T(236, top - 4, "高出 9%", "t-b", "start")] : []),
      T(160, 180, st === "ice" ? "冰" : "水", "t-b"), T(210, 300, `直筒杯子里的${a.name}水${st === "ice" ? "，冻成了冰" : ""}`),
    ];
  }
  function cube(x, base, e, cls) { // 正面边长 e，斜着画出顶面和侧面
    const d = e * 0.28, y = base - e;
    return [s("path", { d: `M${x} ${y} L${x + d} ${y - d} L${x + e + d} ${y - d} L${x + e + d} ${base - d} L${x + e} ${base} L${x} ${base} Z`, class: cls }),
      s("path", { d: `M${x} ${y} L${x + e} ${y} L${x + e} ${base} L${x} ${base} Z M${x} ${y} L${x + d} ${y - d} L${x + e + d} ${y - d} L${x + e} ${y} M${x + e + d} ${y - d} L${x + e + d} ${base - d} L${x + e} ${base}`, class: "ln" })];
  }
  function cubes(a) {
    const E = 190, e = E / Math.cbrt(STEAM), B = 266;
    return [...cube(20, B, E, "f-soft"), ...cube(330, B, e, "f1"),
      T(115, 160, "水蒸气", "t-b"), T(115, 182, `每边约 ${Math.round(cm(a.ml * STEAM))} 厘米`), T(341, 226, "原来的水", "t-b"),
      T(341, 288, `每边约 ${cm(a.ml).toFixed(1)} 厘米`), T(160, 306, "两个方块按真实比例画")];
  }
  function draw() {
    const a = AMT[amt], ml = a.ml, L = two(ml * STEAM / 1000);
    for (const b of ab) b.setAttribute("aria-pressed", String(b.dataset.k === amt));
    for (const b of sb) b.setAttribute("aria-pressed", String(b.dataset.k === st));
    const iceMl = ml === 16.387 ? "18" : ml === 5 ? "5.5" : "218", more = ml === 16.387 ? "1.5" : ml === 5 ? "0.5" : "18";
    const vol = st === "ice" ? `约 ${iceMl} 毫升` : st === "water" ? `${ml === 16.387 ? "约 " : ""}${a.show} 毫升` : `约 ${L} 升`;
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 400 316", role: "img", "aria-label": st === "steam" ? `一个很大的方块是水蒸气，约 ${L} 升；旁边一个小方块是原来的水` : `直筒杯子里的${ST[st]}，${vol}${st === "ice" ? "，比原来的水面高出百分之九" : ""}` }, ...(st === "steam" ? cubes(a) : cylinder(a))));
    say.textContent = st === "ice" ? `冻成冰，多占了约 ${more} 毫升的地方。敞着口，它往上长；要是装满又拧紧，它就往外撑，法拉第的铁瓶就是这么裂的（3.12）。`
      : st === "water" ? `这是${a.name}水，${vol}。点「冰」或「水蒸气」，看同样这些水要占多大地方。`
      : `全部烧成水蒸气，约 ${L} 升，${a.like}。一受冷，它又缩回旁边那个小方块（3.11）。`;
    stats.replaceChildren(stat(vol, "现在的体积"), stat(st === "ice" ? "约 1.09 倍" : st === "water" ? "1 倍" : "约 1670 倍", "是原来那些水的几倍"), stat(a.kg, "重量（三种样子都一样）"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "同一份水，占多大地方"), h("p", { class: "desc" }, "先选多少水，再选它变成什么样子。冰按 0°C 算，水蒸气按 100°C、敞开着、平常的气压算。")),
    h("div", { class: "sim-body" },
      h("div", { class: "controls", role: "group", "aria-label": "多少水" }, h("span", {}, "多少水："), ...ab),
      h("div", { class: "controls", role: "group", "aria-label": "变成什么样子" }, h("span", {}, "变成："), ...sb), stage, say, stats));
  draw();
})();
