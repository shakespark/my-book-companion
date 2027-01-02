// 编程珠玑 · 导读：共享脚本。注入顶栏、页头、「这一页在全书的哪里」、页末导航、页脚；接管分节地图（节号、译本小标题、开头几个字、档、打勾）、本地笔记、估算输入框（.guess）；
// 首页目录、全书最短读法（#path）、全书回顾（recap.html）和两个汇总页：题库（drills.html）、今天怎么看（today.html），概念（terms.html）。
// 给演示用的两样：PP.stepper（单步执行的算法演示，见文件里它的注释）和 PP.chart（折线图）。照 Thinking in Systems 导读的 ts.js 改。
// 读者只读中译本电子版：指路用译本的节号、小标题和这一节开头几个字，不写页码、不给英文。
// localStorage 键一律带 pp- 前缀（全站各教程同一个域名）：pp-done-页、pp-sec-页-节、pp-note-页-…、pp-theme。
(() => {
  const PARTS = window.PP_PARTS || [], CH = window.PP_CHAPTERS || [], SECS = window.PP_SECS || {}, PAGES = window.PP_PAGES || [];
  const EXTRA = window.PP_EXTRA || {};
  const READY = new Set(window.PP_READY || []);
  const ROOT = document.currentScript.src.replace(/assets\/pp\.js.*$/, "");
  const CPM = 350; // 技术书读得慢：每分钟按 350 个汉字算
  const LS = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { v == null || v === "" ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} },
  };
  const h = (tag, attrs = {}, ...kids) => {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) k === "class" ? (el.className = v) : k.startsWith("on") ? (el[k] = v) : el.setAttribute(k, v);
    el.append(...kids.filter((x) => x != null));
    return el;
  };
  const pad = (n) => String(n).padStart(2, "0");
  const sum = (xs, f) => xs.reduce((a, x) => a + (f(x) || 0), 0);
  const fmtT = (c) => { const x = c / CPM, m = x < 5 ? Math.max(1, Math.round(x)) : Math.round(x / 5) * 5; return m >= 60 ? `约 ${(m / 60).toFixed(1).replace(/\.0$/, "")} 小时` : `约 ${m} 分钟`; };
  const fmtZ = (c) => (c >= 10000 ? `${(c / 10000).toFixed(1)} 万字` : c < 100 ? "不到 100 字" : `${Math.round(c / 100) * 100} 字`);
  const TIERS = ["先读", "有空", "可跳过"];
  const tierTag = (t) => (t ? h("span", { class: `tier t-${t}` }, t) : null);
  const extra = (id) => Object.assign({ id, ch: -1, secs: [], need: [] }, EXTRA[id] || {});
  const INTRO = extra("00");
  const ALL = [INTRO, ...PAGES];
  const find = (id) => ALL.find((p) => p.id === id);
  const chOf = (p) => CH.find((c) => c.n === p.ch);
  const secsOf = (p) => p.secs.map((k) => (SECS[pad(p.ch)] || []).find((s) => s.k === String(k))).filter(Boolean);
  const zw = (p) => sum(secsOf(p), (s) => s.zw);
  const href = (id) => `${ROOT}chapters/${id}.html`;
  const sibsOf = (p) => PAGES.filter((x) => x.ch === p.ch);
  const chName = (c) => (c.n <= 15 ? `第 ${c.n} 章` : c.n === 16 ? "跋" : "附录");
  const label = (p) => (p.id === "00" ? "开读之前" : p.lab || chName(chOf(p)));
  const title = (p) => (p.ch >= 0 ? `${label(p)} · ${p.t || ""}`.replace(/ · $/, "") : label(p));
  const zhLoc = (s) => h("span", { class: "zhh" }, s.zs ? h("span", { class: "zs" }, `开头：「${s.zs}」`) : null);
  const isDone = (id) => LS.get(`pp-done-${id}`) === "1";
  const secDone = (id, k) => LS.get(`pp-sec-${id}-${k}`) === "1";
  const pageId = () => document.body.dataset.page || null;
  const simN = (p) => (p.need.includes("sim2") ? 2 : p.need.includes("sim") ? 1 : 0);

  const saved = LS.get("pp-theme");
  if (saved) document.documentElement.dataset.theme = saved;
  function themeBtn() {
    return h("button", { class: "btn", "aria-label": "切换深色/浅色", onclick() {
      const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      const next = dark ? "light" : "dark";
      document.documentElement.dataset.theme = next; LS.set("pp-theme", next);
    } }, "深/浅");
  }

  function mountChrome() {
    const id = pageId(), p = id && find(id);
    document.body.prepend(h("div", { class: "topbar" }, h("div", { class: "topbar-inner" },
      h("a", { class: "home", href: `${ROOT}index.html` }, "编程珠玑 · 导读"),
      h("span", { class: "crumb" }, p ? title(p) : ""),
      themeBtn())));
    document.body.append(h("footer", { class: "site-footer" },
      h("a", { href: "https://beian.miit.gov.cn/", target: "_blank", rel: "noopener" }, "京ICP备18057656号-1")));
    if (!p) return;
    const main = document.querySelector("main");
    document.title = `${title(p)} · 编程珠玑导读`;
    const c = chOf(p), core = secsOf(p).filter((s) => s.tier === "先读");
    main.prepend(h("div", { class: "chapter-head" },
      h("div", { class: "kicker" }, c ? PARTS.find((x) => x.n === c.part).zh : "编程珠玑（第 2 版）"),
      h("h1", {}, p.ch >= 0 ? `${label(p)}　${p.t || ""}` : label(p)),
      c ? h("p", { class: "zhtitle" }, p.d || "") : null,
      c ? h("div", { class: "badges" },
        h("span", { class: "badge" }, `译本约 ${fmtZ(zw(p))}，${fmtT(zw(p))}`),
        core.length && core.length < secsOf(p).length ? h("span", { class: "badge t-先读" }, `只读「先读」${fmtT(sum(core, (s) => s.zw))}`) : null,
        simN(p) ? h("span", { class: "badge b-sim" }, "有单步演示") : null) : null));
    const order = ALL.map((x) => x.id);
    const i = order.indexOf(id), prev = order[i - 1], next = order[i + 1];
    const done = h("button", { class: "btn" });
    const paint = () => { done.textContent = isDone(id) ? "✓ 已读完这一页" : "标记：这一页读完了"; done.setAttribute("aria-pressed", isDone(id)); };
    done.onclick = () => { LS.set(`pp-done-${id}`, isDone(id) ? null : "1"); paint(); };
    paint();
    main.append(h("div", { class: "chapter-end" }, done, h("div", { class: "nav" },
      prev && READY.has(prev) ? h("a", { class: "btn", href: href(prev) }, `← ${label(find(prev))}`) : null,
      h("a", { class: "btn", href: `${ROOT}index.html` }, "目录"),
      next && READY.has(next) ? h("a", { class: "btn primary", href: href(next) }, `${label(find(next))} →`) : null)));
  }

  // 「读之前」里的 <div class="linehere"></div>：全书四段（三个部分、书后），这一页所在的段高亮并列出它的章；下面列这一页每节的档和作用（PP_SECS 的 tier、line）
  function mountLine() {
    const box = document.querySelector(".linehere"), id = pageId(), p = id && find(id);
    if (!box || !p) return;
    const c = chOf(p);
    const band = h("ol", { class: "lineband" });
    for (const pt of PARTS) band.append(h("li", { class: c && c.part === pt.n ? "here" : "" }, h("b", {}, pt.zh), h("span", {}, pt.d || "")));
    const chs = c ? CH.filter((x) => x.part === c.part) : [];
    const chl = h("p", { class: "linechs" }, ...chs.flatMap((x, j) => [j ? "　" : null, x.n === c.n ? h("b", {}, x.zh) : x.zh]));
    const list = h("ul", { class: "linesecs" }, ...secsOf(p).map((s) => h("li", {}, h("span", { class: "k" }, s.lab), tierTag(s.tier), s.line || s.t)));
    box.append(...[h("p", { class: "cap" }, "全书四段", READY.has("00") ? h("a", { href: `${href("00")}#map` }, "　看全书地图 →") : null), band, chs.length > 1 ? chl : null, list.children.length ? list : null].filter((x) => x != null));
  }

  // 分节地图：作者只写 <li data-sec="k"><span class="what">…</span></li>，节号、译本小标题、开头几个字、字数、档、勾选框都从 PP_SECS 补上
  function wireSecmap() {
    const id = pageId(), p = id && find(id), ol = document.querySelector(".secmap");
    if (!ol || !p) return;
    const secs = secsOf(p);
    for (const li of ol.querySelectorAll("li[data-sec]")) {
      const k = li.dataset.sec, key = `pp-sec-${id}-${k}`, s = secs.find((x) => x.k === k);
      if (!s) continue;
      const box = h("input", { type: "checkbox", "aria-label": `${s.lab} 读过了` });
      box.checked = secDone(id, k); li.classList.toggle("done", box.checked);
      box.onchange = () => { LS.set(key, box.checked ? "1" : null); li.classList.toggle("done", box.checked); };
      li.prepend(box, h("span", { class: "k" }, s.lab), h("b", {}, s.t, tierTag(s.tier), h("span", { class: "w" }, fmtZ(s.zw))), zhLoc(s));
      if (s.tier) li.classList.add(`t-${s.tier}`);
    }
    const by = (t) => secs.filter((s) => s.tier === t);
    if (secs.some((s) => s.tier)) ol.before(h("p", { class: "pathline" }, ...TIERS.filter((t) => by(t).length).flatMap((t, i) => [i ? "　" : null, tierTag(t), ` ${by(t).length} 节，${fmtT(sum(by(t), (s) => s.zw))}`])));
  }
  const secProgress = (p) => {
    const k = p.secs.filter((s) => secDone(p.id, s)).length;
    return k && !isDone(p.id) ? h("span", { class: "sp" }, `　已读 ${k} 节`) : null;
  };

  // 本地笔记：<textarea class="note" data-key="04-…">，输入即存到本机（键 pp-note-04-…）
  function wireNotes() {
    for (const el of document.querySelectorAll("input.note, textarea.note")) {
      const key = `pp-note-${el.dataset.key}`;
      el.value = LS.get(key) || "";
      let tip = null;
      if (el.tagName === "TEXTAREA") { tip = h("div", { class: "note-tip" }, el.value ? "已保存在本机浏览器" : "写下来会自动保存在本机浏览器"); el.after(tip); }
      let t = null;
      el.addEventListener("input", () => { clearTimeout(t); t = setTimeout(() => { LS.set(key, el.value.trim() ? el.value : null); if (tip) tip.textContent = "已保存在本机浏览器"; }, 400); });
    }
  }

  // 首页：按四段分组的目录、进度
  function mountHome() {
    const toc = document.getElementById("toc");
    if (!toc) return;
    toc.append(item(INTRO));
    for (const pt of PARTS) {
      const ps = PAGES.filter((x) => chOf(x).part === pt.n);
      if (!ps.length) continue;
      toc.append(h("li", { class: "blk" }, pt.zh, h("span", { class: "te" }, pt.d ? `　${pt.d}` : "")));
      for (const p of ps) toc.append(item(p));
    }
    function item(p) {
      const ready = READY.has(p.id), names = p.ch >= 0 ? (p.ch <= 15 ? secsOf(p).slice(1).filter((s) => !/^(原理|习题|深入阅读)$/.test(s.t)) : secsOf(p)).map((s) => s.t).join(" · ") : p.t;
      const core = secsOf(p).filter((s) => s.tier === "先读");
      return h("li", {}, h("a", Object.assign({ class: (isDone(p.id) ? "done " : "") + (ready ? "" : "todo") }, ready ? { href: href(p.id) } : {}),
        h("span", { class: "n" }, isDone(p.id) ? "✓" : p.id === "00" ? "·" : p.ch > 15 ? "＋" : p.id.replace(/^0/, "")),
        h("span", { class: "t" }, p.ch >= 0 ? `${label(p)}　${p.t}` : label(p), h("span", { class: "te" }, names)),
        h("span", { class: "b" }, ...(p.ch < 0 ? [] : ready ? [h("span", { class: "badge" }, `译本约 ${fmtZ(zw(p))}`), core.length ? h("span", { class: "badge t-先读" }, `先读 ${fmtT(sum(core, (s) => s.zw))}`) : null, simN(p) ? h("span", { class: "badge b-sim" }, "演示") : null] : [h("span", { class: "badge" }, "待写")])),
        p.d ? h("span", { class: "d" }, p.d, p.ch >= 0 ? secProgress(p) : null) : null));
    }
    const doneN = PAGES.filter((p) => isDone(p.id)).length;
    const pr = document.getElementById("progress");
    if (pr) pr.append(h("div", { class: "progress" }, Object.assign(h("i"), { style: `width:${(100 * doneN) / PAGES.length}%` })), h("p", { class: "lede" }, `已读完 ${doneN} / ${PAGES.length} 页`));
  }

  // 全书最短读法（00 页和首页的 #path）：所有「先读」的节，按书里的顺序，带译本的地标（在译本电子书里搜开头那几个字）和时间；读过的节打勾
  function mountPath() {
    const box = document.getElementById("path");
    if (!box) return;
    const all = PAGES.flatMap((p) => secsOf(p).map((s) => ({ p, s })));
    if (!all.some((x) => x.s.tier)) { box.append(h("p", { class: "lede" }, "各节的分档还没定。")); return; }
    const tot = (t) => sum(all.filter((x) => x.s.tier === t), (x) => x.s.zw);
    box.append(h("p", { class: "pathline" }, ...TIERS.flatMap((t, i) => [i ? "　" : null, tierTag(t), ` ${fmtZ(tot(t))}，${fmtT(tot(t))}`])));
    const ol = h("ol", { class: "pathlist" });
    for (const { p, s } of all.filter((x) => x.s.tier === "先读")) {
      ol.append(h("li", { class: secDone(p.id, s.k) ? "done" : "" },
        h("span", { class: "where" }, `${label(p)} ${s.lab}`),
        h("b", {}, s.t), h("span", { class: "en" }, `开头：「${s.zs}」`),
        h("span", { class: "w" }, fmtZ(s.zw)),
        READY.has(p.id) ? h("a", { href: href(p.id) }, `导读 →`) : h("span", { class: "todo" }, "导读待写")));
    }
    box.append(ol);
  }

  async function fetchPage(id) {
    try { return new DOMParser().parseFromString(await (await fetch(href(id))).text(), "text/html"); } catch { return null; }
  }
  // 全书回顾（recap.html 的 #recap）：读各个已完成页的「精彩回顾」和「本站的总体看法」，按原书顺序汇总
  async function mountRecap() {
    const box = document.getElementById("recap");
    if (!box) return;
    let shown = 0, lastPart = -1;
    for (const p of PAGES) {
      if (!READY.has(p.id)) continue;
      const doc = await fetchPage(p.id); if (!doc) continue;
      const line = doc.querySelector(".recall-line"), items = doc.querySelector(".recall"), verdict = doc.querySelector(".verdict");
      if (!items) continue;
      const pt = PARTS.find((x) => x.n === chOf(p).part);
      if (pt.n !== lastPart) { lastPart = pt.n; box.append(h("h2", { class: "recap-part" }, pt.zh)); }
      for (const a of items.querySelectorAll(".sec")) a.replaceWith(h("a", { class: "sec", href: href(p.id) }, a.textContent));
      box.append(h("section", { class: "recap-ch" },
        h("h3", {}, h("a", { href: href(p.id) }, title(p))),
        h("p", { class: "lede" }, p.d || ""),
        line ? document.importNode(line, true) : null, document.importNode(items, true),
        verdict ? document.importNode(verdict, true) : null));
      shown++;
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }
  // 汇总页：terms.html 的 #terms 收 .concept；drills.html 的 #drills 收 .drill；today.html 的 #today 收 .today。按原书顺序，链回原页
  async function mountCollect(boxId, sel, strip) {
    const box = document.getElementById(boxId);
    if (!box) return;
    let shown = 0, last = null;
    for (const p of PAGES) {
      if (!READY.has(p.id)) continue;
      const doc = await fetchPage(p.id); if (!doc) continue;
      for (const c of doc.querySelectorAll(sel)) {
        if (boxId !== "terms" && p.id !== last) { last = p.id; box.append(h("h2", { class: "recap-part" }, title(p))); }
        const node = document.importNode(c, true);
        if (strip) node.querySelector(strip)?.remove();
        const back = h("a", { class: "sec", href: `${href(p.id)}${c.id ? "#" + c.id : ""}` }, label(p));
        const s = node.querySelector("h3 .sec, h4 .sec");
        s ? s.replaceWith(back) : node.querySelector("h3, h4")?.prepend(back, " ");
        box.append(node); wireGuess(node); shown++;
      }
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }


  // 估算输入框：<div class="guess" data-a="3.2e9" data-unit="字节" data-tol="3"></div>（data-a 本站算的数；data-tol 差几倍以内算对，默认 10）。
  // 读者填个数（认 3亿、2.5万、1e9、3G、400M、20K），点「对一下」，只说差几倍；怎么算的写在后面折叠的答案里。
  function parseNum(s) {
    const m = String(s).replace(/[,，\s]/g, "").match(/^([\d.]+(?:e[+-]?\d+)?)(万亿|亿|千万|百万|万|千|[KMGT])?/i);
    if (!m) return NaN;
    return parseFloat(m[1]) * ({ 万亿: 1e12, 亿: 1e8, 千万: 1e7, 百万: 1e6, 万: 1e4, 千: 1e3, K: 1e3, M: 1e6, G: 1e9, T: 1e12 }[(m[2] || "").toUpperCase()] || 1);
  }
  function bigN(v) { return v >= 1e12 ? `${+(v / 1e12).toPrecision(3)} 万亿` : v >= 1e8 ? `${+(v / 1e8).toPrecision(3)} 亿` : v >= 1e4 ? `${+(v / 1e4).toPrecision(3)} 万` : String(+v.toPrecision(3)); }
  function wireGuess(rootEl) {
    for (const g of rootEl.querySelectorAll(".guess")) {
      const a = parseFloat(g.dataset.a), tol = parseFloat(g.dataset.tol || "10"), unit = g.dataset.unit || "";
      const inp = h("input", { type: "text", "aria-label": "你的估计", placeholder: "先估一个，如 3亿、1e9" }), out = h("span", { class: "gout" });
      const go = () => {
        const v = parseNum(inp.value);
        if (!(v > 0)) { out.textContent = "填一个大于 0 的数，可以写 3亿、2.5万、1e9、400M"; out.className = "gout"; return; }
        const r = v > a ? v / a : a / v, ok = r <= tol;
        out.textContent = `你估 ${bigN(v)}，本站算出来约 ${bigN(a)}${unit ? " " + unit : ""}：${r < 1.15 ? "几乎一样" : `差 ${r < 10 ? r.toFixed(1) : bigN(Math.round(r))} 倍`}${ok ? "，够用了。" : "。看看是哪个假设差得远。"}`;
        out.className = `gout ${ok ? "ok" : "bad"}`;
      };
      inp.onkeydown = (e) => { if (e.key === "Enter") go(); };
      g.replaceChildren(inp, h("span", { class: "u" }, unit), h("button", { class: "btn", type: "button", onclick: go }, "对一下"), out);
    }
  }
  // 题库页：按题型筛（.drill 的 data-kind：找错 / 估算 / 选方案）
  function wireKinds() {
    const box = document.getElementById("drills"), all = box ? [...box.querySelectorAll(".drill")] : [];
    if (!all.length) return;
    const bar = h("div", { class: "toolbar" }), paint = (k, b) => {
      for (const d of all) d.hidden = !!k && d.dataset.kind !== k;
      for (const t of box.querySelectorAll("h2")) { let n = t.nextElementSibling, any = false; while (n && n.tagName !== "H2") { if (!n.hidden) any = true; n = n.nextElementSibling; } t.hidden = !any; }
      bar.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    };
    for (const k of ["", "找错", "估算", "选方案"]) { const n = k ? all.filter((d) => d.dataset.kind === k).length : all.length; if (n) bar.append(h("button", { class: "btn", "aria-pressed": String(!k), onclick(e) { paint(k, e.currentTarget); } }, `${k || "全部"} ${n}`)); }
    box.prepend(bar);
  }

  // 固定种子的随机数：const r = PP.rng(7); r() 在 [0,1)，r.int(n) 在 0..n-1。演示里的随机一律用它，同一组设置每次结果一样。
  function rng(seed) { let a = (seed * 2654435761) >>> 0; const f = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; f.int = (n) => Math.floor(f() * n); return f; }

  // ———— 单步演示：PP.stepper("#sim-04", opts) ————
  // 作者只写算法，每走到一个值得看的地方调一次 rec(帧)；界面（控件、代码高亮、画面、走一步 / 退一步 / 自动走 / 走到底、边走边问）全由它画。
  //   opts.controls：[{ key: "t", label: "要找的数", type: "select", options: [[7, "7（在里面）"], [8, "8（不在）"]], value: 7 },
  //                   { key: "n", label: "数组大小", type: "range", min: 4, max: 16, step: 1, value: 10 }, { key: "bug", label: "换成有错的版本", type: "check", value: false }]
  //     value 是默认设置。改了任何一个控件，就重新跑、回到第 1 步。
  //   opts.code：代码行的数组，或者 (c) => 数组（c 是各控件当前的值）。写本站自己的版本，不抄书里的代码。
  //   opts.run：(c, rec) => { … rec({ line: 3, note: "大白话说这一步干了什么", vars: { l, u, m }, views: [ … ], ask: { … } }) }
  //     line 是高亮的代码行（从 1 数，可以是数组）；note 必填；rec 会把传进去的东西复制一份，放心传正在改的数组。
  //     ask（可省）：{ q: "下一步范围变成哪一段？", opts: ["左半", "右半"], a: 1, why: "……" }。走到这一帧先停下来问，答了（或跳过）才能往下走。一个演示 2–4 问，问「下一步会怎样」。
  //   views 里能放：
  //     { k: "arr",  name: "x", data: [3, 5, 8], ptr: { l: 0, u: 2 }, range: [0, 2], cls: { 1: "on" }, base: 0 }   一排格子；ptr 指针标在格子上方；range 以外变灰；cls：on / ok / bad / dim / k1–k4；base 第一个下标
  //     { k: "bars", 其余同 arr }   柱子，能画负数（最大子数组、排序）
  //     { k: "bits", name, data: [0,1,1,0], cls, base }   位图的小方格
  //     { k: "tree", name, root: { v: 12, cls: "on", ptr: "i", l: {…}, r: {…} } }   二叉树；堆用 PP.heapTree(x, n, { cls: {3: "on"}, ptr: {i: 3} })，x[1..n]
  //     { k: "text", name, parts: ["普通文字", ["高亮的词", "on"]] }
  //     { k: "table", name, head: ["列", "行"], rows: [[1, 2]], cls: { "0,1": "on" } }   cls 的键是「行,列」，从 0 数
  //   opts.stats：(c, 走到现在的帧数组, 全部帧) => [["比较次数", 4], …]
  //   opts.after：(c, el, 全部帧) => {}（可省）：在演示下面的 el 里画点别的（如 PP.chart），改设置时重画
  //   返回 { set(key, v), next(), prev(), end(), get i(), get frames() }，也挂在元素的 .pp 上，tools/sim*.mjs 用。
  function stepper(sel, o) {
    const root = document.querySelector(sel); if (!root) return null;
    const c = {}, body = root.querySelector(".sim-body"), ctl = h("div", { class: "controls" }), inputs = {};
    let frames = [], i = 0, answered = {}, timer = null, asking = true;
    for (const x of o.controls || []) {
      c[x.key] = x.value; let el;
      if (x.type === "select") { el = h("select", { "aria-label": x.label }, ...x.options.map(([v, t]) => h("option", { value: String(v) }, t))); el.value = String(x.value); el.onchange = () => { const op = x.options.find(([v]) => String(v) === el.value); c[x.key] = op[0]; reset(); }; }
      else if (x.type === "check") { el = h("input", { type: "checkbox", "aria-label": x.label }); el.checked = !!x.value; el.onchange = () => { c[x.key] = el.checked; reset(); }; }
      else { const out = h("output", {}, String(x.value)); const r = h("input", { type: "range", min: x.min, max: x.max, step: x.step || 1, "aria-label": x.label }); r.value = x.value; r.oninput = () => { c[x.key] = +r.value; out.textContent = r.value; reset(); }; el = h("span", { class: "rng" }, r, out); el.inp = r; }
      inputs[x.key] = el; ctl.append(h("label", {}, x.type === "check" ? el : x.label, x.type === "check" ? x.label : el));
    }
    const B = (t, f, cls) => h("button", { type: "button", class: cls || "", onclick: f }, t);
    const bFirst = B("从头", () => { stop(); i = 0; draw(); }), bPrev = B("‹ 退一步", () => { stop(); if (i) i--; draw(); }), bNext = B("走一步 ›", () => { stop(); next(); }, "go"),
      bPlay = B("自动走", () => (timer ? (stop(), draw()) : play())), bEnd = B("走到底", () => { stop(); i = frames.length - 1; draw(); });
    const qBox = h("input", { type: "checkbox", "aria-label": "边走边问" }); qBox.checked = true; qBox.onchange = () => { asking = qBox.checked; draw(); };
    const pos = h("span", { class: "pos" }), nav = h("div", { class: "controls stepnav" }, bNext, bPrev, bPlay, bEnd, bFirst, h("label", {}, qBox, "边走边问"), pos);
    const code = h("pre", { class: "codeview" }), vars = h("div", { class: "vars" }), stage = h("div", { class: "stage" }), ask = h("div", { class: "askbox" }), note = h("div", { class: "narrate", "aria-live": "polite" }), stats = h("div", { class: "stats" }), after = h("div", { class: "after" });
    body.replaceChildren(ctl, nav, note, ask, h("div", { class: "stepgrid" }, code, h("div", { class: "stepright" }, stage, vars)), stats, after);
    const held = () => asking && frames[i] && frames[i].ask && answered[i] == null;
    const stop = () => { clearInterval(timer); timer = null; };
    const next = () => { if (held()) { ask.classList.add("nudge"); return false; } if (i < frames.length - 1) { i++; draw(); return true; } return false; };
    const play = () => { if (i >= frames.length - 1) i = 0; timer = setInterval(() => { if (!next() || i >= frames.length - 1) { stop(); draw(); } }, 900); draw(); };
    function reset() {
      stop(); frames = []; answered = {}; i = 0;
      o.run({ ...c }, (f) => { if (frames.length >= 3000) throw new Error(`${sel}：超过 3000 帧，算法没停下来`); frames.push(structuredClone(f)); });
      if (o.after) { after.replaceChildren(); o.after({ ...c }, after, frames); }
      draw();
    }
    function draw() {
      const f = frames[i]; if (!f) return;
      const lines = typeof o.code === "function" ? o.code({ ...c }) : o.code || [], on = [].concat(f.line || []);
      code.replaceChildren(...lines.map((t, k) => h("span", { class: on.includes(k + 1) ? "cl on" : "cl" }, t || " "))); code.hidden = !lines.length;
      stage.replaceChildren(...(f.views || []).map(view));
      vars.replaceChildren(...Object.entries(f.vars || {}).map(([k, v]) => h("span", { class: "var" }, h("b", {}, k), ` = ${v}`)));
      note.textContent = f.note || "";
      pos.textContent = `第 ${i + 1} / ${frames.length} 步`;
      ask.className = "askbox"; ask.replaceChildren(); ask.hidden = !(f.ask && asking);
      if (!ask.hidden) {
        const a = answered[i];
        ask.append(h("p", { class: "q" }, `先猜：${f.ask.q}`), h("div", { class: "askopts" }, ...f.ask.opts.map((t, k) => { const b = B(t, () => { answered[i] = k; draw(); }, a == null ? "" : k === f.ask.a ? "right" : k === a ? "wrong" : "off"); b.disabled = a != null; return b; }), a == null ? B("跳过", () => { answered[i] = -1; draw(); }, "skip") : null));
        if (a != null) ask.append(h("p", { class: "why" }, (a === f.ask.a ? "猜对了。" : a < 0 ? "" : "不是这个。") + f.ask.why));
      }
      const st = o.stats ? o.stats({ ...c }, frames.slice(0, i + 1), frames) : [];
      stats.replaceChildren(...st.map(([l, v]) => h("div", { class: "stat" }, h("div", { class: "v" }, String(v)), h("div", { class: "l" }, l)))); stats.hidden = !st.length;
      bPrev.disabled = bFirst.disabled = i === 0; bNext.disabled = bEnd.disabled = i >= frames.length - 1; bPlay.textContent = timer ? "停" : "自动走";
    }
    const api = { set(k, v) { c[k] = v; const el = inputs[k]; if (el) { if (el.inp) { el.inp.value = v; el.querySelector("output").textContent = v; } else if (el.type === "checkbox") el.checked = !!v; else el.value = String(v); } reset(); }, next, prev: () => bPrev.onclick(), end: () => bEnd.onclick(), get i() { return i; }, get frames() { return frames; }, get values() { return { ...c }; } };
    root.pp = api; reset(); return api;
  }
  function view(v) {
    const box = h("div", { class: `vw vw-${v.k}` }, v.name ? h("div", { class: "vn" }, v.name) : null);
    const base = v.base || 0, D = v.data || [], cls = v.cls || {}, ptrs = {};
    for (const [n, p] of Object.entries(v.ptr || {})) (ptrs[p] = ptrs[p] || []).push(n);
    const out = (p) => v.range && (p < v.range[0] || p > v.range[1]);
    if (v.k === "arr" || v.k === "bits") {
      const row = h("div", { class: "cells" });
      D.forEach((x, k) => { const p = k + base; row.append(h("div", { class: "ac" }, v.k === "arr" ? h("span", { class: "pt" }, (ptrs[p] || []).join(" ")) : null, h("span", { class: `cell ${cls[p] || ""}${out(p) ? " out" : ""}${v.k === "bits" && x ? " one" : ""}` }, x === null || x === undefined || x === "" ? " " : String(x)), h("span", { class: "ix" }, String(p)))); });
      for (const p of Object.keys(ptrs)) if (+p < base || +p >= base + D.length) row[+p < base ? "prepend" : "append"](h("div", { class: "ac ghost" }, h("span", { class: "pt" }, ptrs[p].join(" ")), h("span", { class: "cell out" }, " "), h("span", { class: "ix" }, p)));
      box.append(row);
    } else if (v.k === "bars") {
      const hi = Math.max(0, ...D), lo = Math.min(0, ...D), H = 110, sc = H / (hi - lo || 1), row = h("div", { class: "cells bars" });
      D.forEach((x, k) => { const p = k + base, bar = h("i", { class: `bar ${cls[p] || ""}${out(p) ? " out" : ""}` }); bar.style.height = `${Math.max(2, Math.abs(x) * sc)}px`; bar.style.marginTop = `${(x >= 0 ? hi - x : hi) * sc}px`; const w = h("span", { class: "bw" }, bar); w.style.height = `${H + 4}px`; row.append(h("div", { class: "ac" }, h("span", { class: "pt" }, (ptrs[p] || []).join(" ")), w, h("span", { class: "bv" }, String(x)), h("span", { class: "ix" }, String(p)))); });
      box.append(row);
    } else if (v.k === "text") box.append(h("p", { class: "tx" }, ...v.parts.map((p) => (Array.isArray(p) ? h("mark", { class: p[1] }, p[0]) : p))));
    else if (v.k === "table") box.append(h("div", { class: "table-wrap" }, h("table", {}, v.head ? h("thead", {}, h("tr", {}, ...v.head.map((t) => h("th", {}, String(t))))) : null, h("tbody", {}, ...v.rows.map((r, a) => h("tr", {}, ...r.map((t, b) => h("td", { class: cls[`${a},${b}`] || "" }, String(t)))))))));
    else if (v.k === "tree") box.append(treeSvg(v.root));
    return box;
  }
  // x[1..n] 的堆画成树（x[0] 不用，和书里一样从 1 数）
  function heapTree(x, n, o = {}) {
    const mk = (i) => (i > n ? null : { v: x[i], id: i, cls: (o.cls || {})[i], ptr: Object.entries(o.ptr || {}).filter(([, p]) => p === i).map(([k]) => k).join(" "), l: mk(2 * i), r: mk(2 * i + 1) });
    return mk(1);
  }
  function treeSvg(t) {
    const NS = "http://www.w3.org/2000/svg", S = (tag, a, txt) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; };
    let n = 0, deep = 0; const pos = [], edges = [];
    (function go(a, d) { if (!a) return null; const L = go(a.l, d + 1), me = { a, d }; me.x = n++; deep = Math.max(deep, d); const R = go(a.r, d + 1); pos.push(me); for (const q of [L, R]) if (q) edges.push([me, q]); return me; })(t, 0);
    const DX = 27, DY = 48, W = Math.max(1, n) * DX + 16, H = (deep + 1) * DY + 18, X = (m) => 8 + DX / 2 + m.x * DX, Y = (m) => 28 + m.d * DY;
    const svg = S("svg", { class: `diagram treev${n > 15 ? " wide" : ""}`, viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": "二叉树" });
    for (const [a, b] of edges) svg.append(S("line", { x1: X(a), y1: Y(a), x2: X(b), y2: Y(b), class: "ln" }));
    for (const m of pos) { svg.append(S("circle", { cx: X(m), cy: Y(m), r: 12.5, class: `nd ${m.a.cls || ""}` }), S("text", { x: X(m), y: Y(m) + 4.5, "text-anchor": "middle" }, String(m.a.v)));
      if (m.a.ptr) svg.append(S("text", { x: X(m) + 13, y: Y(m) - 13, class: "ptl" }, m.a.ptr)); if (m.a.id) svg.append(S("text", { x: X(m), y: Y(m) + 24, "text-anchor": "middle", class: "t-m" }, String(m.a.id))); }
    return svg;
  }

  // 模拟器画曲线：PP.chart(el, opts) 把 el 的内容换成一张折线图（SVG，viewBox 宽取容器宽，320–640，手机上字不缩小；颜色走 style.css 的 --c1…--c6，深浅主题都清楚）。
  //   opts.series：[{ name: "库存", data: [y0, y1, …], c: 1, dash: false }]，data 的下标就是时间步（第 0 步是初值），c 是 1–6 的颜色号。
  //   opts.xlabel / opts.ylabel：轴名（中文，带单位，如「天」「辆」）；opts.dt：一步多长（默认 1），横轴刻度按 i*dt 标；
  //   opts.ymin / opts.ymax：纵轴范围（不给就按数据取，ymin 默认 0）；opts.marks：[{ x: 25, label: "需求 +10%" }] 竖虚线标记；
  //   opts.hlines：[{ y: 18, label: "设定 18°C" }] 横虚线；opts.height：画面高（默认按宽度定，220 起）。
  //   返回 { svg, y(v), x(i) }，要在图上再画点什么可以用。
  function chart(el, o) {
    const W = Math.round(Math.max(320, Math.min(640, el.clientWidth || 640))), H = o.height || Math.max(220, Math.round(W * 0.44)), L = W < 480 ? 44 : 56, R = 14, T = 26, B = 40;   // 画布宽跟着容器（320–640），手机上字不缩小
    const ser = (o.series || []).filter((s) => s && s.data && s.data.length);
    const n = Math.max(1, ...ser.map((s) => s.data.length - 1)), dt = o.dt || 1;
    const vals = ser.flatMap((s) => s.data).filter((v) => Number.isFinite(v));
    let lo = o.ymin != null ? o.ymin : Math.min(0, ...vals), hi = o.ymax != null ? o.ymax : Math.max(lo + 1, ...vals);
    if (o.ymax == null) hi = lo + (hi - lo) * 1.08;
    const step = niceStep((hi - lo) / 5); if (o.ymax == null) hi = Math.ceil(hi / step) * step;
    const x = (i) => L + ((W - L - R) * i) / n, y = (v) => T + (H - T - B) * (1 - (Math.min(hi, Math.max(lo, v)) - lo) / (hi - lo || 1));
    const NS = "http://www.w3.org/2000/svg";
    const S = (tag, a = {}, txt) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); if (txt != null) e.textContent = txt; return e; };
    const svg = S("svg", { class: "diagram chart", viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.title || ser.map((s) => s.name).join("、") });
    for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) {
      svg.append(S("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }), S("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end", class: "t-m" }, fmtN(v)));
    }
    const xs = niceStep((n * dt) / (W < 480 ? 4 : 6));
    for (let t = 0; t <= n * dt + 1e-9; t += xs) svg.append(S("text", { x: x(t / dt), y: H - B + 16, "text-anchor": "middle", class: "t-m" }, fmtN(t)));
    svg.append(S("line", { x1: L, x2: L, y1: T, y2: H - B, class: "ln" }), S("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, class: "ln" }));
    if (o.xlabel) svg.append(S("text", { x: W - R, y: H - 6, "text-anchor": "end", class: "t-m" }, o.xlabel));
    if (o.ylabel) svg.append(S("text", { x: 4, y: 13, class: "t-m" }, o.ylabel));
    for (const m of o.hlines || []) svg.append(S("line", { x1: L, x2: W - R, y1: y(m.y), y2: y(m.y), class: "ln-d" }), m.label ? S("text", { x: W - R - 4, y: y(m.y) - 5, "text-anchor": "end", class: "t-m" }, m.label) : null);
    for (const m of o.marks || []) svg.append(S("line", { x1: x(m.x / dt), x2: x(m.x / dt), y1: T, y2: H - B, class: "ln-d" }), m.label ? S("text", { x: x(m.x / dt) + 4, y: x(m.x / dt) - L < 90 ? T + 14 : 13, class: "t-m" }, m.label) : null);   // 标记靠左时放进图里，免得和纵轴名叠在一行
    for (const s of ser) {
      const d = s.data.map((v, i) => (Number.isFinite(v) ? `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}` : "")).join("");
      svg.append(S("path", { d, class: `ln s${s.c || 1}${s.dash ? " dash" : ""}`, "stroke-width": 2.5 }));
    }
    const lg = document.createElement("div"); lg.className = "chart-legend";
    for (const s of ser) lg.append(h("span", {}, h("i", { class: `k${s.c || 1}${s.dash ? " dash" : ""}` }), s.name));
    el.replaceChildren(svg, ser.length > 1 ? lg : "");
    return { svg, x, y };
  }
  function niceStep(r) { const p = Math.pow(10, Math.floor(Math.log10(r || 1))), f = r / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; }
  function fmtN(v) { const a = Math.abs(v); return a >= 1e4 ? `${+(v / 1e4).toFixed(1)}万` : a >= 100 || Number.isInteger(v) ? String(Math.round(v)) : String(+v.toFixed(2)); }

  document.addEventListener("DOMContentLoaded", () => {
    mountChrome(); mountLine(); wireSecmap(); wireGuess(document); wireNotes(); mountHome(); mountPath(); mountRecap();
    mountCollect("terms", ".concept", ".use"); mountCollect("drills", ".drill", null).then(wireKinds); mountCollect("today", ".today", null);
  });
  // 跨设备同步：模块在首页仓库里（/_home/sync.js），所有教程站共用。只在线上加载；本地预览要联调时设 localStorage["sync-dev"] = "1"
  // 上线前要把 pp- 加进 sync.js 的 PREFIXES 和 sync_server.py 的 KEY_RE，见 ~/tutorials-deploy/README.md。
  try { if (location.hostname === "t.miaowuao.cn" || localStorage.getItem("sync-dev")) document.head.append(Object.assign(document.createElement("script"), { src: "/_home/sync.js" })); } catch (e) {}
  window.PP = { h, LS, ROOT, href, label, isDone, chart, fmtN, stepper, heapTree, rng, parseNum };
})();
