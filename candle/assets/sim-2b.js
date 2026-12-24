// 2b 小演示：煤气点着以前先掺进多少空气，火焰里还剩多少炭粒、多亮；再往火焰里放铂丝或白瓷勺。
// 依据：2.13（掺足空气，碳在分出来以前就烧掉，火焰又淡又蓝；煤气火焰的亮光来自分出来的碳颗粒）；
//       2.9（火焰本身很暗，放进去的铂丝也能亮得多）。瓷勺接炭黑依据 2.15「别让它熏黑」和今天的常识。
// 五档空气和炭粒的颗数都是示意，不是计算出来的：不同的煤气，黄光消失的位置不一样。
(() => {
  const box = document.getElementById("sim-2b"); if (!box) return;
  const { h, s } = window.CD;
  const AIR = [
    { name: "一点不掺", color: "明黄", soot: "很多", light: "很亮", top: 44, halo: .42,
      say: "煤气出了管口才碰到空气，只有外边一层烧得到。里面的煤气被烤碎，分出许多炭粒，炭粒烤得发光，火焰又黄又亮。" },
    { name: "掺一点", color: "黄，根部发蓝", soot: "少了", light: "暗了一些", top: 66, halo: .26,
      say: "一部分碳在分出来以前就烧掉了。炭粒少了，黄光跟着暗下来，火焰根部露出一圈蓝。" },
    { name: "掺到一半", color: "蓝，尖上带黄", soot: "只剩几颗", light: "暗", top: 88, halo: .1,
      say: "只有火焰尖上还分得出几颗炭粒，那里留着一点黄。别处已经是淡蓝色。" },
    { name: "掺大半", color: "淡蓝", soot: "没有", light: "很暗", top: 104, halo: 0,
      say: "碳还没来得及分出来就烧掉了。煤气里的碳一点没少，火焰里却找不到一颗炭粒，也就没有黄光。" },
    { name: "掺足", color: "淡蓝", soot: "没有", light: "很暗", top: 118, halo: 0,
      say: "空气足够把煤气全烧掉。火焰又短又蓝，在亮处几乎看不见。法拉第用铁丝网罩子做到的就是这样。" },
  ];
  const PUT = {
    none: { name: "什么都不放", res: () => "没放", say: () => "" },
    wire: { name: "一根铂丝", res: (a) => (a < 2 ? "铂丝发亮" : "铂丝比火焰亮"),
      say: (a) => a < 2 ? "铂丝也烧得很亮。只是火焰自己也亮，两样光混在一起，不容易分清是谁的功劳。" : "火焰很暗，铂丝却亮得显眼：缺的不是热，缺的是能发光的固体。" },
    spoon: { name: "一只白瓷勺", res: (a) => ["熏得很黑", "熏黑一块", "有点灰", "还是白的", "还是白的"][a],
      say: (a) => a === 2 ? "勺子举到带黄的尖上，接住了一点炭粒，勺底有点灰。" : a < 2 ? "勺子把炭粒凉下来、接住了：勺底那块黑，就是刚才发光的东西。" : "勺子上没有黑：这朵火焰里没有炭粒可接。" },
  };
  // 炭粒在火焰里的位置（横向离中线、纵向占火焰高度的比例），按档取前 n 颗
  const DOTS = [[0, .9], [-5, .8], [6, .78], [-2, .68], [10, .64], [-12, .62], [3, .56], [-7, .5], [14, .48], [-16, .46], [7, .4], [-1, .36], [-11, .34], [16, .32], [4, .26], [-6, .24], [11, .22], [-15, .7], [15, .56], [0, .47], [-18, .3], [9, .5], [-9, .42], [2, .74]];
  const COUNT = [24, 11, 3, 0, 0];
  let air = 0, put = "none";
  const X = 210, BASE = 214;
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const out = h("output", {}, AIR[0].name);
  const range = h("input", { type: "range", min: 0, max: 4, step: 1, value: 0, "aria-label": "点着以前先掺进多少空气", oninput(e) { air = Number(e.target.value); draw(); } });
  const btns = Object.entries(PUT).map(([k, p]) => h("button", { type: "button", "data-k": k, onclick() { put = k; draw(); } }, p.name));
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  // 一朵火苗：底在 BASE，顶在 top，半宽 w
  const flame = (top, w, cls, op) => { const H = BASE - top; return s("path", { d: `M${X} ${top} C${X - w * 1.25} ${top + H * .45} ${X - w * 1.1} ${BASE - H * .12} ${X - w * .42} ${BASE} L${X + w * .42} ${BASE} C${X + w * 1.1} ${BASE - H * .12} ${X + w * 1.25} ${top + H * .45} ${X} ${top} Z`, class: cls, style: op == null ? "" : `opacity:${op}` }); };
  function draw() {
    const a = AIR[air], p = PUT[put], H = BASE - a.top;
    range.value = air; range.setAttribute("aria-valuetext", a.name); out.textContent = a.name;
    for (const b of btns) b.setAttribute("aria-pressed", String(b.dataset.k === put));
    const body = air === 0 ? [flame(a.top, 40, "fl-outer"), flame(a.top + 34, 26, "fl-mid")]
      : air === 1 ? [flame(a.top, 38, "fl-outer", .65), flame(a.top + 90, 34, "fl-blue", .6)]
      : air === 2 ? [flame(a.top, 36, "fl-pale", .8), flame(a.top + 56, 24, "fl-blue"), s("ellipse", { cx: X, cy: a.top + 22, rx: 7, ry: 15, class: "fl-outer" })]
      : [flame(a.top, 34, "fl-pale", .8), flame(a.top + (air === 3 ? 48 : 44), 21, "fl-blue")];
    const dots = DOTS.slice(0, COUNT[air]).map(([dx, f]) => `M${X + dx} ${(BASE - H * f).toFixed(1)}h.01`).join("");
    const y = put === "spoon" && air === 2 ? 112 : 158; // 掺到一半时炭粒只在尖上，勺子举到那里才接得着
    const thing = put === "wire" ? [s("circle", { cx: X, cy: y, r: 26, class: "fl-mid", style: `opacity:${air < 2 ? .45 : .8}` }), s("path", { d: `M96 ${y} L186 ${y} l6 -9 l9 18 l9 -18 l9 18 l9 -18 l6 9 L324 ${y}`, class: "ln", "stroke-linejoin": "round" }), s("path", { d: `M186 ${y} l6 -9 l9 18 l9 -18 l9 18 l9 -18 l6 9`, class: "s2", "stroke-linejoin": "round" })]
      : put === "spoon" ? [s("path", { d: `M236 ${y - 2} L330 ${y - 14} l0 9 L236 ${y + 6} Z`, class: "wax" }), s("ellipse", { cx: X, cy: y, rx: 36, ry: 11, class: "wax" }),
        ...(COUNT[air] ? [s("path", { d: `M${X - [18, 12, 6][air]} ${y + 3} h${[36, 24, 12][air]}`, class: "wick", style: `stroke-width:${[13, 9, 6][air]};opacity:${[.95, .75, .35][air]}` })] : [])] : [];
    const arrows = [];
    for (let i = 0; i < air; i++) for (const d of [-1, 1]) arrows.push(s("path", { d: `M${X + d * 62} ${243 + i * 9} L${X + d * 16} ${243 + i * 9} m${d * 7} -4 l${-d * 7} 4 l${d * 7} 4`, class: "ln-a", style: "stroke-width:1.8" }));
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 420 300", role: "img", "aria-label": `煤气火焰，先掺进的空气：${a.name}；颜色${a.color}，炭粒${a.soot}${put === "none" ? "" : "；火焰里放着" + p.name + "，" + p.res(air)}` },
      ...(a.halo ? [s("circle", { cx: X, cy: 128, r: 108, class: "fl-mid", style: `opacity:${a.halo * .5}` }), s("circle", { cx: X, cy: 128, r: 74, class: "fl-mid", style: `opacity:${a.halo}` })] : []),
      s("rect", { x: X - 13, y: BASE, width: 26, height: 84, class: "metal" }),
      ...body, s("path", { d: dots || "M0 0", class: "wick", style: "stroke-width:4.5" }), ...thing, ...arrows,
      s("text", { x: 30, y: 44, class: "t-m" }, COUNT[air] ? "黑点是炭粒" : "没有炭粒"),
      s("text", { x: 136, y: 262, "text-anchor": "end", class: "t-m" }, air ? "空气先掺进来" : "进气口关着"),
      s("text", { x: 284, y: 262, class: "t-m" }, "煤气从下面来"),
      ...(put === "wire" ? [s("text", { x: 330, y: y + 5, class: "t-m" }, "铂丝")] : put === "spoon" ? [s("text", { x: 338, y: y - 5, class: "t-m" }, "白瓷勺")] : [])));
    say.textContent = a.say + p.say(air);
    stats.replaceChildren(stat(a.color, "火焰的颜色"), stat(a.soot, "火焰里的炭粒"), stat(a.light, "火焰自己有多亮"), stat(p.res(air), "放进去的东西"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "给火焰先掺点空气"), h("p", { class: "desc" }, "一根煤气管，点着以前可以先放空气进来。拖滑块改空气的多少，再选一样东西放进火焰。画面和五档刻度都是示意。")),
    h("div", { class: "sim-body" },
      h("div", { class: "controls" }, h("label", {}, "先掺进的空气：", range), out),
      h("div", { class: "controls", role: "group", "aria-label": "往火焰里放什么" }, h("span", {}, "往火焰里放："), ...btns), stage, say, stats));
  draw();
})();
