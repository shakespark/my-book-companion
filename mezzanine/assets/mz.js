// The Mezzanine · 英文伴读：共享脚本。注入顶栏、页头、「这一页」的思绪带、页末导航、页脚；接管思绪地图和脚注地图（段名、在哪儿、英文开头、词数、打勾）、
// 英文词条的「记下」、「今天怎么看」的图例；首页目录、全书回顾（recap.html）、脚注总表（notes.html）、今天怎么看汇总（today.html）。
// 照 The 13th Hour 伴读的 th.js 改。段是本站分的（MZ_SECS，原书一章之内没有分隔），段号写 §章.段；脚注号全书连续 1–50，和读者电子书里的 {k} 一致。
// 页 id 是 MZ_PAGES 里的 01–09，另有主编页 00「开读之前」（MZ_EXTRA）。
// localStorage 键一律带 mz- 前缀（全站各教程同一个域名）：mz-done-页、mz-sec-段号、mz-fn-脚注号、mz-star-页-词条、mz-theme。
(() => {
  const SECS = window.MZ_SECS || {}, NOTES = window.MZ_NOTES || {}, PAGES = window.MZ_PAGES || [];
  const EXTRA = window.MZ_EXTRA || {};
  const READY = new Set(window.MZ_READY || []);
  const ROOT = document.currentScript.src.replace(/assets\/mz\.js.*$/, "");
  const WPM = 170; // 读者每分钟读多少个英文词（母语不是英文，长句多）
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
  const fmtT = (c) => { const m = Math.max(5, Math.round(c / WPM / 5) * 5); return m >= 60 ? `约 ${(m / 60).toFixed(1).replace(/\.0$/, "")} 小时` : `约 ${m} 分钟`; };
  const fmtW = (c) => (c < 100 ? "不到 100 词" : `约 ${Math.round(c / 100) * 100} 词`);
  const INTRO = Object.assign({ id: "00", chs: [], secs: [], fns: [], w: 0, fw: 0 }, EXTRA["00"] || {});
  const ALL = [INTRO, ...PAGES];
  const find = (id) => ALL.find((p) => p.id === id);
  const secsOf = (p) => p.secs.map((k) => SECS[k]).filter(Boolean);
  const href = (id) => `${ROOT}chapters/${id}.html`;
  const anchor = (k) => `s${k.replace(".", "-")}`;
  const label = (p) => (p.id === "00" ? "开读之前" : p.chs.length > 1 ? `第 ${p.chs[0]}–${p.chs[p.chs.length - 1]} 章` : `第 ${p.chs[0]} 章`);
  const title = (p) => (p.id === "00" || !p.t ? label(p) : `${label(p)} · ${p.t}`);
  const isDone = (id) => LS.get(`mz-done-${id}`) === "1";
  const pageId = () => document.body.dataset.page || null;
  const KINDS = { 此刻: ["now", "走向扶梯、站在扶梯上"], 午休: ["noon", "那个中午早些时候"], 从前: ["past", "小时候、上学、刚上班"], 后来: ["later", "那天以后"], 琢磨: ["muse", "没有时间，在想一件东西"] };
  const kindCls = (k) => (KINDS[k] ? `k-${KINDS[k][0]}` : "k-none");
  const VERDICTS = { 还成立: "他那句话今天照样说得通", 变了: "东西还在，他说的那一点不一样了", 没了: "东西或者那个场面基本见不到了", 说错了: "他的解释本来就站不住，和年代无关", 说不准: "没找到能下结论的材料" };

  const saved = LS.get("mz-theme");
  if (saved) document.documentElement.dataset.theme = saved;
  function themeBtn() {
    return h("button", { class: "btn", "aria-label": "切换深色/浅色", onclick() {
      const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      const next = dark ? "light" : "dark";
      document.documentElement.dataset.theme = next; LS.set("mz-theme", next);
    } }, "深/浅");
  }

  function mountChrome() {
    const id = pageId(), p = id && find(id);
    document.body.prepend(h("div", { class: "topbar" }, h("div", { class: "topbar-inner" },
      h("a", { class: "home", href: `${ROOT}index.html` }, "The Mezzanine · 英文伴读"),
      h("span", { class: "crumb" }, p ? title(p) : ""),
      themeBtn())));
    document.body.append(h("footer", { class: "site-footer" },
      h("a", { href: "https://beian.miit.gov.cn/", target: "_blank", rel: "noopener" }, "京ICP备18057656号-1")));
    if (!p) return;
    const main = document.querySelector("main");
    document.title = `${title(p)} · The Mezzanine 英文伴读`;
    main.prepend(h("div", { class: "chapter-head" },
      h("div", { class: "kicker" }, p.chs.length ? `Chapter ${p.chs.length > 1 ? `${p.chs[0]}–${p.chs[p.chs.length - 1]}` : p.chs[0]}` : "The Mezzanine"),
      h("h1", {}, p.chs.length && p.t ? `${label(p)}　${p.t}` : label(p)),
      p.chs.length ? h("div", { class: "badges" },
        h("span", { class: "badge" }, `正文 ${fmtW(p.w)}，脚注 ${p.fns.length} 条，${fmtW(p.fw)}`),
        h("span", { class: "badge" }, `连脚注${fmtT(p.w + p.fw)}`)) : null));
    const order = ALL.map((x) => x.id);
    const i = order.indexOf(id), prev = order[i - 1], next = order[i + 1];
    const done = h("button", { class: "btn" });
    const paint = () => { done.textContent = isDone(id) ? "✓ 已读完这一页" : "标记：这一页读完了"; done.setAttribute("aria-pressed", isDone(id)); };
    done.onclick = () => { LS.set(`mz-done-${id}`, isDone(id) ? null : "1"); paint(); };
    paint();
    main.append(h("div", { class: "chapter-end" }, done, h("div", { class: "nav" },
      prev && READY.has(prev) ? h("a", { class: "btn", href: href(prev) }, `← ${label(find(prev))}`) : null,
      h("a", { class: "btn", href: `${ROOT}index.html` }, "目录"),
      next && READY.has(next) ? h("a", { class: "btn primary", href: href(next) }, `${label(find(next))} →`) : null)));
  }

  // 思绪带：<div class="drift"></div>（章节页「这一页」的第一行；首页每页一条）。从左到右是读的顺序，宽度按词数；上面一道是正文，颜色是「在哪儿」；
  // 读到脚注记号就往下掉一格，下面一道是脚注。link 为假时只画不链（首页整条链到那一页）
  function band(p, link) {
    const box = h("div", { class: "band", role: "img", "aria-label": `思绪带：${secsOf(p).map((s) => `§${s.k}${s.kind || ""}`).join("、")}；脚注 ${p.fns.join("、")}` });
    const bit = (cls, w, tip, to, txt) => {
      const el = h(link ? "a" : "span", Object.assign({ class: cls, title: tip }, link ? { href: to, tabindex: "-1" } : {}), txt || "");
      el.style.flexGrow = w; box.append(el);
    };
    for (const s of secsOf(p)) {
      let from = 0;
      const seg = (w, first) => w > 0 && bit(`seg ${kindCls(s.kind)}${first ? " first" : ""}`, w, `§${s.k} ${s.t}`, `#${anchor(s.k)}`);
      s.fns.forEach(([n, at]) => {
        seg(at - from, from === 0); from = at;
        bit("fn", NOTES[n].w, `注 ${n}，${fmtW(NOTES[n].w)}`, `#fn-${n}`, NOTES[n].w >= 200 ? String(n) : "");
      });
      seg(s.w - from, from === 0);
    }
    return box;
  }
  const kindLegend = () => h("p", { class: "legend" }, ...Object.entries(KINDS).map(([k, [c, d]]) => h("span", {}, h("i", { class: `k-${c}` }), h("b", {}, k), ` ${d}`)), h("span", {}, h("i", { class: "fn" }), h("b", {}, "脚注"), " 往下掉的那些格"));
  function mountDrift() {
    const p = pageId() && find(pageId());
    for (const box of document.querySelectorAll(".drift")) {
      const of = box.dataset.of && find(box.dataset.of);   // 00 页拿某一页的带子当例子：只画不链
      if (of) { box.append(band(of, false), kindLegend()); continue; }
      if (p && p.chs.length) box.append(h("p", { class: "cap" }, "从左往右读，宽度按词数。上面一道是正文，下面一道是脚注；点一格跳到地图里那一条。"), band(p, true), kindLegend());
    }
  }

  const tick = (li, key, lab) => {
    const box = h("input", { type: "checkbox", "aria-label": lab });
    box.checked = LS.get(key) === "1"; li.classList.toggle("done", box.checked);
    box.onchange = () => { LS.set(key, box.checked ? "1" : null); li.classList.toggle("done", box.checked); };
    return box;
  };
  // 思绪地图：作者只写 <li data-sec="1.2"><span class="what">…</span></li>，段号、段名、在哪儿、英文开头、词数、这一段挂的脚注都从 MZ_SECS 补上
  function wireSecmap() {
    for (const li of document.querySelectorAll(".secmap li[data-sec]")) {
      const s = SECS[li.dataset.sec];
      if (!s) continue;
      li.id = anchor(s.k);
      li.prepend(tick(li, `mz-sec-${s.k}`, `§${s.k} 读过了`), h("span", { class: "k" }, `§${s.k}`),
        h("b", {}, s.t, s.kind ? h("span", { class: `kind ${kindCls(s.kind)}` }, s.kind) : null, h("span", { class: "w" }, `${fmtW(s.w)}`)),
        h("span", { class: "en" }, `书里搜：${s.en}`));
      if (s.fns.length) li.append(h("span", { class: "fns" }, "脚注 ", ...s.fns.map(([n]) => h("a", { href: `#fn-${n}` }, `{${n}}`))));
    }
  }
  // 脚注地图：作者只写 <li data-fn="2" data-do="停|跳"><span class="what">…</span></li>，号、开头词、词数、挂在哪一句后面由脚本补
  function wireFnmap(root, back) {
    for (const li of root.querySelectorAll(".fnmap li[data-fn]")) {
      const n = li.dataset.fn, f = NOTES[n];
      if (!f) continue;
      const stop = li.dataset.do === "停";
      li.id = `fn-${n}`;
      li.prepend(tick(li, `mz-fn-${n}`, `注 ${n} 读过了`), h("span", { class: "k" }, `{${n}}`),
        h("b", {}, h("span", { class: `do ${stop ? "stop" : "skip"}` }, stop ? "停下来读" : "可先跳过"), h("span", { class: "w" }, `${fmtW(f.w)}`),
          h("a", { class: "sec", href: back ? `${back}#fn-${n}` : `#${anchor(f.sec)}` }, `§${f.sec}`)),
        h("span", { class: "en" }, `开头：${f.en}`));
      if (!back) li.append(h("span", { class: "fns" }, `记号在「…${f.at}」后面`));
    }
  }
  function wireToday() {
    const ns = [...document.querySelectorAll(".now[data-v]")];
    const h2 = [...document.querySelectorAll("h2")].find((x) => x.textContent === "今天怎么看");
    if (h2 && ns.length) verdictLegend(h2);
    ns.forEach(tagNow);
  }
  const tagNow = (n) => n.querySelector("h4")?.append(h("span", { class: "v", "data-v": n.dataset.v }, n.dataset.v));
  const verdictLegend = (after) => after.after(h("p", { class: "legend" }, "标签判的是每张卡里「他说的」那一句：", ...Object.entries(VERDICTS).map(([k, d]) => h("span", {}, h("b", { class: "v", "data-v": k }, k), ` ${d}`))));

  // 词条：<div class="entry [trap]"><div class="en">…</div><div class="loc" data-p="段号">…</div>…</div>。「记下」存 mz-star-页-词条，首页和跨书词本（/_home/words.html）汇总
  function wireEntries() {
    const entries = [...document.querySelectorAll(".entry")];
    if (!entries.length) return;
    const id = pageId();
    const count = h("span", { class: "count" });
    const mk = (lab, cls) => h("button", { class: "btn", "aria-pressed": String(!cls), onclick(e) {
      document.body.classList.remove("only-traps", "only-starred");
      if (cls) document.body.classList.add(cls);
      bar.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === e.currentTarget)));
    } }, lab);
    const bar = h("div", { class: "toolbar" }, mk("全部", ""), mk("只看「每个字都认识」", "only-traps"), mk("只看我记下的", "only-starred"), count);
    const ws = [...document.querySelectorAll("h2")].find((x) => x.textContent === "原文里的词和句");
    (ws ? ws.nextElementSibling : entries[0]).after(bar, h("p", { class: "empty-note" }, "还没有记下任何词条。回到「全部」，点词条右边的「记下」。"));
    const refresh = () => {
      const k = entries.filter((e) => e.classList.contains("starred")).length;
      document.body.classList.toggle("none-starred", k === 0);
      count.textContent = `共 ${entries.length} 条 · 已记下 ${k}`;
    };
    for (const e of entries) {
      const en = e.querySelector(".en"), text = en.textContent.trim();
      const key = `mz-star-${id}-${text}`;
      if (e.classList.contains("trap")) en.append(h("span", { class: "tag" }, "每个字都认识"));
      const btn = h("button", { class: "btn star" });
      const paint = () => { btn.textContent = e.classList.contains("starred") ? "已记下" : "记下"; };
      if (LS.get(key)) e.classList.add("starred");
      btn.onclick = () => {
        const on = e.classList.toggle("starred");
        LS.set(key, on ? JSON.stringify({ zh: e.querySelector(".zh")?.textContent.trim() || "" }) : null);
        paint(); refresh();
      };
      paint(); en.after(btn);
    }
    refresh();
  }

  // 首页：目录、进度，每页一条思绪带
  function mountHome() {
    const toc = document.getElementById("toc");
    if (!toc) return;
    for (const p of ALL) {
      const ready = READY.has(p.id), c = p.chs.length;
      toc.append(h("li", {}, h("a", Object.assign({ class: (isDone(p.id) ? "done " : "") + (ready ? "" : "todo") }, ready ? { href: href(p.id) } : {}),
        h("span", { class: "n" }, isDone(p.id) ? "✓" : c ? p.id : "·"),
        h("span", { class: "t" }, c ? `${label(p)}　${p.t || ""}` : label(p)),
        h("span", { class: "b" }, h("span", { class: "badge" }, !ready ? "待写" : c ? fmtT(p.w + p.fw) : "先看")),
        p.d ? h("span", { class: "d" }, p.d) : null, c ? band(p, false) : null)));
    }
    const doneN = PAGES.filter((p) => isDone(p.id)).length, pr = document.getElementById("progress");
    if (pr) pr.append(h("div", { class: "progress" }, Object.assign(h("i"), { style: `width:${(100 * doneN) / PAGES.length}%` })), h("p", { class: "lede" }, `已读完 ${doneN} / ${PAGES.length} 页。每一页下面那条带子是这一页的思绪：上面一道是正文，下面一道是脚注，宽度按词数。`), kindLegend());
  }

  async function fetchPage(id) {
    try { return new DOMParser().parseFromString(await (await fetch(href(id))).text(), "text/html"); } catch { return null; }
  }
  // 汇总页：按页抓已收的页里的一节，做完各自的处理再放进来
  async function collect(boxId, pick) {
    const box = document.getElementById(boxId);
    if (!box) return;
    let shown = 0;
    for (const p of PAGES) {
      if (!READY.has(p.id)) continue;
      const doc = await fetchPage(p.id), got = doc && pick(doc, p);
      if (!got || !got.length) continue;
      box.append(h("section", { class: "recap-ch" }, h("h3", {}, h("a", { href: href(p.id) }, title(p))), ...got)); shown++;
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }
  const grab = (doc, sel) => [...doc.querySelectorAll(sel)].map((x) => document.importNode(x, true));
  const linkSecs = (els, p) => { for (const e of els) for (const a of e.querySelectorAll(".sec")) { const k = a.textContent.replace("§", "").trim(); a.replaceWith(h("a", { class: "sec", href: `${href(p.id)}#${anchor(k)}` }, a.textContent)); } return els; };
  function mountCollections() {
    collect("recap", (d, p) => linkSecs(grab(d, ".recall-line, .recall"), p));
    collect("today", (d, p) => { const c = linkSecs(grab(d, ".now"), p); c.forEach(tagNow); return c; });
    collect("notes", (d, p) => { const c = grab(d, ".fnmap"); c.forEach((ol) => wireFnmap(h("div", {}, ol), href(p.id))); return c; });
    const t = document.getElementById("today"); if (t) verdictLegend(t.previousElementSibling);
  }

  document.addEventListener("DOMContentLoaded", () => {
    mountChrome(); mountDrift(); wireSecmap(); wireFnmap(document); wireToday(); wireEntries(); mountHome(); mountCollections();
    if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
  });
  // 跨设备同步：模块在首页仓库里（/_home/sync.js），所有教程站共用。只在线上加载；本地预览要联调时设 localStorage["sync-dev"] = "1"
  // 上线前要把 mz- 加进 sync.js 的 PREFIXES 和 sync_server.py 的 KEY_RE，见 ~/tutorials-deploy/README.md。
  try { if (location.hostname === "t.miaowuao.cn" || localStorage.getItem("sync-dev")) document.head.append(Object.assign(document.createElement("script"), { src: "/_home/sync.js" })); } catch (e) {}
  window.MZ = { h, LS, ROOT, href, label, isDone };
})();
