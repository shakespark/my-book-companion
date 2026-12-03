// 艺术创造学 · 导读：共享脚本。注入顶栏、页头、「这一页在全书的哪里」、页末导航、页脚；接管分节地图（节名、开头几个字、字数、档、打勾）、本地笔记；
// 首页目录、全书最短读法（00 页和首页的 #path）、全书回顾（recap.html）和两个汇总页：概念（terms.html）、今天怎么看（today.html）。
// 照乡土中国导读的 xt.js 改；读者读的是书库里那本中文电子版，地标是每节开头的几个字（一字不差，在电子书里搜）。
// 页 id 是 AC_PAGES 里的 id（yl 引论，篇号 0；01–11 十一章），另有主编页 00「开读之前」（AC_EXTRA）。
// 节是原书的小节（lab 一、二…；第一个小节之前的正文 lab「开篇」），底稿把长的小节按段号拆开时 lab 写成「一·1」「一·2」。data-sec 写节表里的 k。
// localStorage 键一律带 ac- 前缀（全站各教程同一个域名）：ac-done-页、ac-sec-页-节号、ac-note-页-…、ac-theme。
(() => {
  const PARTS = window.AC_PARTS || [], CH = window.AC_CHAPTERS || [], SECS = window.AC_SECS || {}, PAGES = window.AC_PAGES || [];
  const EXTRA = window.AC_EXTRA || {};
  const READY = new Set(window.AC_READY || []);
  const ROOT = document.currentScript.src.replace(/assets\/ac\.js.*$/, "");
  const CPM = 400; // 读者每分钟读多少个汉字（理论书，引文多，比读散文慢一点）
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
  const fmtT = (c) => { const m = Math.max(5, Math.round(c / CPM / 5) * 5); return m >= 60 ? `约 ${(m / 60).toFixed(1).replace(/\.0$/, "")} 小时` : `约 ${m} 分钟`; };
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
  const CN = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一"];
  const chName = (c) => (c.n === 0 ? "引论" : `第${CN[c.n]}章`);
  const label = (p) => (p.id === "00" ? "开读之前" : chName(chOf(p)));
  const title = (p) => (p.ch >= 0 ? `${label(p)} · ${chOf(p).t}` : label(p));
  const secName = (s) => (s.t ? `${s.on} · ${s.t}` : s.on);
  const onNames = (p) => [...new Set(secsOf(p).filter((s) => !s.lab.startsWith("开篇")).map((s) => s.on))].join(" · "); // 原书小节名（拆开的小节只列一次）
  const zsText = (s) => `开头：「${s.zs}」`;
  const zsLoc = (s) => h("span", { class: "zhh" }, zsText(s));
  const isDone = (id) => LS.get(`ac-done-${id}`) === "1";
  const secDone = (id, k) => LS.get(`ac-sec-${id}-${k}`) === "1";
  const pageId = () => document.body.dataset.page || null;

  const saved = LS.get("ac-theme");
  if (saved) document.documentElement.dataset.theme = saved;
  function themeBtn() {
    return h("button", { class: "btn", "aria-label": "切换深色/浅色", onclick() {
      const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      const next = dark ? "light" : "dark";
      document.documentElement.dataset.theme = next; LS.set("ac-theme", next);
    } }, "深/浅");
  }

  function mountChrome() {
    const id = pageId(), p = id && find(id);
    document.body.prepend(h("div", { class: "topbar" }, h("div", { class: "topbar-inner" },
      h("a", { class: "home", href: `${ROOT}index.html` }, "艺术创造学 · 导读"),
      h("span", { class: "crumb" }, p ? title(p) : ""),
      themeBtn())));
    document.body.append(h("footer", { class: "site-footer" },
      h("a", { href: "https://beian.miit.gov.cn/", target: "_blank", rel: "noopener" }, "京ICP备18057656号-1")));
    if (!p) return;
    const main = document.querySelector("main");
    document.title = `${title(p)} · 艺术创造学导读`;
    const c = chOf(p);
    const core = secsOf(p).filter((s) => s.tier === "先读");
    main.prepend(h("div", { class: "chapter-head" },
      h("div", { class: "kicker" }, c ? `余秋雨《艺术创造学》　${chName(c)}` : "余秋雨《艺术创造学》"),
      h("h1", {}, p.ch >= 0 ? `${label(p)}　${c.t}` : p.t || label(p)),
      c && p.t ? h("p", { class: "zhtitle" }, p.t) : null,
      c ? h("ul", { class: "secnames" }, ...secsOf(p).map((s) => h("li", {}, h("span", { class: "k" }, s.lab), secName(s), h("span", { class: "en" }, `　${zsText(s)}`)))) : null,
      c ? h("div", { class: "badges" },
        h("span", { class: "badge" }, `原文约 ${fmtZ(zw(p))}，${fmtT(zw(p))}`),
        core.length && core.length < secsOf(p).length ? h("span", { class: "badge t-先读" }, `只读「先读」${fmtT(sum(core, (s) => s.zw))}`) : null) : null));
    const order = ALL.map((x) => x.id);
    const i = order.indexOf(id), prev = order[i - 1], next = order[i + 1];
    const done = h("button", { class: "btn" });
    const paint = () => { done.textContent = isDone(id) ? "✓ 已读完这一页" : "标记：这一页读完了"; done.setAttribute("aria-pressed", isDone(id)); };
    done.onclick = () => { LS.set(`ac-done-${id}`, isDone(id) ? null : "1"); paint(); };
    paint();
    main.append(h("div", { class: "chapter-end" }, done, h("div", { class: "nav" },
      prev && READY.has(prev) ? h("a", { class: "btn", href: href(prev) }, `← ${label(find(prev))}`) : null,
      h("a", { class: "btn", href: `${ROOT}index.html` }, "目录"),
      next && READY.has(next) ? h("a", { class: "btn primary", href: href(next) }, `${label(find(next))} →`) : null)));
  }

  // 「读之前」里的 <div class="linehere"></div>：全书五段（本站分的，原书没有「部」），这一页所在的段高亮并列出它的章；下面列这一页每节的档和作用（AC_SECS 的 tier、line）
  function mountLine() {
    const box = document.querySelector(".linehere"), id = pageId(), p = id && find(id);
    if (!box || !p) return;
    const c = chOf(p);
    const band = h("ol", { class: "lineband" });
    for (const pt of PARTS) band.append(h("li", { class: c && c.part === pt.n ? "here" : "" }, h("b", {}, pt.zh), pt.sub ? h("span", {}, pt.sub) : null));
    const chs = c ? CH.filter((x) => x.part === c.part) : [];
    const chl = h("p", { class: "linechs" }, ...chs.flatMap((x, j) => [j ? "　" : null, x.n === c.n ? h("b", {}, x.t) : `${x.t}`]));
    const list = h("ul", { class: "linesecs" }, ...secsOf(p).map((s) => h("li", {}, h("span", { class: "k" }, s.lab), tierTag(s.tier), s.line || secName(s))));
    box.append(...[h("p", { class: "cap" }, "全书五段（本站分的）", READY.has("00") ? h("a", { href: `${href("00")}#map` }, "　看全书地图 →") : null), band, chs.length > 1 ? chl : null, list.children.length ? list : null].filter((x) => x != null));
  }

  // 分节地图：作者只写 <li data-sec="k"><span class="what">…</span></li>，节名、开头几个字、字数、档、勾选框都从 AC_SECS 补上
  function wireSecmap() {
    const id = pageId(), p = id && find(id), ol = document.querySelector(".secmap");
    if (!ol || !p) return;
    const secs = secsOf(p);
    for (const li of ol.querySelectorAll("li[data-sec]")) {
      const k = li.dataset.sec, key = `ac-sec-${id}-${k}`, s = secs.find((x) => x.k === k);
      if (!s) continue;
      const box = h("input", { type: "checkbox", "aria-label": `${s.lab} 读过了` });
      box.checked = secDone(id, k); li.classList.toggle("done", box.checked);
      box.onchange = () => { LS.set(key, box.checked ? "1" : null); li.classList.toggle("done", box.checked); };
      li.prepend(box, h("span", { class: "k" }, s.lab), h("b", {}, secName(s), tierTag(s.tier), h("span", { class: "w" }, `约 ${Math.round(s.zw / 100) * 100} 字`)), zsLoc(s));
      if (s.tier) li.classList.add(`t-${s.tier}`);
    }
    const by = (t) => secs.filter((s) => s.tier === t);
    if (secs.some((s) => s.tier)) ol.before(h("p", { class: "pathline" }, ...TIERS.filter((t) => by(t).length).flatMap((t, i) => [i ? "　" : null, tierTag(t), ` ${by(t).length} 节，${fmtT(sum(by(t), (s) => s.zw))}`])));
  }
  const secProgress = (p) => {
    const k = p.secs.filter((s) => secDone(p.id, s)).length;
    return k && !isDone(p.id) ? h("span", { class: "sp" }, `　已读 ${k} 节`) : null;
  };

  // 本地笔记：<textarea class="note" data-key="04-oneline">，输入即存到本机（键 ac-note-04-oneline）
  function wireNotes() {
    for (const el of document.querySelectorAll("input.note, textarea.note")) {
      const key = `ac-note-${el.dataset.key}`;
      el.value = LS.get(key) || "";
      let tip = null;
      if (el.tagName === "TEXTAREA") { tip = h("div", { class: "note-tip" }, el.value ? "已保存在本机浏览器" : "写下来会自动保存在本机浏览器"); el.after(tip); }
      let t = null;
      el.addEventListener("input", () => { clearTimeout(t); t = setTimeout(() => { LS.set(key, el.value.trim() ? el.value : null); if (tip) tip.textContent = "已保存在本机浏览器"; }, 400); });
    }
  }

  // 首页：按五段分组的目录、进度
  function mountHome() {
    const toc = document.getElementById("toc");
    if (!toc) return;
    toc.append(item(INTRO));
    for (const pt of PARTS) {
      const ps = PAGES.filter((x) => chOf(x).part === pt.n);
      if (!ps.length) continue;
      toc.append(h("li", { class: "blk" }, pt.zh, pt.sub ? h("span", { class: "te" }, `　${pt.sub}`) : null));
      for (const p of ps) toc.append(item(p));
    }
    function item(p) {
      const ready = READY.has(p.id), names = p.ch >= 0 ? onNames(p) : p.t;
      const core = secsOf(p).filter((s) => s.tier === "先读");
      return h("li", {}, h("a", Object.assign({ class: (isDone(p.id) ? "done " : "") + (ready ? "" : "todo") }, ready ? { href: href(p.id) } : {}),
        h("span", { class: "n" }, isDone(p.id) ? "✓" : p.id === "00" ? "·" : p.id === "yl" ? "引" : p.id.replace(/^0/, "")),
        h("span", { class: "t" }, p.ch >= 0 ? `${label(p)}　${chOf(p).t}` : label(p), h("span", { class: "te" }, names)),
        h("span", { class: "b" }, ...(p.ch < 0 ? [] : ready ? [h("span", { class: "badge" }, `约 ${fmtZ(zw(p))}`), core.length ? h("span", { class: "badge t-先读" }, `先读 ${fmtT(sum(core, (s) => s.zw))}`) : null] : [h("span", { class: "badge" }, "待写")])),
        p.d ? h("span", { class: "d" }, p.d, p.ch >= 0 ? secProgress(p) : null) : null));
    }
    const doneN = PAGES.filter((p) => isDone(p.id)).length;
    const pr = document.getElementById("progress");
    if (pr) pr.append(h("div", { class: "progress" }, Object.assign(h("i"), { style: `width:${(100 * doneN) / PAGES.length}%` })), h("p", { class: "lede" }, `已读完 ${doneN} / ${PAGES.length} 页`));
  }

  // 全书最短读法（00 页和首页的 #path）：所有「先读」的节，按书里的顺序，带开头几个字（在电子书里搜）和时间；读过的节打勾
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
        h("span", { class: "where" }, `${chName(chOf(p))}「${chOf(p).t}」${s.lab}`),
        h("b", {}, secName(s)), h("span", { class: "en" }, zsText(s)),
        h("span", { class: "w" }, `约 ${Math.round(s.zw / 100) * 100} 字`),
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
      const pt = PARTS[chOf(p).part];
      if (pt.n !== lastPart) { lastPart = pt.n; box.append(h("h2", { class: "recap-part" }, pt.zh)); }
      for (const a of items.querySelectorAll(".sec")) a.replaceWith(h("a", { class: "sec", href: href(p.id) }, a.textContent));
      box.append(h("section", { class: "recap-ch" },
        h("h3", {}, h("a", { href: href(p.id) }, title(p))),
        h("p", { class: "lede" }, onNames(p)),
        line ? document.importNode(line, true) : null, document.importNode(items, true),
        verdict ? document.importNode(verdict, true) : null));
      shown++;
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }
  // 汇总页：terms.html 的 #terms 收 .concept；today.html 的 #today 收 .today。按原书顺序，链回原页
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
        box.append(node); shown++;
      }
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }


  document.addEventListener("DOMContentLoaded", () => {
    mountChrome(); mountLine(); wireSecmap(); wireNotes(); mountHome(); mountPath(); mountRecap();
    mountCollect("terms", ".concept", ".use"); mountCollect("today", ".today", null);
  });
  // 跨设备同步：模块在首页仓库里（/_home/sync.js），所有教程站共用。只在线上加载；本地预览要联调时设 localStorage["sync-dev"] = "1"
  // 上线前要把 ac- 加进 sync.js 的 PREFIXES 和 sync_server.py 的 KEY_RE，见 ~/tutorials-deploy/README.md。
  try { if (location.hostname === "t.miaowuao.cn" || localStorage.getItem("sync-dev")) document.head.append(Object.assign(document.createElement("script"), { src: "/_home/sync.js" })); } catch (e) {}
  window.AC = { h, LS, ROOT, href, label, isDone };
})();
