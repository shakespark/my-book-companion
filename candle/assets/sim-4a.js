// 4a 小演示：通电拆水，两只筒分开收气；再各取一些放进抽空的容器，打火花合回去。
// 依据：4.9（右筒 H 是左筒 O 的两倍；图 20 左 O 右 H）、4.6（抽空的容器、火花、无声、壁上有水、容器空出来）。
// 不同配比会剩下什么，法拉第没有演示，是按今天的化学算的：2 份氢 + 1 份氧 → 水，按全部化合算
//（可选的配比氢占 25%–92%，都在氢氧混合气能点着的范围 4%–94% 里）。
// 体积按 25°C、一个大气压：1 摩尔气体 24465 毫升，水 18.015 克；V 毫升氢 ← V/24465×18015 毫克水。没算水汽和溶进水里的气。一滴水按 0.05 毫升 = 50 毫克。
(() => {
  const box = document.getElementById("sim-4a"); if (!box) return;
  const { h, s } = window.CD;
  const MAX = 6, mg = (v) => Math.round(v / 24465 * 18015);
  let H, O, runs, th, to, done, back, note;
  const reset = () => { H = O = runs = th = to = back = 0; done = null; note = "start"; };
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const range = (label, step, set) => h("input", { type: "range", min: 0, max: 0, step, value: 0, "aria-label": label, oninput(e) { if (done) { done = null; } set(+e.target.value); note = "mix"; draw(); } });
  // H 每格 20、O 每格 10：剩下的气总是 10 的整数倍，圆点才画得出（剩 5 毫升会让 Array(0.5) 报错）
  const rh = range("从右筒 H 取多少毫升", 20, (v) => { th = v; }), ro = range("从左筒 O 取多少毫升", 10, (v) => { to = v; });
  const oh = h("output", {}), oo = h("output", {});
  const run = h("button", { type: "button", onclick() { if (runs < MAX) { runs++; H += 20; O += 10; note = "run"; draw(); } } }, "通电一会儿");
  const spark = h("button", { type: "button", onclick() {
    if (th && to) { const x = Math.min(th / 2, to); done = { h: th - 2 * x, o: to - x, w: 2 * x }; back += 2 * x; H -= th; O -= to; th = to = 0; note = "spark"; } else note = "dud";
    draw(); } }, "打一个电火花");
  const again = h("button", { type: "button", onclick() { reset(); draw(); } }, "从头来");
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const T = (x, y, t, c = "t-m", a = "middle") => s("text", { x, y, class: c, "text-anchor": a }, t);
  const drops = (m) => { const d = m / 50; return d < 0.95 ? `不到一滴水` : `约 ${d.toFixed(1)} 滴水`; };
  function words() {
    if (note === "start") return "还没通电。两只筒都灌满了水，倒扣在电极上。先点「通电一会儿」。";
    if (note === "run") return `两头都在冒泡，右筒 H 比左筒 O 快一倍。到现在一共拆掉 ${mg(runs * 20)} 毫克水，${drops(mg(runs * 20))}。${runs === MAX ? "右筒满了，通电就到这里。" : ""}`;
    if (note === "dud") return th || to ? "没有动静。容器里只有一样气体，空气又抽光了，火花点不着它。" : "容器是空的，火花没有东西可点。先用滑块取一些气体进来。";
    if (note === "mix") return th || to ? `容器先抽空，再放进右筒的气 ${th} 毫升、左筒的气 ${to} 毫升。可以打火花了。` : "容器抽空了，里面什么也没有。";
    const { h: a, o: b, w } = done;
    return `容器里亮了一下，没有声音。壁上蒙了一层水，共 ${mg(w)} 毫克。` + (a ? `右筒的气剩下 ${a} 毫升，左筒的气用完了。` : b ? `左筒的气剩下 ${b} 毫升，右筒的气用完了。` : "两样气体都用完了，容器空了出来。");
  }
  function dots(a, b) {       // 一个圆点 10 毫升，6 个一排，从上往下
    const list = [...Array(a / 10).fill("f1"), ...Array(b / 10).fill("f2")];
    return list.map((c, i) => s("circle", { cx: 316 + (i % 6) * 13, cy: 92 + Math.floor(i / 6) * 15, r: 5, class: c }));
  }
  function tube(x, ml, letter, cls) {   // 筒高 150，每毫升 1.15
    const top = 50, gas = ml * 1.15, w = 44;
    return [s("rect", { x: x - w / 2, y: top + gas, width: w, height: 164 - gas, class: "water" }),
      ml ? s("rect", { x: x - w / 2, y: top, width: w, height: gas, class: cls, opacity: .28 }) : null,
      s("path", { d: `M${x - w / 2} 214 L${x - w / 2} 58 Q${x - w / 2} 48 ${x - w / 2 + 10} 48 L${x + w / 2 - 10} 48 Q${x + w / 2} 48 ${x + w / 2} 58 L${x + w / 2} 214`, class: "glass" }),
      s("rect", { x: x - 4, y: 196, width: 8, height: 34, class: "metal" }),
      ...(note === "run" ? (letter === "H" ? [[-10, 188], [9, 196], [-13, 204], [12, 206], [2, 190], [-7, 198]] : [[-10, 192], [10, 200], [1, 189]]).map(([dx, y]) => s("circle", { cx: x + dx, cy: y, r: 2.6, class: cls })) : []),
      T(x, 38, letter === "H" ? "右筒 H" : "左筒 O", "t-b"), T(x, Math.max(72, top + gas / 2 + 5), ml ? `${ml}` : "", "t-b")].filter(Boolean);
  }
  function draw() {
    th = Math.min(th, H); to = Math.min(to, O);
    rh.max = H; ro.max = O; rh.value = th; ro.value = to; rh.disabled = !H; ro.disabled = !O;
    oh.textContent = `${th} 毫升`; oo.textContent = `${to} 毫升`; run.disabled = runs >= MAX;
    const v = done || { h: th, o: to, w: 0 };
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: "0 0 420 290", role: "img", "aria-label": `右筒 H 里有 ${H - th} 毫升气体，左筒 O 里有 ${O - to} 毫升；右边的容器里有 H ${v.h} 毫升、O ${v.o} 毫升${v.w ? "，壁上有水珠" : ""}` },
      s("rect", { x: 14, y: 176, width: 226, height: 66, class: "water" }), s("path", { d: "M14 160 L14 242 L240 242 L240 160", class: "glass" }),
      ...tube(72, O - to, "O", "f2"), ...tube(182, H - th, "H", "f1"),
      s("path", { d: "M72 230 L72 262 L112 262 M182 230 L182 262 L142 262", class: "ln" }), s("rect", { x: 108, y: 252, width: 38, height: 20, rx: 3, class: "box" }), T(127, 267, "电池"),
      T(72, 282, "接正极"), T(182, 282, "接负极"),
      s("path", { d: "M336 78 Q290 84 290 128 Q292 176 336 200 L336 222 L362 222 L362 200 Q406 176 408 128 Q408 84 362 78 Z", class: "glass" }),
      s("path", { d: "M318 62 L342 76 M380 62 L356 76", class: "ln" }), note === "spark" ? s("path", { d: "M342 76 L347 71 L351 81 L356 76", class: "ln-a" }) : null,
      T(349, 38, "抽空的容器", "t-b"), ...dots(v.h, v.o),
      ...(v.w ? [[300, 146], [307, 163], [398, 148], [390, 165], [320, 179], [378, 180], [334, 190], [364, 191]].slice(0, Math.max(2, Math.ceil(v.w / 15))).map(([cx, cy]) => s("ellipse", { cx, cy, rx: 3.6, ry: 5, class: "water" })) : []),
      s("circle", { cx: 274, cy: 250, r: 5, class: "f1" }), T(285, 255, "一点是 H 10 毫升", "t-m", "start"), s("circle", { cx: 274, cy: 272, r: 5, class: "f2" }), T(285, 277, "一点是 O 10 毫升", "t-m", "start")));
    say.textContent = words();
    stats.replaceChildren(stat(`${H - th} 毫升`, "右筒 H 里现有的气"), stat(`${O - to} 毫升`, "左筒 O 里现有的气"), stat(`${mg(runs * 20)} 毫克`, "通电拆掉的水"), stat(`${mg(back)} 毫克`, "打火花合回来的水"));
  }
  reset();
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "把水拆开，再合回去"), h("p", { class: "desc" }, "先通电，两只筒各收一样气体；再用滑块从两只筒里各取一些，放进抽空的容器，打个电火花。画面是示意，毫升和毫克是按今天的化学算的。法拉第只点过拆水得来的原配比，别的配比是本站加的。")),
    h("div", { class: "sim-body" },
      h("div", { class: "controls", role: "group", "aria-label": "拆水" }, run, again),
      h("div", { class: "controls", role: "group", "aria-label": "取气体、打火花" }, h("label", {}, "从右筒 H 取", rh, oh), h("label", {}, "从左筒 O 取", ro, oo), spark), stage, say, stats));
  draw();
})();
