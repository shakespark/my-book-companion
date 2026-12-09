// The 13th Hour · 英文伴读：共享脚本。注入顶栏、页头、「这一小时」的钟带、页末导航、页脚；接管分节地图（节名、谁的场面、原书时间戳、英文开头、词数、打勾）、
// 英文词条的「记下」、本地笔记；首页目录、全书回顾（recap.html）和四个汇总页：时间线（timeline.html）、伏笔和回声（clues.html）、译本删改（zh.html）、人物（people.html）。
// 照 The Art of Self-Improvement 导读的 si.js 改：读者读英文 Kindle，地图给每节开头几个英文词（全书唯一，读者在 Kindle 里搜）。
// 章号倒着排：读的顺序是 12、11 … 1、13（TH_PAGES 的顺序就是阅读顺序）。每到整点 Nick 退回两小时、重活那一小时，所以一章比一章早一小时。节就是原书的场景分隔（TH_SECS）。
// 页 id 是 TH_PAGES 里的 id（12、05a、02c…），另有主编页 00「开读之前」（TH_EXTRA）。
// localStorage 键一律带 th- 前缀（全站各教程同一个域名）：th-done-页、th-sec-页-节号、th-star-页-词条、th-note-页-…、th-theme。
(() => {
  const CH = window.TH_CHAPTERS || [], SECS = window.TH_SECS || {}, PAGES = window.TH_PAGES || [];
  const EXTRA = window.TH_EXTRA || {};
  const READY = new Set(window.TH_READY || []);
  const ROOT = document.currentScript.src.replace(/assets\/th\.js.*$/, "");
  const WPM = 180; // 读者每分钟读多少个英文词（母语不是英文，小说读得快些）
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
  const fmtT = (c) => { const m = Math.max(5, Math.round(c / WPM / 5) * 5); return m >= 60 ? `约 ${(m / 60).toFixed(1).replace(/\.0$/, "")} 小时` : `约 ${m} 分钟`; };
  const fmtW = (c) => (c < 100 ? "不到 100 词" : `${Math.round(c / 100) * 100} 词`);
  const extra = (id) => Object.assign({ id, ch: -1, secs: [] }, EXTRA[id] || {});
  const INTRO = extra("00");
  const ALL = [INTRO, ...PAGES];
  const find = (id) => ALL.find((p) => p.id === id);
  const chOf = (p) => CH.find((c) => c.n === p.ch);
  const secsOf = (p) => p.secs.map((k) => (SECS[pad(p.ch)] || []).find((s) => s.k === String(k))).filter(Boolean);
  const wc = (p) => sum(secsOf(p), (s) => s.w);
  const href = (id) => `${ROOT}chapters/${id}.html`;
  const sibsOf = (p) => PAGES.filter((x) => x.ch === p.ch);
  const clock = (c) => { const hh = Math.floor(c.h), mm = Math.round((c.h - hh) * 60); return `${hh > 12 ? hh - 12 : hh}:${pad(mm)} ${hh >= 12 ? "pm" : "am"}`; };
  const label = (p) => {
    if (p.id === "00") return "开读之前";
    const c = chOf(p), s = sibsOf(p);
    return c.t + (s.length > 1 ? `（${s.indexOf(p) + 1}/${s.length}）` : "");
  };
  const title = (p) => (p.ch >= 0 ? `${label(p)} · ${p.t || ""}`.replace(/ · $/, "") : label(p));
  const isDone = (id) => LS.get(`th-done-${id}`) === "1";
  const secDone = (id, k) => LS.get(`th-sec-${id}-${k}`) === "1";
  const pageId = () => document.body.dataset.page || null;

  const saved = LS.get("th-theme");
  if (saved) document.documentElement.dataset.theme = saved;
  function themeBtn() {
    return h("button", { class: "btn", "aria-label": "切换深色/浅色", onclick() {
      const dark = document.documentElement.dataset.theme ? document.documentElement.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
      const next = dark ? "light" : "dark";
      document.documentElement.dataset.theme = next; LS.set("th-theme", next);
    } }, "深/浅");
  }

  function mountChrome() {
    const id = pageId(), p = id && find(id);
    document.body.prepend(h("div", { class: "topbar" }, h("div", { class: "topbar-inner" },
      h("a", { class: "home", href: `${ROOT}index.html` }, "The 13th Hour · 英文伴读"),
      h("span", { class: "crumb" }, p ? title(p) : ""),
      themeBtn())));
    document.body.append(h("footer", { class: "site-footer" },
      h("a", { href: "https://beian.miit.gov.cn/", target: "_blank", rel: "noopener" }, "京ICP备18057656号-1")));
    if (!p) return;
    const main = document.querySelector("main");
    document.title = `${title(p)} · The 13th Hour 英文伴读`;
    const c = chOf(p);
    const sibs = c ? sibsOf(p) : [];
    main.prepend(h("div", { class: "chapter-head" },
      h("div", { class: "kicker" }, c ? `Chapter ${c.n === 13 ? "13 + Epilogue" : c.n}　·　${c.stamp}` : "The 13th Hour"),
      h("h1", {}, p.ch >= 0 ? `${label(p)}　${p.t || ""}` : p.t || label(p)),
      c ? h("div", { class: "badges" },
        h("span", { class: "badge" }, `${p.secs.length} 个场景，约 ${fmtW(wc(p))}，${fmtT(wc(p))}`),
        sibs.length > 1 ? h("span", { class: "badge" }, `这一章分 ${sibs.length} 页，这是第 ${sibs.indexOf(p) + 1} 页`) : null) : null));
    const order = ALL.map((x) => x.id);
    const i = order.indexOf(id), prev = order[i - 1], next = order[i + 1];
    const done = h("button", { class: "btn" });
    const paint = () => { done.textContent = isDone(id) ? "✓ 已读完这一页" : "标记：这一页读完了"; done.setAttribute("aria-pressed", isDone(id)); };
    done.onclick = () => { LS.set(`th-done-${id}`, isDone(id) ? null : "1"); paint(); };
    paint();
    main.append(h("div", { class: "chapter-end" }, done, h("div", { class: "nav" },
      prev && READY.has(prev) ? h("a", { class: "btn", href: href(prev) }, `← ${label(find(prev))}`) : null,
      h("a", { class: "btn", href: `${ROOT}index.html` }, "目录"),
      next && READY.has(next) ? h("a", { class: "btn primary", href: href(next) }, `${label(find(next))} →`) : null)));
  }

  // 钟带：<div class="clock"></div>（章节页「这一小时」的第一行，timeline.html 每章一条也用它）。
  // 十三格按阅读顺序从左到右：第 12 章（晚 9:22）往回走到第 1 章（早 10 点），最后一格是第 13 章（晚 10 点）。这一章的格高亮，读完的章打勾。
  function clockBand(cur) {
    const band = h("ol", { class: "clockband" });
    for (const c of CH) {
      const pg = PAGES.filter((x) => x.ch === c.n), done = pg.length && pg.every((x) => isDone(x.id));
      const cell = h("li", { class: (c.n === cur ? "here " : "") + (done ? "done " : "") + (c.n === 13 ? "last" : "") }, h("b", {}, c.n === 13 ? "13" : String(c.n)), h("span", {}, clock(c)));
      band.append(cell);
    }
    return band;
  }
  function mountClock() {
    const id = pageId(), p = id && find(id);
    for (const box of document.querySelectorAll(".clock")) {
      const cur = box.dataset.ch ? +box.dataset.ch : p && p.ch;
      box.append(h("p", { class: "cap" }, "读的顺序从左往右，书里的钟往回走：每到整点 Nick 退回两小时、重活那一小时，一章比一章早一小时；最后一格回到晚上 10 点", READY.has("00") ? h("a", { href: `${href("00")}#clock` }, "　怎么读这条钟带 →") : null), clockBand(cur));
      if (p && p.ch >= 0 && !box.dataset.ch) {
        box.append(h("ul", { class: "clocksecs" }, ...secsOf(p).map((s) => h("li", {}, h("span", { class: "k" }, s.lab), s.stamp ? h("span", { class: "stamp" }, s.stamp) : null, s.who ? h("span", { class: "who-tag" }, s.who) : null, s.t))));
      }
    }
  }

  // 分节地图：作者只写 <li data-sec="k"><span class="what">…</span></li>，节号、节名、谁的场面、时间戳、英文开头、词数、勾选框都从 TH_SECS 补上
  function wireSecmap() {
    const id = pageId(), p = id && find(id), ol = document.querySelector(".secmap");
    if (!ol || !p) return;
    const secs = secsOf(p);
    for (const li of ol.querySelectorAll("li[data-sec]")) {
      const k = li.dataset.sec, key = `th-sec-${id}-${k}`, s = secs.find((x) => x.k === k);
      if (!s) continue;
      const box = h("input", { type: "checkbox", "aria-label": `${s.lab} 读过了` });
      box.checked = secDone(id, k); li.classList.toggle("done", box.checked);
      box.onchange = () => { LS.set(key, box.checked ? "1" : null); li.classList.toggle("done", box.checked); };
      li.prepend(box, h("span", { class: "k" }, s.lab), h("b", {}, s.t, s.who ? h("span", { class: "who-tag" }, s.who) : null, s.stamp ? h("span", { class: "stamp" }, s.stamp) : null, h("span", { class: "w" }, `约 ${fmtW(s.w)}`)), h("span", { class: "en" }, `Kindle 搜：${s.en}`));
    }
  }
  const secProgress = (p) => {
    const k = p.secs.filter((s) => secDone(p.id, s)).length;
    return k && !isDone(p.id) ? h("span", { class: "sp" }, `　已读 ${k} 个场景`) : null;
  };

  // 词条：<div class="entry [trap]"><div class="en">…</div><div class="loc" data-p="段号">…</div>…</div>。「记下」存 th-star-页-词条，首页和跨书词本（/_home/words.html）汇总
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
      const key = `th-star-${id}-${text}`;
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

  // 本地笔记：<textarea class="note" data-key="10-oneline">，输入即存到本机（键 th-note-10-oneline）
  function wireNotes() {
    for (const el of document.querySelectorAll("input.note, textarea.note")) {
      const key = `th-note-${el.dataset.key}`;
      el.value = LS.get(key) || "";
      let tip = null;
      if (el.tagName === "TEXTAREA") { tip = h("div", { class: "note-tip" }, el.value ? "已保存在本机浏览器" : "写下来会自动保存在本机浏览器"); el.after(tip); }
      let t = null;
      el.addEventListener("input", () => { clearTimeout(t); t = setTimeout(() => { LS.set(key, el.value.trim() ? el.value : null); if (tip) tip.textContent = "已保存在本机浏览器"; }, 400); });
    }
  }

  // 首页：按阅读顺序的目录（一章一格，章下面是页）、进度、钟带
  function mountHome() {
    const toc = document.getElementById("toc");
    if (!toc) return;
    toc.append(item(INTRO));
    for (const c of CH) {
      const ps = PAGES.filter((x) => x.ch === c.n);
      if (ps.length > 1) toc.append(h("li", { class: "blk" }, `${c.t}　${clock(c)}`, h("span", { class: "te" }, `　Chapter ${c.n}，这一章分 ${ps.length} 页`)));
      for (const p of ps) toc.append(item(p));
    }
    function item(p) {
      const ready = READY.has(p.id), c = p.ch >= 0 && chOf(p);
      const names = c ? secsOf(p).map((s) => s.t).filter(Boolean).join(" · ") : p.d;
      return h("li", {}, h("a", Object.assign({ class: (isDone(p.id) ? "done " : "") + (ready ? "" : "todo") }, ready ? { href: href(p.id) } : {}),
        h("span", { class: "n" }, isDone(p.id) ? "✓" : c ? clock(c) : "·"),
        h("span", { class: "t" }, c ? `${label(p)}　${p.t || ""}` : label(p), h("span", { class: "te" }, names)),
        h("span", { class: "b" }, ...(!c ? [] : ready ? [h("span", { class: "badge" }, `约 ${fmtW(wc(p))}`)] : [h("span", { class: "badge" }, "待写")])),
        c && p.d ? h("span", { class: "d" }, p.d, secProgress(p)) : null));
    }
    const doneN = PAGES.filter((p) => isDone(p.id)).length;
    const pr = document.getElementById("progress");
    if (pr) pr.append(clockBand(-1), h("div", { class: "progress" }, Object.assign(h("i"), { style: `width:${(100 * doneN) / PAGES.length}%` })), h("p", { class: "lede" }, `已读完 ${doneN} / ${PAGES.length} 页`));
  }

  async function fetchPage(id) {
    try { return new DOMParser().parseFromString(await (await fetch(href(id))).text(), "text/html"); } catch { return null; }
  }
  // 全书回顾（recap.html 的 #recap）：读各个已完成页的「精彩回顾」，按阅读顺序汇总
  async function mountRecap() {
    const box = document.getElementById("recap");
    if (!box) return;
    let shown = 0;
    for (const p of PAGES) {
      if (!READY.has(p.id)) continue;
      const doc = await fetchPage(p.id); if (!doc) continue;
      const line = doc.querySelector(".recall-line"), items = doc.querySelector(".recall");
      if (!items) continue;
      for (const a of items.querySelectorAll(".sec")) a.replaceWith(h("a", { class: "sec", href: href(p.id) }, a.textContent));
      box.append(h("section", { class: "recap-ch" },
        h("h3", {}, h("a", { href: href(p.id) }, title(p)), h("span", { class: "stamp" }, clock(chOf(p)))),
        h("p", { class: "lede" }, secsOf(p).map((s) => s.t).filter(Boolean).join(" · ")),
        line ? document.importNode(line, true) : null, document.importNode(items, true)));
      shown++;
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }
  // 时间线（timeline.html 的 #timeline）：每章一条：钟带、各页的「Nick 这一轮」（.loop）和这一章的场景表，按阅读顺序
  async function mountTimeline() {
    const box = document.getElementById("timeline");
    if (!box) return;
    let shown = 0;
    for (const c of CH) {
      const ps = PAGES.filter((x) => x.ch === c.n && READY.has(x.id));
      if (!ps.length) continue;
      const sec = h("section", { class: "recap-ch" }, h("h2", { class: "recap-part" }, `${c.t}　${c.stamp}`));
      for (const p of ps) {
        const doc = await fetchPage(p.id); if (!doc) continue;
        const loop = doc.querySelector(".loop");
        if (loop) sec.append(h("p", { class: "lede" }, h("a", { href: href(p.id) }, title(p))), document.importNode(loop, true));
        sec.append(h("ul", { class: "clocksecs" }, ...secsOf(p).map((s) => h("li", {}, h("span", { class: "k" }, s.lab), s.stamp ? h("span", { class: "stamp" }, s.stamp) : null, s.who ? h("span", { class: "who-tag" }, s.who) : null, s.t))));
      }
      box.append(sec); shown++;
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }
  // 汇总页：clues.html 的 #clues 收 .clue、.payoff 和 .echo；zh.html 的 #zh 收 .cut；people.html 的 #people 收 .who 里的人物卡。按阅读顺序，链回原页
  async function mountCollect(boxId, sel, strip) {
    const box = document.getElementById(boxId);
    if (!box) return;
    let shown = 0, last = null;
    for (const p of PAGES) {
      if (!READY.has(p.id)) continue;
      const doc = await fetchPage(p.id); if (!doc) continue;
      for (const c of doc.querySelectorAll(sel)) {
        if (p.id !== last) { last = p.id; box.append(h("h2", { class: "recap-part" }, title(p))); }
        const node = document.importNode(c, true);
        if (strip) node.querySelectorAll(strip).forEach((x) => x.remove());
        const back = h("a", { class: "sec", href: `${href(p.id)}${c.id ? "#" + c.id : ""}` }, label(p));
        const s = node.querySelector("h3 .sec, h4 .sec");
        s ? s.replaceWith(back) : node.querySelector("h3, h4, b")?.prepend(back, " ");
        box.append(node); shown++;
      }
    }
    if (!shown) box.append(h("p", { class: "lede" }, "还没有写好的页。"));
  }

  document.addEventListener("DOMContentLoaded", () => {
    mountChrome(); mountClock(); wireSecmap(); wireEntries(); wireNotes(); mountHome(); mountRecap(); mountTimeline();
    mountCollect("clues", ".clue, .payoff, .echo", null); mountCollect("zh", ".cut", null); mountCollect("people", ".who > div", null);
  });
  // 跨设备同步：模块在首页仓库里（/_home/sync.js），所有教程站共用。只在线上加载；本地预览要联调时设 localStorage["sync-dev"] = "1"
  // 上线前要把 th- 加进 sync.js 的 PREFIXES 和 sync_server.py 的 KEY_RE，见 ~/tutorials-deploy/README.md。
  try { if (location.hostname === "t.miaowuao.cn" || localStorage.getItem("sync-dev")) document.head.append(Object.assign(document.createElement("script"), { src: "/_home/sync.js" })); } catch (e) {}
  window.TH = { h, LS, ROOT, href, label, isDone };
})();
