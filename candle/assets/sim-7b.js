// 7b 小演示：选一种火，看竖线（火焰能到的最高温度）越过了哪些金属的熔点。
// 熔点（°C，source/LINE.md）：铅 327、银 962、金 1064、铁 1538、铂 1768、铱 2446、锇约 3033；锑 631；石灰（氧化钙）2613。
// 火焰（大约，source/LINE.md）：蜡烛 1400、煤气加空气 1950、煤气加氧 2700、氢加氧 2800。烧热的东西到不了火焰的温度，页面写明。
// 「锑块光举着不熔」「细铂丝在蜡烛上熔掉」依据 7.15；「锇没人熔化过」依据 7.2；石灰没坏依据 7.14。金属的样子是示意。
(() => {
  const box = document.getElementById("sim-7b"); if (!box) return;
  const { h, s } = window.CD;
  const M = [["铅", 327], ["锑", 631], ["银", 962], ["金", 1064], ["铁", 1538], ["铂", 1768], ["铱", 2446], ["锇", 3033]], LIME = 2613, PT = 1768;
  const F = {
    candle: { name: "蜡烛", t: 1400, say: "线停在金和铁之间。照数字，铅、锑、银、金够得着；铁和铂还差一截。够得着不等于一定熔得了，还要看热送得够不够快。" },
    air: { name: "煤气加空气", t: 1950, say: "线刚刚过了铂，只多出不到两百度。烧热的东西总比火焰凉一些，这点富余一散就没了：大块的铂还是熔不了。" },
    oxy: { name: "煤气加氧气", t: 2700, say: "空气换成氧气，线一下子往右跳了一大截。铂被甩在后面九百多度，铱也够得着了。法拉第的铂箔就是在这种火里像蜡一样淌下来的。" },
    hyd: { name: "氢气加氧气", t: 2800, say: "他说这是化学作用能给的最强的热。锇还是够不着。石灰的熔点也在线的左边，可是烧热的东西到不了火焰的温度，石灰又把热散出去、反射出去，所以炉子没化，里面的铂早就化了。" },
  };
  const SHOW = {
    sb: { row: 1, tag: "整块举着：没熔", say: "锑 631°C 就熔，蜡烛有 1400°C，照数字早该熔了。可他把整块锑举在火里，就是熔不掉：火送来的热，赶不上它散掉的热。用吹管把热气流冲上去，它才熔。" },
    pt: { row: 5, tag: "极细的丝：熔了", say: "铂 1768°C 才熔，蜡烛约 1400°C，照数字熔不了。他却说极细的铂丝很容易就熔掉了。1400°C 是常说的数，火焰里有极薄的一层还要更热，细丝正好待得进去。这是本站的推测，见「今天怎么看」。" },
  };
  let cur = "candle", show = null;
  const X0 = 100, K = 0.093, x = (t) => X0 + t * K, R = 30, Y0 = 52;
  const stage = h("div", { class: "stage" }), say = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" });
  const btns = Object.entries(F).map(([k, f]) => h("button", { type: "button", "data-k": k, onclick() { cur = k; show = null; draw(); } }, f.name));
  const shows = [["sb", "看他的锑块"], ["pt", "看他的细铂丝"]].map(([k, n]) => h("button", { type: "button", "data-s": k, onclick() { cur = "candle"; show = k; draw(); } }, n));
  const stat = (v, l) => h("div", { class: "stat" }, h("div", { class: "v" }, v), h("div", { class: "l" }, l));
  const piece = (t, y, ok) => ok
    ? s("path", { d: `M${x(t) - 15} ${y + 7} Q${x(t) - 12} ${y - 3} ${x(t)} ${y - 3} Q${x(t) + 12} ${y - 3} ${x(t) + 15} ${y + 7} Z`, class: "f2" })
    : s("rect", { x: x(t) - 8, y: y - 8, width: 16, height: 15, class: "metal" });
  function draw() {
    const f = F[cur], ok = M.filter(([, t]) => t < f.t), bottom = Y0 + R * M.length + 34;
    for (const b of btns) b.setAttribute("aria-pressed", String(b.dataset.k === cur));
    for (const b of shows) b.setAttribute("aria-pressed", String(b.dataset.s === show));
    const rows = M.flatMap(([n, t], i) => {
      const y = Y0 + 12 + i * R, on = show && SHOW[show].row === i;
      return [s("text", { x: 6, y: y + 5, class: on ? "t-b" : "" }, n), s("text", { x: 88, y: y + 5, "text-anchor": "end", class: "t-m" }, `${t}°`),
        s("path", { d: `M${X0} ${y + 8} L${x(3200)} ${y + 8}`, class: "ln-d", opacity: ".45" }), piece(t, y, t < f.t),
        on ? s("text", { x: Math.max(x(t) + 20, x(f.t) + 8), y: y + 3, class: "t-b" }, SHOW[show].tag) : null].filter(Boolean);
    });
    const ly = Y0 + 20 + M.length * R;
    stage.replaceChildren(s("svg", { class: "diagram", viewBox: `0 0 420 ${bottom + 34}`, role: "img", "aria-label": `${f.name}的火焰约 ${f.t} 度，熔点在它以下的有${ok.map((m) => m[0]).join("、")}` },
      s("rect", { x: X0, y: 34, width: f.t * K, height: bottom - 34, class: "fl-mid", opacity: ".35" }),
      s("path", { d: `M${x(f.t)} 28 L${x(f.t)} ${bottom}`, class: "ln-a" }),
      s("text", { x: x(f.t), y: 20, "text-anchor": "middle", class: "t-b" }, `火焰约 ${f.t}°C`),
      ...rows,
      s("text", { x: 6, y: ly + 5 }, "石灰"), s("text", { x: 88, y: ly + 5, "text-anchor": "end", class: "t-m" }, `${LIME}°`),
      s("path", { d: `M${X0} ${ly + 8} L${x(3200)} ${ly + 8}`, class: "ln-d", opacity: ".45" }),
      s("rect", { x: x(LIME) - 8, y: ly - 8, width: 16, height: 15, class: "wax" }), s("text", { x: x(LIME) - 16, y: ly + 3, "text-anchor": "end", class: "t-m" }, "做炉子的"),
      s("path", { d: `M8 ${bottom + 22} Q11 ${bottom + 12} 23 ${bottom + 12} Q35 ${bottom + 12} 38 ${bottom + 22} Z`, class: "f2" }), s("text", { x: 46, y: bottom + 22, class: "t-m" }, "火够热，够得着"),
      s("rect", { x: 186, y: bottom + 8, width: 16, height: 15, class: "metal" }), s("text", { x: 210, y: bottom + 22, class: "t-m" }, "火不够热")));
    say.textContent = show ? SHOW[show].say : f.say;
    const d = f.t - PT;
    stats.replaceChildren(stat(`约 ${f.t}°C`, "这种火最高能到"), stat(`${ok.length} / ${M.length} 种`, "够得着的金属"), stat(d < 0 ? `还差约 ${-d}°` : `多出约 ${d}°`, "跟铂的熔点比"));
  }
  box.replaceChildren(
    h("div", { class: "sim-head" }, h("span", { class: "tag" }, "小演示"), h("h3", {}, "选一种火，看它够得着哪些金属"), h("p", { class: "desc" }, "名字旁边的数是熔点：烧到这么热，它才化。竖线是火焰最高大约能到多热。实际烧热的东西总比火焰凉一些。")),
    h("div", { class: "sim-body" },
      h("div", { class: "controls", role: "group", "aria-label": "选一种火" }, h("span", {}, "哪种火："), ...btns),
      h("div", { class: "controls", role: "group", "aria-label": "对照他的两个蜡烛实验" }, h("span", {}, "他在蜡烛上做的："), ...shows), stage, say, stats));
  draw();
})();
