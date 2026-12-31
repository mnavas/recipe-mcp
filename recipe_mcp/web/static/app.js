// Cookbook — your recipes, with Claude beside them.
// Plain ES module, no build step. Recipes come from the same files the
// recipe-mcp tools use, so changes by Claude show up here live.

/* ================================================================ basics */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ESC[c]);
const wide = () => matchMedia("(min-width: 1081px)").matches;
const phone = () => matchMedia("(max-width: 820px)").matches;
const store = {
  get: (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* full */ } },
};

const ICONS = {
  search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  import: '<path d="M12 3v12m0 0-4-4m4 4 4-4"/><path d="M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  phone: '<rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M11 18.5h2"/>',
  book: '<path d="M12 6.5C10 5 7 4.5 3.5 5v13c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5z"/><path d="M12 6.5v13"/>',
  edit: '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16v4z"/><path d="m13.5 6.5 4 4"/>',
  play: '<path d="M7 4.5v15l12.5-7.5z"/>',
  more: '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
  trash: '<path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  check: '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
  left: '<path d="m15 5-7 7 7 7"/>',
  right: '<path d="m9 5 7 7-7 7"/>',
  timer: '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 9.5v4l2.5 2M10 2.5h4"/>',
  spark: '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7z"/><path d="M19 15.5c.25 1.6 1 2.35 2.5 2.5-1.5.25-2.25 1-2.5 2.5-.25-1.5-1-2.25-2.5-2.5 1.5-.15 2.25-.9 2.5-2.5z"/>',
  send: '<path d="M12 19V5m0 0-6 6m6-6 6 6"/>',
  stop: '<rect x="7" y="7" width="10" height="10" rx="2"/>',
  undo: '<path d="M9 14 4 9l5-5"/><path d="M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
  grip: '<circle cx="9" cy="6" r="1.2"/><circle cx="15" cy="6" r="1.2"/><circle cx="9" cy="12" r="1.2"/><circle cx="15" cy="12" r="1.2"/><circle cx="9" cy="18" r="1.2"/><circle cx="15" cy="18" r="1.2"/>',
  mountain: '<path d="m3 19 6.5-11 4 6.5 2.5-3.5L21 19z"/><path d="m8 10.5 1.5 1.5 1.5-1.5"/>',
  scale: '<path d="M12 4v16M5 8h14"/><path d="M5 8 2.5 14a3 3 0 0 0 5 0zM19 8l-2.5 6a3 3 0 0 0 5 0z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
  list: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
  keyboard: '<rect x="2.5" y="6" width="19" height="12" rx="2.5"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
  link: '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
  download: '<path d="M12 4v11m0 0-4-4m4 4 4-4M5 20h14"/>',
  flame: '<path d="M12 21c4 0 7-2.8 7-6.8 0-4.2-3.4-6.6-4.5-10.2-2.6 1.6-3.8 4-3.5 6.5-1.4-.6-2.3-1.8-2.5-3.3C6 9 5 11.4 5 14.2 5 18.2 8 21 12 21z"/>',
  pause: '<path d="M9 5v14M15 5v14"/>',
  bowl: '<path d="M3 11h18a9 9 0 0 1-18 0z"/><path d="M8 7c0-1.5 1-2 1-3.5M12 7c0-1.5 1-2 1-3.5M16 7c0-1.5 1-2 1-3.5"/>',
  camera: '<path d="M4 8h3l1.6-2.4h6.8L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.4"/>',
  star: '<path d="m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z"/>',
  note: '<path d="M5 4h14v12l-4 4H5z"/><path d="M15 20v-4h4M9 9h6M9 13h4"/>',
};
const ic = (n, cls = "") => `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[n] || ""}</svg>`;

const TILE = ["#C8472D", "#E08A1E", "#4F7A3A", "#7B4B6E", "#2F6F7A", "#7A5236", "#8C8A2E", "#B4533A", "#3E6A9A"];
function hash(s) { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
// a recipe's own icon: an emoji, or "photo:<file>" (a picture of its own)
function tile(name, big = false, cover = null, icon = null) {
  if (icon && icon.startsWith("photo:")) return `<span class="tile photo${big ? " big" : ""}"><img src="/photos/${esc(icon.slice(6))}?t=1" alt="" loading="lazy"></span>`;
  if (icon) return `<span class="tile emoji${big ? " big" : ""}" style="background:color-mix(in srgb,${TILE[hash(name) % TILE.length]} 16%,var(--paper-2))">${esc(icon)}</span>`;
  if (cover) return `<span class="tile photo${big ? " big" : ""}"><img src="/photos/${esc(cover)}?t=1" alt="" loading="lazy"></span>`;
  const c = TILE[hash(name) % TILE.length];
  const letter = (String(name).trim().match(/\p{L}|\d/u) || ["?"])[0].toUpperCase();
  return `<span class="tile${big ? " big" : ""}" style="background:linear-gradient(140deg,color-mix(in srgb,${c} 70%,#FFE9C9),${c})">${esc(letter)}</span>`;
}
function num(x) { if (x == null || x === "") return ""; const r = Math.round(Number(x) * 100) / 100; return String(r); }
function plural(unit, n) {
  if (!unit) return "";
  if (Math.abs(n - 1) < 1e-9) return unit;
  const irr = { loaf: "loaves", leaf: "leaves", knife: "knives", serving: "servings", batch: "batches", dish: "dishes", glass: "glasses" };
  if (irr[unit]) return irr[unit];
  if (/(s|x|ch|sh)$/.test(unit)) return unit;
  if (/[^aeiou]y$/.test(unit)) return unit.slice(0, -1) + "ies";
  return unit + "s";
}
const makes = (n, unit) => `${num(n)} ${plural(unit || "serving", Number(n))}`;
function ago(iso) {
  if (!iso) return "";
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.round(s / 60)} min ago`;
  if (s < 86400) return `${Math.round(s / 3600)} h ago`;
  const d = Math.round(s / 86400);
  return d === 1 ? "yesterday" : d < 30 ? `${d} days ago` : new Date(iso).toLocaleDateString();
}
function greeting() {
  const h = new Date().getHours();
  return h < 5 ? "Late-night cooking" : h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening";
}
function debounce(fn, ms) { let t; const d = (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; d.flush = () => { clearTimeout(t); return fn(); }; d.cancel = () => clearTimeout(t); return d; }
function typing(e) { const t = e.target; return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)); }

/* ================================================================== api */
async function api(path, opts = {}) {
  const init = { method: opts.method || (opts.body ? "POST" : "GET"), headers: {} };
  if (opts.body !== undefined) { init.body = JSON.stringify(opts.body); init.headers["Content-Type"] = "application/json"; }
  let r;
  try { r = await fetch(path, init); } catch { throw Object.assign(new Error("Can't reach the Cookbook — is it still running on the computer?"), { status: 0 }); }
  let j = null;
  try { j = await r.json(); } catch { /* not json */ }
  if (!r.ok) throw Object.assign(new Error((j && j.error) || `Something went wrong (${r.status})`), { status: r.status, data: j });
  return j;
}

/* ================================================================ state */
const S = {
  data: null,            // /api/state
  route: { name: "home" },
  view: null,            // recipe view from the server
  edit: null,            // editor state
  cook: null,            // cooking session payload
  cookIdx: 0,
  tag: store.get("cb-tag", null),
  tagsOpen: store.get("cb-tags-open", false),
  q: "",
  bakers: store.get("cb-bakers", true),
  chatOpen: store.get("cb-chat-open", null),
  side: store.get("cb-side", "recipes"),
  book: null,            // book being shown
};
const shell = $("#shell");

/* =============================================================== toasts */
function toast(msg, { action, onAction, bad = false, ms = 6000 } = {}) {
  const el = document.createElement("div");
  el.className = "toast" + (bad ? " bad" : "");
  el.innerHTML = `<span>${esc(msg)}</span>${action ? `<button class="act">${esc(action)}</button>` : ""}<button class="x" aria-label="Close">${ic("x", "s")}</button>`;
  const close = () => { el.style.opacity = "0"; el.style.transition = "opacity .2s"; setTimeout(() => el.remove(), 200); };
  if (action) $(".act", el).onclick = () => { close(); onAction && onAction(); };
  $(".x", el).onclick = close;
  const box = $("#toasts");
  [...box.children].filter((t) => t.textContent === el.textContent).forEach((t) => t.remove());
  box.append(el);
  while (box.children.length > 3) box.firstElementChild.remove();
  setTimeout(close, ms);
  return close;
}
const fail = (e) => toast(e.message || String(e), { bad: true, ms: 8000 });

/* =============================================================== router */
function parseHash() {
  const h = location.hash.replace(/^#\/?/, "");
  const [path, qs] = h.split("?");
  const q = Object.fromEntries(new URLSearchParams(qs || ""));
  const parts = path.split("/").filter(Boolean).map(decodeURIComponent);
  if (parts[0] === "r" && parts[1]) return { name: parts[2] === "edit" ? "edit" : "recipe", id: parts[1], q };
  if (parts[0] === "b" && parts[1] && parts[2] === "r" && parts[3]) return { name: parts[4] === "edit" ? "edit" : "recipe", book: parts[1], id: parts[3], q };
  if (parts[0] === "b" && parts[1]) return { name: "book", book: parts[1], q };
  if (parts[0] === "new") return { name: "new", q };
  if (parts[0] === "cook" && parts[1]) return { name: "cook", sid: parts[1], q };
  return { name: "home", q };
}
function nav(hash, { replace = false } = {}) {
  if (replace) { history.replaceState(null, "", hash); route(); }
  else if (location.hash === hash) route();
  else location.hash = hash;
}
const qstr = (q) => { const qs = new URLSearchParams(Object.entries(q || {}).filter(([, v]) => v !== undefined && v !== null && v !== "")).toString(); return qs ? "?" + qs : ""; };
const recipeHash = (id, q = {}) => `#/r/${encodeURIComponent(id)}${qstr(q)}`;
const bookHash = (bid) => `#/b/${encodeURIComponent(bid)}`;
const bookRecipeHash = (bid, id, q = {}) => `#/b/${encodeURIComponent(bid)}/r/${encodeURIComponent(id)}${qstr(q)}`;
// the recipe being shown: household, or a book's edition of it
const hereHash = (id, q = {}) => (S.route.book ? bookRecipeHash(S.route.book, id, q) : recipeHash(id, q));
const hereEditHash = (id) => `${hereHash(id)}/edit`;
const recipeApi = (id, book = S.route.book) => (book ? `/api/books/${encodeURIComponent(book)}/recipes/${encodeURIComponent(id)}` : `/api/recipes/${encodeURIComponent(id)}`);

async function route() {
  const prev = S.route;
  S.route = parseHash();
  closePhoto();
  const r = S.route;
  closePopover();
  if (S.edit && S.edit.id && S.edit.dirty && !(r.name === "edit" && r.id === S.edit.id && r.book === S.edit.book)) await saveEdit.flush();
  if (r.book && S.side !== "books") { S.side = "books"; store.set("cb-side", "books"); renderSide(); }
  if (r.name !== "cook" && !$("#cook").hidden) closeCookOverlay();
  shell.classList.toggle("route-list", r.name === "home");
  shell.classList.toggle("route-recipe", r.name !== "home");
  renderList();
  if (r.name === "home") { S.view = null; S.edit = null; renderHome(); }
  else if (r.name === "book") { S.view = null; S.edit = null; await loadBook(); }
  else if (r.name === "recipe") { S.edit = null; await loadRecipe({ keepScroll: prev.name === "recipe" && prev.id === r.id }); }
  else if (r.name === "edit") { await openEditor(r.id); }
  else if (r.name === "new") { openDraft(); }
  else if (r.name === "cook") { await openCook(r.sid); }
  renderChatContext();
  if (r.name !== "recipe" || prev.id !== r.id || prev.book !== r.book) { if (r.name !== "cook" && !(r.name === "book" && prev.name === "book" && prev.book === r.book)) $("#main").scrollTop = 0; }
}

/* ============================================================== sidebar */
function renderSide() {
  const d = S.data;
  $("#side").innerHTML = `
    <div class="brand">
      <span class="brand-mark">${ic("book")}</span>
      <div><div class="brand-name">Cookbook</div><div class="brand-sub">${d ? `${d.recipes.length} recipe${d.recipes.length === 1 ? "" : "s"}` : ""}</div></div>
      <span class="spacer"></span>
      <button class="iconbtn" id="themeBtn" title="Light or dark">${ic(document.documentElement.dataset.theme === "dark" ? "sun" : "moon")}</button>
    </div>
    <div class="sidetabs"><span class="seg" id="sideTabs"><button data-t="recipes" class="${S.side === "recipes" ? "on" : ""}">${ic("bowl", "s")} Recipes</button><button data-t="books" class="${S.side === "books" ? "on" : ""}">${ic("book", "s")} Books${d && d.books.length ? ` <span class="n">${d.books.length}</span>` : ""}</button></span></div>
    <label class="search">${ic("search", "s")}<span class="sr">Search recipes</span>
      <input id="q" type="search" placeholder="Search recipes" autocomplete="off" value="${esc(S.q)}"><kbd>/</kbd></label>
    <div class="tagbar" id="tagbar"></div>
    <div class="rlist" id="rlist"></div>
    <div class="side-foot">
      ${S.side === "books" ? `<button class="btn small primary" id="newBookBtn">${ic("plus", "s")} New book</button>`
        : `<button class="btn small primary" id="newBtn" title="New recipe (N)">${ic("plus", "s")} New</button>`}
      <button class="btn small" id="importBtn" title="Import a recipe or a cookbook file (I)">${ic("import", "s")} Import</button>
      <button class="iconbtn" id="sideMore" title="Share and export">${ic("more")}</button>
      <span class="grow"></span>
      ${phone() && d && d.claude ? `<button class="iconbtn" id="sideAsk" title="Ask Claude" style="color:var(--saffron-2)">${ic("spark")}</button>` : ""}
      ${d && d.local ? `<button class="iconbtn" id="shareBtn" title="Open on your phone">${ic("phone")}</button>` : ""}
      <button class="iconbtn" id="setBtn" title="Settings">${ic("gear")}</button>
    </div>`;
  $("#q").addEventListener("input", (e) => { S.q = e.target.value; renderList(); if (S.route.name === "home") renderHome(); });
  $("#q").addEventListener("keydown", (e) => {
    if (e.key === "Enter") { const first = $("#rlist .rrow"); if (first) { first.click(); e.target.blur(); } }
    if (e.key === "Escape") { e.target.value = ""; S.q = ""; renderList(); e.target.blur(); if (S.route.name === "home") renderHome(); }
  });
  if ($("#newBtn")) $("#newBtn").onclick = () => nav("#/new");
  if ($("#newBookBtn")) $("#newBookBtn").onclick = openNewBook;
  $("#sideMore").onclick = (e) => popover(e.currentTarget, [
    { icon: "download", label: "Print, export or share recipes…", run: () => openExport({}) },
    { icon: "import", label: "Import a cookbook file…", run: () => openImport("file") },
    { icon: "plus", label: "New book…", run: openNewBook },
  ]);
  $$("#sideTabs button").forEach((b) => (b.onclick = () => { S.side = b.dataset.t; store.set("cb-side", S.side); renderSide(); }));
  $("#importBtn").onclick = () => openImport();
  $("#setBtn").onclick = openSettings;
  if ($("#shareBtn")) $("#shareBtn").onclick = openShare;
  if ($("#sideAsk")) $("#sideAsk").onclick = () => toggleChat(true);
  $("#themeBtn").onclick = () => setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  renderList();
}

function filtered() {
  if (!S.data) return [];
  const q = S.q.trim().toLowerCase();
  const words = q.split(/\s+/).filter(Boolean);
  return S.data.recipes.filter((r) => (!S.tag || r.tags.includes(S.tag)) && words.every((w) => r.search.includes(w)));
}

function renderList() {
  const d = S.data;
  if (!d || !$("#rlist")) return;
  const tb = $("#tagbar");
  if (S.side === "books") {
    tb.innerHTML = "";
    const q = S.q.trim().toLowerCase();
    const list = d.books.filter((b) => !q || `${b.title} ${b.subtitle} ${b.author}`.toLowerCase().includes(q));
    $("#rlist").innerHTML = list.length ? list.map((b, i) => {
      const n = b.n_recipes || 0;
      return `<a class="rrow ${b.id === S.route.book ? "on" : ""}" href="${bookHash(b.id)}" style="--i:${i}">
        <span class="tile booktile">${ic("book")}</span>
        <div style="min-width:0;flex:1"><div class="rname">${esc(b.title)}</div>
        <div class="rmeta">${n} recipe${n === 1 ? "" : "s"}${n ? ` · ${b.status.ready} ready` : ""}${b.author ? " · " + esc(b.author) : ""}</div>
        ${n ? `<div class="minibar"><i class="ready" style="width:${(b.status.ready / n) * 100}%"></i><i class="edited" style="width:${(b.status.edited / n) * 100}%"></i></div>` : ""}</div></a>`;
    }).join("") : `<div class="none">${d.books.length ? "No book matches." : `Writing a cookbook? A book gathers your recipes into chapters, with its own edited copy of each, a house style, and PDF / Markdown export.<br><button class="btn small primary" id="firstBook" style="margin-top:12px">${ic("plus", "s")} Start a book</button>`}</div>`;
    const fb = $("#firstBook"); if (fb) fb.onclick = openNewBook;
    return;
  }
  if (d.tags.length) {
    // Groups wrap onto lines; the biggest come first, the rest behind "+N more".
    // The chosen group always shows, even when the list is folded.
    const FOLDED = 7;
    let shown = S.tagsOpen ? d.tags : d.tags.slice(0, FOLDED);
    if (S.tag && !shown.some(([t]) => t === S.tag)) shown = [...shown, ...d.tags.filter(([t]) => t === S.tag)];
    const hidden = d.tags.length - shown.length;
    tb.innerHTML = `<button class="chip ${S.tag ? "" : "on"}" data-tag="">All</button>` +
      shown.map(([t, n]) => `<button class="chip ${S.tag === t ? "on" : ""}" data-tag="${esc(t)}">${esc(t)} <span class="n">${n}</span></button>`).join("") +
      (hidden > 0 ? `<button class="chip more" id="tagsMore" aria-expanded="false">+${hidden} more</button>`
        : d.tags.length > FOLDED ? `<button class="chip more" id="tagsMore" aria-expanded="true">Fewer</button>` : "");
    $$(".chip[data-tag]", tb).forEach((b) => (b.onclick = () => pickTag(b.dataset.tag || null)));
    const more = $("#tagsMore");
    if (more) more.onclick = () => { S.tagsOpen = !S.tagsOpen; store.set("cb-tags-open", S.tagsOpen); renderList(); };
  } else tb.innerHTML = "";
  const list = filtered();
  const cooking = new Set((d.cooking || []).map((s) => s.recipe_id));
  const cur = S.route.id;
  $("#rlist").innerHTML = list.length ? list.map((r, i) => `
      <a class="rrow ${r.id === cur ? "on" : ""}" href="${recipeHash(r.id)}" style="--i:${Math.min(i, 20)}">
        ${tile(r.name, false, r.cover, r.icon)}
        <div style="min-width:0"><div class="rname">${esc(r.name)}</div>
        <div class="rmeta">${esc(makes(r.servings, r.yield_unit))}${r.total_minutes || r.prep_minutes ? " · " + esc(r.total_minutes ? durR(r, "total_minutes") : durR(r, "prep_minutes")) : ""}${r.tags.length ? " · " + esc(r.tags.slice(0, r.total_minutes || r.prep_minutes ? 1 : 2).join(", ")) : ""}</div></div>
        ${cooking.has(r.id) ? '<span class="cooking-dot" title="Cooking now"></span>' : ""}
      </a>`).join("")
    : `<div class="none">${d.recipes.length ? `Nothing matches “${esc(S.q || S.tag)}”.<br><button class="btn small" id="clearQ" style="margin-top:10px">Show all recipes</button>` : "No recipes yet."}</div>`;
  const cq = $("#clearQ");
  if (cq) cq.onclick = () => { S.q = ""; S.tag = null; store.set("cb-tag", null); $("#q").value = ""; renderList(); if (S.route.name === "home") renderHome(); };
}

function pickTag(t) {
  S.tag = t || null; store.set("cb-tag", S.tag); renderList();
  if (S.route.name === "home") { renderHome(); $("#main").scrollTo?.({ top: 0 }); }
}

/* ================================================================= home */
function renderHome() {
  const d = S.data;
  const m = $("#main");
  if (!d) return;
  if (!d.recipes.length) {
    m.innerHTML = `<div class="page"><div class="empty">
      <div class="art">${ic("bowl")}</div>
      <h2>Your cookbook is empty</h2>
      <p>Start with ${d.examples} tried-and-tested staples (bread, pizza dough, pancakes, sauces…) and a demo book, write your own, or let Claude read one from a link.</p>
      <div class="row">
        <button class="btn primary big" id="addStarters">${ic("book")} Add ${d.examples} starter recipes</button>
        <button class="btn big" id="eNew">${ic("plus")} New recipe</button>
        <button class="btn big" id="eImp">${ic("import")} Import</button>
      </div></div></div>`;
    $("#addStarters").onclick = async () => { try { const r = await api("/api/starters", { body: {} }); toast(`Added ${r.added} recipes`); await refresh(); } catch (e) { fail(e); } };
    $("#eNew").onclick = () => nav("#/new");
    $("#eImp").onclick = openImport;
    return;
  }
  const list = filtered();
  const recent = [...d.recipes].sort((a, b) => (b.updated_at || "").localeCompare(a.updated_at || "")).slice(0, 4);
  const cooking = d.cooking || [];
  const card = (r, i) => `
    <a class="rcard" href="${recipeHash(r.id)}" style="--i:${i}">
      ${tile(r.name, true, r.cover, r.icon)}
      <div><h3>${esc(r.name)}</h3><div class="rmeta">${esc(makes(r.servings, r.yield_unit))} · ${r.total_minutes || r.prep_minutes ? `${ic("timer", "s")} ${esc(r.total_minutes ? durR(r, "total_minutes") : "prep " + durR(r, "prep_minutes"))}` : `${r.n_ingredients} ingredients · ${r.n_steps} steps`}</div></div>
      <div class="tags">${r.tags.slice(0, 3).map((t) => `<span class="minitag">${esc(t)}</span>`).join("")}</div>
    </a>`;
  const filt = S.q || S.tag;
  m.innerHTML = `<div class="page">
    <div class="hello">${greeting()}</div>
    <h1 class="hero-title">What are we <em>cooking</em> today?</h1>
    ${cooking.map((s) => {
      const p = s.steps_total ? Math.round((s.steps_done / s.steps_total) * 100) : 0;
      return `<div class="cookcard"><div class="ring" style="--p:${p}"><span>${s.steps_done}/${s.steps_total}</span></div>
        <div class="grow"><div class="t">${esc(s.recipe_name)}</div><div class="s">You're cooking this · step ${Math.min(s.steps_done + 1, s.steps_total)} of ${s.steps_total}${s.scale && s.scale.factor !== 1 ? ` · ×${num(s.scale.factor)}` : ""}</div></div>
        <a class="btn herb" href="#/cook/${encodeURIComponent(s.id)}">${ic("play", "s")} Continue</a></div>`;
    }).join("")}
    ${!filt ? `<div class="section-h"><h2>Recently changed</h2></div><div class="cards">${recent.map(card).join("")}</div>` : ""}
    ${!filt && d.tags.length > 1 ? `<div class="section-h"><h2>Browse by group</h2><span class="hint">${d.tags.length} groups</span></div>
      <div class="groups">${d.tags.map(([t, n], i) => {
        const some = d.recipes.filter((r) => r.tags.includes(t)).slice(0, 3);
        return `<button class="group" data-tag="${esc(t)}" style="--i:${Math.min(i, 16)}">
          <span class="g-tiles">${some.map((r) => tile(r.name, false, r.cover, r.icon)).join("")}</span>
          <span class="g-name">${esc(t)}</span><span class="g-n">${n} recipe${n === 1 ? "" : "s"}</span></button>`;
      }).join("")}</div>` : ""}
    <div class="section-h"><h2>${filt ? "Matching recipes" : "All recipes"}</h2><span class="hint">${list.length}${S.tag ? ` · in “${esc(S.tag)}”` : ""}</span>
      ${S.tag ? `<button class="chip on" id="clearTag" title="Show every group">${esc(S.tag)} ${ic("x", "s")}</button>` : ""}</div>
    <div class="cards">${list.map((r, i) => card(r, Math.min(i, 12))).join("") || `<p class="hint" style="color:var(--muted)">Nothing matches. Try another word.</p>`}</div>
  </div>`;
  $$("#main .group").forEach((b) => (b.onclick = () => pickTag(b.dataset.tag)));
  const ct = $("#clearTag");
  if (ct) ct.onclick = () => pickTag(null);
}

/* =============================================================== recipe */
function unitsMode() { return (S.data && S.data.settings.units) || "as-written"; }

async function loadRecipe({ keepScroll = false } = {}) {
  const r = S.route;
  const q = new URLSearchParams({ units: unitsMode() });
  for (const k of ["x", "servings", "weight"]) if (r.q[k]) q.set(k, r.q[k]);
  const top = $("#main").scrollTop;
  try {
    S.view = await api(`${recipeApi(r.id)}?${q}`);
  } catch (e) {
    S.view = null;
    if (e.status === 404) {
      $("#main").innerHTML = `<div class="page"><div class="empty"><div class="art">${ic("book")}</div><h2>This recipe isn't here any more</h2>
        <p>It may have been deleted or renamed.</p><div class="row"><a class="btn primary" href="#/">Back to the cookbook</a></div></div></div>`;
      return;
    }
    return fail(e);
  }
  renderRecipe();
  if (keepScroll) $("#main").scrollTop = top;
}

/* =============================================================== photos */
const photoSrc = (p, thumb = false) => `/photos/${p.id}.${p.ext || "jpg"}${thumb ? "?t=1" : ""}`;

function heroHTML(r) {
  const ps = r.photos || [];
  const i = ps.findIndex((p) => p.step === null || p.step === undefined);
  if (i < 0) return "";
  const p = ps[i];
  return `<figure class="r-hero" data-ph="${i}" style="--ar:${p.w && p.h ? p.w / p.h : 1.5}"><img src="${photoSrc(p)}" alt="${esc(p.caption || r.name)}">${p.caption ? `<figcaption>${esc(p.caption)}</figcaption>` : ""}</figure>`;
}

function stepPhotosHTML(r, si) {
  const ps = (r.photos || []).map((p, i) => [p, i]).filter(([p]) => p.step === si);
  if (!ps.length) return "";
  return `<div class="step-photos">${ps.map(([p, i]) => `<figure data-ph="${i}"><img src="${photoSrc(p, true)}" alt="${esc(p.caption)}" loading="lazy">${p.caption ? `<figcaption>${esc(p.caption)}</figcaption>` : ""}</figure>`).join("")}</div>`;
}

function galleryHTML(r) {
  const ps = r.photos || [];
  return `<section class="gallery-sec"><h2 class="r-col-h">Photos ${ps.length ? `<span class="hint">click one for its caption, or to move it to a step</span>` : ""}</h2>
    <div class="gallery">${ps.map((p, i) => `<figure data-ph="${i}"><img src="${photoSrc(p, true)}" alt="${esc(p.caption)}" loading="lazy">
      <span class="where">${p.step === null || p.step === undefined ? "The dish" : `Step ${p.step + 1}`}</span>${p.caption ? `<figcaption>${esc(p.caption)}</figcaption>` : ""}</figure>`).join("")}
      <button class="ph-add" id="phAdd">${ic("camera")}<b>${ps.length ? "Add photos" : "Add a photo of the dish"}</b><span>or drop images on the page</span></button></div></section>`;
}

function pickPhotos(step) {
  const inp = document.createElement("input");
  inp.type = "file"; inp.accept = "image/*"; inp.multiple = step === null;
  inp.onchange = () => uploadPhotos([...inp.files], step);
  inp.click();
}

function invalidateEdit(id) { if (S.edit && S.edit.id === id && !S.edit.dirty) S.edit = null; }

async function uploadPhotos(files, step = null) {
  files = files.filter((f) => /^image\//.test(f.type) || /\.(jpe?g|png|webp|gif|bmp|tiff?)$/i.test(f.name));
  if (!files.length) return toast("Choose image files (JPEG, PNG or WebP)", { bad: true });
  const { id, book } = S.route;
  let first = null, n = 0;
  const busy = toast(files.length > 1 ? `Adding ${files.length} photos…` : "Adding the photo…", { ms: 120000 });
  for (const f of files) {
    try {
      const q = step === null ? "" : `?step=${step}`;
      const res = await fetch(`${recipeApi(id, book)}/photos${q}`, { method: "POST", body: f, headers: { "Content-Type": f.type || "application/octet-stream" } });
      const j = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(j.error || "Couldn't add it");
      first = first || j.undo; n++;
    } catch (e) { toast(`${f.name}: ${e.message}`, { bad: true, ms: 9000 }); }
  }
  busy();
  invalidateEdit(id);
  if (S.route.name === "recipe" && S.route.id === id) await loadRecipe({ keepScroll: true });
  refresh();
  if (n) toast(n > 1 ? `Added ${n} photos` : step === null ? "Photo added" : `Photo added to step ${step + 1}`,
    { action: "Undo", ms: 9000, onAction: () => undoToken(first, () => loadRecipe({ keepScroll: true })) });
}

function closePhoto() { const el = $("#lightbox"); if (el) { el.remove(); document.body.classList.remove("lb-open"); } }

function openPhoto(i) {
  const r = S.view && S.view.recipe;
  const ps = (r && r.photos) || [];
  const p = ps[i];
  if (!p) return closePhoto();
  closePhoto();
  const isDish = p.step === null || p.step === undefined;
  const cover = ps.findIndex((x) => x.step === null || x.step === undefined);
  const el = document.createElement("div");
  el.className = "lightbox"; el.id = "lightbox";
  el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Photo");
  el.innerHTML = `
    <figure class="lb-img"><img src="${photoSrc(p)}" alt="${esc(p.caption)}"></figure>
    ${ps.length > 1 ? `<button class="lb-nav prev" aria-label="Previous photo">${ic("left")}</button><button class="lb-nav next" aria-label="Next photo">${ic("right")}</button>` : ""}
    <aside class="lb-side">
      <div class="lb-top"><span class="lb-count">Photo ${i + 1} of ${ps.length}</span><button class="iconbtn lb-x" aria-label="Close">${ic("x")}</button></div>
      <label class="field"><span>Caption · optional</span><textarea class="in" id="lbCap" rows="3" placeholder="What it shows, or a tip for this moment…">${esc(p.caption)}</textarea></label>
      <label class="field"><span>Goes with</span><select class="in" id="lbStep"><option value="">The dish</option>${r.steps.map((t, si) => `<option value="${si}" ${p.step === si ? "selected" : ""}>Step ${si + 1} · ${esc(t.length > 44 ? t.slice(0, 44) + "…" : t)}</option>`).join("")}</select></label>
      <div class="lb-acts">${isDish ? (i === cover ? `<span class="lb-note">${ic("star", "s")} Cover photo</span>` : `<button class="btn small" id="lbCover">${ic("star", "s")} Make it the cover</button>`) : ""}
        <span class="grow"></span><button class="btn small danger" id="lbDel">${ic("trash", "s")} Remove</button></div>
      <p class="lb-meta">${p.w}×${p.h} px${S.route.book ? " · in this book's edition" : ""}</p>
    </aside>`;
  document.body.append(el);
  document.body.classList.add("lb-open");
  const send = async (body, msg) => {
    try {
      const res = await api(`${recipeApi(S.route.id, S.route.book)}/photos/${p.id}`, { method: body ? "PUT" : "DELETE", body });
      S.view.recipe.photos = res.photos; S.view.recipe.updated_at = res.updated_at;
      invalidateEdit(S.route.id);
      const top = $("#main").scrollTop; renderRecipe(); $("#main").scrollTop = top;
      refresh();
      if (msg) toast(msg, { action: "Undo", onAction: () => undoToken(res.undo, () => loadRecipe({ keepScroll: true })) });
      return res;
    } catch (e) { fail(e); }
  };
  const cap = $("#lbCap", el);
  let lastCap = p.caption;
  const saveCap = async () => { if (cap.value.trim() === lastCap) return; lastCap = cap.value.trim(); p.caption = lastCap; await send({ caption: lastCap }); };
  cap.onblur = saveCap;
  cap.onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); cap.blur(); } };
  $("#lbStep", el).onchange = async (e) => {
    const v = e.target.value === "" ? null : Number(e.target.value);
    const res = await send({ step: v, caption: cap.value.trim() });
    if (res) openPhoto(res.photos.findIndex((x) => x.id === p.id));
  };
  const cv = $("#lbCover", el);
  if (cv) cv.onclick = async () => { const res = await send({ position: cover, caption: cap.value.trim() }, "This is now the cover photo"); if (res) openPhoto(cover); };
  $("#lbDel", el).onclick = async () => { closePhoto(); await send(null, "Photo removed"); };
  const go = async (d) => { await saveCap(); openPhoto((i + d + ps.length) % ps.length); };
  if (ps.length > 1) { $(".prev", el).onclick = () => go(-1); $(".next", el).onclick = () => go(1); }
  $(".lb-x", el).onclick = async () => { await saveCap(); closePhoto(); };
  el.onclick = async (e) => { if (e.target === el || e.target.classList.contains("lb-img")) { await saveCap(); closePhoto(); } };
  el.onkeydown = async (e) => {
    const typing = e.target.matches("textarea, select, input");
    if (e.key === "Escape") { e.stopPropagation(); await saveCap(); closePhoto(); }
    else if (!typing && e.key === "ArrowLeft" && ps.length > 1) { e.stopPropagation(); go(-1); }
    else if (!typing && e.key === "ArrowRight" && ps.length > 1) { e.stopPropagation(); go(1); }
  };
  el.tabIndex = -1; el.focus();
}

function gotKey() { return `cb-got:${S.route.book ? S.route.book + "/" : ""}${S.route.id}`; }

function stepHTML(step) {
  let out = "", at = 0;
  for (const t of step.timers || []) {
    out += esc(step.text.slice(at, t.start));
    out += `<button class="tchip" data-sec="${t.seconds}" data-max="${t.max_seconds || ""}" data-label="${esc(t.label)}" title="Start a ${esc(t.label)} timer">${ic("timer")}${esc(t.label)}</button>`;
    at = t.end;
  }
  return out + esc(step.text.slice(at));
}

const UNIT_SYSTEMS = [["as-written", "As written"], ["metric", "Metric"], ["us", "US"]];

// A heading row where a section starts ("Dough", "Filling"); a quiet gap where sections end.
function secHead(cur, prev, i, cls) {
  if ((cur || null) === (prev || null)) return "";
  return cur ? `<li class="${cls}" role="presentation">${esc(cur)}</li>` : i ? `<li class="${cls} gap" role="presentation"></li>` : "";
}
async function copyText(text) {
  try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; } } catch { /* fall back */ }
  const t = document.createElement("textarea");
  t.value = text; t.setAttribute("readonly", ""); Object.assign(t.style, { position: "fixed", top: "-1000px", opacity: "0" });
  document.body.append(t); t.select(); t.setSelectionRange(0, text.length);
  let ok = false; try { ok = document.execCommand("copy"); } catch { ok = false; }
  t.remove(); return ok;
}

function ingHTML(rows, got, showPct, choose = false) {
  return rows.map((g, i) => {
    const head = secHead(g.section, i ? rows[i - 1].section : null, i, "ing-sec");
    const amount = `${g.approx ? '<span class="approx">≈</span>' : ""}${esc(g.text_amount)}<small>${esc(g.text_unit)}</small>`;
    const can = choose && g.options && (g.options.weight || g.options.volume);
    return `${head}
    <li class="ing ${got.has(i) ? "got" : ""}" data-i="${i}" title="${g.original ? esc(`As written: ${g.original}`) : ""}">
      <span class="box"></span>
      ${can ? `<button class="amt pick ${g.measure_set ? "set" : ""}" data-m="${i}" title="Weigh it or measure it by volume">${amount}</button>` : `<span class="amt">${amount}</span>`}
      <span class="nm">${esc(g.name)}</span>
      <span class="pct">${showPct && g.bakers_percent ? num(g.bakers_percent) + "%" : ""}</span>
    </li>`;
  }).join("");
}

function measurePop(anchor, i) {
  const v = S.view, g = v.ingredients[i], r = v.recipe;
  closePopover();
  pop = document.createElement("div");
  pop.className = "note-card measure-pop";
  Object.assign(pop.style, { position: "fixed", zIndex: 50, margin: 0, boxShadow: "var(--shadow-lift)" });
  const cur = g.measure_set || "auto";
  const row = (m, icon, label, value, note) => `<button class="mrow ${cur === m ? "on" : ""}" data-m="${m}" ${value === null ? "disabled" : ""}>
      <span class="mi">${ic(icon, "s")}</span><span class="ml"><b>${label}</b><span>${note}</span></span><span class="mv">${value === null ? "—" : esc(value)}</span></button>`;
  pop.innerHTML = `<div class="mh">${esc(g.name)}</div>
    ${row("weight", "scale", "Weigh it", g.options.weight, "on the scale")}
    ${row("volume", "bowl", "Measure it", g.options.volume, "cups, spoons, ml")}
    ${row("auto", "spark", "Automatic", (g.options[g.auto] ?? (g.auto === "count" ? "by count" : "as written")), "liquids and spoonfuls by volume, the rest by weight")}
    <p class="mf">${!g.options.volume ? "No volume for this one: the app doesn't know how dense it is." : !g.options.weight ? "No weight for this one." : "Saved with this recipe: cook mode, prints and Claude use it too."}</p>`;
  document.body.append(pop);
  const b = anchor.getBoundingClientRect();
  pop.style.top = `${Math.min(b.bottom + 6, innerHeight - pop.offsetHeight - 10)}px`;
  pop.style.left = `${Math.max(10, Math.min(b.left, innerWidth - pop.offsetWidth - 10))}px`;
  $$(".mrow", pop).forEach((btn) => (btn.onclick = async (e) => {
    e.stopPropagation();
    const m = btn.dataset.m;
    closePopover();
    if (m === cur) return;
    try {
      const res = await api(`${recipeApi(r.id, S.route.book)}/measure`, { body: { index: i, measure: m === "auto" ? null : m } });
      invalidateEdit(r.id);
      await loadRecipe({ keepScroll: true });
      toast(m === "auto" ? `${g.name}: back to automatic` : `${g.name}: ${m === "weight" ? "weighed" : "measured by volume"} in this recipe`,
        { action: "Undo", onAction: () => undoToken(res.undo, () => loadRecipe({ keepScroll: true })) });
    } catch (err) { fail(err); }
  }));
  setTimeout(() => document.addEventListener("click", function off(e) { if (pop && !pop.contains(e.target)) closePopover(); document.removeEventListener("click", off); }), 0);
}

function renderRecipe() {
  const v = S.view;
  if (!v) return;
  const r = v.recipe;
  const got = new Set(store.get(gotKey(), []));
  const f = v.factor;
  const scaled = Math.abs(f - 1) > 1e-6;
  const mode = v.mode;
  const base = Number(r.servings) || 1;
  const bk = v.book;            // set when this is a book's edition
  const printed = bk && S.printed;
  const cooking = bk ? null : (S.data.cooking || []).find((s) => s.recipe_id === r.id);
  const showPct = v.has_bakers && S.bakers;
  const quick = [[0.5, "½"], [1, "1×"], [2, "2×"], [3, "3×"]];
  $("#main").innerHTML = `<article class="recipe">
    <div class="crumbs">
      ${bk ? `<a class="btn small ghost booklink" href="${bookHash(bk.id)}">${ic("left", "s")} ${esc(bk.title)}</a>
              <span class="seg" id="status">${["draft", "edited", "ready"].map((x) => `<button data-s="${x}" class="st-${x} ${r.status === x ? "on" : ""}">${x[0].toUpperCase() + x.slice(1)}</button>`).join("")}</span>`
           : `<a class="btn small ghost back" href="#/">${ic("left", "s")} Recipes</a>
              ${r.tags.map((t) => `<button class="chip" data-tag="${esc(t)}">${esc(t)}</button>`).join("")}`}
    </div>
    ${bk && bk.origin && bk.origin.changed ? `<div class="banner">${ic("spark", "s")}<span class="grow">Your family recipe “${esc(bk.origin.name)}” changed after you added it to this book.</span>
      <a class="btn small" href="${recipeHash(bk.origin.id)}">Open it</a><button class="btn small primary" id="refreshOrigin">Update this edition from it</button></div>` : ""}
    ${heroHTML(r)}
    <h1 class="r-title">${esc(r.name)}</h1>
    ${bk && r.headnote ? `<p class="headnote">${esc(r.headnote)}</p>` : ""}
    <div class="r-meta">
      <span>Makes <b>${esc(makes(base, r.yield_unit))}</b></span>
      ${r.prep_minutes ? `<span title="Hands-on time">${ic("timer", "s")} Prep <b>${durR(r, "prep_minutes")}</b></span>` : ""}
      ${r.total_minutes ? `<span title="From starting to eating, waiting included">${r.prep_minutes ? "" : ic("timer", "s") + " "}Ready in <b>${durR(r, "total_minutes")}</b></span>` : ""}
      <span>${r.ingredients.length} ingredients</span><span>${r.steps.length} steps</span>
      ${v.total_grams ? `<span>${num(v.total_grams * (1 / f))} g in all</span>` : ""}
    </div>
    <div class="r-actions">
      ${bk ? `<a class="btn primary" href="${hereEditHash(r.id)}">${ic("edit", "s")} Edit for the book <kbd>E</kbd></a>`
      : cooking ? `<a class="btn herb" href="#/cook/${encodeURIComponent(cooking.id)}">${ic("play", "s")} Continue cooking · step ${Math.min(cooking.steps_done + 1, cooking.steps_total)}</a>`
                : `<button class="btn primary" id="cookBtn">${ic("play", "s")} Start cooking <kbd>C</kbd></button>`}
      ${bk ? "" : `<a class="btn" href="${hereEditHash(r.id)}">${ic("edit", "s")} Edit <kbd>E</kbd></a>`}
      <button class="btn" id="askBtn">${ic("spark", "s")} Ask Claude <kbd>A</kbd></button>
      <span class="grow"></span>
      <button class="iconbtn" id="moreBtn" title="More">${ic("more")}</button>
    </div>
    <div class="scalebar">
      <span class="lbl">Make</span>
      <span class="stepper"><button id="sDown" aria-label="Fewer">−</button><input id="sIn" inputmode="decimal" value="${num(v.servings)}" aria-label="How many"><span class="u">${esc(plural(r.yield_unit || "serving", v.servings))}</span><button id="sUp" aria-label="More">+</button></span>
      <span class="seg" id="quick">${quick.map(([x, l]) => `<button data-x="${x}" class="${Math.abs(f - x) < 1e-6 ? "on" : ""}">${l}</button>`).join("")}</span>
      ${v.total_grams ? `<label class="weight">or <input id="wIn" inputmode="decimal" placeholder="${num(v.total_grams)}" value="${v.scale.weight ? num(v.scale.weight) : ""}"> g total</label>` : ""}
      ${scaled ? `<span class="changed">×${num(f)}</span><button class="btn small ghost" id="sReset">${ic("undo", "s")} Original</button>` : ""}
      <span style="flex:1"></span>
      <span class="seg" id="units" title="Units">${UNIT_SYSTEMS.map(([k, l]) => `<button data-u="${k}" class="${!printed && mode === k ? "on" : ""}">${l}</button>`).join("")}${bk ? `<button data-u="printed" class="${printed ? "on" : ""}" title="As it will be printed, in the book's house style">As printed</button>` : ""}</span>
      ${v.has_bakers ? `<span class="toggle ${S.bakers ? "on" : ""}" id="bakers" role="switch" aria-checked="${S.bakers}" tabindex="0"><i></i>Baker's %</span>` : ""}
    </div>
    ${v.scale_error ? `<div class="banner">${esc(v.scale_error)}</div>` : ""}
    <div class="r-grid">
      <section>
        <h2 class="r-col-h">Ingredients <span class="hint">${got.size ? `${got.size} of ${v.ingredients.length} ready · <a href="#" id="clearGot">clear</a>` : "tap to tick off"}</span>
          <button class="btn small ghost copy-ings" id="copyIngs" title="Copy the list as text, to paste into a message">${ic("copy", "s")} Copy</button></h2>
        <ul class="ings" id="ings">${printed ? bk.styled.ingredients.map((g, i, all) => `${secHead(g.section, i ? all[i - 1].section : null, i, "ing-sec")}<li class="ing ${got.has(i) ? "got" : ""}" data-i="${i}"><span class="box"></span><span class="amt">${esc(g.amount)}</span><span class="nm">${esc(g.name)}</span><span class="pct"></span></li>`).join("") : ingHTML(v.ingredients, got, showPct, true)}</ul>
      </section>
      <section>
        <h2 class="r-col-h">Method</h2>
        ${r.steps.length ? `<ol class="steps">${(printed ? bk.styled.steps.map((t, i) => { const h = (bk.styled.step_titles || [])[i]; return { text: t, timers: [], heading: h && (i === 0 || bk.styled.step_titles[i - 1] !== h) ? h : null }; }) : v.steps).map((s, i) => `${s.heading ? `<li class="step-sec" role="presentation">${esc(s.heading)}</li>` : ""}<li class="step" style="--i:${i}"><span class="num">${i + 1}</span><div class="txt">${stepHTML(s)}${stepPhotosHTML(r, i)}</div><button class="step-cam" data-step="${i}" title="Add a photo of step ${i + 1}" aria-label="Add a photo of step ${i + 1}">${ic("camera", "s")}</button></li>`).join("")}</ol>`
          : `<p style="color:var(--muted)">No steps yet. <a href="${hereEditHash(r.id)}">Add them</a> or ask Claude to write them.</p>`}
        ${scaled && v.caveats.length ? `<div class="note-card scale"><h4>${ic("scale", "s")} Scaling ×${num(f)} — worth knowing</h4><ul>${v.caveats.map((c) => `<li>${esc(c)}</li>`).join("")}</ul></div>` : ""}
        ${v.altitude ? altitudeCard(v.altitude) : ""}
        ${r.notes ? `<h2 class="r-col-h" style="margin-top:26px">Notes</h2><p class="notes">${esc(printed ? bk.styled.notes : r.notes)}</p>` : ""}
        ${bk && r.editor_notes ? `<div class="note-card editor"><h4>${ic("note", "s")} Editor's notes <span style="font-weight:500;color:var(--muted)">· private, never printed</span></h4><div style="white-space:pre-wrap;font-size:14px">${esc(r.editor_notes)}</div></div>` : ""}
        ${galleryHTML(r)}
        <div class="r-foot">
          <span>Updated ${esc(ago(r.updated_at))}</span>
          ${bk && bk.origin && bk.origin.name ? `<span>From your family recipe <a href="${recipeHash(bk.origin.id)}">${esc(bk.origin.name)}</a></span>` : ""}
          ${r.source ? `<span>Source: ${/^https?:\/\//.test(r.source) ? `<a href="${esc(r.source)}" target="_blank" rel="noopener">${esc(r.source.replace(/^https?:\/\/(www\.)?/, "").slice(0, 60))}</a>` : esc(r.source)}</span>` : ""}
        </div>
      </section>
    </div>
  </article>`;

  // interactions
  $$(".crumbs .chip").forEach((b) => (b.onclick = () => { S.tag = b.dataset.tag; store.set("cb-tag", S.tag); nav("#/"); }));
  if ($("#cookBtn")) $("#cookBtn").onclick = startCooking;
  $("#askBtn").onclick = () => toggleChat(true);
  $("#moreBtn").onclick = (e) => recipeMenu(e.currentTarget);
  $$("#main [data-ph]").forEach((el) => (el.onclick = () => openPhoto(Number(el.dataset.ph))));
  $("#phAdd").onclick = () => pickPhotos(null);
  $$("#main .step-cam").forEach((b) => (b.onclick = () => pickPhotos(Number(b.dataset.step))));
  const setScale = (q) => nav(hereHash(r.id, q), { replace: true });
  if (bk) {
    $$("#status button").forEach((b) => (b.onclick = () => setBookStatus(bk.id, r.id, b.dataset.s)));
    const ro = $("#refreshOrigin");
    if (ro) ro.onclick = async () => { try { const res = await api(`${recipeApi(r.id)}/refresh`, { body: {} }); await loadRecipe({ keepScroll: true }); toast("Updated from your family recipe — headnote kept, status back to draft", { action: "Undo", onAction: () => undoToken(res.undo, () => loadRecipe({ keepScroll: true })) }); } catch (e) { fail(e); } };
  }
  const stepAmt = base >= 10 ? Math.max(1, Math.round(base / 6)) : 1;
  $("#sDown").onclick = () => { const n = Math.max(stepAmt, (Number(v.servings) || base) - stepAmt); setScale({ servings: num(n) }); };
  $("#sUp").onclick = () => setScale({ servings: num((Number(v.servings) || base) + stepAmt) });
  $("#sIn").onchange = (e) => { const n = parseFloat(String(e.target.value).replace(",", ".")); if (n > 0) setScale({ servings: num(n) }); };
  $("#sIn").onkeydown = (e) => { if (e.key === "Enter") e.target.blur(); };
  $$("#quick button").forEach((b) => (b.onclick = () => setScale(b.dataset.x === "1" ? {} : { x: b.dataset.x })));
  if ($("#wIn")) $("#wIn").onchange = (e) => { const n = parseFloat(String(e.target.value).replace(",", ".")); setScale(n > 0 ? { weight: num(n) } : {}); };
  if ($("#sReset")) $("#sReset").onclick = () => setScale({});
  $$("#units button").forEach((b) => (b.onclick = () => { if (b.dataset.u === "printed") { S.printed = true; renderRecipe(); } else { S.printed = false; setUnits(b.dataset.u); } }));
  const bkT = $("#bakers");
  if (bkT) bkT.onclick = bkT.onkeydown = (e) => { if (e.type === "keydown" && e.key !== " " && e.key !== "Enter") return; e.preventDefault(); S.bakers = !S.bakers; store.set("cb-bakers", S.bakers); renderRecipe(); };
  $$("#ings .amt.pick").forEach((b) => (b.onclick = (e) => { e.stopPropagation(); measurePop(b, Number(b.dataset.m)); }));
  $$("#ings .ing").forEach((li) => (li.onclick = () => {
    const i = Number(li.dataset.i);
    got.has(i) ? got.delete(i) : got.add(i);
    store.set(gotKey(), [...got]);
    li.classList.toggle("got");
    const h = li.closest("section").querySelector(".hint");
    if (h) h.innerHTML = got.size ? `${got.size} of ${v.ingredients.length} ready · <a href="#" id="clearGot">clear</a>` : "tap to tick off";
    bindClearGot();
  }));
  $("#copyIngs").onclick = async () => {
    // the list as shown now (scaled, in the chosen units), ready to paste into a message
    const rows = printed ? bk.styled.ingredients.map((g) => ({ section: g.section, line: `${g.amount} ${g.name}`.trim() }))
      : v.ingredients.map((g) => {
        const amt = `${g.approx ? "≈ " : ""}${g.text_amount || ""}${g.text_unit && g.text_amount ? " " + g.text_unit : ""}`.trim();
        return { section: g.section, line: !g.text_amount && /taste/i.test(g.text_unit || "") ? `${g.name}, to taste` : `${amt} ${g.name}`.trim() };
      });
    const out = [`${r.name} · ${makes(v.servings, r.yield_unit)}`];
    rows.forEach((x, i) => {
      if (x.section && (i === 0 || rows[i - 1].section !== x.section)) out.push("", `${x.section}:`);
      else if (!x.section && i && rows[i - 1].section) out.push("");
      else if (i === 0) out.push("");
      out.push(`- ${x.line}`);
    });
    const ok = await copyText(out.join("\n"));
    const b = $("#copyIngs");
    if (ok) { b.innerHTML = `${ic("check", "s")} Copied`; toast("Ingredients copied — paste them into a message"); setTimeout(() => { if (b.isConnected) b.innerHTML = `${ic("copy", "s")} Copy`; }, 2000); }
    else toast("Couldn't copy here — select the list and copy it by hand");
  };
  const bindClearGot = () => { const c = $("#clearGot"); if (c) c.onclick = (e) => { e.preventDefault(); store.set(gotKey(), []); renderRecipe(); }; };
  bindClearGot();
  bindTimerChips($("#main"), r.name);
}

function altitudeCard(a) {
  const b = a.boiling || {};
  const bp = b.boiling_point_c ?? b.celsius ?? b.boiling_point;
  const adj = a.baking || {};
  const items = [];
  for (const [k, val] of Object.entries(adj)) {
    if (["altitude_m", "altitude_ft", "band", "note", "altitude"].includes(k)) continue;
    if (typeof val === "string") items.push(`<li><b>${esc(k.replace(/_/g, " "))}:</b> ${esc(val)}</li>`);
  }
  if (Array.isArray(adj.adjustments)) adj.adjustments.forEach((x) => items.push(`<li>${esc(typeof x === "string" ? x : JSON.stringify(x))}</li>`));
  return `<div class="note-card alt"><h4>${ic("mountain", "s")} At your altitude (${num(a.altitude_m)} m)</h4>
    ${bp ? `<div style="font-size:14px;color:var(--ink-2)">Water boils at about <b>${num(bp)} °C</b> — boiling and simmering take a little longer.</div>` : ""}
    ${items.length ? `<ul>${items.join("")}</ul>` : ""}
    ${adj.note ? `<div style="font-size:13px;color:var(--muted);margin-top:6px">${esc(adj.note)}</div>` : ""}</div>`;
}

async function setUnits(u) {
  S.data.settings.units = u;
  try { await api("/api/settings", { body: { units: u } }); } catch (e) { fail(e); }
  if (S.route.name === "recipe") loadRecipe({ keepScroll: true });
  if (S.cook) reloadCook();
}

/* ------------------------------------------------------------- popover */
let pop = null;
function closePopover() { if (pop) { pop.remove(); pop = null; } }
function popover(anchor, items) {
  closePopover();
  pop = document.createElement("div");
  pop.className = "note-card";
  Object.assign(pop.style, { position: "fixed", zIndex: 50, padding: "6px", margin: 0, minWidth: "230px", boxShadow: "var(--shadow-lift)" });
  pop.innerHTML = items.map((it, i) => it === "-" ? '<div style="height:1px;background:var(--line);margin:4px 6px"></div>'
    : `<button class="btn ghost ${it.danger ? "danger" : ""}" data-i="${i}" style="width:100%;justify-content:flex-start;font-weight:550">${ic(it.icon, "s")} ${esc(it.label)}</button>`).join("");
  document.body.append(pop);
  const r = anchor.getBoundingClientRect();
  const w = pop.offsetWidth;
  pop.style.top = `${Math.min(r.bottom + 6, innerHeight - pop.offsetHeight - 10)}px`;
  pop.style.left = `${Math.max(10, Math.min(r.right - w, innerWidth - w - 10))}px`;
  $$("button", pop).forEach((b) => (b.onclick = () => { const it = items[Number(b.dataset.i)]; closePopover(); it.run(); }));
  setTimeout(() => document.addEventListener("click", function off(e) { if (pop && !pop.contains(e.target)) { closePopover(); } document.removeEventListener("click", off); }), 0);
}

function recipeMenu(anchor) {
  const v = S.view, r = v.recipe;
  const scaled = Math.abs(v.factor - 1) > 1e-6;
  if (v.book) {
    return popover(anchor, [
      ...(v.book.origin && v.book.origin.name ? [{ icon: "book", label: "Open the family recipe", run: () => nav(recipeHash(v.book.origin.id)) }] : []),
      { icon: "download", label: "Download as JSON", run: () => downloadJSON(r) },
      "-",
      { icon: "trash", label: "Remove from the book", danger: true, run: () => removeFromBook(v.book.id, r) },
    ]);
  }
  popover(anchor, [
    { icon: "copy", label: "Duplicate", run: () => duplicate(r.id, {}) },
    ...(scaled ? [{ icon: "scale", label: `Save a copy for ${makes(v.servings, r.yield_unit)}`, run: () => duplicate(r.id, { factor: v.factor, name: `${r.name} (${makes(v.servings, r.yield_unit)})` }) }] : []),
    { icon: "download", label: "Download as JSON", run: () => downloadJSON(r) },
    { icon: "book", label: "Add to a book…", run: () => openAddToBook([r.id]) },
    { icon: "download", label: "Print or save as PDF…", run: () => openExport({ ids: [r.id] }) },
    { icon: "import", label: "Share as a cookbook file", run: () => download(`/export/package?ids=${encodeURIComponent(r.id)}&title=${encodeURIComponent(r.name)}`) },
    "-",
    { icon: "trash", label: "Delete recipe", danger: true, run: () => deleteRecipe(r) },
  ]);
}

async function duplicate(id, body) {
  try {
    const r = await api(`/api/recipes/${encodeURIComponent(id)}/duplicate`, { body });
    await refresh();
    nav(recipeHash(r.id));
    toast(`Made “${r.name}”`, { action: "Edit it", onAction: () => nav(`#/r/${encodeURIComponent(r.id)}/edit`) });
  } catch (e) { fail(e); }
}

function downloadJSON(r) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(r, null, 2)], { type: "application/json" }));
  a.download = `${r.id}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

async function deleteRecipe(r) {
  try {
    const res = await api(`/api/recipes/${encodeURIComponent(r.id)}`, { method: "DELETE" });
    await refresh();
    nav("#/");
    toast(`Deleted “${r.name}”`, { action: "Undo", ms: 10000, onAction: () => undoToken(res.undo, () => nav(recipeHash(r.id))) });
  } catch (e) { fail(e); }
}

async function undoToken(token, then) {
  try { await api(`/api/undo/${token}`, { body: {} }); await refresh(); toast("Undone"); then && then(); }
  catch (e) { fail(e); }
}

/* =============================================================== editor */
const UNITS = ["g", "kg", "ml", "l", "cup", "tbsp", "tsp", "oz", "lb", "count", "clove", "slice", "leaf", "pinch", "to taste", "can"];

// Section headings live in the editor as rows of their own: {h: "Filling"} among the
// ingredients and among the steps. They are sent the same way ({section: "Filling"});
// the server turns them into each ingredient's section and the recipe's step_sections.
function stepTitles(r) {
  const n = (r.steps || []).length, out = Array(n).fill(null);
  const secs = [...(r.step_sections || [])].filter((x) => x.start < n).sort((a, b) => a.start - b.start);
  secs.forEach((x, k) => { const end = k + 1 < secs.length ? secs[k + 1].start : n; for (let i = x.start; i < end; i++) out[i] = x.title || null; });
  return out;
}
function withHeads(rows, titleOf) {
  const out = [];
  let prev = null;
  rows.forEach((row, i) => {
    const t = titleOf(row, i) || null;
    if (t !== prev) { out.push({ h: t || "" }); prev = t; }
    out.push(row);
  });
  return out;
}
function blankRecipe() { return { name: "", servings: 4, yield_unit: "serving", tags: [], ingredients: [{ amount: "", unit: "g", name: "" }], steps: [{ t: "", o: null }], notes: "", source: "", photos: [], prep_minutes: "", total_minutes: "" }; }

/* how long a recipe takes (recipe_mcp/times.py does the same on the server, which has the last word) */
function dur(m) {
  m = Math.round(Number(m) || 0); if (!m) return "";
  const d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60), mm = m % 60, out = [];
  if (d) out.push(`${d} day${d > 1 ? "s" : ""}`); if (h) out.push(`${h} h`); if (mm && !d) out.push(`${mm} min`);
  return out.join(" ");
}
const DUR_UNIT = { d: 1440, day: 1440, days: 1440, h: 60, hr: 60, hrs: 60, hour: 60, hours: 60, m: 1, min: 1, mins: 1, minute: 1, minutes: 1,
  "día": 1440, "días": 1440, dia: 1440, dias: 1440, hora: 60, horas: 60, minuto: 1, minutos: 1 };
function parseDur(v) {  // → minutes, 0 for empty, null for "that isn't a time"
  const s = String(v ?? "").trim().toLowerCase(); if (!s) return 0;
  const c = s.match(/^(\d+):(\d{1,2})$/); if (c) return Number(c[1]) * 60 + Number(c[2]);
  const re = /(\d+(?:[.,]\d+)?[½¼¾⅓⅔]?|[½¼¾⅓⅔])\s*([a-zá-ú]+)?/g;
  if (s.replace(re, "").replace(/\band\b|\by\b|[\s,+]/g, "")) return null;
  let t = 0, any = false;
  for (const [, n, u] of s.matchAll(re)) {
    if (u && !DUR_UNIT[u]) return null;
    const fr = FRAC[n.slice(-1)] || 0, base = fr ? n.slice(0, -1) : n;
    t += ((base ? parseFloat(base.replace(",", ".")) : 0) + fr) * (u ? DUR_UNIT[u] : 1); any = true;
  }
  return any ? Math.round(t) : null;
}
// a time may be a range: "20-30 min", "1-2 h", "45 min - 1 h" (times.py: shorter end in
// prep_minutes / total_minutes, longer in prep_max_minutes / total_max_minutes)
function durRange(lo, hi) {
  lo = Math.round(Number(lo) || 0); hi = Math.round(Number(hi) || 0);
  if (!lo) return ""; if (!hi || hi <= lo) return dur(lo);
  if (hi < 60) return `${lo}–${hi} min`;
  if (lo % 60 === 0 && hi % 60 === 0 && hi < 1440) return `${lo / 60}–${hi / 60} h`;
  if (lo % 1440 === 0 && hi % 1440 === 0) return `${lo / 1440}–${hi / 1440} days`;
  return `${dur(lo)} – ${dur(hi)}`;
}
const durR = (r, k) => durRange(r[k], r[k.replace("_minutes", "_max_minutes")]);
function parseRange(v) {  // → { lo, hi } in minutes (hi 0 when it's one time), { lo: 0 } for empty, null for "that isn't a time"
  const s = String(v ?? "").trim().toLowerCase();
  const halves = /^\d+:\d{1,2}$/.test(s) ? [s] : s.split(/\s*(?:-|–|—|~|〜)\s*/);
  if (halves.length === 1) { const m = parseDur(s); return m === null ? null : { lo: m, hi: 0 }; }
  if (halves.length !== 2 || !halves[0] || !halves[1]) return null;
  let [a, b] = halves;
  const unit = b.match(/[a-zá-ú]+/);
  if (!/[a-zá-ú:]/.test(a) && unit) a = `${a} ${unit[0]}`;
  const lo = parseDur(a), hi = parseDur(b);
  if (!lo || !hi) return null;
  return { lo: Math.min(lo, hi), hi: Math.max(lo, hi) > Math.min(lo, hi) ? Math.max(lo, hi) : 0 };
}
function timesText(r) { return [["prep_minutes", "Prep"], ["total_minutes", "Ready in"]].filter(([k]) => r[k]).map(([k, l]) => `${l} ${durR(r, k)}`).join(" · "); }
function editable(r) {
  return {
    name: r.name || "", servings: r.servings ?? 1, yield_unit: r.yield_unit || "serving", tags: [...(r.tags || [])],
    ingredients: withHeads(r.ingredients || [], (i) => i.section).map((i) => (i.h !== undefined ? i
      : { amount: i.amount === 0 && /taste/.test(i.unit || "") ? "" : num(i.amount), unit: i.unit || "", name: i.name, ...(i.measure ? { measure: i.measure } : {}) })),
    // each step remembers its saved position (o), so photos stay with their step when steps move
    steps: (() => { const titles = stepTitles(r); return withHeads((r.steps || []).map((x, i) => [x, i]), (p) => titles[p[1]])
      .map((p) => (p.h !== undefined ? p : typeof p[0] === "string" ? { t: p[0], o: r.id ? p[1] : null } : { t: p[0].t, o: p[0].o ?? null })); })(),
    photos: (r.photos || []).map((p) => ({ ...p })), icon: r.icon || "",
    notes: r.notes || "", source: r.source || "",
    prep_minutes: durR(r, "prep_minutes"), total_minutes: durR(r, "total_minutes"),
    headnote: r.headnote || "", editor_notes: r.editor_notes || "", status: r.status || "draft",
  };
}

async function openEditor(id) {
  const book = S.route.book || null;
  if (!(S.edit && S.edit.id === id && S.edit.book === book)) {
    try {
      const v = await api(`${recipeApi(id, book)}?units=as-written`);
      S.edit = { id, book, bookTitle: v.book && v.book.title, base: v.recipe.updated_at, data: editable(v.recipe), dirty: false, status: "saved" };
    } catch (e) { fail(e); return nav("#/"); }
  }
  renderEditor();
}

function openDraft() {
  if (!(S.edit && !S.edit.id)) S.edit = { id: null, data: blankRecipe(), dirty: false, status: "draft" };
  renderEditor();
  setTimeout(() => { const t = $("#eName"); if (t && !t.value) t.focus(); }, 30);
}

function saveStateHTML() {
  const e = S.edit;
  if (!e.id) return `<span class="savestate">${e.imported ? "Imported — check it, then save" : "Not saved yet"}</span>`;
  return { saving: `<span class="savestate">${ic("timer", "s")} Saving…</span>`, saved: `<span class="savestate ok">${ic("check", "s")} All changes saved</span>`,
    dirty: `<span class="savestate">Editing…</span>`, error: `<span class="savestate bad">Couldn't save · <a href="#" id="retry">Retry</a></span>` }[e.status] || "";
}
function updateSaveState() {
  const el = $("#saveState");
  if (el) { el.innerHTML = saveStateHTML(); const rt = $("#retry"); if (rt) rt.onclick = (ev) => { ev.preventDefault(); saveEdit.flush(); }; }
}

function renderEditor() {
  const e = S.edit, d = e.data;
  const isNew = !e.id;
  $("#main").innerHTML = `<article class="recipe edit">
    <div class="crumbs"><a class="btn small ghost ${e.book ? "booklink" : "back"}" href="${isNew ? "#/" : hereHash(e.id)}">${ic("left", "s")} ${isNew ? "Recipes" : e.book ? "Back to the recipe" : "Recipe"}</a>
      ${e.book ? `<span class="chip on">${ic("book", "s")} Editing the edition in “${esc(e.bookTitle || "")}” · your family recipe stays as it is</span>` : ""}</div>
    <div id="conflict"></div>
    <div class="r-actions" style="margin-top:0">
      <span id="saveState">${saveStateHTML()}</span><span class="grow"></span>
      ${isNew ? `<a class="btn" href="#/" id="discard">Discard</a><button class="btn primary" id="saveNew">${ic("check", "s")} Save recipe</button>`
              : `<button class="btn primary" id="doneBtn">${ic("check", "s")} Done</button>`}
    </div>
    <div class="name-row"><button class="icon-btn" id="eIcon" title="Change the icon" aria-label="Change the icon" aria-expanded="false">${editTile(d)}</button>
      <input class="r-title-in" id="eName" placeholder="Recipe name" value="${esc(d.name)}" aria-label="Recipe name"></div>
    <div class="icon-pick" id="iconPick" hidden>
      <div class="ip-head"><b>Icon</b><span>An emoji or a picture of yours. Without one, lists show the dish photo or the first letter.</span></div>
      <div class="ip-emojis">${FOOD_EMOJI.map((x) => `<button data-e="${x}" class="${d.icon === x ? "on" : ""}">${x}</button>`).join("")}</div>
      <div class="ip-acts"><label class="field"><span>Another emoji</span><input class="in" id="ipOther" maxlength="16" style="width:90px" placeholder="🙂"></label>
        <button class="btn small" id="ipUpload">${ic("camera", "s")} Use a picture…</button>
        <button class="btn small ghost" id="ipNone">${ic("x", "s")} No icon</button></div>
    </div>
    ${e.book ? `<label class="field" style="margin-bottom:12px"><span>Headnote · the short introduction printed above the recipe</span><textarea class="in headnote-in" id="eHead" rows="2" placeholder="Why this recipe matters, when to make it, what makes it work…">${esc(d.headnote)}</textarea></label>
      <div class="fields"><div class="field"><span>Status</span><span class="seg" id="eStatus">${["draft", "edited", "ready"].map((x) => `<button data-s="${x}" class="st-${x} ${d.status === x ? "on" : ""}">${x[0].toUpperCase() + x.slice(1)}</button>`).join("")}</span></div></div>` : ""}
    <div class="fields">
      <label class="field"><span>Makes</span><input class="in" id="eServ" inputmode="decimal" style="width:80px" value="${esc(num(d.servings))}"></label>
      <label class="field"><span>of</span><input class="in" id="eYield" list="yields" style="width:130px" value="${esc(d.yield_unit)}" placeholder="servings"></label>
      <label class="field time-f" title="Hands-on time: measuring, chopping, kneading"><span>Prep <i class="opt">optional</i></span><input class="in" id="ePrep" style="width:110px" value="${esc(d.prep_minutes || "")}" placeholder="20-30 min"><em class="tnote" id="ePrepN"></em></label>
      <label class="field time-f" title="From starting to eating, waiting included: rising, resting, baking"><span>Ready in <i class="opt">optional</i></span><input class="in" id="eTotal" style="width:110px" value="${esc(d.total_minutes || "")}" placeholder="1-2 h"><em class="tnote" id="eTotalN"></em></label>
      <div class="field" style="flex:1"><span>Tags</span><div class="tagsin" id="eTags">${d.tags.map((t, i) => `<span class="chip">${esc(t)}<button data-i="${i}" aria-label="Remove ${esc(t)}">${ic("x", "s")}</button></span>`).join("")}<input id="eTagIn" placeholder="${d.tags.length ? "" : "bread, quick, vegetarian…"}" list="taglist"></div></div>
    </div>
    <datalist id="yields">${["serving", "loaf", "cookie", "muffin", "pizza", "cake", "batch", "jar", "piece"].map((y) => `<option value="${y}">`).join("")}</datalist>
    <datalist id="taglist">${(S.data?.tags || []).map(([t]) => `<option value="${esc(t)}">`).join("")}</datalist>
    <datalist id="units">${UNITS.map((u) => `<option value="${u}">`).join("")}</datalist>
    <div class="edit-grid">
      <section class="edit-sec"><h3>Ingredients <span class="hint">Amount, unit, name · missed one? use the + between rows · paste a whole list into a name box</span></h3>
        <div class="erows" id="eIngs"></div>
        <div class="addrows"><button class="btn small addrow" id="addIng">${ic("plus", "s")} Add ingredient</button>
          <button class="btn small ghost addrow" id="addIngSec" title="For recipes in parts: “Dough” and “Filling”, “Sauce” and “Meat”">${ic("plus", "s")} Add section</button></div></section>
      <section class="edit-sec"><h3>Method <span class="hint">One step per box · the + between steps adds one there · write times as numbers (“rest 30 min”) to get timers</span></h3>
        <div class="erows" id="eSteps"></div>
        <div class="addrows"><button class="btn small addrow" id="addStep">${ic("plus", "s")} Add step</button>
          <button class="btn small ghost addrow" id="addStepSec" title="For methods in parts: make the dough, make the filling, assemble">${ic("plus", "s")} Add section</button></div></section>
      <section class="edit-sec"><h3>Notes</h3><textarea class="in" id="eNotes" rows="3" style="width:100%" placeholder="Tips, what worked, what to try next time">${esc(d.notes)}</textarea></section>
      <section class="edit-sec"><h3>Source</h3><input class="in" id="eSource" style="width:100%" placeholder="A link, a book, Grandma…" value="${esc(d.source)}"></section>
      ${e.book ? `<section class="edit-sec"><h3>Editor's notes <span class="hint">Private: tester feedback, questions for the publisher · never printed</span></h3><textarea class="in" id="eEdNotes" rows="3" style="width:100%">${esc(d.editor_notes)}</textarea></section>` : ""}
      ${isNew ? "" : e.book ? `<section class="edit-sec"><button class="btn danger" id="eRemove">${ic("trash", "s")} Remove from the book</button></section>`
        : `<section class="edit-sec"><button class="btn danger" id="eDelete">${ic("trash", "s")} Delete this recipe</button></section>`}
    </div>
  </article>`;
  renderIngRows();
  renderStepRows();
  const bind = (id, key, conv = (x) => x) => ($(id).oninput = (ev) => { d[key] = conv(ev.target.value); changed(); });
  bindIconPicker(d);
  bind("#eName", "name"); bind("#eServ", "servings"); bind("#eYield", "yield_unit"); bind("#eNotes", "notes"); bind("#eSource", "source");
  // times: say how it was read ("= 1 h 30 min") or that it wasn't, as they type
  [["#ePrep", "prep_minutes"], ["#eTotal", "total_minutes"]].forEach(([id, key]) => {
    const inp = $(id), note = $(id + "N");
    const show = () => {
      const t = parseRange(inp.value), m = t && t.lo, typed = inp.value.trim(), read = t ? durRange(t.lo, t.hi) : "";
      inp.classList.toggle("bad", t === null);
      note.textContent = t === null ? "try “45 min”, “1 h 30” or “20-30 min”" : m && typed !== read ? `= ${read}` : "";
      note.classList.toggle("bad", t === null);
    };
    inp.oninput = () => { d[key] = inp.value; show(); changed(); };
    inp.onblur = () => { const t = parseRange(inp.value); if (t && t.lo) { inp.value = d[key] = durRange(t.lo, t.hi); show(); } };
    show();
  });
  autosize($("#eNotes"));
  if (e.book) {
    bind("#eHead", "headnote"); bind("#eEdNotes", "editor_notes"); autosize($("#eHead")); autosize($("#eEdNotes"));
    $$("#eStatus button").forEach((b) => (b.onclick = () => { d.status = b.dataset.s; $$("#eStatus button").forEach((x) => x.classList.toggle("on", x === b)); changed(); }));
    $("#eRemove").onclick = async () => { saveEdit.cancel(); const { id, book } = e; S.edit = null; await removeFromBook(book, { id, name: d.name }); };
  }
  const tagIn = $("#eTagIn");
  const addTag = () => { const t = tagIn.value.trim().toLowerCase().replace(/,$/, ""); if (t && !d.tags.includes(t)) { d.tags.push(t); changed(); } tagIn.value = ""; renderEditor(); $("#eTagIn").focus(); };
  tagIn.onkeydown = (ev) => {
    if (ev.key === "Enter" || ev.key === ",") { ev.preventDefault(); addTag(); }
    else if (ev.key === "Backspace" && !tagIn.value && d.tags.length) { d.tags.pop(); changed(); renderEditor(); $("#eTagIn").focus(); }
  };
  tagIn.onchange = () => { if (tagIn.value.trim()) addTag(); };
  $$("#eTags .chip button").forEach((b) => (b.onclick = () => { d.tags.splice(Number(b.dataset.i), 1); changed(); renderEditor(); }));
  $("#addIng").onclick = () => { d.ingredients.push({ amount: "", unit: "g", name: "" }); changed(); renderIngRows(); focusRow("#eIngs", d.ingredients.length - 1, ".amount"); };
  $("#addStep").onclick = () => { d.steps.push({ t: "", o: null }); changed(); renderStepRows(); focusRow("#eSteps", d.steps.length - 1, "textarea"); };
  // a new section comes with an empty row under it, ready to type into
  $("#addIngSec").onclick = () => { d.ingredients.push({ h: "" }, { amount: "", unit: "g", name: "" }); changed(); renderIngRows(); focusRow("#eIngs", d.ingredients.length - 2, ".sec-in"); };
  $("#addStepSec").onclick = () => { d.steps.push({ h: "" }, { t: "", o: null }); changed(); renderStepRows(); focusRow("#eSteps", d.steps.length - 2, ".sec-in"); };
  if ($("#doneBtn")) $("#doneBtn").onclick = async () => { await saveEdit.flush(); if (S.edit.status !== "error") nav(hereHash(e.id)); };
  if ($("#saveNew")) $("#saveNew").onclick = saveNew;
  if ($("#eDelete")) $("#eDelete").onclick = async () => { saveEdit.cancel(); const id = e.id; const name = d.name; S.edit = null; await deleteRecipe({ id, name }); };
}

function focusRow(sel, i, inner) { setTimeout(() => { const row = $$(`${sel} .erow`)[i]; if (row) $(inner, row).focus(); }, 20); }
function autosize(t) { if (!t) return; const f = () => { t.style.height = "auto"; t.style.height = t.scrollHeight + 2 + "px"; }; f(); t.addEventListener("input", f); }

const FRAC = { "½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": 0.125 };
function parseAmount(s) {
  s = String(s).trim();
  if (!s) return null;
  let total = 0, ok = false;
  for (const part of s.split(/\s+/)) {
    if (FRAC[part]) { total += FRAC[part]; ok = true; continue; }
    const m = part.match(/^(\d+(?:[.,]\d+)?)([½¼¾⅓⅔⅛])?$/);
    const fr = part.match(/^(\d+)\/(\d+)$/);
    if (m) { total += parseFloat(m[1].replace(",", ".")) + (m[2] ? FRAC[m[2]] : 0); ok = true; }
    else if (fr) { total += Number(fr[1]) / Number(fr[2]); ok = true; }
    else return null;
  }
  return ok ? Math.round(total * 1000) / 1000 : null;
}
const UNIT_RE = /^(g|grams?|kg|mg|ml|l|liters?|litres?|cups?|tbsp|tablespoons?|tsp|teaspoons?|oz|ounces?|lb|lbs|pounds?|cloves?|slices?|pinch(?:es)?|leaves|leaf|cans?|sticks?|count)\.?$/i;
function parseIngLine(line) {
  line = line.replace(/^[-•*\d]+[.)]\s+/, (m) => (/^\d+[.)]\s/.test(m) ? m : "")).replace(/^[-•*]\s*/, "").trim();
  if (!line) return null;
  const words = line.split(/\s+/);
  let i = 0, amt = "";
  while (i < words.length && /^[\d.,/½¼¾⅓⅔⅛]+$/.test(words[i])) { amt += (amt ? " " : "") + words[i]; i++; }
  let unit = "";
  if (i < words.length && UNIT_RE.test(words[i])) {
    unit = words[i].toLowerCase().replace(/\.$/, "");
    unit = { grams: "g", gram: "g", cups: "cup", tablespoon: "tbsp", tablespoons: "tbsp", teaspoon: "tsp", teaspoons: "tsp", ounces: "oz", ounce: "oz", lbs: "lb", pound: "lb", pounds: "lb", cloves: "clove", slices: "slice", pinches: "pinch", leaves: "leaf", liters: "l", litres: "l", liter: "l", litre: "l", cans: "can", sticks: "stick" }[unit] || unit;
    i++;
    if (words[i] === "of") i++;
  }
  const name = words.slice(i).join(" ");
  if (!amt && !unit) return { amount: "", unit: "to taste", name: line };
  return { amount: amt ? num(parseAmount(amt) ?? amt) : "", unit: unit || "count", name };
}

// the spot between two rows: hover (or, on a phone, the small +) to put a row right there
function insHTML(i, what) {
  return `<button class="ins" data-at="${i}" title="Insert ${what} here" aria-label="Insert ${what} here"><span>${ic("plus", "s")} ${what[0].toUpperCase() + what.slice(1)} here</span></button>`;
}
function bindIns(box, arr, blank, rerender, sel, inner) {
  $$(".ins", box).forEach((b) => (b.onclick = () => {
    const at = Number(b.dataset.at);
    arr.splice(at, 0, blank(at)); changed(); rerender(); focusRow(sel, at, inner);
  }));
}

function secRowHTML(row, i, what) {
  return `
    <div class="erow sec-row" data-i="${i}" draggable="false">
      <span class="grip" title="Drag to reorder">${ic("grip", "s")}</span>
      <input class="in sec-in" value="${esc(row.h)}" placeholder="Section, e.g. ${what}" aria-label="Section name">
      <button class="iconbtn x" title="Remove the heading (its rows stay)">${ic("x", "s")}</button>
    </div>`;
}
function bindSecRow(row, arr, i, rerender, sel) {
  const inp = $(".sec-in", row);
  inp.oninput = (e) => { arr[i].h = e.target.value; changed(); };
  inp.onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); focusRow(sel, i + 1, sel === "#eIngs" ? ".amount" : "textarea"); } };
  $(".x", row).onclick = () => { arr.splice(i, 1); changed(); rerender(); };
  dragRow(row, $(sel), arr, rerender);
}

function renderIngRows() {
  const d = S.edit.data;
  const box = $("#eIngs");
  box.innerHTML = d.ingredients.map((g, i) => (i ? insHTML(i, "ingredient") : "") + (g.h !== undefined ? secRowHTML(g, i, "Dough, Filling, Sauce") : `
    <div class="erow" data-i="${i}" draggable="false">
      <span class="grip" title="Drag to reorder">${ic("grip", "s")}</span>
      <input class="in amount" value="${esc(g.amount)}" placeholder="0" inputmode="decimal" aria-label="Amount">
      <input class="in unit" value="${esc(g.unit)}" list="units" placeholder="unit" aria-label="Unit">
      <input class="in name" value="${esc(g.name)}" placeholder="ingredient" aria-label="Ingredient">
      <button class="iconbtn x" title="Remove">${ic("x", "s")}</button>
    </div>`)).join("");
  // a new row takes the unit of the ingredient above it (a heading above: grams)
  bindIns(box, d.ingredients, (at) => ({ amount: "", unit: (d.ingredients[at - 1] && d.ingredients[at - 1].unit) || "g", name: "" }), renderIngRows, "#eIngs", ".amount");
  $$(".erow", box).forEach((row) => {
    const i = Number(row.dataset.i);
    const g = d.ingredients[i];
    if (g.h !== undefined) return bindSecRow(row, d.ingredients, i, renderIngRows, "#eIngs");
    $(".amount", row).oninput = (e) => { g.amount = e.target.value; changed(); };
    $(".unit", row).oninput = (e) => { g.unit = e.target.value; changed(); };
    const nm = $(".name", row);
    nm.oninput = (e) => { g.name = e.target.value; changed(); };
    nm.onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); d.ingredients.splice(i + 1, 0, { amount: "", unit: g.unit || "g", name: "" }); changed(); renderIngRows(); focusRow("#eIngs", i + 1, ".amount"); } };
    nm.onpaste = (e) => {
      const text = e.clipboardData.getData("text");
      if (!text.includes("\n")) return;
      e.preventDefault();
      const rows = text.split(/\r?\n/).map(parseIngLine).filter(Boolean);
      const empty = !g.name && !g.amount;
      d.ingredients.splice(i, empty ? 1 : 0, ...rows);
      changed(); renderIngRows();
      toast(`Added ${rows.length} ingredients — check the amounts`);
    };
    $(".x", row).onclick = () => { d.ingredients.splice(i, 1); if (!d.ingredients.some((x) => x.h === undefined)) d.ingredients.push({ amount: "", unit: "g", name: "" }); changed(); renderIngRows(); };
    dragRow(row, box, d.ingredients, renderIngRows);
  });
}

function renderStepRows() {
  const d = S.edit.data;
  const box = $("#eSteps");
  let n = 0;
  box.innerHTML = d.steps.map((s, i) => (i ? insHTML(i, "step") : "") + (s.h !== undefined ? secRowHTML(s, i, "Make the dough") : (n++, `
    <div class="erow step-row" data-i="${i}">
      <span class="grip" title="Drag to reorder">${ic("grip", "s")}</span>
      <span class="n">${n}</span>
      <textarea class="in" rows="1" placeholder="What to do…" aria-label="Step ${n}">${esc(s.t)}</textarea>
      ${stepPhotoThumbs(d, s)}
      <button class="iconbtn x" title="Remove">${ic("x", "s")}</button>
    </div>`))).join("");
  bindIns(box, d.steps, () => ({ t: "", o: null }), renderStepRows, "#eSteps", "textarea");
  $$(".erow", box).forEach((row) => {
    const i = Number(row.dataset.i);
    if (d.steps[i].h !== undefined) return bindSecRow(row, d.steps, i, renderStepRows, "#eSteps");
    const t = $("textarea", row);
    autosize(t);
    t.oninput = (e) => { d.steps[i].t = e.target.value; changed(); };
    t.onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); d.steps.splice(i + 1, 0, { t: "", o: null }); changed(); renderStepRows(); focusRow("#eSteps", i + 1, "textarea"); } };
    t.onpaste = (e) => {
      const text = e.clipboardData.getData("text");
      if (!text.includes("\n")) return;
      e.preventDefault();
      const rows = text.split(/\r?\n+/).map((x) => x.replace(/^\s*(\d+[.)]|step\s*\d+[:.]?|[-•*])\s*/i, "").trim()).filter(Boolean);
      d.steps.splice(i, d.steps[i].t ? 0 : 1, ...rows.map((t) => ({ t, o: null })));
      changed(); renderStepRows();
    };
    $(".x", row).onclick = () => {
      const had = d.photos.some((p) => p.step !== null && p.step === d.steps[i].o);
      d.steps.splice(i, 1); if (!d.steps.some((x) => x.h === undefined)) d.steps.push({ t: "", o: null }); changed(); renderStepRows();
      if (had) toast("That step's photos now go with the dish");
    };
    dragRow(row, box, d.steps, renderStepRows);
  });
}

let dragFrom = null;
function dragRow(row, box, arr, rerender) {
  const grip = $(".grip", row);
  grip.onmousedown = grip.ontouchstart = () => (row.draggable = true);
  row.ondragstart = (e) => { dragFrom = Number(row.dataset.i); row.classList.add("dragging"); e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", "row"); };
  row.ondragend = () => { row.draggable = false; row.classList.remove("dragging"); $$(".over", box).forEach((x) => x.classList.remove("over")); };
  row.ondragover = (e) => { if (dragFrom === null) return; e.preventDefault(); $$(".over", box).forEach((x) => x.classList.remove("over")); row.classList.add("over"); };
  row.ondrop = (e) => {
    e.preventDefault();
    const to = Number(row.dataset.i);
    if (dragFrom === null || dragFrom === to) return;
    const [it] = arr.splice(dragFrom, 1);
    arr.splice(to, 0, it);
    dragFrom = null;
    changed(); rerender();
  };
}

const FOOD_EMOJI = ["🍗", "🍖", "🥩", "🍔", "🌮", "🌯", "🥙", "🍕", "🍝", "🍜", "🍲", "🥘", "🍛", "🍣", "🍤", "🐟", "🦐", "🥗", "🥪", "🍳",
  "🥚", "🥞", "🧇", "🥓", "🥐", "🍞", "🥖", "🫓", "🧀", "🍚", "🫘", "🌽", "🥔", "🥕", "🍅", "🥑", "🥦", "🧅", "🧄", "🌶️",
  "🍎", "🍌", "🍓", "🍋", "🥥", "🍰", "🎂", "🧁", "🥧", "🍪", "🍩", "🍫", "🍮", "🍨", "☕", "🍵", "🥤", "🍹", "🥛", "🍯"];
// the icon the lists will show: its own, else the dish photo, else the letter
function editTile(d) {
  const dish = (d.photos || []).find((p) => p.step === null || p.step === undefined);
  return tile(d.name || "?", true, dish ? `${dish.id}.${dish.ext || "jpg"}` : null, d.icon || null);
}
function bindIconPicker(d) {
  const btn = $("#eIcon"), pick = $("#iconPick");
  const set = (icon) => {
    d.icon = icon; changed();
    btn.innerHTML = editTile(d);
    pick.querySelectorAll(".ip-emojis button").forEach((b) => b.classList.toggle("on", b.dataset.e === icon));
  };
  btn.onclick = () => { pick.hidden = !pick.hidden; btn.setAttribute("aria-expanded", String(!pick.hidden)); };
  pick.querySelectorAll(".ip-emojis button").forEach((b) => (b.onclick = () => set(b.dataset.e)));
  const other = $("#ipOther");
  other.onchange = other.onkeydown = (ev) => { if ((ev.type === "change" || ev.key === "Enter") && other.value.trim()) { set(other.value.trim()); other.value = ""; } };
  $("#ipNone").onclick = () => set("");
  $("#ipUpload").onclick = () => {
    const inp = document.createElement("input");
    inp.type = "file"; inp.accept = "image/*";
    inp.onchange = async () => {
      const f = inp.files[0];
      if (!f) return;
      const busy = toast("Adding the picture…", { ms: 60000 });
      try {
        const res = await fetch("/api/icon", { method: "POST", body: f, headers: { "Content-Type": f.type || "application/octet-stream" } });
        const j = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(j.error || "Couldn't add it");
        set(j.icon);
      } catch (e) { toast(e.message, { bad: true, ms: 9000 }); }
      busy();
    };
    inp.click();
  };
  // the name gives the letter: keep the button in step while typing
  $("#eName").addEventListener("input", () => { if (!d.icon) btn.innerHTML = editTile(d); });
}

function payload() {
  const d = S.edit.data;
  const steps = d.steps.filter((x) => x.h === undefined && x.t.trim());
  // photos follow their step to its new place; a deleted step's photos go with the dish
  const photos = d.photos.map((p) => {
    if (p.step === null || p.step === undefined) return { ...p, step: null };
    const at = steps.findIndex((x) => x.o === p.step);
    return { ...p, step: at < 0 ? null : at };
  });
  const sent = d.steps.filter((x) => x.h !== undefined || x.t.trim()).map((x) => (x.h !== undefined ? { section: x.h } : x.t));
  // one time goes as minutes, a range as "20-30" (the server splits it); anything else as typed, to be refused
  const mins = (v) => { const t = parseRange(v); return t === null ? v : t.hi ? `${t.lo}-${t.hi}` : t.lo; };
  return { ...d, steps: sent, photos, _sent: steps, prep_minutes: mins(d.prep_minutes), total_minutes: mins(d.total_minutes),
    servings: d.servings, ingredients: d.ingredients.map((g) => (g.h !== undefined ? { section: g.h } : { ...g, amount: g.amount === "" ? "" : (parseAmount(g.amount) ?? g.amount) })) };
}

function stepPhotoThumbs(d, s) {
  const ph = s.o === null ? [] : d.photos.filter((p) => p.step === s.o);
  return `<span class="step-thumbs" ${ph.length ? `title="${ph.length} photo${ph.length === 1 ? "" : "s"} with this step — they move with it"` : ""}>${ph.slice(0, 2).map((p) => `<img src="${photoSrc(p, true)}" alt="">`).join("")}</span>`;
}

function changed() {
  const e = S.edit;
  e.dirty = true;
  if (e.id) { e.status = "dirty"; updateSaveState(); saveEdit(); }
}

const saveEdit = debounce(async () => {
  const e = S.edit;
  if (!e || !e.id || !e.dirty) return;
  if (!e.data.name.trim()) { e.status = "error"; updateSaveState(); return; }
  e.status = "saving"; updateSaveState();
  e.dirty = false;
  try {
    const { _sent, ...body } = payload();
    const r = await api(recipeApi(e.id, e.book), { method: "PUT", body: { ...body, base_updated_at: e.base } });
    if (S.edit !== e) return;
    e.base = r.updated_at;
    // the server now numbers steps as sent: remember that, so the next save maps photos right
    e.data.steps.forEach((x) => { if (!_sent.includes(x)) x.o = null; });
    _sent.forEach((x, i) => (x.o = i));
    e.data.photos = r.photos || body.photos;
    e.status = e.dirty ? "dirty" : "saved";
    $("#conflict") && ($("#conflict").innerHTML = "");
  } catch (err) {
    e.dirty = true;
    if (err.status === 409) { e.status = "dirty"; showConflict(err.data.recipe); }
    else { e.status = "error"; toast(err.message, { bad: true }); }
  }
  updateSaveState();
}, 700);

function showConflict(theirs) {
  const c = $("#conflict");
  if (!c) return;
  c.innerHTML = `<div class="banner">${ic("spark", "s")}<span class="grow">This recipe was changed somewhere else (maybe by Claude) while you were editing.</span>
    <button class="btn small" id="cfTheirs">Load the new version</button><button class="btn small primary" id="cfMine">Keep mine</button></div>`;
  $("#cfTheirs").onclick = () => { S.edit = { ...S.edit, base: theirs.updated_at, data: editable(theirs), dirty: false, status: "saved" }; renderEditor(); };
  $("#cfMine").onclick = async () => { S.edit.base = theirs.updated_at; c.innerHTML = ""; S.edit.dirty = true; await saveEdit.flush(); };
}

async function saveNew() {
  const e = S.edit;
  if (!e.data.name.trim()) { toast("Give the recipe a name first", { bad: true }); $("#eName").focus(); return; }
  try {
    const { _sent, ...body } = payload();
    const r = await api("/api/recipes", { body });
    S.edit = null;
    await refresh();
    nav(recipeHash(r.id), { replace: true });
    toast(`Saved “${r.name}”`);
  } catch (err) { fail(err); }
}

/* ============================================================ cook mode */
async function startCooking() {
  const v = S.view;
  try {
    const s = await api("/api/cook", { body: { recipe_id: v.recipe.id, factor: v.factor, units: unitsMode() } });
    await refresh();
    nav(`#/cook/${encodeURIComponent(s.id)}`);
  } catch (e) { fail(e); }
}

async function openCook(sid) {
  try { S.cook = await api(`/api/cook/${encodeURIComponent(sid)}?units=${unitsMode()}`); }
  catch (e) { fail(e); return nav("#/"); }
  const first = S.cook.steps.findIndex((s) => !s.done);
  S.cookIdx = first === -1 ? S.cook.steps.length : first;
  const el = $("#cook");
  el.hidden = false;
  document.body.style.overflow = "hidden";
  keepAwake(true);
  if (!$("#main").innerHTML.trim()) renderHome();
  renderCook();
}

async function reloadCook() {
  if (!S.cook) return;
  try { S.cook = await api(`/api/cook/${encodeURIComponent(S.cook.id)}?units=${unitsMode()}`); renderCook(); }
  catch (e) { if (e.status === 404) { toast("This cooking session has ended"); closeCook(); } }
}

function closeCookOverlay() {
  $("#cook").hidden = true;
  document.body.style.overflow = "";
  keepAwake(false);
  S.cook = null;
}
function closeCook() {
  const rid = S.cook && S.cook.recipe_id;
  closeCookOverlay();
  nav(rid ? recipeHash(rid) : "#/");
}

function renderCook() {
  const c = S.cook, el = $("#cook");
  if (!c) return;
  const n = c.steps.length;
  const done = c.steps.filter((s) => s.done).length;
  const idx = S.cookIdx;
  const finished = idx >= n;
  const checked = new Set(c.checked || []);
  const scaled = Math.abs(c.scale.factor - 1) > 1e-6;
  el.innerHTML = `
    <div class="cook-top">
      <button class="iconbtn" id="cClose" title="Leave cook mode (Esc) — your progress is kept">${ic("x")}</button>
      <div class="grow"><div class="t">${esc(c.recipe_name)}</div>
        <div class="s">${finished ? "All steps done" : `Step ${idx + 1} of ${n}`} · ${esc(makes(c.servings, c.yield_unit))}${scaled ? ` (×${num(c.scale.factor)})` : ""}</div>
        <div class="progress"><i style="width:${n ? (done / n) * 100 : 0}%"></i></div></div>
      <span class="seg" id="cUnits">${UNIT_SYSTEMS.map(([k, l]) => `<button data-u="${k}" class="${unitsMode() === k ? "on" : ""}">${l}</button>`).join("")}</span>
      ${S.data && S.data.claude ? `<button class="btn" id="cAsk" title="Ask Claude (A)">${ic("spark", "s")}<span>Ask Claude</span></button>` : ""}
      <button class="iconbtn" id="cMore" title="More">${ic("more")}</button>
    </div>
    <div class="cook-tabs"><span class="seg"><button id="tStep" class="on">Step</button><button id="tIngs">Ingredients · ${checked.size}/${c.ingredients.length}</button></span></div>
    <div class="cook-body">
      <aside class="cook-ings"><h3>Ingredients</h3><ul class="ings" id="cIngs">${ingHTML(c.ingredients, checked, false)}</ul></aside>
      ${finished ? `<section class="cook-step finished">
          <div class="done-art">Enjoy!</div>
          <p style="color:var(--muted);font-size:17px;max-width:480px">That's every step of ${esc(c.recipe_name)}. Anything to remember for next time?</p>
          <textarea class="in" id="cNote" rows="3" style="width:min(520px,100%);font-size:16px" placeholder="Needed 5 more minutes; less salt next time…"></textarea>
          <label class="toggle on" id="cToRecipe" style="margin:12px 0" role="switch" aria-checked="true" tabindex="0"><i></i>Add the note to the recipe</label>
        </section>`
      : `<section class="cook-step" aria-live="polite"><div class="k">${c.steps[idx].section ? `<span class="k-sec">${esc(c.steps[idx].section)}</span> · ` : ""}Step ${idx + 1}</div><div class="big">${stepHTML(c.steps[idx])}</div>${(c.steps[idx].photos || []).length ? `<div class="cook-photos">${c.steps[idx].photos.map((p) => `<figure><img src="${photoSrc(p)}" alt="${esc(p.caption)}">${p.caption ? `<figcaption>${esc(p.caption)}</figcaption>` : ""}</figure>`).join("")}</div>` : ""}</section>`}
      <aside class="cook-next"><h3>All steps</h3>${c.steps.map((s, i) => `${s.heading ? `<div class="nstep-sec">${esc(s.heading)}</div>` : ""}<div class="nstep ${s.done ? "done" : ""} ${i === idx ? "cur" : ""}" data-i="${i}"><span class="n">${i + 1}</span><span>${esc(s.text)}</span></div>`).join("")}</aside>
    </div>
    <div class="cook-bottom">
      <button class="btn big" id="cBack" ${idx === 0 ? "disabled" : ""}>${ic("left")} Back</button>
      <span class="grow"></span>
      ${finished ? `<button class="btn big herb" id="cFinish">${ic("check")} Finish cooking</button>`
                 : `<button class="btn big herb" id="cNext">${ic("check")} ${idx === n - 1 ? "Last step done" : "Done · next"} <kbd style="border-color:rgba(255,255,255,.5)">Space</kbd></button>`}
    </div>`;
  $("#cClose").onclick = closeCook;
  if ($("#cAsk")) $("#cAsk").onclick = () => toggleChat(true);
  $$("#cUnits button").forEach((b) => (b.onclick = () => setUnits(b.dataset.u)));
  $("#cMore").onclick = (e) => popover(e.currentTarget, [
    { icon: "undo", label: "Start over", run: async () => { for (let i = 0; i < n; i++) if (c.steps[i].done) await cookPost({ step: i, done: false }); S.cookIdx = 0; await reloadCook(); } },
    { icon: "book", label: "Open the recipe", run: () => closeCook() },
    "-",
    { icon: "trash", label: "Stop cooking (forget progress)", danger: true, run: async () => { await cookPost({ discard: true }); toast("Stopped cooking"); closeCook(); refresh(); } },
  ]);
  $("#tStep").onclick = () => { el.classList.remove("show-ings"); $("#tStep").classList.add("on"); $("#tIngs").classList.remove("on"); };
  $("#tIngs").onclick = () => { el.classList.add("show-ings"); $("#tIngs").classList.add("on"); $("#tStep").classList.remove("on"); };
  if (el.classList.contains("show-ings")) { $("#tIngs").classList.add("on"); $("#tStep").classList.remove("on"); }
  $$("#cIngs .ing").forEach((li) => (li.onclick = () => {
    const i = Number(li.dataset.i);
    checked.has(i) ? checked.delete(i) : checked.add(i);
    c.checked = [...checked];
    li.classList.toggle("got");
    $("#tIngs").textContent = `Ingredients · ${checked.size}/${c.ingredients.length}`;
    cookPost({ checked: c.checked }, false);
  }));
  $$(".nstep").forEach((d) => (d.onclick = () => { S.cookIdx = Number(d.dataset.i); renderCook(); }));
  $("#cBack").onclick = cookBack;
  if ($("#cNext")) $("#cNext").onclick = cookNext;
  if ($("#cFinish")) $("#cFinish").onclick = cookFinish;
  const tr = $("#cToRecipe");
  if (tr) tr.onclick = () => { tr.classList.toggle("on"); tr.setAttribute("aria-checked", tr.classList.contains("on")); };
  bindTimerChips(el, c.recipe_name);
}

async function cookPost(body, rerender = true) {
  try {
    const r = await api(`/api/cook/${encodeURIComponent(S.cook.id)}`, { body: { ...body, units: unitsMode() } });
    if (rerender && r.steps) { S.cook = r; }
    return r;
  } catch (e) { fail(e); }
}
async function cookNext() {
  const c = S.cook, i = S.cookIdx;
  if (i >= c.steps.length) return;
  c.steps[i].done = true;
  const nextUndone = c.steps.findIndex((s, j) => j > i && !s.done);
  const anyUndone = c.steps.findIndex((s) => !s.done);
  S.cookIdx = nextUndone !== -1 ? nextUndone : anyUndone !== -1 ? anyUndone : c.steps.length;
  renderCook();
  await cookPost({ step: i, done: true });
}
async function cookBack() {
  const c = S.cook;
  if (S.cookIdx <= 0) return;
  S.cookIdx -= 1;
  const i = S.cookIdx;
  if (c.steps[i].done) { c.steps[i].done = false; renderCook(); await cookPost({ step: i, done: false }); }
  else renderCook();
}
async function cookFinish() {
  const c = S.cook;
  const note = ($("#cNote")?.value || "").trim();
  const toRecipe = $("#cToRecipe")?.classList.contains("on");
  await cookPost({ note: note || undefined, finish: true });
  if (note && toRecipe) {
    try {
      const v = await api(`/api/recipes/${encodeURIComponent(c.recipe_id)}?units=as-written`);
      const r = v.recipe;
      const stamp = new Date().toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
      await api(`/api/recipes/${encodeURIComponent(r.id)}`, { method: "PUT", body: { ...r, notes: (r.notes ? r.notes + "\n\n" : "") + `${stamp}: ${note}` } });
    } catch (e) { fail(e); }
  }
  toast(note && toRecipe ? "Nicely done — your note is on the recipe" : "Nicely done!");
  closeCook();
  refresh();
}

let wakeLock = null;
async function keepAwake(on) {
  try {
    if (on && "wakeLock" in navigator) { wakeLock = await navigator.wakeLock.request("screen"); }
    else if (!on && wakeLock) { await wakeLock.release(); wakeLock = null; }
  } catch { /* not allowed (e.g. plain http on a phone) */ }
}
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && S.cook) keepAwake(true); });

/* =============================================================== timers */
let timers = store.get("cb-timers", []);
let audio = null, ringLoop = null;
function saveTimers() { store.set("cb-timers", timers); }
function bindTimerChips(root, recipeName) {
  $$(".tchip", root).forEach((b) => (b.onclick = (e) => {
    e.stopPropagation();
    startTimer(Number(b.dataset.sec), b.dataset.label, recipeName, Number(b.dataset.max) || 0);
  }));
}
// a range ("35-40 min") rings at the short end to check it, and can keep going to the long end
function startTimer(sec, label, sub, max = 0) {
  try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch { /* no audio */ }
  if ("Notification" in window && Notification.permission === "default") Notification.requestPermission().catch(() => {});
  if (max > sec && timerPrefs().start === "max") { sec = max; max = 0; }   // Settings: start at the long end
  timers.push({ id: Date.now() + Math.random(), label, sub, total: sec, max: max > sec ? max : 0, end: Date.now() + sec * 1000, paused: null, ringing: false });
  saveTimers();
  renderTimers();
  toast(`Timer started · ${label}`);
}
function fmtClock(ms) {
  const s = Math.max(0, Math.ceil(ms / 1000));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(x).padStart(2, "0")}` : `${m}:${String(x).padStart(2, "0")}`;
}
// timer settings (Settings → Timers), kept in this browser
const TIMER_DEFAULTS = { start: "min", tone: "chime", more: true };
const timerPrefs = () => ({ ...TIMER_DEFAULTS, ...store.get("cb-timer", {}) });
const TONES = [["chime", "Sound 1"], ["bell", "Sound 2"]];
function beep(tone = timerPrefs().tone) {
  if (!audio) return;
  const t0 = audio.currentTime;
  // chime: three quick rising notes · bell: a slower ding-dong that rings on
  const notes = tone === "bell" ? [[0, 659, 0.9, "triangle"], [0.45, 523, 1.1, "triangle"]]
    : [[0, 880, 0.18, "sine"], [0.22, 946, 0.18, "sine"], [0.44, 1012, 0.18, "sine"]];
  notes.forEach(([d, f, len, type]) => {
    const o = audio.createOscillator(), g = audio.createGain();
    o.type = type; o.frequency.value = f;
    g.gain.setValueAtTime(0.0001, t0 + d); g.gain.exponentialRampToValueAtTime(0.35, t0 + d + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t0 + d + len);
    o.connect(g).connect(audio.destination); o.start(t0 + d); o.stop(t0 + d + len + 0.02);
  });
}
// seconds left from what a range timer has run (extra time included) to its long end
const toMax = (t) => (t.max && !t.extended ? Math.max(0, t.max - (t.ran ?? t.total)) : 0);
function renderTimers() {
  const box = $("#timers");
  const now = Date.now();
  let anyRing = false;
  for (const t of timers) {
    if (!t.paused && !t.ringing && now >= t.end) {
      t.ringing = true; saveTimers();
      try { navigator.vibrate && navigator.vibrate([300, 150, 300, 150, 300]); } catch { /* */ }
      if ("Notification" in window && Notification.permission === "granted" && document.visibilityState !== "visible") {
        try { new Notification(toMax(t) ? `${t.label} — check it` : `${t.label} — time's up`, { body: t.sub || "Cookbook timer", icon: "/static/icon.svg" }); } catch { /* */ }
      }
    }
    anyRing ||= t.ringing && !t.adding;   // quiet while you choose how much to add
  }
  const sig = timers.map((t) => `${t.id}:${t.ringing}:${t.paused != null}:${!!t.adding}`).join("|");
  const offerMore = timerPrefs().more;
  if (sig === box.dataset.sig) {
    for (const t of timers) {
      const el = box.querySelector(`[data-id="${t.id}"] .clock`);
      if (el && !t.ringing) el.textContent = fmtClock(t.paused != null ? t.paused : t.end - now);
    }
  } else {
  box.dataset.sig = sig;
  box.innerHTML = timers.map((t) => {
    const left = t.paused != null ? t.paused : t.end - now;
    const more = t.ringing ? toMax(t) : 0;   // seconds to the long end
    return `<div class="timer ${t.ringing ? "ringing" : ""} ${more ? "check" : ""} ${t.adding ? "adding" : ""} ${t.paused != null ? "paused" : ""}" data-id="${t.id}">
      ${ic(t.ringing ? "flame" : "timer")}
      <div class="grow"><div class="clock">${t.ringing ? (more ? "Check it" : "Time's up") : fmtClock(left)}</div><div class="lb">${esc(t.label)}${t.sub ? " · " + esc(t.sub) : ""}</div></div>
      ${t.adding ? `<span class="tadd">${[1, 5, 10].map((m) => `<button class="tm" data-add="${m}">+${m} min</button>`).join("")}<input class="tin" inputmode="numeric" placeholder="min" aria-label="Minutes to add"><button class="tok" title="Add">${ic("check", "s")}</button></span>`
        : `${more ? `<button class="tm" title="Keep going to the long end">+${more < 60 ? `${more} s` : `${Math.round(more / 60)} min`}</button>` : ""}
      ${t.ringing && offerMore ? `<button class="tplus" title="Add more time">${ic("plus", "s")}</button>` : ""}`}
      ${t.ringing ? "" : `<button class="tp" title="${t.paused != null ? "Resume" : "Pause"}">${ic(t.paused != null ? "play" : "pause", "s")}</button>`}
      <button class="tx" title="${t.ringing ? "Stop" : "Cancel"}">${ic(t.ringing ? "check" : "x", "s")}</button></div>`;
  }).join("");
  $$(".timer", box).forEach((el) => {
    const t = timers.find((x) => String(x.id) === el.dataset.id);
    $(".tx", el).onclick = () => { if (t.adding) { t.adding = false; renderTimers(); return; } timers = timers.filter((x) => x !== t); saveTimers(); renderTimers(); };
    const addTime = (sec) => { if (!(sec > 0)) return; t.ran = (t.ran ?? t.total) + sec; t.end = Date.now() + sec * 1000; t.total = sec; t.ringing = false; t.adding = false; saveTimers(); renderTimers(); };
    const tm = $(".tm:not([data-add])", el);
    if (tm) tm.onclick = () => addTime(toMax(t));
    $$("[data-add]", el).forEach((b) => (b.onclick = () => addTime(Number(b.dataset.add) * 60)));
    const plus = $(".tplus", el);
    if (plus) plus.onclick = () => { t.adding = true; renderTimers(); setTimeout(() => { const i = $(`[data-id="${t.id}"] .tin`); if (i) i.focus(); }); };
    const tin = $(".tin", el), tok = $(".tok", el);
    const own = () => addTime(Math.round(parseFloat(String(tin.value).replace(",", ".")) * 60));
    if (tok) tok.onclick = own;
    if (tin) tin.onkeydown = (e) => { if (e.key === "Enter") own(); if (e.key === "Escape") { t.adding = false; renderTimers(); } };
    const tp = $(".tp", el);
    if (tp) tp.onclick = () => { if (t.paused != null) { t.end = Date.now() + t.paused; t.paused = null; } else { t.paused = t.end - Date.now(); } saveTimers(); renderTimers(); };
  });
  }
  if (anyRing && !ringLoop) { beep(); ringLoop = setInterval(beep, 1400); }
  if (!anyRing && ringLoop) { clearInterval(ringLoop); ringLoop = null; }
}
setInterval(() => { if (timers.length) renderTimers(); }, 500);

/* ================================================================= chat */
const C = {
  session: store.get("cb-chat-session", null),
  msgs: store.get("cb-chat-msgs", []),
  running: null,      // {runId, controller}
};
function saveChat() { store.set("cb-chat-session", C.session); store.set("cb-chat-msgs", C.msgs.slice(-60)); }

function chatContext() {
  const r = S.route;
  if (S.cook) return { recipe_id: S.cook.recipe_id, cooking: S.cook.id, factor: S.cook.scale.factor, units: unitsMode(), label: `Cooking <b>${esc(S.cook.recipe_name)}</b> · step ${Math.min(S.cookIdx + 1, S.cook.steps.length)}` };
  if (r.book && r.name === "book" && S.book) return { book_id: S.book.id, units: unitsMode(), label: `Writing <b>${esc(S.book.title)}</b>` };
  if (r.book && (r.name === "recipe" || r.name === "edit") && (S.view || S.edit)) {
    const nm = S.view ? S.view.recipe.name : S.edit.data.name, bt = S.view ? S.view.book.title : S.edit.bookTitle;
    return { book_id: r.book, recipe_id: r.id, units: unitsMode(), label: `<b>${esc(nm)}</b> in the book <b>${esc(bt || "")}</b>` };
  }
  if ((r.name === "recipe") && S.view) return { recipe_id: S.view.recipe.id, factor: S.view.factor, units: unitsMode(), label: `Looking at <b>${esc(S.view.recipe.name)}</b>${Math.abs(S.view.factor - 1) > 1e-6 ? ` ×${num(S.view.factor)}` : ""}` };
  if (r.name === "edit" && S.edit) return { recipe_id: S.edit.id, units: unitsMode(), label: `Editing <b>${esc(S.edit.data.name)}</b>` };
  return { units: unitsMode(), label: "Your whole cookbook" };
}

function suggestions() {
  const ctx = chatContext();
  if (ctx.book_id && ctx.recipe_id) return ["Edit this recipe to the house style and mark it edited", "Write a headnote for this recipe", "Make the method clearer for a first-time cook", "What's different from my family recipe?"];
  if (ctx.book_id) return ["Check the whole book against the house style and list what to fix", "Write headnotes for recipes that don't have one", "Suggest a better chapter order", "Draft the book's introduction"];
  if (S.cook) return ["How do I know when it's ready?", "I'm missing one ingredient — what can I use instead?", "Something went wrong, help me rescue it"];
  if (ctx.recipe_id) return ["Convert this recipe to cups and spoons, and save it", "Make a vegetarian version as a new recipe", "Adjust this recipe for my altitude", "What can I use instead of one of the ingredients?"];
  return ["What can I make with eggs, flour and milk?", "Add my favourite banana bread: 3 ripe bananas, 250 g flour…", "Which recipes are good for a beginner?", "Plan three dinners from my cookbook"];
}

function renderChat() {
  const d = S.data;
  const el = $("#chat");
  if (!d) return;
  if (!d.claude) {
    el.innerHTML = `<div class="chat-head"><span class="spark">${ic("spark")}</span><div class="grow"><div class="t">Ask Claude</div></div><button class="iconbtn" id="chClose" title="Close">${ic("x")}</button></div>
      <div class="chat-off"><h3>Claude Code isn't installed here</h3><p>The chat uses Claude Code on this computer, with your recipes connected. Install it from <a href="https://claude.com/claude-code" target="_blank" rel="noopener">claude.com/claude-code</a>, sign in once with <code>claude</code> in a terminal, then reload this page.</p><p>Everything else in the Cookbook works without it.</p></div>`;
    $("#chClose").onclick = () => toggleChat(false);
    return;
  }
  el.innerHTML = `
    <div class="chat-head"><span class="spark">${ic("spark")}</span>
      <div class="grow"><div class="t">Ask Claude</div><div class="s">Reads and changes your recipes · every change can be undone</div></div>
      <button class="iconbtn" id="chNew" title="New conversation">${ic("plus")}</button>
      <button class="iconbtn" id="chClose" title="Close (A)">${ic("x")}</button></div>
    <div class="ctx" id="chCtx"></div>
    <div class="msgs" id="msgs"></div>
    <div class="composer"><div class="box">
      <textarea id="chIn" rows="1" placeholder="Ask, or ask for a change…" aria-label="Message to Claude"></textarea>
      <button class="send" id="chSend" title="Send (Enter)">${ic("send")}</button></div>
      <div class="meta"><span>Enter to send · Shift+Enter for a new line</span><span id="chModel">${esc((d.models[d.settings.model] || d.settings.model).split(" —")[0])}</span></div></div>`;
  $("#chClose").onclick = () => toggleChat(false);
  $("#chNew").onclick = () => { if (C.running) return; C.session = null; C.msgs = []; saveChat(); renderMsgs(); $("#chIn").focus(); };
  const inp = $("#chIn");
  autosize(inp);
  inp.onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); } if (e.key === "Escape") inp.blur(); };
  inp.oninput = () => updateSend();
  $("#chSend").onclick = () => (C.running ? stopChat() : sendChat());
  renderChatContext();
  renderMsgs();
}
function renderChatContext() { const c = $("#chCtx"); if (c) c.innerHTML = `${ic("book", "s")}<span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${chatContext().label}</span>`; if ($("#msgs") && !C.msgs.length) renderMsgs(); }
function updateSend() {
  const b = $("#chSend");
  if (!b) return;
  b.classList.toggle("stop", !!C.running);
  b.innerHTML = ic(C.running ? "stop" : "send");
  b.title = C.running ? "Stop" : "Send (Enter)";
  b.disabled = !C.running && !$("#chIn").value.trim();
}

function md(src) {
  const blocks = [];
  src = String(src || "").replace(/```[\w-]*\n?([\s\S]*?)```/g, (_, code) => { blocks.push(`<pre><code>${esc(code)}</code></pre>`); return `\u0000${blocks.length - 1}\u0000`; });
  const inline = (t) => esc(t)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<i>$2</i>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  const lines = src.split("\n");
  let out = "", list = null, para = [], table = [];
  const flushP = () => { if (para.length) { out += `<p>${para.map(inline).join("<br>")}</p>`; para = []; } };
  const flushL = () => { if (list) { out += `<${list.t}>${list.items.map((x) => `<li>${inline(x)}</li>`).join("")}</${list.t}>`; list = null; } };
  const flushT = () => {
    if (table.length) {
      const rows = table.filter((r) => !/^\s*\|?\s*:?-{2,}/.test(r)).map((r) => r.replace(/^\s*\||\|\s*$/g, "").split("|").map((c) => c.trim()));
      out += `<table>${rows.map((r, i) => `<tr>${r.map((c) => (i ? `<td>${inline(c)}</td>` : `<th>${inline(c)}</th>`)).join("")}</tr>`).join("")}</table>`;
      table = [];
    }
  };
  for (const line of lines) {
    const ul = line.match(/^\s*[-*•]\s+(.*)/), ol = line.match(/^\s*\d+[.)]\s+(.*)/), h = line.match(/^#{1,4}\s+(.*)/);
    if (/^\s*\|.*\|\s*$/.test(line)) { flushP(); flushL(); table.push(line); continue; }
    flushT();
    if (h) { flushP(); flushL(); out += `<h4>${inline(h[1])}</h4>`; }
    else if (ul || ol) { flushP(); const t = ul ? "ul" : "ol"; if (!list || list.t !== t) { flushL(); list = { t, items: [] }; } list.items.push((ul || ol)[1]); }
    else if (!line.trim()) { flushP(); flushL(); }
    else if (/^\u0000\d+\u0000$/.test(line.trim())) { flushP(); flushL(); out += line.trim(); }
    else { flushL(); para.push(line); }
  }
  flushP(); flushL(); flushT();
  return out.replace(/\u0000(\d+)\u0000/g, (_, i) => blocks[Number(i)]);
}

function renderMsgs() {
  const box = $("#msgs");
  if (!box) return;
  if (!C.msgs.length) {
    const ctx = chatContext();
    box.innerHTML = `<div class="suggest"><div class="hi">${ctx.recipe_id ? "What would you like to change?" : "What's cooking?"}</div>
      <div class="sub">Claude can read every recipe, convert and scale with the cookbook's own maths, write new recipes and edit the ones you have.</div>
      ${suggestions().map((s, i) => `<button style="--i:${i}">${ic("spark", "s")}<span>${esc(s)}</span></button>`).join("")}</div>`;
    $$(".suggest button", box).forEach((b) => (b.onclick = () => {
      const t = b.textContent.trim();
      if (t.endsWith("…")) { $("#chIn").value = t.replace(/…$/, ""); $("#chIn").focus(); updateSend(); }
      else sendChat(t);
    }));
    updateSend();
    return;
  }
  box.innerHTML = C.msgs.map((m, mi) => {
    if (m.role === "user") return `<div class="msg user">${esc(m.text)}</div>`;
    const tools = (m.tools || []).length ? `<div class="tools">${m.tools.map((t) => `<div class="tool ${t.done ? (t.ok === false ? "bad" : "done") : ""}"><span class="dot"></span>${esc(t.label)}</div>`).join("")}</div>` : "";
    const text = m.text ? `<div class="msg bot">${md(m.text)}</div>` : "";
    const thinking = m.pending && !m.text ? `<div class="thinking"><i></i><i></i><i></i></div>` : "";
    const err = m.error ? `<div class="msg err">${esc(m.error)}</div>` : "";
    const ch = m.changes ? `<div class="change ${m.changes.undone ? "undone" : ""}">${ic("check", "s")}<div class="grow">${m.changes.list.map((c) => `<div>${{ added: "Added", changed: "Changed", deleted: "Deleted" }[c.kind]} <b>${esc(c.name)}</b>${c.where ? ` <span style="color:var(--muted)">${esc(c.where)}</span>` : ""}${c.kind !== "deleted" ? ` · <a data-open="${esc(c.href || recipeHash(c.id))}">Open</a>` : ""}</div>`).join("")}</div>
        ${m.changes.undone ? "<span>Undone</span>" : `<button class="btn small" data-undo="${mi}">${ic("undo", "s")} Undo</button>`}</div>` : "";
    return tools + text + thinking + err + ch;
  }).join("");
  $$("[data-open]", box).forEach((a) => (a.onclick = () => { if (!wide()) toggleChat(false); if (S.cook) closeCookOverlay(); nav(a.dataset.open); }));
  $$("[data-undo]", box).forEach((b) => (b.onclick = async () => {
    const m = C.msgs[Number(b.dataset.undo)];
    try { await api(`/api/undo/${m.changes.undo}`, { body: {} }); m.changes.undone = true; saveChat(); renderMsgs(); await refresh(); toast("Claude's change is undone"); }
    catch (e) { fail(e); }
  }));
  box.scrollTop = box.scrollHeight;
  updateSend();
}

let rafPending = false;
function renderMsgsSoon() { if (rafPending) return; rafPending = true; requestAnimationFrame(() => { rafPending = false; renderMsgs(); }); }

async function sendChat(text) {
  const inp = $("#chIn");
  text = (text ?? inp.value).trim();
  if (!text || C.running) return;
  inp.value = ""; inp.style.height = "auto";
  C.msgs.push({ role: "user", text });
  const bot = { role: "bot", text: "", tools: [], pending: true };
  C.msgs.push(bot);
  renderMsgs();
  const ctx = chatContext();
  const controller = new AbortController();
  C.running = { controller };
  updateSend();
  try {
    const resp = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text, session: C.session, context: ctx }), signal: controller.signal });
    if (!resp.ok) { let j = null; try { j = await resp.json(); } catch { /* */ } throw new Error((j && j.error) || `Claude couldn't answer (${resp.status})`); }
    const reader = resp.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let nl;
      while ((nl = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, nl); buf = buf.slice(nl + 1);
        if (line.trim()) handleChatEvent(bot, JSON.parse(line));
      }
    }
  } catch (e) {
    if (e.name !== "AbortError") bot.error = e.message.includes("fetch") ? "Lost the connection to the Cookbook." : e.message;
  } finally {
    bot.pending = false;
    C.running = null;
    if (!bot.text && !bot.error && !bot.changes && !bot.tools.length) bot.error = "No answer came back. Try again?";
    saveChat();
    renderMsgs();
  }
}

function handleChatEvent(bot, ev) {
  switch (ev.type) {
    case "run": if (C.running) C.running.runId = ev.id; break;
    case "session": if (ev.id) { C.session = ev.id; saveChat(); } break;
    case "text": bot.text += ev.delta; break;
    case "break": if (bot.text && !bot.text.endsWith("\n\n")) bot.text += "\n\n"; break;
    case "tool": bot.tools.push({ id: ev.id, label: ev.label }); break;
    case "tool_done": { const t = bot.tools.find((x) => x.id === ev.id); if (t) { t.done = true; t.ok = ev.ok; } break; }
    case "result": if (!bot.text.trim() && ev.text) bot.text = ev.text; bot.text = bot.text.trim(); if (ev.session) C.session = ev.session; break;
    case "error": bot.error = ev.message; break;
    case "stopped": bot.error = "Stopped."; break;
    case "changes": bot.changes = { list: ev.changes, undo: ev.undo }; refresh(); break;
  }
  renderMsgsSoon();
}

async function stopChat() {
  if (!C.running) return;
  if (C.running.runId) { try { await api(`/api/chat/${C.running.runId}/stop`, { body: {} }); } catch { /* */ } }
  else C.running.controller.abort();
}

function toggleChat(open) {
  const isOpen = !shell.classList.contains("chat-closed");
  open = open ?? !isOpen;
  shell.classList.toggle("chat-closed", !open);
  if (wide()) { S.chatOpen = open; store.set("cb-chat-open", open); }
  if (open) { renderChatContext(); setTimeout(() => $("#chIn") && $("#chIn").focus(), 60); }
}


/* ================================================================ books */
let dragBook = null;
const STATUS_LABEL = { draft: "Draft", edited: "Edited", ready: "Ready" };

async function loadBook({ keepScroll = false } = {}) {
  const top = $("#main").scrollTop;
  try { S.book = await api(`/api/books/${encodeURIComponent(S.route.book)}`); }
  catch (e) {
    S.book = null;
    $("#main").innerHTML = `<div class="page"><div class="empty"><div class="art">${ic("book")}</div><h2>This book isn't here any more</h2><p>${esc(e.message)}</p><div class="row"><a class="btn primary" href="#/">Back</a></div></div></div>`;
    return;
  }
  renderBook();
  renderChatContext();
  if (keepScroll) $("#main").scrollTop = top;
}

function bookCounts(b) {
  const c = { draft: 0, edited: 0, ready: 0 };
  b.chapters.forEach((ch) => ch.recipes.forEach((r) => (c[r.status] = (c[r.status] || 0) + 1)));
  return c;
}

function renderBook() {
  const b = S.book;
  const c = bookCounts(b);
  const n = c.draft + c.edited + c.ready;
  const st = b.style;
  $("#main").innerHTML = `<article class="recipe bookpage">
    <div class="crumbs"><a class="btn small ghost back" href="#/">${ic("left", "s")} Books</a>
      <span class="chip">${ic("book", "s")} Book</span></div>
    <input class="r-title-in" id="bTitle" value="${esc(b.title)}" placeholder="Book title" aria-label="Book title">
    <div class="fields">
      <label class="field" style="flex:2;min-width:220px"><span>Subtitle</span><input class="in" id="bSub" value="${esc(b.subtitle)}" placeholder="Everyday bread at 2850 m"></label>
      <label class="field" style="flex:1;min-width:160px"><span>Author</span><input class="in" id="bAuthor" value="${esc(b.author)}" placeholder="Your name"></label>
    </div>
    <div class="r-actions">
      <button class="btn primary" id="bExport">${ic("download", "s")} Export · PDF, Markdown, package</button>
      <button class="btn" id="bStyle">${ic("note", "s")} House style</button>
      <button class="btn" id="bAsk">${ic("spark", "s")} Ask Claude <kbd>A</kbd></button>
      <span class="grow"></span><span id="bSave" class="savestate"></span>
      <button class="iconbtn" id="bMore" title="More">${ic("more")}</button>
    </div>
    <div class="bookstats">
      <div class="stackbar">${n ? `<i class="ready" style="flex:${c.ready}"></i><i class="edited" style="flex:${c.edited}"></i><i class="draft" style="flex:${c.draft}"></i>` : "<i class=draft style='flex:1'></i>"}</div>
      <div class="legend"><span><b class="dot ready"></b>${c.ready} ready</span><span><b class="dot edited"></b>${c.edited} edited</span><span><b class="dot draft"></b>${c.draft} draft</span>
        <span class="style-sum">${ic("scale", "s")} ${esc(S.data.unit_styles[st.units] || st.units)} · ${{ c: "°C", f: "°F", "c+f": "°C (°F)" }[st.temperature] || ""}${st.guidelines ? " · publisher's guidelines set" : ""}</span></div>
    </div>
    <label class="field" style="margin:18px 0 6px"><span>Introduction</span>
      <textarea class="in intro-in" id="bIntro" rows="3" placeholder="The first pages of the book: why these recipes, who they're for…">${esc(b.intro)}</textarea></label>
    <div id="chapters">${b.chapters.map((ch, ci) => `
      <section class="chapter-card" data-ci="${ci}">
        <div class="ch-head"><span class="ch-n">${ci + 1}</span>
          <input class="in ch-title" value="${esc(ch.title)}" aria-label="Chapter title">
          <span class="hint">${ch.recipes.length} recipe${ch.recipes.length === 1 ? "" : "s"}</span>
          <button class="iconbtn ch-up" title="Move chapter up" ${ci === 0 ? "disabled" : ""}>${ic("send", "s")}</button>
          <button class="iconbtn ch-del" title="Delete chapter">${ic("trash", "s")}</button></div>
        <div class="ch-rows">${ch.recipes.map((r, ri) => `
          <div class="brow" draggable="true" data-ci="${ci}" data-ri="${ri}" data-id="${esc(r.id)}">
            <span class="grip">${ic("grip", "s")}</span>${tile(r.name, false, r.cover, r.icon)}
            <a class="grow" href="${bookRecipeHash(b.id, r.id)}"><div class="rname">${esc(r.name)}</div>
              <div class="rmeta">${r.headnote ? "" : '<span class="warn">no headnote</span> · '}${r.n_ingredients} ingredients · ${r.n_steps} steps${r.origin_changed ? ' · <span class="warn">family recipe changed</span>' : ""}</div></a>
            <button class="pill st-${r.status}" data-id="${esc(r.id)}" title="Click to change">${STATUS_LABEL[r.status] || r.status}</button>
            <button class="iconbtn x" data-id="${esc(r.id)}" title="Remove from the book">${ic("x", "s")}</button>
          </div>`).join("") || `<div class="ch-empty">Drag recipes here, or add some.</div>`}</div>
        <button class="btn small ch-add">${ic("plus", "s")} Add recipes</button>
      </section>`).join("")}</div>
    <button class="btn" id="addChapter" style="margin-top:12px">${ic("plus", "s")} Add chapter</button>
  </article>`;

  const save = debounce(async (patch) => {
    $("#bSave").innerHTML = `${ic("timer", "s")} Saving…`;
    try { S.book = await api(`/api/books/${encodeURIComponent(b.id)}`, { method: "PUT", body: patch }); $("#bSave").innerHTML = `${ic("check", "s")} Saved`; $("#bSave").className = "savestate ok"; refresh(); }
    catch (e) { $("#bSave").innerHTML = "Couldn't save"; $("#bSave").className = "savestate bad"; fail(e); }
  }, 600);
  const meta = () => ({ title: $("#bTitle").value, subtitle: $("#bSub").value, author: $("#bAuthor").value, intro: $("#bIntro").value });
  ["#bTitle", "#bSub", "#bAuthor", "#bIntro"].forEach((id) => ($(id).oninput = () => save(meta())));
  autosize($("#bIntro"));
  const chaptersPatch = () => S.book.chapters.map((ch) => ({ title: ch.title, intro: ch.intro || "", recipes: ch.recipes.map((r) => r.id) }));
  const saveChapters = async () => { try { S.book = await api(`/api/books/${encodeURIComponent(b.id)}`, { method: "PUT", body: { chapters: chaptersPatch() } }); renderBook(); refresh(); } catch (e) { fail(e); } };
  $$(".chapter-card").forEach((card) => {
    const ci = Number(card.dataset.ci);
    $(".ch-title", card).oninput = (e) => { S.book.chapters[ci].title = e.target.value; save({ chapters: chaptersPatch() }); };
    $(".ch-up", card).onclick = () => { const a = S.book.chapters; [a[ci - 1], a[ci]] = [a[ci], a[ci - 1]]; saveChapters(); };
    $(".ch-del", card).onclick = () => {
      const ch = S.book.chapters[ci];
      if (ch.recipes.length && S.book.chapters.length === 1) return toast("A book needs at least one chapter", { bad: true });
      const target = S.book.chapters[ci === 0 ? 1 : ci - 1];
      if (target) target.recipes.push(...ch.recipes);
      S.book.chapters.splice(ci, 1);
      saveChapters();
      toast(ch.recipes.length ? `Deleted “${ch.title}” — its recipes moved to “${target.title}”` : `Deleted “${ch.title}”`);
    };
    $(".ch-add", card).onclick = () => openAddRecipesToBook(ci);
    card.ondragover = (e) => { if (!dragBook) return; e.preventDefault(); card.classList.add("dropping"); };
    card.ondragleave = () => card.classList.remove("dropping");
    card.ondrop = (e) => {
      e.preventDefault(); card.classList.remove("dropping");
      if (!dragBook) return;
      const over = e.target.closest(".brow");
      const from = S.book.chapters[dragBook.ci];
      const [row] = from.recipes.splice(dragBook.ri, 1);
      const to = S.book.chapters[ci];
      let at = over ? Number(over.dataset.ri) : to.recipes.length;
      if (over && dragBook.ci === ci && dragBook.ri < at) at -= 0;
      to.recipes.splice(at, 0, row);
      dragBook = null;
      saveChapters();
    };
  });
  $$(".brow").forEach((row) => {
    row.ondragstart = (e) => { dragBook = { ci: Number(row.dataset.ci), ri: Number(row.dataset.ri) }; row.classList.add("dragging"); e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", row.dataset.id); };
    row.ondragend = () => { row.classList.remove("dragging"); setTimeout(() => (dragBook = null), 50); };
  });
  $$(".brow .pill").forEach((pl) => (pl.onclick = () => { const order = ["draft", "edited", "ready"]; const cur = order.indexOf(pl.textContent.trim().toLowerCase()); setBookStatus(b.id, pl.dataset.id, order[(cur + 1) % 3]); }));
  $$(".brow .x").forEach((x) => (x.onclick = () => { const r = S.book.chapters.flatMap((c) => c.recipes).find((r) => r.id === x.dataset.id); removeFromBook(b.id, r); }));
  $("#addChapter").onclick = () => { S.book.chapters.push({ title: `Chapter ${S.book.chapters.length + 1}`, intro: "", recipes: [] }); saveChapters().then(() => { const t = $$(".ch-title").pop(); if (t) { t.focus(); t.select(); } }); };
  $("#bExport").onclick = () => openExport({ book: b });
  $("#bStyle").onclick = () => openHouseStyle(b);
  $("#bAsk").onclick = () => toggleChat(true);
  $("#bMore").onclick = (e) => popover(e.currentTarget, [
    { icon: "plus", label: "Add recipes…", run: () => openAddRecipesToBook(S.book.chapters.length - 1) },
    { icon: "note", label: "House style…", run: () => openHouseStyle(S.book) },
    "-",
    { icon: "trash", label: "Delete this book", danger: true, run: async () => {
      try { const res = await api(`/api/books/${encodeURIComponent(b.id)}`, { method: "DELETE" }); await refresh(); nav("#/"); toast(`Deleted the book “${b.title}” — your recipes are untouched`, { action: "Undo", ms: 10000, onAction: () => undoToken(res.undo, () => nav(bookHash(b.id))) }); } catch (e) { fail(e); }
    } },
  ]);
}

async function setBookStatus(bid, rid, status) {
  try {
    await api(`/api/books/${encodeURIComponent(bid)}/recipes/${encodeURIComponent(rid)}`, { method: "PUT", body: { status } });
    toast(status === "ready" ? "Marked ready for the publisher" : `Marked ${status}`);
    if (S.route.name === "book") await loadBook({ keepScroll: true }); else await loadRecipe({ keepScroll: true });
    refresh();
  } catch (e) { fail(e); }
}

async function removeFromBook(bid, r) {
  try {
    const res = await api(`/api/books/${encodeURIComponent(bid)}/recipes/${encodeURIComponent(r.id)}`, { method: "DELETE" });
    if (S.route.name !== "book") nav(bookHash(bid)); else await loadBook({ keepScroll: true });
    refresh();
    toast(`Took “${r.name}” out of the book (your family recipe stays)`, { action: "Undo", ms: 10000, onAction: () => undoToken(res.undo, () => (S.route.name === "book" ? loadBook({ keepScroll: true }) : null)) });
  } catch (e) { fail(e); }
}

function openNewBook() {
  openDialog(`<div class="dlg-h"><h2>Start a book</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b"><p class="hint">A book gathers your recipes into chapters. Each recipe you add becomes the book's own copy, so you can edit it for the publisher (house style, headnotes) without changing the family version.</p>
      <label class="field"><span>Title</span><input class="in" id="nbTitle" placeholder="Bread at Altitude"></label>
      <div class="fields" style="margin-top:10px"><label class="field" style="flex:2"><span>Subtitle</span><input class="in" id="nbSub"></label>
      <label class="field" style="flex:1"><span>Author</span><input class="in" id="nbAuthor"></label></div>
      <label class="field" style="margin-top:10px"><span>Chapters · one per line (you can change them later)</span><textarea class="in" id="nbCh" rows="3">Breakfast\nMains\nBaking</textarea></label></div>
    <div class="dlg-f"><button class="btn" data-close>Cancel</button><button class="btn primary" id="nbGo">${ic("book", "s")} Create book</button></div>`, () => {
    $("#nbTitle").focus();
    $("#nbGo").onclick = async () => {
      try {
        const b = await api("/api/books", { body: { title: $("#nbTitle").value, subtitle: $("#nbSub").value, author: $("#nbAuthor").value, chapters: $("#nbCh").value.split("\n").map((x) => x.trim()).filter(Boolean) } });
        dlg.close(); await refresh(); S.side = "books"; store.set("cb-side", "books"); renderSide(); nav(bookHash(b.id));
        toast("Book created — now add recipes to its chapters");
      } catch (e) { fail(e); }
    };
  });
}

function openAddRecipesToBook(ci) {
  const b = S.book;
  const inBook = new Set(b.chapters.flatMap((c) => c.recipes.map((r) => r.id)));
  const all = S.data.recipes.filter((r) => !inBook.has(r.id));
  const chosen = new Set();
  const list = (q = "") => all.filter((r) => !q || r.search.includes(q.toLowerCase())).map((r) => `
    <label class="pickrow">${tile(r.name, false, r.cover, r.icon)}<div class="grow"><div class="rname">${esc(r.name)}</div><div class="rmeta">${esc(r.tags.join(", "))}</div></div>
    <input type="checkbox" data-id="${esc(r.id)}" ${chosen.has(r.id) ? "checked" : ""}></label>`).join("") || `<p class="hint">${all.length ? "Nothing matches." : "Every recipe is already in this book."}</p>`;
  openDialog(`<div class="dlg-h"><h2>Add recipes</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b"><div class="fields"><label class="field" style="flex:1"><span>To the chapter</span><select class="in" id="arCh">${b.chapters.map((c, i) => `<option value="${i}" ${i === ci ? "selected" : ""}>${esc(c.title)}</option>`).join("")}</select></label></div>
      <input class="in" id="arQ" placeholder="Search your recipes" style="width:100%;margin:10px 0">
      <div class="picklist" id="arList">${list()}</div></div>
    <div class="dlg-f"><span class="grow" id="arN">The book gets its own copy of each.</span><button class="btn" data-close>Cancel</button><button class="btn primary" id="arGo" disabled>Add</button></div>`, () => {
    const bindChecks = () => $$("#arList input").forEach((c) => (c.onchange = () => { c.checked ? chosen.add(c.dataset.id) : chosen.delete(c.dataset.id); $("#arGo").disabled = !chosen.size; $("#arGo").textContent = chosen.size ? `Add ${chosen.size}` : "Add"; }));
    bindChecks();
    $("#arQ").oninput = (e) => { $("#arList").innerHTML = list(e.target.value); bindChecks(); };
    $("#arGo").onclick = async () => {
      try {
        const res = await api(`/api/books/${encodeURIComponent(b.id)}/recipes`, { body: { recipe_ids: [...chosen], chapter: Number($("#arCh").value) } });
        dlg.close(); await loadBook({ keepScroll: true }); refresh();
        toast(`Added ${res.added.length} recipe${res.added.length === 1 ? "" : "s"} to the book`);
      } catch (e) { fail(e); }
    };
  });
}

function openAddToBook(ids) {
  const books = S.data.books;
  if (!books.length) return openNewBook();
  openDialog(`<div class="dlg-h"><h2>Add to a book</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b"><div class="picklist">${books.map((b) => `<button class="pickrow" data-id="${esc(b.id)}"><span class="tile booktile">${ic("book")}</span><div class="grow" style="text-align:left"><div class="rname">${esc(b.title)}</div><div class="rmeta">${b.n_recipes} recipes</div></div>${ic("right", "s")}</button>`).join("")}</div></div>
    <div class="dlg-f"><button class="btn" id="atNew">${ic("plus", "s")} New book</button><span class="grow"></span><button class="btn" data-close>Cancel</button></div>`, () => {
    $("#atNew").onclick = () => { dlg.close(); openNewBook(); };
    $$(".pickrow").forEach((b) => (b.onclick = async () => {
      try {
        const res = await api(`/api/books/${encodeURIComponent(b.dataset.id)}/recipes`, { body: { recipe_ids: ids } });
        dlg.close(); refresh();
        if (res.added.length) toast("Added to the book", { action: "Open the book", onAction: () => nav(bookHash(b.dataset.id)) });
        else toast("It's already in that book");
      } catch (e) { fail(e); }
    }));
  });
}

function openHouseStyle(b) {
  const st = b.style;
  openDialog(`<div class="dlg-h"><h2>House style</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b"><p class="hint">How “${esc(b.title)}” prints. The export converts amounts and oven temperatures for you; Claude follows the guidelines when it edits.</p>
      <div class="setrow"><div class="grow"><div class="t">Amounts</div></div><select class="in" id="hsUnits">${Object.entries(S.data.unit_styles).map(([k, l]) => `<option value="${k}" ${st.units === k ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>
      <div class="setrow"><div class="grow"><div class="t">Oven temperatures</div></div><span class="seg" id="hsTemp">${[["c", "°C"], ["f", "°F"], ["c+f", "°C (°F)"]].map(([k, l]) => `<button data-t="${k}" class="${st.temperature === k ? "on" : ""}">${l}</button>`).join("")}</span></div>
      <label class="field" style="margin-top:12px"><span>Publisher's guidelines</span><textarea class="in" id="hsG" rows="7" style="width:100%" placeholder="Paste the publisher's style sheet: voice, ingredient order, how to write times, spelling (UK/US), what a headnote should say…">${esc(st.guidelines || "")}</textarea></label></div>
    <div class="dlg-f"><button class="btn" data-close>Cancel</button><button class="btn primary" id="hsGo">Save house style</button></div>`, () => {
    let temp = st.temperature;
    $$("#hsTemp button").forEach((x) => (x.onclick = () => { temp = x.dataset.t; $$("#hsTemp button").forEach((y) => y.classList.toggle("on", y === x)); }));
    $("#hsGo").onclick = async () => {
      try { S.book = await api(`/api/books/${encodeURIComponent(b.id)}`, { method: "PUT", body: { style: { units: $("#hsUnits").value, temperature: temp, guidelines: $("#hsG").value } } }); dlg.close(); if (S.route.name === "book") renderBook(); toast("House style saved"); }
      catch (e) { fail(e); }
    };
  });
}

function download(url) {
  const a = document.createElement("a");
  a.href = url; a.download = ""; document.body.append(a); a.click(); a.remove();
}

function openExport({ book, ids }) {
  const filt = filtered();
  const scopes = book ? [] : [["all", `All ${S.data.recipes.length}`],
    ...(S.tag || S.q ? [["shown", `The ${filt.length} shown${S.tag ? ` (“${S.tag}”)` : ""}`]] : []), ["pick", "Choose…"]];
  let scope = ids ? "pick" : scopes.some(([k]) => k === "shown") ? "shown" : "all";
  const chosen = new Set(ids || []);
  let touched = false; // the title page / contents switches follow the count until changed by hand
  const chosenIds = () => scope === "pick" ? S.data.recipes.filter((r) => chosen.has(r.id)).map((r) => r.id)
    : scope === "shown" ? filt.map((r) => r.id) : null;
  const count = () => book ? 2 : (chosenIds() || S.data.recipes).length;
  const q = () => {
    if (book) return `book=${encodeURIComponent(book.id)}`;
    const p = new URLSearchParams({ units: $("#exUnits") ? $("#exUnits").value : "as-written" });
    const sel = chosenIds();
    if (sel) p.set("ids", sel.join(","));
    if ($("#exTitle") && $("#exTitle").value) p.set("title", $("#exTitle").value);
    else if (sel && sel.length === 1) p.set("title", S.data.recipes.find((r) => r.id === sel[0]).name);
    return p.toString();
  };
  // the ones already chosen (opened from a recipe) come first, so they are in sight
  const order = [...S.data.recipes.filter((r) => chosen.has(r.id)), ...S.data.recipes.filter((r) => !chosen.has(r.id))];
  const list = (qs = "") => order.filter((r) => !qs || r.search.includes(qs.toLowerCase())).map((r) => `
    <label class="pickrow">${tile(r.name, false, r.cover, r.icon)}<div class="grow"><div class="rname">${esc(r.name)}</div><div class="rmeta">${esc(r.tags.join(", "))}</div></div>
    <input type="checkbox" data-id="${esc(r.id)}" ${chosen.has(r.id) ? "checked" : ""}></label>`).join("") || `<p class="hint">Nothing matches.</p>`;
  const page = store.get("cb-print-page", "A5");
  openDialog(`<div class="dlg-h"><h2>${book ? `Export “${esc(book.title)}”` : ids && ids.length === 1 ? "Print or share this recipe" : "Print, export or share recipes"}</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b">
      ${book ? `<p class="hint">Uses the book's house style. Draft recipes are included too; the counts are on the book page.</p>` : `
        <div class="ex-which"><span class="ex-lbl">Recipes</span><span class="seg" id="exScope">${scopes.map(([k, l]) => `<button data-s="${k}" class="${k === scope ? "on" : ""}">${esc(l)}</button>`).join("")}</span>
          <span class="ex-n" id="exN"></span></div>
        <div id="exPick" ${scope === "pick" ? "" : "hidden"}>
          <div class="ex-pickbar"><input class="in" id="exQ" placeholder="Search your recipes"><button class="btn small ghost" id="exNone">Clear</button></div>
          <div class="picklist" id="exList">${list()}</div></div>
        <div class="fields"><label class="field" style="flex:1"><span>Title</span><input class="in" id="exTitle" placeholder="${ids && ids.length === 1 ? "The recipe's name" : "My recipes"}" value="${S.tag && !ids ? esc(S.tag[0].toUpperCase() + S.tag.slice(1)) : ""}"></label>
        <label class="field"><span>Amounts</span><select class="in" id="exUnits">${Object.entries(S.data.unit_styles).map(([k, l]) => `<option value="${k}" ${k === unitsMode() ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></label></div>`}
      <div class="formats">
        <div class="fmt fmt-pdf"><span class="fi pdf">${ic("book")}</span><div><b>PDF</b><span>Print-ready pages, each recipe starting on a new page. Opens a preview; choose “Save as PDF” or a printer.</span>
            <div class="ex-incl"><label><input type="checkbox" id="exCover"> Title page</label><label><input type="checkbox" id="exToc"> Contents</label>
              <select class="in" id="exPage" title="Page size">${[["A5", "A5"], ["6x9", "6×9 in"], ["A4", "A4"], ["letter", "Letter"]].map(([k, l]) => `<option value="${k}" ${k === page ? "selected" : ""}>${l}</option>`).join("")}</select></div></div>
          <button class="btn primary" id="exPdf">Open</button></div>
        <button class="fmt" id="exMd"><span class="fi md">${ic("note")}</span><div><b>Markdown (.md)</b><span>The manuscript as plain text: edit it in any editor, or send it to an editor or publisher.</span></div></button>
        <button class="fmt" id="exPkg"><span class="fi pkg">${ic("import")}</span><div><b>Cookbook file (.cookbook.zip)</b><span>Share with someone who uses recipe-mcp: they import it and get every recipe${book ? ", and the book" : ""}.</span></div></button>
      </div></div>
    <div class="dlg-f"><button class="btn" data-close>Close</button></div>`, () => {
    const sync = () => {
      const n = count();
      if (!book) $("#exN").textContent = scope === "pick" ? (n ? `${n} chosen` : "none chosen yet") : "";
      if (!touched) { $("#exCover").checked = n > 1; $("#exToc").checked = n > 1; }
      ["#exPdf", "#exMd", "#exPkg"].forEach((id) => ($(id).disabled = !n));
    };
    const bindChecks = () => $$("#exList input").forEach((c) => (c.onchange = () => { c.checked ? chosen.add(c.dataset.id) : chosen.delete(c.dataset.id); sync(); }));
    $$("#exScope button").forEach((b) => (b.onclick = () => {
      scope = b.dataset.s; $$("#exScope button").forEach((x) => x.classList.toggle("on", x === b));
      $("#exPick").hidden = scope !== "pick"; if (scope === "pick") $("#exQ").focus(); sync();
    }));
    if (!book) {
      bindChecks();
      $("#exQ").oninput = (e) => { $("#exList").innerHTML = list(e.target.value); bindChecks(); };
      $("#exNone").onclick = () => { chosen.clear(); $$("#exList input").forEach((c) => (c.checked = false)); sync(); };
    }
    ["#exCover", "#exToc"].forEach((id) => ($(id).onchange = () => (touched = true)));
    $("#exPage").onchange = (e) => store.set("cb-print-page", e.target.value);
    sync();
    $("#exPdf").onclick = () => {
      window.open(`/print?${q()}&page=${$("#exPage").value}&cover=${$("#exCover").checked ? 1 : 0}&contents=${$("#exToc").checked ? 1 : 0}`, "_blank");
    };
    $("#exMd").onclick = () => { download(`/export/md?${q()}`); toast("Markdown downloaded"); };
    $("#exPkg").onclick = () => { download(`/export/package?${q()}`); toast("Cookbook file downloaded — send it to anyone with recipe-mcp"); };
  });
}

async function previewPackage(file, statusEl, done) {
  statusEl.innerHTML = `<div class="busy"><span class="spinner"></span>Reading ${esc(file.name)}…</div>`;
  let pv;
  try {
    const r = await fetch("/api/package/preview", { method: "POST", body: file });
    pv = await r.json();
    if (!r.ok) throw new Error(pv.error || "Couldn't read that file");
  } catch (e) { statusEl.innerHTML = `<div class="msg err">${esc(e.message)}</div>`; return; }
  const clashes = pv.recipes.filter((r) => r.exists);
  statusEl.innerHTML = `
    <div class="pkg-sum"><b>${esc(pv.title || file.name)}</b> · ${pv.recipes.length} recipe${pv.recipes.length === 1 ? "" : "s"}${pv.book ? ` · the book “${esc(pv.book.title)}” (${pv.book.n_recipes} recipes, ${pv.book.n_chapters} chapters) goes to your Books` : ""}</div>
    <div class="picklist">${pv.recipes.map((r) => `<div class="pickrow">${tile(r.name)}<div class="grow"><div class="rname">${esc(r.name)}</div><div class="rmeta">${r.exists ? '<span class="warn">you already have one with this name</span>' : `${r.n_ingredients} ingredients · new`}</div></div>
      ${r.exists ? `<select class="in small" data-id="${esc(r.id)}"><option value="copy">Keep both</option><option value="replace">Replace mine</option><option value="skip">Skip</option></select>` : ""}</div>`).join("")}</div>
    ${clashes.length ? `<p class="hint">${clashes.length} already in your cookbook — choose for each above.</p>` : ""}`;
  done(pv);
}

async function doImportPackage(pv) {
  const choices = {};
  $$("#dlg select[data-id]").forEach((s) => (choices[s.dataset.id] = s.value));
  try {
    const res = await api("/api/package/import", { body: { token: pv.token, choices } });
    dlg.close();
    await refresh();
    const n = res.added.length + res.replaced.length;
    toast(`Imported ${n} recipe${n === 1 ? "" : "s"}${res.book ? " and a book" : ""}${res.skipped.length ? `, skipped ${res.skipped.length}` : ""}`, { action: res.undo ? "Undo" : null, onAction: () => undoToken(res.undo), ms: 10000 });
    if (res.book) nav(bookHash(res.book));
  } catch (e) { fail(e); }
}

/* ============================================================== dialogs */
const dlg = $("#dlg");
function openDialog(html, onOpen) {
  dlg.innerHTML = html;
  if (!dlg.open) dlg.showModal();
  $$("[data-close]", dlg).forEach((b) => (b.onclick = () => dlg.close()));
  onOpen && onOpen(dlg);
}
dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });

function setTheme(t) {
  localStorage.setItem("cb-theme", t);
  const dark = t === "dark" || (t === "auto" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  $('meta[name="theme-color"]').content = dark ? "#191411" : "#FAF5EA";
  const tb = $("#themeBtn"); if (tb) tb.innerHTML = ic(dark ? "sun" : "moon");
}

function openSettings() {
  const d = S.data, s = d.settings;
  const theme = localStorage.getItem("cb-theme") || "auto";
  openDialog(`
    <div class="dlg-h"><h2>Settings</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b">
      <div class="setrow"><div class="grow"><div class="t">Home altitude</div><div class="s">For boiling points and baking tips. 0 turns the tips off.</div></div>
        <input class="in" id="stAlt" inputmode="decimal" style="width:100px;text-align:right" value="${num(s.altitude_m)}"> <span style="color:var(--muted)">m</span></div>
      <div class="setrow"><div class="grow"><div class="t">Claude model</div><div class="s">For the chat and for importing recipes</div></div>
        <select class="in" id="stModel">${Object.entries(d.models).map(([k, l]) => `<option value="${k}" ${k === s.model ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>
      <div class="setrow"><div class="grow"><div class="t">Units</div><div class="s">How amounts are shown everywhere</div></div>
        <span class="seg" id="stUnits">${UNIT_SYSTEMS.map(([k, l]) => `<button data-u="${k}" class="${s.units === k ? "on" : ""}">${l}</button>`).join("")}</span></div>
      <div class="setrow"><div class="grow"><div class="t">Look</div></div>
        <span class="seg" id="stTheme">${[["auto", "Auto"], ["light", "Light"], ["dark", "Dark"]].map(([k, l]) => `<button data-t="${k}" class="${theme === k ? "on" : ""}">${l}</button>`).join("")}</span></div>
      <div class="setrow"><div class="grow"><div class="t">Timers with a range</div><div class="s">Choose whether they start with the shorter or the longer time. With the shorter, when it rings you can add what's left up to the longer.</div></div>
        <span class="seg" id="stTStart">${[["min", "Shortest"], ["max", "Longest"]].map(([k, l]) => `<button data-v="${k}" class="${timerPrefs().start === k ? "on" : ""}">${l}</button>`).join("")}</span></div>
      <div class="setrow"><div class="grow"><div class="t">Alarm sound</div><div class="s">What a timer plays when it's done</div></div>
        <span class="seg" id="stTone">${TONES.map(([k, l]) => `<button data-v="${k}" class="${timerPrefs().tone === k ? "on" : ""}">${l}</button>`).join("")}</span>
        <button class="btn small" id="stToneTry" title="Play it">${ic("play", "s")} Try</button></div>
      <div class="setrow"><div class="grow"><div class="t">More time when a timer ends</div><div class="s">A + button on the timer: add 1, 5, 10 minutes or your own</div></div>
        <span class="toggle ${timerPrefs().more ? "on" : ""}" id="stTMore" role="switch" aria-checked="${timerPrefs().more}" tabindex="0"><i></i></span></div>
      <div class="setrow"><div class="grow"><div class="t">Examples</div><div class="s" id="stExS">${d.examples_here
        ? `${d.examples_here} example${d.examples_here === 1 ? " is" : "s are"} in your cookbook (recipes and a demo book). Remove them to keep only your own; examples you've changed stay.`
        : `${d.examples} staple recipes and a demo book, for trying things out`}</div></div>
        ${d.examples_here ? `<button class="btn small" id="stExRemove">${ic("trash", "s")} Remove examples</button>` : `<button class="btn small" id="stStarters">${ic("book", "s")} Add them</button>`}</div>
      <div class="setrow"><div class="grow"><div class="t">Recipe folder</div><div class="s" style="font-family:var(--mono);font-size:12px;word-break:break-all">${esc(d.data_dir)}/recipes</div></div></div>
    </div>
    <div class="dlg-f"><span class="grow">Cookbook ${esc(d.version)} · recipe-mcp</span><button class="btn primary" data-close>Done</button></div>`, () => {
    const save = async (body, msg) => { try { await api("/api/settings", { body }); Object.assign(S.data.settings, body); if (msg) toast(msg); } catch (e) { fail(e); } };
    $("#stAlt").onchange = async (e) => { const v = parseFloat(String(e.target.value).replace(",", ".")) || 0; await save({ altitude_m: v }, v ? `Altitude set to ${num(v)} m` : "Altitude tips are off"); if (S.route.name === "recipe") loadRecipe({ keepScroll: true }); };
    $("#stModel").onchange = async (e) => { await save({ model: e.target.value }, "Claude model changed"); renderChat(); };
    $$("#stUnits button").forEach((b) => (b.onclick = () => { $$("#stUnits button").forEach((x) => x.classList.toggle("on", x === b)); setUnits(b.dataset.u); }));
    $$("#stTheme button").forEach((b) => (b.onclick = () => { $$("#stTheme button").forEach((x) => x.classList.toggle("on", x === b)); setTheme(b.dataset.t); }));
    const setTP = (k, v) => { store.set("cb-timer", { ...timerPrefs(), [k]: v }); renderTimers(); };
    $$("#stTStart button").forEach((b) => (b.onclick = () => { $$("#stTStart button").forEach((x) => x.classList.toggle("on", x === b)); setTP("start", b.dataset.v); }));
    const tryTone = () => { try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch { /* no audio */ } beep(); };
    $$("#stTone button").forEach((b) => (b.onclick = () => { $$("#stTone button").forEach((x) => x.classList.toggle("on", x === b)); setTP("tone", b.dataset.v); tryTone(); }));
    $("#stToneTry").onclick = tryTone;
    const tm = $("#stTMore");
    tm.onclick = tm.onkeydown = (e) => { if (e.type === "keydown" && e.key !== " " && e.key !== "Enter") return; e.preventDefault(); const on = !timerPrefs().more; setTP("more", on); tm.classList.toggle("on", on); tm.setAttribute("aria-checked", on); };
    const st = $("#stStarters");
    if (st) st.onclick = async () => { try { const r = await api("/api/starters", { body: {} }); toast(r.added || r.books ? `Added ${r.added} recipes${r.books ? " and the demo book" : ""}` : "You already have all of them"); dlg.close(); await refresh(); } catch (e) { fail(e); } };
    const rm = $("#stExRemove");
    if (rm) rm.onclick = async () => {
      try {
        const r = await api("/api/examples/remove", { body: {} });
        dlg.close();
        if (S.route.name !== "home") nav("#/");
        await refresh();
        const what = [r.recipes && `${r.recipes} example recipe${r.recipes === 1 ? "" : "s"}`, r.books && "the demo book"].filter(Boolean).join(" and ");
        toast(`Removed ${what || "the examples"}${r.kept ? ` · kept ${r.kept} you changed` : ""}`, { action: "Undo", ms: 12000, onAction: () => undoToken(r.undo, refresh) });
      } catch (e) { fail(e); }
    };
  });
}

async function openShare() {
  let s;
  try { s = await api("/api/share"); } catch (e) { return fail(e); }
  const qrSvg = () => { if (!s.url || !window.qrcode) return ""; const q = window.qrcode(0, "M"); q.addData(s.url); q.make(); return q.createSvgTag({ cellSize: 5, margin: 0, scalable: true }); };
  openDialog(`
    <div class="dlg-h"><h2>Open on your phone</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b">
      ${s.url ? `<p class="hint">Scan this with the phone's camera. The phone must be on the same Wi-Fi as this computer. Handy in the kitchen: cook mode, timers and Claude all work there.</p>
        <div class="qr">${qrSvg()}</div>
        <div class="linkbox"><input class="in" readonly value="${esc(s.url)}" id="shUrl"><button class="btn" id="shCopy">${ic("copy", "s")} Copy</button></div>
        <p class="hint" style="margin-top:12px">The link has a private key in it, so only people you give it to can open your cookbook (and use Claude through it). If it doesn't open on the phone, the computer's firewall may be blocking port ${esc(String(location.port || 80))}.</p>`
      : `<p>This computer isn't on a network right now, or the Cookbook was started with <code>--local</code>. Connect to Wi-Fi and restart the Cookbook.</p>`}
    </div>
    <div class="dlg-f">${s.url ? `<button class="btn danger" id="shNew">${ic("undo", "s")} New link (old one stops working)</button>` : ""}<span class="grow"></span><button class="btn primary" data-close>Done</button></div>`, () => {
    if ($("#shCopy")) $("#shCopy").onclick = async () => { try { await navigator.clipboard.writeText(s.url); toast("Link copied"); } catch { $("#shUrl").select(); } };
    if ($("#shNew")) $("#shNew").onclick = async () => { try { await api("/api/settings", { body: { new_key: true } }); toast("New phone link made — scan it again on your phone"); openShare(); } catch (e) { fail(e); } };
  });
}

function openImport(initial = "text", file = null) {
  const claude = S.data.claude;
  let mode = !claude && initial !== "file" ? "file" : initial;
  let pv = null;
  const body = () => mode === "text"
    ? `<textarea class="in" id="imText" rows="10" style="width:100%" placeholder="Paste a recipe from a website, a message, or your notes — ingredients and method in any format."></textarea>`
    : mode === "url" ? `<input class="in" id="imUrl" style="width:100%" placeholder="https://…" inputmode="url"><p class="hint">Claude opens the page and reads only the recipe out of it.</p>`
    : `<label class="drop" id="imDrop"><input type="file" id="imFile" accept=".zip,.json,application/zip,application/json" hidden>${ic("import", "l")}<b>Choose a cookbook file</b><span>or drop it here · .cookbook.zip or a recipe .json</span></label>`;
  openDialog(`
    <div class="dlg-h"><h2>Import</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b">
      <span class="seg" id="imMode" style="margin-bottom:12px">
        ${claude ? `<button data-m="text">${ic("note", "s")} Paste text</button><button data-m="url">${ic("link", "s")} From a link</button>` : ""}
        <button data-m="file">${ic("book", "s")} Cookbook file</button></span>
      <div id="imBody"></div>
      <div id="imStatus"></div>
      ${claude ? "" : `<p class="hint">Reading recipes from text or links needs Claude Code on this computer.</p>`}
    </div>
    <div class="dlg-f"><span class="grow" id="imFoot"></span><button class="btn" data-close>Cancel</button><button class="btn primary" id="imGo"></button></div>`, () => {
    const setMode = (m) => {
      mode = m; pv = null;
      $$("#imMode button").forEach((x) => x.classList.toggle("on", x.dataset.m === m));
      $("#imBody").innerHTML = body(); $("#imStatus").innerHTML = "";
      $("#imGo").innerHTML = m === "file" ? `${ic("import", "s")} Import` : `${ic("spark", "s")} Read recipe`;
      $("#imGo").disabled = m === "file";
      $("#imFoot").textContent = m === "file" ? "Nothing is changed until you press Import." : "You'll check it before it's saved.";
      if (m === "file") {
        const drop = $("#imDrop"), inp = $("#imFile");
        const take = (f) => { if (!f) return; previewPackage(f, $("#imStatus"), (p) => { pv = p; $("#imGo").disabled = false; $("#imGo").innerHTML = `${ic("import", "s")} Import ${p.recipes.length} recipe${p.recipes.length === 1 ? "" : "s"}`; }); };
        inp.onchange = () => take(inp.files[0]);
        drop.ondragover = (e) => { e.preventDefault(); drop.classList.add("over"); };
        drop.ondragleave = () => drop.classList.remove("over");
        drop.ondrop = (e) => { e.preventDefault(); drop.classList.remove("over"); take(e.dataTransfer.files[0]); };
        if (file) { take(file); file = null; }
      } else ($("#imText") || $("#imUrl")).focus();
    };
    $$("#imMode button").forEach((b) => (b.onclick = () => setMode(b.dataset.m)));
    setMode(mode);
    $("#imGo").onclick = async () => {
      if (mode === "file") { if (pv) doImportPackage(pv); return; }
      const text = $("#imText")?.value.trim(), url = $("#imUrl")?.value.trim();
      if (!text && !url) return;
      const go = $("#imGo"); go.disabled = true;
      $("#imStatus").innerHTML = `<div class="busy"><span class="spinner"></span><div><b>Claude is reading the recipe…</b><div style="color:var(--muted);font-size:13px">Usually 10–40 seconds${url ? ", a bit longer for big pages" : ""}.</div></div></div>`;
      try {
        const r = await api("/api/import", { body: mode === "text" ? { text } : { url } });
        dlg.close();
        S.edit = { id: null, imported: true, data: editable({ ...blankRecipe(), ...r.draft }), dirty: true, status: "draft" };
        nav("#/new");
        toast("Here's the recipe — check it, then press Save recipe");
      } catch (e) {
        $("#imStatus").innerHTML = `<div class="msg err" style="margin-top:12px">${esc(e.message)}</div>`;
        go.disabled = false;
      }
    };
  });
}

// drop a cookbook file anywhere on the window
window.addEventListener("dragover", (e) => { if ([...(e.dataTransfer?.types || [])].includes("Files")) e.preventDefault(); });
window.addEventListener("drop", (e) => {
  const f = e.dataTransfer?.files?.[0];
  if (!f || dlg.open) return;
  e.preventDefault();
  const images = [...e.dataTransfer.files].filter((x) => /^image\//.test(x.type));
  if (images.length && S.route.name === "recipe") uploadPhotos(images, null);
  else if (/\.(zip|json)$/i.test(f.name)) openImport("file", f);
  else toast(S.route.name === "recipe" ? "Drop photos, a .cookbook.zip or a recipe .json file" : "Drop a .cookbook.zip or a recipe .json file (open a recipe to drop photos on it)", { bad: true });
});

document.addEventListener("paste", (e) => {
  if (S.route.name !== "recipe" || e.target.matches("input, textarea, [contenteditable]") || $("#lightbox")) return;
  const images = [...(e.clipboardData?.files || [])].filter((x) => /^image\//.test(x.type));
  if (images.length) { e.preventDefault(); uploadPhotos(images, null); }
});

function openKeys() {
  const k = [["/", "Search recipes"], ["N", "New recipe"], ["I", "Import a recipe"], ["E", "Edit this recipe"], ["B", "Go to your book"], ["C", "Start cooking"], ["A", "Ask Claude (open / close)"],
    ["Ctrl S", "Save now (editing)"], ["Space / →", "Cook mode: step done, next"], ["←", "Cook mode: back a step"], ["Esc", "Close / leave cook mode"], ["?", "This list"]];
  openDialog(`<div class="dlg-h"><h2>Keyboard shortcuts</h2><button class="iconbtn" data-close>${ic("x")}</button></div>
    <div class="dlg-b"><div class="keys">${k.map(([a, b]) => `<kbd>${a}</kbd><span>${b}</span>`).join("")}</div></div>
    <div class="dlg-f"><button class="btn primary" data-close>Got it</button></div>`);
}

/* ============================================================ keyboard */
document.addEventListener("keydown", (e) => {
  const cookOpen = !$("#cook").hidden;
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
    if (S.edit) { e.preventDefault(); S.edit.id ? (S.edit.dirty = true, saveEdit.flush()) : saveNew(); }
    return;
  }
  if (e.key === "Escape") {
    if (dlg.open) return;
    if (pop) return closePopover();
    if (cookOpen) return closeCook();
    if (!shell.classList.contains("chat-closed") && !wide()) return toggleChat(false);
    return;
  }
  if (typing(e) || e.ctrlKey || e.metaKey || e.altKey || dlg.open) return;
  if (cookOpen && S.cook) {
    if (e.key === " " || e.key === "ArrowRight" || e.key === "Enter") { e.preventDefault(); return S.cookIdx < S.cook.steps.length ? cookNext() : null; }
    if (e.key === "ArrowLeft") { e.preventDefault(); return cookBack(); }
    if (e.key.toLowerCase() === "a") { e.preventDefault(); return toggleChat(); }
    return;
  }
  const k = e.key;
  if (k === "/") { e.preventDefault(); if (phone() && S.route.name !== "home") nav("#/"); setTimeout(() => $("#q").focus(), 30); }
  else if (k === "?") openKeys();
  else if (k === "n") nav("#/new");
  else if (k === "i") openImport();
  else if (k === "b") nav(S.data.books[0] ? bookHash(S.data.books[0].id) : "#/") ;
  else if (k === "a") { e.preventDefault(); toggleChat(); }
  else if (k === "e" && S.route.name === "recipe") nav(hereEditHash(S.route.id));
  else if (k === "c" && S.route.name === "recipe" && S.view && !S.view.book) { const c = (S.data.cooking || []).find((s) => s.recipe_id === S.view.recipe.id); c ? nav(`#/cook/${encodeURIComponent(c.id)}`) : startCooking(); }
});

/* ======================================================== live updates */
async function refresh() {
  try { S.data = await api("/api/state"); } catch (e) { return; }
  $(".brand-sub") && ($(".brand-sub").textContent = `${S.data.recipes.length} recipe${S.data.recipes.length === 1 ? "" : "s"}`);
  const bt = $('#sideTabs button[data-t="books"]');
  if (bt) bt.innerHTML = `${ic("book", "s")} Books${S.data.books.length ? ` <span class="n">${S.data.books.length}</span>` : ""}`;
  renderList();
  if (S.route.name === "home") renderHome();
}

let lastSig = null, liveTimer = null;
function live() {
  const es = new EventSource("/api/events");
  es.addEventListener("changed", async () => {
    await refresh();
    const r = S.route;
    if (r.name === "recipe" && S.view && !pop && !document.activeElement?.closest?.(".scalebar")) loadRecipe({ keepScroll: true });
    if (r.name === "book" && !document.activeElement?.closest?.("#main input, #main textarea") && !dragBook) loadBook({ keepScroll: true });
    if (r.name === "edit" && S.edit && S.edit.id) {
      try {
        const v = await api(`${recipeApi(S.edit.id, S.edit.book)}?units=as-written`);
        if (v.recipe.updated_at !== S.edit.base && S.edit.status !== "saving") {
          if (!S.edit.dirty) { S.edit.base = v.recipe.updated_at; S.edit.data = editable(v.recipe); renderEditor(); toast("Updated with the latest changes"); }
          else showConflict(v.recipe);
        }
      } catch { /* deleted */ }
    }
    if (S.cook) reloadCook();
  });
  es.onerror = () => {
    clearTimeout(liveTimer);
    liveTimer = setTimeout(() => { if (es.readyState === 2) live(); }, 4000);
  };
}

/* ================================================================ boot */
async function boot() {
  $("#fab").innerHTML = `${ic("spark")} Ask Claude`;
  $("#fab").onclick = () => toggleChat(true);
  try { S.data = await api("/api/state"); }
  catch (e) { $("#main").innerHTML = `<div class="page"><div class="empty"><h2>Can't open the cookbook</h2><p>${esc(e.message)}</p></div></div>`; return; }
  if (S.data.settings.theme && !localStorage.getItem("cb-theme")) setTheme(S.data.settings.theme);
  const open = S.chatOpen ?? (S.data.claude && wide());
  shell.classList.toggle("chat-closed", !(wide() && open));
  renderSide();
  renderChat();
  renderTimers();
  window.addEventListener("hashchange", route);
  await route();
  live();
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => setTheme(localStorage.getItem("cb-theme") || "auto"));
}
boot();
