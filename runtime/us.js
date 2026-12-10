/* Understudy reader runtime. Plain JavaScript, no network, no AI, no accounts.
   Progress lives in localStorage and can be exported to a file and imported elsewhere. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const el = (tag, attrs = {}, html) => { const e = document.createElement(tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (html !== undefined) e.innerHTML = html; return e; };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const dataTag = $("#us-data");
  const D = dataTag ? JSON.parse(dataTag.textContent) : { book: "shelf", graph: { sections: [], chapters: [] }, terms: {}, cards: [], questions: [] };
  const KEY = "us:" + D.book;
  let P;
  try { P = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { P = {}; }
  P.q = P.q || {}; P.cards = P.cards || {}; P.lost = P.lost || []; P.seen = P.seen || {}; P.v = 1;
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(P)); } catch (e) { /* storage full or blocked: progress stays in memory */ } };
  const widgets = {};
  const US = window.US = { widget: (name, fn) => { widgets[name] = fn; }, data: D, progress: () => P, esc, el };

  /* ---------- theme ---------- */
  const theme = localStorage.getItem("us:theme");
  if (theme) document.documentElement.setAttribute("data-theme", theme);
  function setTheme(t) { if (t === "auto") { localStorage.removeItem("us:theme"); document.documentElement.removeAttribute("data-theme"); } else { localStorage.setItem("us:theme", t); document.documentElement.setAttribute("data-theme", t); } }

  /* ---------- bottom sheet ---------- */
  let lastFocus = null;
  function sheet(html, onOpen) {
    const s = $("#sheet"); if (!s) return;
    lastFocus = document.activeElement;
    $(".sheet-body", s).innerHTML = html; s.hidden = false; document.body.style.overflow = "hidden";
    $(".sheet-x", s).focus();
    if (onOpen) onOpen($(".sheet-body", s));
  }
  function closeSheet() { const s = $("#sheet"); if (!s || s.hidden) return; s.hidden = true; document.body.style.overflow = ""; if (lastFocus) lastFocus.focus(); }
  US.sheet = sheet; US.closeSheet = closeSheet;
  document.addEventListener("click", e => {
    if (e.target.matches(".sheet") || e.target.closest(".sheet-x")) closeSheet();
  });
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeSheet(); });

  function toast(msg) {
    const t = el("div", { role: "status", style: "position:fixed;left:50%;bottom:20px;transform:translateX(-50%);z-index:60;background:var(--ink);color:var(--bg);padding:10px 16px;border-radius:10px;font-weight:700;max-width:90vw" }, esc(msg));
    document.body.appendChild(t); setTimeout(() => t.remove(), 2600);
  }
  function download(name, text) {
    const a = el("a", { href: URL.createObjectURL(new Blob([text], { type: "application/json" })), download: name });
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).then(() => true, () => fallbackCopy(text));
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    const t = el("textarea", { style: "position:fixed;top:-100px" }); t.value = text; document.body.appendChild(t); t.select();
    let ok = false; try { ok = document.execCommand("copy"); } catch (e) { } t.remove(); return ok;
  }

  /* ---------- small page helpers ---------- */
  function wrapTables() { $$("main table").forEach(t => { if (!t.parentElement.classList.contains("tablewrap")) { const w = el("div", { class: "tablewrap", tabindex: "0" }); t.parentNode.insertBefore(w, t); w.appendChild(t); } }); }
  function codeWrap() { document.addEventListener("click", e => { const b = e.target.closest(".wrap-btn"); if (!b) return; const f = b.closest(".code, .term"); f.classList.toggle("wrapped"); b.setAttribute("aria-pressed", f.classList.contains("wrapped")); }); }

  /* ---------- terms: tap a term, read its card in a sheet ---------- */
  function termCard(key) {
    const t = D.terms[key]; if (!t) return "";
    const row = (k, lab) => t[k] ? `<div class="def-row"><dt>${lab}</dt><dd>${esc(t[k]).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/\*([^*]+)\*/g, "<i>$1</i>")}</dd></div>` : "";
    return `<h3>${esc(t.term)}</h3><dl>${row("plain", "In plain words")}${row("textbook", "Textbook definition")}${row("letters", "The letters")}${row("read", "Say it as")}${row("confused", "Often confused with")}</dl>
      <p><a class="btn small ghost" href="${t.chapter}.html#def-${key}">Open its card in chapter ${t.chapter.slice(2)}</a></p>`;
  }
  document.addEventListener("click", e => {
    const a = e.target.closest("a.t"); if (!a || e.ctrlKey || e.metaKey) return;
    e.preventDefault(); sheet(termCard(a.dataset.t));
  });

  /* ---------- practice that checks itself ---------- */
  const norm = s => String(s).trim().toLowerCase().replace(/\s+/g, " ").replace(/[.。]$/, "").replace(/^["'`]|["'`]$/g, "");
  const num = s => { const x = String(s).replace(/[,\s_₹]/g, ""); return x === "" ? NaN : Number(x); };
  function matches(spec, given) {
    const all = [spec.answer].concat(spec.accept.flatMap(a => a.split("|")));
    if (spec.type === "number") return all.some(a => num(a) === num(given) && !isNaN(num(given)));
    if (spec.type === "choice") return String(Number(given) + 1) === String(spec.answer);
    return all.some(a => a.startsWith("/") && a.endsWith("/") ? new RegExp(a.slice(1, -1), "i").test(given) : norm(a) === norm(given));
  }
  function explainCheck(spec, given) {
    return spec.keys.map(k => { const [label, pat] = k.includes("=>") ? k.split("=>") : [k, k]; return { label: label.trim(), hit: new RegExp(pat.trim(), "i").test(given) }; });
  }
  /* ---------- W3: numbers computed in the page with the same language the book used ---------- */
  const SUPD = "⁰¹²³⁴⁵⁶⁷⁸⁹";
  function fmtNum(v) {            // must match understudy/example.py fmt()
    if (Array.isArray(v)) return "[" + v.map(fmtNum).join(", ") + "]";
    if (Math.abs(v - Math.round(v)) < 1e-9 && Math.abs(v) < 1e15) { const n = Math.round(v); return Math.abs(n) >= 10000 ? n.toLocaleString("en-US") : String(n); }
    return String(parseFloat(v.toFixed(4)));
  }
  const sup = s => s.replace(/[0-9]/g, d => SUPD[d]).replace(/-/g, "⁻");
  function applyEnv(root, env) {
    $$(".uv", root).forEach(s => { const t = fmtNum(env[s.dataset.v]); s.textContent = s.classList.contains("sup") ? sup(t) : t; });
    $$(".ux", root).forEach(s => { try { const t = fmtNum(window.UXL.calc(s.dataset.x, env)); s.textContent = s.classList.contains("sup") ? sup(t) : t; } catch (e) { s.textContent = "?"; } });
  }
  US.fmtNum = fmtNum; US.applyEnv = applyEnv;
  function initOwn(d) {
    const vars = JSON.parse(d.dataset.vars), box = d.closest(".example"), wrap = $(".own-inputs", d);
    wrap.innerHTML = vars.map(v => `<label>${esc(v.name)} <span class="small">(${fmtNum(v.lo)} to ${fmtNum(v.hi)})</span><input type="text" inputmode="decimal" data-n="${esc(v.name)}" value="${fmtNum(v.default)}"></label>`).join("") + '<p class="own-msg small" aria-live="polite"></p>';
    const run = () => {
      const env = {}; let bad = "";
      vars.forEach(v => { const x = Number($(`[data-n="${v.name}"]`, wrap).value.replace(/[,\s]/g, "")); if (!Number.isFinite(x) || x < v.lo || x > v.hi || x !== Math.trunc(x)) bad = `${v.name} must be a whole number from ${fmtNum(v.lo)} to ${fmtNum(v.hi)}.`; env[v.name] = x; });
      $(".own-msg", wrap).textContent = bad;
      if (!bad) applyEnv(box, env);
    };
    wrap.addEventListener("input", run);
    d.addEventListener("toggle", () => { if (!d.open) applyEnv(box, Object.fromEntries(vars.map(v => [v.name, v.default]))); });
  }

  function initQ(box) {
    const spec = JSON.parse(box.dataset.q);
    if (spec.gen) setupGen(box, spec);
    const st = P.q[spec.id] = P.q[spec.id] || { tries: 0, solved: false, revealed: false };
    const fb = $(".q-fb", box), reveal = $(".reveal", box);
    const input = () => spec.type === "choice" ? ((($("input:checked", box) || {}).value) ?? "") : $(".ans", box).value;
    const show = (cls, html) => { fb.className = "q-fb " + cls; fb.innerHTML = html; };
    const solution = () => `<p class="verdict">Solution</p>${spec.solution}`;
    const refresh = () => { reveal.disabled = st.tries < 1 && !st.solved; reveal.title = reveal.disabled ? "Make one honest attempt first" : ""; box.classList.toggle("solved", st.solved); };
    if (st.solved) show("ok", `<p class="verdict">Solved earlier ✓</p>`);
    refresh();
    $(".check", box).addEventListener("click", () => {
      const g = input();
      if (String(g).trim() === "") { show("bad", "<p>Type an answer first, even a guess: a guess you check teaches more than a solution you read.</p>"); return; }
      if (spec.type === "explain") {
        const pts = explainCheck(spec, g), got = pts.filter(p => p.hit).length;
        st.tries++; const ok = got === pts.length; if (ok) st.solved = true;
        show(ok ? "ok" : "bad", `<p class="verdict">${ok ? "All the key points are there ✓" : `${got} of ${pts.length} key points`}</p><ul class="keypoints">${pts.map(p => `<li class="${p.hit ? "hit" : ""}">${esc(p.label)}</li>`).join("")}</ul>${!ok && spec.hints[Math.min(st.tries, spec.hints.length) - 1] ? "<p><b>Hint:</b></p>" + spec.hints[Math.min(st.tries, spec.hints.length) - 1] : ""}${!ok && st.tries >= 3 ? solution() : ""}`);
        save(); refresh(); return;
      }
      if (matches(spec, g)) {
        st.tries++; st.solved = true; save(); refresh();
        show("ok", `<p class="verdict">Correct ✓</p>${st.tries > 1 ? "" : "<p>First try.</p>"}<details><summary>See the model solution</summary>${spec.solution}</details>`);
        return;
      }
      st.tries++; save(); refresh();
      const m = spec.mistakes.find(([v]) => spec.type === "number" ? num(v) === num(g) : spec.type === "choice" ? String(Number(g) + 1) === v.trim() : norm(v) === norm(g));
      let html = `<p class="verdict">Not yet.</p>`;
      if (m) html += `<p>${m[1]}</p>`;
      if (st.tries >= 3) html += solution();
      else if (spec.hints[st.tries - 1]) html += `<p><b>Hint ${st.tries}:</b></p>${spec.hints[st.tries - 1]}`;
      show("bad", html);
    });
    reveal.addEventListener("click", () => { if (reveal.disabled) return; st.revealed = true; save(); show("", solution()); });
    const nn = $(".newnums", box);
    if (nn) nn.addEventListener("click", () => { box._newEnv(); st.tries = 0; save(); refresh(); fb.className = "q-fb"; fb.innerHTML = ""; $(".ans", box).value = ""; $(".ans", box).focus(); });
    $(".askai", box).addEventListener("click", () => {
      const tmp = el("div", {}, spec.solution);
      const prompt = `I am studying from a book and answered a practice question.\n\nQuestion: ${spec.q}\n\nMy answer: ${input() || "(none yet)"}\n\nThe book's marking points / model solution: ${tmp.textContent.trim()}\n\nPlease tell me what I got right, what I got wrong and why, without just giving me a new answer to copy. Then ask me one follow-up question.`;
      copy(prompt).then(ok => toast(ok ? "Copied. Paste it into any chatbot." : "Could not copy on this device."));
    });
    box.addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches("input.ans")) $(".check", box).click(); });
  }

  /* a generated question: fresh numbers on request; answer, mistakes, hints and solution all recomputed */
  function setupGen(box, spec) {
    const g = spec.gen, tmpl = document.createElement("div");
    const hintsT = spec.hints.slice(), solT = spec.solution, misT = g.mistakes.map(m => m[1]);
    const render = (html, env) => { tmpl.innerHTML = html; applyEnv(tmpl, env); return tmpl.innerHTML; };
    function use(env) {
      box._env = env;
      applyEnv($(".q-text", box), env);
      spec.answer = fmtNum(window.UXL.calc(g.answer, env)).replace(/,/g, "");
      spec.mistakes = g.mistakes.map(([e], i) => [fmtNum(window.UXL.calc(e, env)).replace(/,/g, ""), render(misT[i], env)])
        .filter(([v]) => v !== spec.answer);
      spec.hints = hintsT.map(h => render(h, env));
      spec.solution = render(solT, env);
      spec.q = $(".q-text", box).textContent.trim();
    }
    box._newEnv = () => {
      const env = {};
      for (let tries = 0; tries < 20; tries++) {
        for (const k in g.ranges) { const [lo, hi] = g.ranges[k]; env[k] = lo + Math.floor(Math.random() * (hi - lo + 1)); }
        if (Object.keys(env).some(k => env[k] !== box._env[k])) break;
      }
      use(env);
    };
    use(Object.assign({}, g.start));
  }

  /* ---------- sequence animation: lanes, travelling messages, stepper ---------- */
  function initSeq(box) {
    const spec = JSON.parse(box.dataset.seq); const n = spec.steps.length;
    box.classList.add("live");
    const stage = $(".seq-stage", box);
    const cap = el("div", { class: "seq-cap", "aria-live": "polite" });
    const ctl = el("div", { class: "seq-ctl" }, `<button class="btn ghost prev" type="button" aria-label="Previous step">◀</button><span class="count"></span><button class="btn ghost play" type="button">▶ Play</button><button class="btn next" type="button" aria-label="Next step">▶</button>`);
    box.appendChild(cap); box.appendChild(ctl);
    let i = 0, timer = null, anim = null;
    function laneLabel(name, x, bw) {
      const fit = n => Math.max(12, Math.min(15, (bw - 10) / (n * 0.62)));
      const fs1 = fit(name.length);
      if (fs1 * name.length * 0.62 <= bw - 8) return `<text class="lane-name" x="${x}" y="32" text-anchor="middle" style="font-size:${fs1}px">${esc(name)}</text>`;
      const parts = name.replace(/([a-z])([A-Z])/g, "$1 $2").split(" "), half = Math.ceil(parts.length / 2);
      const a = parts.slice(0, half).join(" "), b = parts.slice(half).join(" ") || "", fs = fit(Math.max(a.length, b.length));
      return `<text class="lane-name" x="${x}" y="25" text-anchor="middle" style="font-size:${fs}px">${esc(a)}</text><text class="lane-name" x="${x}" y="${25 + fs}" text-anchor="middle" style="font-size:${fs}px">${esc(b)}</text>`;
    }
    function draw(animate) {
      const W = Math.max(280, stage.clientWidth || box.clientWidth), L = spec.lanes.length;
      const pad = Math.min(70, W / (L * 2)), gap = (W - 2 * pad) / Math.max(1, L - 1);
      const X = k => L === 1 ? W / 2 : pad + k * gap, top = 56, row = 50, H = top + 20 + n * row;
      const lanes = spec.lanes.map((name, k) => `<line class="lifeline" x1="${X(k)}" y1="${top}" x2="${X(k)}" y2="${H}"/><rect class="lane-box l${k}" x="${X(k) - Math.min(62, gap / 2 - 4, pad + 50)}" y="8" width="${2 * Math.min(62, gap / 2 - 4, pad + 50)}" height="38" rx="8"/>${laneLabel(name, X(k), 2 * Math.min(62, gap / 2 - 4, pad + 50))}`).join("");
      let msgs = "";
      spec.steps.forEach((s, k) => {
        if (k > i) return;
        const y = top + 30 + k * row, cls = k < i ? "past" : "";
        if (s.at !== undefined) {
          const w = Math.min(W - 8, 16 + s.msg.length * 7.4), x = Math.min(Math.max(4, X(s.at) - w / 2), W - w - 4);
          msgs += `<g class="note ${cls}"><rect x="${x}" y="${y - 18}" width="${w}" height="28" rx="6"/><text x="${x + w / 2}" y="${y + 1}" text-anchor="middle">${esc(s.msg)}</text></g>`;
        } else {
          const x1 = X(s.from), x2 = X(s.to), dir = x2 > x1 ? 1 : -1, lost = s.kind === "--x";
          const end = lost ? x1 + (x2 - x1) * 0.62 : x2 - dir * 4;
          const maxch = Math.floor((W - 8) / 7.6), label = s.msg.length > maxch ? s.msg.slice(0, maxch - 1) + "…" : s.msg;
          const lw = label.length * 7.6, mid = (x1 + x2) / 2, lx = Math.min(Math.max(lw / 2 + 4, mid), W - lw / 2 - 4);
          msgs += `<g class="msg ${cls} ${lost ? "lost" : ""}"><text x="${lx}" y="${y - 8}" text-anchor="middle">${esc(label)}</text><line x1="${x1}" y1="${y}" x2="${end}" y2="${y}"/>` +
            (lost ? `<text x="${end + dir * 4}" y="${y + 5}" text-anchor="${dir > 0 ? "start" : "end"}" style="fill:var(--bad);font-weight:900">✕</text>` : `<path d="M${x2 - dir * 4} ${y} l${-dir * 12} -7 v14 z" fill="var(--ink)"/>`) + `</g>`;
          if (k === i) msgs += `<circle class="dot" r="9" cx="${animate && !reduced() ? x1 : end}" cy="${y}" data-x1="${x1}" data-x2="${end}"/>`;
        }
      });
      stage.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Step ${i + 1} of ${n}">${lanes}${msgs}</svg>`;
      cap.innerHTML = spec.steps[i].cap || `<p><code>${esc(spec.steps[i].msg)}</code></p>`;
      $(".count", ctl).textContent = `${i + 1} / ${n}`;
      $(".prev", ctl).disabled = i === 0; $(".next", ctl).disabled = i === n - 1;
      const dot = $(".dot", stage);
      if (dot && animate && !reduced()) {
        const a = +dot.dataset.x1, b = +dot.dataset.x2, t0 = performance.now();
        cancelAnimationFrame(anim);
        const f = t => { const p = Math.min(1, (t - t0) / 650), e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2; dot.setAttribute("cx", a + (b - a) * e); if (p < 1) anim = requestAnimationFrame(f); };
        anim = requestAnimationFrame(f);
      }
    }
    const go = d => { i = Math.max(0, Math.min(n - 1, i + d)); draw(d > 0); };
    $(".prev", ctl).onclick = () => { stop(); go(-1); };
    $(".next", ctl).onclick = () => { stop(); go(1); };
    function stop() { clearInterval(timer); timer = null; $(".play", ctl).textContent = "▶ Play"; }
    $(".play", ctl).onclick = () => {
      if (timer) return stop();
      if (i === n - 1) { i = -1; }
      $(".play", ctl).textContent = "❚❚ Pause"; go(1);
      timer = setInterval(() => { if (i >= n - 1) return stop(); go(1); }, 2600);
    };
    swipe(stage, d => { stop(); go(d); });
    box.tabIndex = 0; box.addEventListener("keydown", e => { if (e.key === "ArrowRight") { stop(); go(1); } if (e.key === "ArrowLeft") { stop(); go(-1); } });
    new ResizeObserver(() => draw(false)).observe(stage);
    draw(false);
  }
  function swipe(target, cb) {
    let x0 = null, y0 = null;
    target.addEventListener("touchstart", e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    target.addEventListener("touchend", e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; if (Math.abs(dx) > 50 && Math.abs(dx) > 1.5 * Math.abs(dy)) cb(dx < 0 ? 1 : -1); x0 = null; }, { passive: true });
  }
  function initFrames(box) {
    const fr = $$(".frame", box), n = fr.length; let i = 0;
    box.classList.add("live");
    const ctl = el("div", { class: "frames-ctl" }, `<button class="btn ghost prev" type="button" aria-label="Previous">◀</button><span class="count"></span><button class="btn next" type="button" aria-label="Next">▶</button>`);
    box.appendChild(ctl);
    const show = () => { fr.forEach((f, k) => f.classList.toggle("on", k === i)); $(".count", ctl).textContent = `${i + 1} / ${n}`; $(".prev", ctl).disabled = i === 0; $(".next", ctl).disabled = i === n - 1; };
    $(".prev", ctl).onclick = () => { i = Math.max(0, i - 1); show(); };
    $(".next", ctl).onclick = () => { i = Math.min(n - 1, i + 1); show(); };
    swipe(box, d => { i = Math.max(0, Math.min(n - 1, i + d)); show(); });
    show();
  }

  /* ---------- section state, shared by the map ---------- */
  const secQs = {}; D.questions.forEach(q => (secQs[q.section] = secQs[q.section] || []).push(q.id));
  const now = () => Date.now();
  function secState(sid) {
    const qs = secQs[sid] || [];
    const solved = qs.filter(id => P.q[id] && P.q[id].solved).length, tried = qs.filter(id => P.q[id] && P.q[id].tries).length;
    const due = D.cards.some(c => c.section === sid && P.cards[c.id] && P.cards[c.id].due <= now());
    if (qs.length && solved === qs.length) return due ? "due" : "solid";
    if (tried || P.seen[sid]) return "learning";
    return "new";
  }
  US.secState = secState;

  /* ---------- the metro map: one trunk, chapters as coloured segments, dependency arcs ---------- */
  function initMetro(box) {
    const G = D.graph, S = G.sections; if (!S.length) { box.textContent = "No sections yet."; return; }
    const chColour = {}; G.chapters.forEach(c => chColour[c.id] = c.colour);
    const byId = {}; S.forEach(s => byId[s.id] = s);
    const needsOf = s => [...new Set(s.needs.map(t => G.taught[t]).filter(x => x && x !== s.id))];
    const unlocks = id => S.filter(s => needsOf(s).includes(id)).map(s => s.id);
    const crossTargets = id => unlocks(id).some(u => byId[u].chapter !== byId[id].chapter);
    box.innerHTML = `<div class="metro-tools"><select aria-label="Plan a route to a section"><option value="">Plan a route to…</option>${S.map(s => `<option value="${s.id}">${esc(s.num + " " + s.title)}</option>`).join("")}</select><button class="btn ghost small clear" type="button" hidden>Clear route</button></div>
      <div class="route-sum" aria-live="polite"></div>
      <div class="metro-legend"><span><i style="background:var(--card)"></i>not started</span><span><i style="background:#ffd43b"></i>learning</span><span><i style="background:#40c057"></i>solid</span><span><i style="background:#ff922b"></i>due for review</span><span><i style="background:var(--card);box-shadow:0 0 6px #ffd43b"></i>ready for you</span></div>
      <div class="metro-body"><svg class="metro-svg" aria-hidden="true"></svg></div>`;
    const body = $(".metro-body", box), svg = $(".metro-svg", box);
    const GUT = 66, TX = 50;
    let curCh = null;
    S.forEach(s => {
      if (s.chapter !== curCh) {
        curCh = s.chapter; const c = G.chapters.find(c => c.id === curCh);
        body.appendChild(el("div", { class: "metro-chhead", style: `padding-left:${GUT}px;color:inherit` }, `<span style="display:inline-block;width:12px;height:12px;border-radius:3px;border:2px solid var(--line);background:${c.colour};margin-right:6px;vertical-align:-1px"></span>Chapter ${c.num} · ${esc(c.title)}`));
      }
      const b = el("button", { class: "metro-row", type: "button", "data-id": s.id, style: `padding-left:${GUT}px` },
        `<span class="lbl">${esc(s.num)} ${esc(s.title)}<small>${s.teaches.map(t => D.terms[t] ? D.terms[t].term : t).join(" · ")} · ${s.time} min</small></span>`);
      b.addEventListener("click", () => openStation(s.id));
      body.appendChild(b);
    });
    let route = null;
    function ready(s) { const st = secState(s.id); return st !== "solid" && st !== "due" && needsOf(s).every(n => ["solid", "due"].includes(secState(n))); }
    function draw() {
      const rows = $$(".metro-row", body), bb = body.getBoundingClientRect();
      const Y = {}; rows.forEach(r => { const q = r.getBoundingClientRect(); Y[r.dataset.id] = q.top - bb.top + q.height / 2; });
      const H = body.scrollHeight; svg.setAttribute("width", GUT); svg.setAttribute("height", H); svg.setAttribute("viewBox", `0 0 ${GUT} ${H}`);
      let out = "";
      // trunk segments, coloured by chapter (consecutive stations of a chapter)
      for (let k = 0; k + 1 < S.length; k++) {
        const a = S[k], b = S[k + 1], col = a.chapter === b.chapter ? chColour[a.chapter] : "var(--ink)";
        out += `<path class="ml" stroke="${col}" ${a.chapter === b.chapter ? "" : 'stroke-dasharray="1 10"'} d="M${TX} ${Y[a.id]} L${TX} ${Y[b.id]}"/>`;
      }
      // dependency arcs (skip the ones the trunk already shows: the station right before)
      S.forEach((s, k) => needsOf(s).forEach(n => {
        if (k > 0 && S[k - 1].id === n) return;
        const y1 = Y[n], y2 = Y[s.id], bulge = Math.min(TX - 6, 12 + Math.abs(y2 - y1) * 0.06);
        const hot = route && route.has(s.id) && route.has(n);
        out += `<path class="mx ${hot ? "hot" : ""}" data-a="${n}" data-b="${s.id}" d="M${TX - 8} ${y1} C${TX - bulge} ${y1}, ${TX - bulge} ${y2}, ${TX - 8} ${y2}"/>`;
      }));
      S.forEach(s => {
        const st = secState(s.id), cls = `st ${st} ${ready(s) ? "ready" : ""} ${route && route.has(s.id) ? "route" : ""}`;
        out += crossTargets(s.id)
          ? `<rect class="${cls}" x="${TX - 11}" y="${Y[s.id] - 16}" width="22" height="32" rx="11"/>`
          : `<circle class="${cls}" cx="${TX}" cy="${Y[s.id]}" r="10"/>`;
      });
      svg.innerHTML = out;
      rows.forEach(r => { r.classList.toggle("dim", !!route && !route.has(r.dataset.id)); r.classList.toggle("route", !!route && route.has(r.dataset.id)); });
    }
    function planRoute(target) {
      const need = new Set(), stack = [target];
      while (stack.length) { const id = stack.pop(); if (need.has(id)) continue; need.add(id); needsOf(byId[id]).forEach(n => stack.push(n)); }
      route = new Set([...need].filter(id => id === target || !["solid", "due"].includes(secState(id))));
      const stops = S.filter(s => route.has(s.id)), mins = stops.reduce((a, s) => a + s.time, 0);
      $(".route-sum", box).innerHTML = `${stops.length} stop${stops.length > 1 ? "s" : ""} · about ${mins} min · start at <a href="${stops[0].chapter}.html#${stops[0].id}">${esc(stops[0].num + " " + stops[0].title)}</a>`;
      $(".clear", box).hidden = false; draw();
    }
    $("select", box).addEventListener("change", e => { if (e.target.value) planRoute(e.target.value); else clear(); });
    function clear() { route = null; $(".route-sum", box).innerHTML = ""; $(".clear", box).hidden = true; $("select", box).value = ""; draw(); }
    $(".clear", box).onclick = clear;
    function openStation(id) {
      const s = byId[id], st = secState(id), ns = needsOf(s), us = unlocks(id), ch = G.chapters.find(c => c.id === s.chapter);
      const chip = x => `<button class="chip" type="button" data-go="${x}">${esc(byId[x].num + " " + byId[x].title)}</button>`;
      sheet(`<p class="kicker" style="color:inherit">Chapter ${ch.num} · ${esc(ch.title)}</p><h3>${esc(s.num + " " + s.title)}</h3>
        <p><b>State:</b> ${{ new: "not started", learning: "learning", solid: "solid", due: "solid, cards due for review" }[st]}${ready(s) ? " · <b>ready for you</b>" : ""} · about ${s.time} min</p>
        <h4>Needs first</h4><div class="chips">${ns.length ? ns.map(chip).join("") : "<span class=small>Nothing in this book: only Class X Java.</span>"}</div>
        <h4>Unlocks</h4><div class="chips">${us.length ? us.map(chip).join("") : "<span class=small>Nothing yet.</span>"}</div>
        <h4>Teaches</h4><div class="chips">${s.teaches.map(t => `<a class="chip t" href="#" data-t="${t}">${esc(D.terms[t] ? D.terms[t].term : t)}</a>`).join("")}</div>
        <p style="margin-top:18px;display:flex;gap:10px;flex-wrap:wrap"><a class="btn" href="${s.chapter}.html#${s.id}">Open this section</a><button class="btn ghost" type="button" data-route="${s.id}">Plan a route here</button></p>`,
        b => {
          $$("[data-go]", b).forEach(x => x.onclick = () => openStation(x.dataset.go));
          $("[data-route]", b).onclick = () => { closeSheet(); $("select", box).value = id; planRoute(id); box.scrollIntoView({ block: "start", behavior: reduced() ? "auto" : "smooth" }); };
        });
    }
    new ResizeObserver(draw).observe(body);
    draw();
  }

  /* ---------- flashcards on a schedule ---------- */
  function initReview(root) {
    const DAY = 864e5;
    function queue() {
      const due = D.cards.filter(c => P.cards[c.id] && P.cards[c.id].due <= now());
      const fresh = D.cards.filter(c => !P.cards[c.id] && (P.seen[c.section] || (secQs[c.section] || []).some(id => P.q[id] && P.q[id].tries))).slice(0, 15);
      return due.concat(fresh);
    }
    function show() {
      const q = queue();
      const total = D.cards.length, known = D.cards.filter(c => P.cards[c.id]).length;
      if (!q.length) { root.innerHTML = `<div class="rcard"><h3>Nothing due right now ✓</h3><p>${known} of ${total} cards are in your schedule. New cards join after you read their section or try its questions.</p><p><a class="btn" href="index.html#map">Back to the map</a></p></div>`; return; }
      const c = q[0];
      root.innerHTML = `<p class="small">${q.length} card${q.length > 1 ? "s" : ""} to go · ${known} of ${total} in your schedule</p><div class="rcard"><div class="front">${c.f}</div><div class="back" hidden><hr>${c.b}</div></div>
        <p style="margin-top:14px"><button class="btn big showb" type="button">Show answer</button></p><div class="rbtns" hidden><button class="btn ghost" data-g="0" type="button">Again</button><button class="btn" data-g="1" type="button">Good</button><button class="btn ghost" data-g="2" type="button">Easy</button></div>`;
      $(".showb", root).onclick = () => { $(".back", root).hidden = false; $(".showb", root).hidden = true; $(".rbtns", root).hidden = false; $("[data-g='1']", root).focus(); };
      $$("[data-g]", root).forEach(b => b.onclick = () => {
        const g = +b.dataset.g, s = P.cards[c.id] || { ivl: 0, ease: 2.5, reps: 0 };
        if (g === 0) { s.ivl = 0; s.ease = Math.max(1.3, s.ease - 0.2); s.due = now() + 10 * 60e3; }
        else { s.reps++; s.ivl = s.ivl < 1 ? (g === 2 ? 4 : 1) : Math.round(s.ivl * s.ease * (g === 2 ? 1.3 : 1)); if (g === 2) s.ease += 0.15; s.due = now() + s.ivl * DAY; }
        P.cards[c.id] = s; save(); show();
      });
    }
    show();
  }

  /* ---------- mixed practice: questions from every section reached, shuffled, a few at a time ---------- */
  function initMixed(root) {
    const all = $$(".q", root), reached = new Set(Object.keys(P.seen));
    D.questions.forEach(q => { if (P.q[q.id] && P.q[q.id].tries) reached.add(q.section); });
    const pool = all.filter(q => reached.has((D.questions.find(x => x.id === q.id) || {}).section));
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const pick = new Set(pool.slice(0, 8));
    all.forEach(q => { q.hidden = !pick.has(q); });
    pick.forEach(q => root.appendChild(q));
    $("#mixed-note").textContent = pool.length
      ? `${Math.min(8, pool.length)} questions, mixed from ${reached.size} section${reached.size === 1 ? "" : "s"} you have reached. Reload for a new mix. Each is checked exactly as in its chapter.`
      : "Read a section (or try one of its questions) and its questions will join the mix.";
  }

  /* ---------- reading aids: progress bar, where am I, phone contents button ---------- */
  function readingAids() {
    if (!document.body.classList.contains("chapter") || document.body.classList.contains("print-edition")) return;
    const bar = el("div", { class: "progress", "aria-hidden": "true" }); document.body.appendChild(bar);
    const toc = $(".toc"), links = toc ? $$("a", toc) : [], secs = $$(".sec");
    let ticking = false;
    const update = () => {
      ticking = false;
      const h = document.documentElement, max = h.scrollHeight - h.clientHeight;
      bar.style.width = (max > 0 ? Math.min(100, 100 * h.scrollTop / max) : 0) + "%";
      let cur = null; for (const s of secs) { if (s.getBoundingClientRect().top < 140) cur = s.id; }
      links.forEach(a => a.classList.toggle("here", a.getAttribute("href") === "#" + cur));
    };
    window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
    if (toc) {
      const fab = el("button", { class: "toc-fab", type: "button", "aria-label": "Contents of this chapter" }, "☰ Contents");
      fab.onclick = () => {
        const list = $("ol", toc).cloneNode(true);
        sheet('<h3>In this chapter</h3><nav class="toc-sheet"></nav>', b => {
          $(".toc-sheet", b).appendChild(list);
          $$("a", b).forEach(a => a.addEventListener("click", () => closeSheet()));
        });
      };
      document.body.appendChild(fab);
    }
  }

  /* ---------- seen sections, lost-me-here, menu ---------- */
  function trackSeen() {
    if (!("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting && e.intersectionRatio > 0) { const id = e.target.dataset.sec; if (!P.seen[id]) { P.seen[id] = now(); save(); } } }), { rootMargin: "0px 0px -70% 0px" });
    $$(".sec-lesson").forEach(s => io.observe(s));
  }
  document.addEventListener("click", e => {
    const b = e.target.closest(".lost"); if (!b) return;
    const sid = b.dataset.sec, title = (b.closest(".sec").querySelector("h2") || {}).textContent || sid;
    sheet(`<h3>Lost me here</h3><p>What stopped you in <b>${esc(title)}</b>? A word, a step, a jump. Your note stays on this device; export the notes from the ⋯ menu and give the file to the author.</p>
      <textarea class="ans" rows="4" aria-label="Your note"></textarea><p><button class="btn" type="button">Save note</button></p>`, body => {
      $("textarea", body).focus();
      $("button.btn", body).onclick = () => { const t = $("textarea", body).value.trim(); if (!t) return; P.lost.push({ book: D.book, page: location.pathname.split("/").pop(), section: sid, note: t, when: new Date().toISOString() }); save(); closeSheet(); b.textContent = "Saved ✓ (thank you)"; b.classList.add("saved"); };
    });
  });
  function menu() {
    const cur = localStorage.getItem("us:theme") || "auto";
    sheet(`<h3>Settings and progress</h3><div class="menu-grid">
      <div><b>Theme</b><div class="switch" role="group" aria-label="Theme">${["auto", "light", "dark"].map(t => `<button class="btn ghost" type="button" data-theme="${t}" aria-pressed="${t === cur}">${t[0].toUpperCase() + t.slice(1)}</button>`).join("")}</div></div>
      <div><b>Your progress</b> stays in this browser. Move it to another device with a file.<div class="switch" style="margin-top:6px"><button class="btn ghost" type="button" id="exp">Export progress</button><label class="btn ghost" style="margin:0">Import progress<input type="file" accept=".json,application/json" id="imp" hidden></label></div></div>
      <div><b>Lost-me-here notes:</b> ${P.lost.length}<div class="switch" style="margin-top:6px"><button class="btn ghost" type="button" id="lostx" ${P.lost.length ? "" : "disabled"}>Export notes for the author</button></div></div>
      <div><button class="btn ghost" type="button" id="reset">Reset progress for this book</button></div></div>`, body => {
      $$("[data-theme]", body).forEach(b => b.onclick = () => { setTheme(b.dataset.theme); $$("[data-theme]", body).forEach(x => x.setAttribute("aria-pressed", x === b)); });
      $("#exp", body).onclick = () => download(`understudy-progress-${D.book}.json`, JSON.stringify({ understudy: 1, book: D.book, progress: P }, null, 1));
      $("#imp", body).onchange = e => { const f = e.target.files[0]; if (!f) return; f.text().then(t => { try { const j = JSON.parse(t); if (j.book !== D.book) throw new Error("This file is for the book '" + j.book + "'."); P = j.progress; save(); location.reload(); } catch (err) { toast("Could not import: " + err.message); } }); };
      $("#lostx", body).onclick = () => download(`understudy-lost-notes-${D.book}.json`, JSON.stringify(P.lost, null, 1));
      $("#reset", body).onclick = () => { if (confirm("Erase all progress for this book on this device?")) { localStorage.removeItem(KEY); location.reload(); } };
    });
  }

  /* ---------- start ---------- */
  document.addEventListener("DOMContentLoaded", () => {
    wrapTables(); codeWrap(); trackSeen(); readingAids();
    // printing: every folded box opens, so nothing is lost on paper
    const openAll = () => $$("details").forEach(d => { if (!d.open) { d.dataset.wasClosed = "1"; d.open = true; } });
    window.addEventListener("beforeprint", openAll);
    window.addEventListener("afterprint", () => $$("details[data-was-closed]").forEach(d => { d.open = false; delete d.dataset.wasClosed; }));
    if (document.body.classList.contains("print-edition")) openAll();
    const mb = $("#menu-btn"); if (mb) mb.onclick = menu;
    $$(".q").forEach(initQ);
    $$("details.own").forEach(initOwn);
    if (typeof EXPLORE !== "undefined") $$("figure[data-explore]").forEach(fig => {
      try {
        const spec = EXPLORE.parse(fig.dataset.explore);
        const store = { get: k => (P.ex || {})[k], set: (k, v) => { P.ex = P.ex || {}; P.ex[k] = v; save(); } };
        EXPLORE.mount(fig, spec, store);
      } catch (e) { /* the static chart stays */ }
    });
    $$(".seq").forEach(initSeq);
    $$(".frames").forEach(initFrames);
    $$("[data-metro]").forEach(initMetro);
    $$(".widget").forEach(w => { const f = widgets[w.dataset.widget]; if (f) { w.innerHTML = ""; try { f(w, JSON.parse(w.dataset.cfg || "{}")); } catch (err) { w.innerHTML = "<p>This widget failed to start: " + esc(err.message) + "</p>"; } } });
    const r = $("#review"); if (r) initReview(r);
    const mx = $("#mixed"); if (mx) initMixed(mx);
    const gf = $("#gl-filter"); if (gf) gf.addEventListener("input", () => { const v = gf.value.toLowerCase(); $$(".glossary .defcard").forEach(c => c.hidden = v && !c.textContent.toLowerCase().includes(v)); });
    if (location.protocol.startsWith("http") && "serviceWorker" in navigator) navigator.serviceWorker.register(new URL("../sw.js", document.querySelector('script[src$="us.js"]').src)).catch(() => { });
  });
})();
