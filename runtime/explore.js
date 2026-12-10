/* ---- explore: "plug in your own values and check". One spec in a chapter's <!-- explore: --> marker becomes the
   book's static figure (us_explore.py runs this file in node) and, on the page, a live widget: sliders, outputs,
   the chart redrawn, a Check mode that marks the learner's own working, and numbers in the prose that follow ---- */
const EXPLORE = (() => {
  const U = typeof UXL !== 'undefined' ? UXL : require('./uxl.js');
  const P = typeof PLOT !== 'undefined' ? PLOT : require('./plot.js');
  const unq = s => s && s[0] === '"' ? s.slice(1, -1) : s;
  /** split on spaces, keeping "quoted parts" and [brackets] whole */
  function words(s) {
    const out = []; let cur = '', q = false, depth = 0;
    for (const c of s) {
      if (c === '"') q = !q;
      if (!q && (c === '[' || c === '(')) depth++;
      if (!q && (c === ']' || c === ')')) depth--;
      if (!q && !depth && /\s/.test(c)) { if (cur) out.push(cur); cur = ''; } else cur += c;
    }
    if (cur) out.push(cur);
    return out;
  }
  const kv = ws => { const o = {}, pos = []; for (const w of ws) { const m = /^([A-Za-z_]\w*)=(.*)$/.exec(w); if (m && !/^[=]/.test(m[2])) o[m[1]] = unq(m[2]); else pos.push(unq(w)); } return [o, pos]; };
  function splitTop(s, sep) { const out = []; let cur = '', q = false, d = 0; for (const c of s) { if (c === '"') q = !q; if (!q) { if ('[('.includes(c)) d++; if ('])'.includes(c)) d--; } if (c === sep && !q && !d) { out.push(cur); cur = ''; } else cur += c; } out.push(cur); return out.map(x => x.trim()).filter(Boolean); }
  /** The marker's text (everything between '<!--' and '-->') to a spec. */
  function parse(text) {
    const lines = text.replace(/^\s*explore:\s*/, '').split('\n');
    const [head] = kv(words(lines.shift()));
    const spec = { id: head.id, title: head.title || head.id, w: +head.w || 360, h: +head.h || 300, ins: [], lets: [], outs: [], plots: [], checks: [], axis: {} };
    for (const raw of lines) {
      const m = /^\s*(in|let|out|plot|check|axis|note):\s*(.*)$/.exec(raw);
      if (!m) continue;
      const [, k, rest] = m;
      if (k === 'in') for (const part of splitTop(rest, ';')) {
        const x = /^([A-Za-z_]\w*)\s*=\s*(\[[^\]]*\]|[^\s\["]+)\s*(?:\[([^\]]*\.\.[^\]]*)\])?\s*(?:"([^"]*)")?\s*$/.exec(part);
        if (!x) throw new Error(`explore ${spec.id}: cannot read the input "${part}"`);
        const def = U.calc(x[2]), inp = { name: x[1], def, label: x[4] || x[1] };
        if (Array.isArray(def)) inp.list = true;
        else {
          const r = x[3] ? /^\s*([^.]+(?:\.\d+)?)\s*\.\.\s*(\S+)(?:\s+step\s+(\S+))?\s*$/.exec(x[3]) : null;
          const a = Math.abs(def) || 1;
          inp.lo = r ? U.calc(r[1]) : (def > 0 ? 0 : def - 2 * a); inp.hi = r ? U.calc(r[2]) : (def > 0 ? 2 * a : def + 2 * a);
          inp.step = r && r[3] ? U.calc(r[3]) : niceStep((inp.hi - inp.lo) / 100);
        }
        spec.ins.push(inp);
      }
      if (k === 'let') for (const part of splitTop(rest, ';')) { const x = /^([A-Za-z_]\w*)\s*=\s*([\s\S]+)$/.exec(part); if (!x) throw new Error(`explore ${spec.id}: let needs name = expression, found "${part}"`); spec.lets.push({ name: x[1], expr: x[2].trim() }); }
      if (k === 'out') for (const part of splitTop(rest, ';')) {
        const x = /^([A-Za-z_]\w*)\s*(?:=\s*([^"]+?))?\s*(?:"([^"]*)")?\s*((?:\s*\w+=\S+)*)\s*$/.exec(part);
        if (!x) throw new Error(`explore ${spec.id}: cannot read the output "${part}"`);
        const [o] = kv(words(x[4] || ''));
        spec.outs.push({ name: x[1], expr: x[2] ? x[2].trim() : null, label: x[3] || x[1], fmt: o.fmt || '', unit: o.unit || '' });
      }
      if (k === 'plot') { const ws = words(rest), [o, pos] = kv(ws.slice(1)); spec.plots.push({ type: ws[0], args: pos, opt: o }); }
      if (k === 'check') for (const part of splitTop(rest, ';')) { const ws = words(part), [o, pos] = kv(ws.slice(1)); spec.checks.push({ name: ws[0], tol: o.tol !== undefined ? +o.tol : null, label: pos[0] || null }); }
      if (k === 'axis') { const [o] = kv(words(rest)); spec.axis = o; }
      if (k === 'note') spec.note = rest.trim();
    }
    if (!spec.id) throw new Error('an explore needs id=');
    return spec;
  }
  function niceStep(raw) { if (!(raw > 0)) return 1; const p = 10 ** Math.floor(Math.log10(raw)); return [1, 2, 5, 10].map(m => m * p).find(s => s >= raw); }
  /** Inputs (defaults, or the learner's) to every value. Errors are per line, never thrown. */
  function compute(spec, values = {}) {
    const env = {}, errors = [];
    for (const i of spec.ins) env[i.name] = values[i.name] !== undefined ? values[i.name] : i.def;
    for (const l of spec.lets) { try { env[l.name] = U.calc(l.expr, env); } catch (e) { errors.push(`${l.name}: ${e.message}`); } }
    for (const o of spec.outs) if (o.expr) { try { env[o.name] = U.calc(o.expr, env); } catch (e) { errors.push(`${o.name}: ${e.message}`); } }
    return { env, errors };
  }
  function show(o, v) {
    if (v === undefined) return '?';
    if (Array.isArray(v)) return '[' + v.map(x => Array.isArray(x) ? show({}, x) : U.fmtG(x, 4)).join(', ') + ']';
    const f = /^\.(\d+)f$/.exec(o.fmt || '');
    const s = f ? v.toFixed(+f[1]) : o.fmt === '%' ? (v * 100).toFixed(1) + '%' : U.fmtG(v, 4);
    return s + (o.unit ? ' ' + o.unit : '');
  }
  /** Range text "a..b" (each side an expression) to numbers. */
  const range = (s, env) => { if (!s) return null; const k = s.indexOf('..', s[0] === '-' ? 1 : 0); return [U.calc(s.slice(0, k), env), U.calc(s.slice(k + 2), env)]; };
  const list = (e, env) => { const v = U.calc(e, env); return Array.isArray(v) ? v : [v]; };
  /** The chart for these values. */
  function model(spec, env) {
    const layers = [], ax = spec.axis, xr = range(ax.x, env), yr = range(ax.y, env);
    for (const p of spec.plots) {
      const o = p.opt, a = p.args, cls = o.cls;
      if (p.type === 'curve') {
        const [lo, hi] = range(o.x || '-5..5', env), n = 240, pts = [], shade = [];
        for (let i = 0; i <= n; i++) {
          const x = lo + (hi - lo) * i / n; let y = NaN;
          try { y = U.calc(a[0], { ...env, x }); } catch (e) { /* a gap */ }
          pts.push([x, y]);
          if (o.shade) { let s = 0; try { s = U.calc(o.shade, { ...env, x }); } catch (e) { s = 0; } shade.push(s ? [x, y] : null); }
        }
        if (o.shade) { let run = []; for (const s of [...shade, null]) { if (s && Number.isFinite(s[1])) run.push(s); else if (run.length) { layers.push({ type: 'area', pts: run }); run = []; } } }
        layers.push({ type: 'curve', pts, cls: cls || 'blue', label: o.label });
        if (o.mark) { const mx = U.calc(o.mark, env); let my = NaN; try { my = U.calc(a[0], { ...env, x: mx }); } catch (e) { /* off the curve */ } layers.push({ type: 'mark', x: mx, y: my, label: o.marklabel || `${o.mark} = ${U.fmtG(mx, 4)}` }); }
      }
      if (p.type === 'scatter' || p.type === 'line') {
        const xs = list(a[0], env), ys = list(a[1], env), pts = xs.map((x, i) => [x, ys[i]]);
        if (p.type === 'line') layers.push({ type: 'curve', pts, cls: cls || 'k', label: o.label });
        else layers.push({ type: 'points', pts, cls, label: o.label });
        if (o.fit !== undefined || a.includes('fit')) {
          const b1 = U.calc('slope(x, y)', { x: xs, y: ys }), b0 = U.calc('intercept(x, y)', { x: xs, y: ys }), lo = Math.min(...xs), hi = Math.max(...xs), pad = (hi - lo) * 0.08;
          layers.push({ type: 'curve', pts: [[lo - pad, b0 + b1 * (lo - pad)], [hi + pad, b0 + b1 * (hi + pad)]], cls: 'red', label: o.fitlabel || `ŷ = ${U.fmtG(b0, 4)} + ${U.fmtG(b1, 4)}x` });
          if (a.includes('resid')) layers.push({ type: 'segs', segs: xs.map((x, i) => [x, ys[i], x, b0 + b1 * x]) });
        }
      }
      if (p.type === 'hist') {
        const v = list(a[0], env), k = +(o.bins || Math.ceil(Math.log2(v.length) + 1)), lo = o.from !== undefined ? +o.from : Math.min(...v), hi = o.to !== undefined ? +o.to : Math.max(...v), w = (hi - lo) / k || 1;
        const bins = Array.from({ length: k }, (_, i) => [lo + i * w, lo + (i + 1) * w, 0]);
        for (const x of v) bins[Math.min(k - 1, Math.max(0, Math.floor((x - lo) / w)))][2]++;
        layers.push({ type: 'bars', bins });
      }
      if (p.type === 'bar') {
        const v = list(a[0], env), first = o.start !== undefined ? +o.start : 1, labels = o.labels ? o.labels.split(',').map(s => s.trim()) : v.map((_, i) => String(i + first));
        layers.push({ type: 'bars', bins: v.map((h, i) => [i + 0.5, i + 1.5, h]), labels: v.length > 24 ? labels.map((l, i) => i % Math.ceil(v.length / 12) ? '' : l) : labels, hot: o.hot ? list(o.hot, env).map(i => i - first) : [] });
      }
      if (p.type === 'box') {
        const v = list(a[0], env), q1 = U.calc('quantile(v, 0.25)', { v }), q3 = U.calc('quantile(v, 0.75)', { v }), md = U.calc('median(v)', { v }), f = 1.5 * (q3 - q1);
        const inside = v.filter(x => x >= q1 - f && x <= q3 + f), out = v.filter(x => x < q1 - f || x > q3 + f);
        layers.push({ type: 'box', q: [Math.min(...inside), q1, md, q3, Math.max(...inside)], out });
      }
      if (p.type === 'vline') layers.push({ type: 'vline', x: U.calc(a[0], env), label: o.label ? o.label.replace(/\{(\w+)\}/g, (_, k) => show({}, env[k])) : undefined, cls });
      if (p.type === 'hline') layers.push({ type: 'hline', y: U.calc(a[0], env), label: o.label ? o.label.replace(/\{(\w+)\}/g, (_, k) => show({}, env[k])) : undefined, cls });
      if (p.type === 'region') {
        const [xa, xb] = range(o.x, env), [ya, yb] = range(o.y, env), n = 48, cells = [];
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
          const x = xa + (xb - xa) * (i + 0.5) / n, y = ya + (yb - ya) * (j + 0.5) / n; let s = 0;
          try { s = U.calc(a[0], { ...env, x, y }); } catch (e) { s = 0; }
          cells.push([xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n, ya + (yb - ya) * j / n, ya + (yb - ya) * (j + 1) / n, s > 0 ? 'reg1' : 'reg0']);
        }
        layers.unshift({ type: 'region', cells });
      }
      if (p.type === 'points2') { const xs = list(a[0], env), ys = list(a[1], env); layers.push({ type: 'points', pts: xs.map((x, i) => [x, ys[i]]), cls: 'red', label: o.label }); }
    }
    return { title: spec.title, x: { label: ax.xlabel || '', range: xr }, y: { label: ax.ylabel || '', range: yr, zero: ax.zero === 'yes' }, layers };
  }
  function svgFor(spec, env, theme, bare) {
    const ins = spec.ins.filter(i => !i.list).map(i => `${i.label} ${U.fmtG(env[i.name], 4)}`).join(', ');
    const m = model(spec, env);
    if (bare) m.title = '';   // the widget's own header already names it
    return P.svg(m, { w: spec.w, h: spec.h, id: spec.id, theme, desc: `${spec.title}${ins ? '. Inputs: ' + ins : ''}. ${spec.outs.map(o => `${o.label} = ${show(o, env[o.name])}`).join('; ')}.` });
  }
  /** Each step with the learner's numbers put in: name = expression = substituted = value. */
  function working(spec, env) {
    return [...spec.lets.map(l => ({ name: l.name, expr: l.expr })), ...spec.outs.filter(o => o.expr)].map(s => ({
      name: s.name, expr: s.expr, sub: (() => { try { return U.substitute(s.expr, env); } catch (e) { return s.expr; } })(),
      val: show(spec.outs.find(o => o.name === s.name) || {}, env[s.name]),
    }));
  }
  /** The caption a book prints under the static figure. */
  function caption(spec, env) {
    const ins = spec.ins.filter(i => !i.list).map(i => `${i.label} = ${U.fmtG(env[i.name], 4)}`);
    const outs = spec.outs.map(o => `${o.label} = ${show(o, env[o.name])}`);
    return `${spec.title}.${ins.length ? ' With ' + ins.join(', ') + ':' : ''} ${outs.join('; ')}.`;
  }
  /* ------------------------------------------------ the page widget (browser only) */
  function mount(fig, spec, store) {
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const box = document.createElement('section');
    box.className = 'explore'; box.setAttribute('aria-label', `Explore: ${spec.title}`);
    let vals = {}, predict = false;
    try { vals = (store && store.get(`ex:${spec.id}`)) || {}; } catch (e) { vals = {}; }
    const inHTML = spec.ins.map(i => i.list
      ? `<label class="ex-row ex-list"><span>${esc(i.label)}</span><input type="text" inputmode="decimal" data-n="${esc(i.name)}" value="${esc(i.def.join(', '))}" aria-label="${esc(i.label)}, a list of numbers"></label>`
      : `<label class="ex-row"><span>${esc(i.label)} <code>${esc(i.name)}</code></span><input type="range" data-n="${esc(i.name)}" min="${i.lo}" max="${i.hi}" step="${i.step}" value="${i.def}" aria-label="${esc(i.label)}"><input type="number" data-n="${esc(i.name)}" min="${i.lo}" max="${i.hi}" step="${i.step}" value="${i.def}" aria-label="${esc(i.label)}, exact"></label>`).join('');
    const checks = spec.checks.length ? spec.checks : [];
    box.innerHTML = `<header class="ex-head"><b>Explore</b> <span>${esc(spec.title)}</span></header>
      <div class="ex-grid"><div class="ex-in">${inHTML}<div class="ex-btns"><button class="btn flat" type="button" data-a="reset">Reset</button>${checks.length ? '<button class="btn flat" type="button" data-a="new">New values: you work it out</button>' : ''}</div></div>
      <div class="ex-plot" aria-live="polite"></div></div>
      <table class="ex-out"><tbody></tbody></table>
      ${checks.length ? `<div class="ex-check"><p class="ex-k">Check your own working: put in any values above, work the answer out on paper, then type it here.</p>${checks.map(c => { const o = spec.outs.find(x => x.name === c.name) || { label: c.name }; return `<label class="ex-row"><span>Your answer: ${esc(c.label || o.label)}</span><input type="text" inputmode="decimal" data-c="${esc(c.name)}"></label>`; }).join('')}<button class="btn" type="button" data-a="check">Check</button><div class="ex-verdict" role="status"></div><details class="ex-work"><summary>The working, with these numbers</summary><ol></ol></details></div>` : ''}
      <p class="ex-err" role="alert"></p>`;
    const plot = box.querySelector('.ex-plot'), out = box.querySelector('.ex-out tbody'), err = box.querySelector('.ex-err');
    function read() {
      const v = {};
      for (const inp of box.querySelectorAll('.ex-in input[type=number], .ex-in input[type=text]')) {
        const i = spec.ins.find(x => x.name === inp.dataset.n);
        if (i.list) { const xs = inp.value.split(/[,\s]+/).filter(Boolean).map(Number); if (xs.length && xs.every(Number.isFinite)) v[i.name] = xs; }
        else if (inp.value !== '' && Number.isFinite(+inp.value)) v[i.name] = +inp.value;
      }
      return v;
    }
    let last = null;
    function draw() {
      vals = read();
      const { env, errors } = compute(spec, vals);
      last = env;
      err.textContent = errors.length ? 'Cannot compute with these values: ' + errors.join('; ') : '';
      try { plot.innerHTML = svgFor(spec, env, document.documentElement.dataset.theme, true); } catch (e) { plot.textContent = ''; }
      out.innerHTML = spec.outs.map(o => `<tr><th scope="row">${esc(o.label)} <code>${esc(o.name)}</code></th><td>${predict && spec.checks.some(c => c.name === o.name) ? '?' : esc(show(o, env[o.name]))}</td></tr>`).join('');
      const work = box.querySelector('.ex-work ol');
      if (work) work.innerHTML = working(spec, env).map(w => `<li><code>${esc(w.name)} = ${esc(w.expr)}</code><br><code>= ${esc(w.sub)}</code> <b>= ${esc(w.val)}</b></li>`).join('');
      for (const s of document.querySelectorAll(`[data-x^="${CSS.escape(spec.id)}."]`)) { const n = s.dataset.x.slice(spec.id.length + 1), o = spec.outs.find(x => x.name === n) || {}; if (env[n] !== undefined) s.textContent = show(o, env[n]); }
      try { if (store) store.set(`ex:${spec.id}`, vals); } catch (e) { /* not kept */ }
    }
    box.addEventListener('input', e => {
      const t = e.target; if (!t.dataset.n) return;
      for (const twin of box.querySelectorAll(`.ex-in input[data-n="${CSS.escape(t.dataset.n)}"]`)) if (twin !== t) twin.value = t.value;
      draw();
    });
    box.addEventListener('click', e => {
      const a = e.target.closest('[data-a]'); if (!a) return;
      if (a.dataset.a === 'reset') { predict = false; for (const i of spec.ins) for (const inp of box.querySelectorAll(`.ex-in input[data-n="${CSS.escape(i.name)}"]`)) inp.value = i.list ? i.def.join(', ') : i.def; draw(); }
      if (a.dataset.a === 'new') {
        predict = true;
        for (const i of spec.ins) if (!i.list) { const k = Math.round((i.lo + Math.random() * (i.hi - i.lo)) / i.step) * i.step; for (const inp of box.querySelectorAll(`.ex-in input[data-n="${CSS.escape(i.name)}"]`)) inp.value = +k.toFixed(10); }
        box.querySelector('.ex-verdict').textContent = 'New values are in. Work the answer out, type it below, then press Check.';
        box.querySelector('.ex-work').open = false; draw();
      }
      if (a.dataset.a === 'check') {
        const res = spec.checks.map(c => {
          const inp = box.querySelector(`[data-c="${CSS.escape(c.name)}"]`), want = last[c.name], got = parseFloat(inp.value);
          const tol = c.tol !== null ? c.tol : Math.max(1e-9, Math.abs(want) * 0.01);
          const ok = Number.isFinite(got) && Math.abs(got - want) <= tol;
          inp.setAttribute('aria-invalid', ok ? 'false' : 'true');
          return { c, ok, want, got };
        });
        const o = r => spec.outs.find(x => x.name === r.c.name) || {};
        box.querySelector('.ex-verdict').innerHTML = res.map(r => r.ok ? `<span class="ok">Right: ${esc(o(r).label || r.c.name)} = ${esc(show(o(r), r.want))}.</span>` : `<span class="no">${Number.isFinite(r.got) ? 'Not yet' : 'No number yet'}: ${esc(o(r).label || r.c.name)} is ${esc(show(o(r), r.want))}. Open the working and find the first line that differs from yours.</span>`).join(' ');
        predict = false; draw();
        if (res.some(r => !r.ok)) box.querySelector('.ex-work').open = true;
      }
    });
    fig.classList.add('has-explore');
    fig.after(box);
    for (const [n, v] of Object.entries(vals)) for (const inp of box.querySelectorAll(`.ex-in input[data-n="${CSS.escape(n)}"]`)) inp.value = Array.isArray(v) ? v.join(', ') : v;
    draw();
    return box;
  }
  return { parse, compute, model, svgFor, working, caption, show, mount };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = EXPLORE;
