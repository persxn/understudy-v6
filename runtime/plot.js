/* ---- plot: charts in the understudy look (2.5 px black strokes, offset shadows, #FFE600 for what matters), as an
   SVG string with no DOM, so the same code draws the book's static figure (node, at build time) and the live
   widget on the page. A model is axes plus layers of plain numbers; explore.js turns a spec into a model ---- */
const PLOT = (() => {
  const FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif";
  const MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace";
  const LIGHT = { bg: '#E6ECF0', box: '#FFFFFF', ink: '#000000', soft: '#3B4651', grid: '#CDD5DC', hot: '#FFE600', blue: '#1F4BFF', red: '#D92B2B', green: '#0A7A3B', fill: '#1F4BFF' };
  const DARK = { bg: '#000000', box: '#15181B', ink: '#FFFFFF', soft: '#B9C3CC', grid: '#3A424A', hot: '#FFE600', blue: '#7D9BFF', red: '#FF6464', green: '#4CD38A', fill: '#7D9BFF' };
  const css = (c, sel = 'svg.uxp ') => `${sel}.bg{fill:${c.bg}}${sel}.box{fill:${c.box};stroke:${c.ink};stroke-width:2.5}${sel}.sh{fill:${c.ink}}${sel}.ax{stroke:${c.ink};stroke-width:2;fill:none}` +
    `${sel}.gr{stroke:${c.grid};stroke-width:1}${sel}.ink{fill:${c.ink}}${sel}.soft{fill:${c.soft}}${sel}.k{stroke:${c.ink};fill:none;stroke-width:2.5;stroke-linejoin:round}` +
    `${sel}.blue{stroke:${c.blue};fill:none;stroke-width:3;stroke-linejoin:round}${sel}.red{stroke:${c.red};fill:none;stroke-width:3;stroke-linejoin:round}${sel}.green{stroke:${c.green};fill:none;stroke-width:3}` +
    `${sel}.dash{stroke:${c.ink};fill:none;stroke-width:2;stroke-dasharray:7 5}${sel}.hotf{fill:${c.hot};stroke:${c.ink};stroke-width:2}${sel}.area{fill:${c.hot};opacity:.85}` +
    `${sel}.barf{fill:${c.box};stroke:${c.ink};stroke-width:2}${sel}.pt{fill:${c.blue};stroke:${c.ink};stroke-width:1.5}${sel}.pt2{fill:${c.red};stroke:${c.ink};stroke-width:1.5}` +
    `${sel}.res{stroke:${c.red};stroke-width:1.5;stroke-dasharray:3 3}${sel}.reg0{fill:${c.blue};opacity:.13}${sel}.reg1{fill:${c.red};opacity:.13}${sel}.mk{fill:${c.hot};stroke:${c.ink};stroke-width:2.5}` +
    `${sel}.lab{fill:${c.box};stroke:${c.ink};stroke-width:1.5}`;
  // scoped under svg.uxp: an SVG put straight into a page (the widget, the lab) must not restyle the page around it
  const STYLE = `<style>${css(LIGHT)}svg.uxp .t{font-family:${FONT};font-size:16px;font-weight:700}svg.uxp .s{font-family:${FONT};font-size:14px;font-weight:600}svg.uxp .m{font-family:${MONO};font-size:13px}` +
    `@media (prefers-color-scheme:dark){${css(DARK, 'svg.uxp:not([data-theme="light"]) ')}}${css(DARK, 'svg.uxp[data-theme="dark"] ')}</style>`;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const r2 = v => Math.round(v * 100) / 100;
  function fmt(v) {
    if (!Number.isFinite(v)) return '';
    const a = Math.abs(v);
    if (a !== 0 && (a >= 1e5 || a < 1e-3)) return v.toExponential(1).replace('e+', 'e');
    return String(+v.toPrecision(4));
  }
  /** Round tick marks: about `count` of them, at 1, 2 or 5 times a power of ten. */
  function ticks(lo, hi, count = 6) {
    if (!(hi > lo)) { hi = lo + 1; lo -= 1; }
    const raw = (hi - lo) / count, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map(m => m * p).find(s => s >= raw) || 10 * p;
    const out = [];
    for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-9; v += step) out.push(Math.abs(v) < step * 1e-9 ? 0 : +v.toPrecision(12));
    return out;
  }
  /** The data's extent along one axis, padded, unless the spec fixed it. */
  function extent(vals, fixed, pad = 0.06, zero = false) {
    if (fixed && Number.isFinite(fixed[0]) && Number.isFinite(fixed[1])) return fixed;
    const v = vals.filter(Number.isFinite);
    if (!v.length) return [0, 1];
    let lo = Math.min(...v), hi = Math.max(...v);
    if (zero) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
    if (lo === hi) { lo -= 1; hi += 1; }
    const d = (hi - lo) * pad;
    return [zero && lo === 0 ? 0 : lo - d, hi + d];
  }
  /**
   * model = { title, x: {label, range}, y: {label, range, zero}, layers: [...] }; layer types:
   *  curve {pts, cls, label}   area {pts, base}   points {pts, cls, label}   segs {segs, cls}   bars {bins:[[x0,x1,h]], labels}
   *  vline {x, label}   hline {y, label}   mark {x, y, label}   region {cells:[[x0,x1,y0,y1,cls]]}   box {q:[min,q1,med,q3,max], out:[...], y}
   */
  function svg(model, opt = {}) {
    const W = opt.w || 640, H = opt.h || 380, title = model.title || '';
    const keyW = model.layers.filter(l => l.label && (l.type === 'curve' || l.type === 'points')).reduce((w, l) => w + String(l.label).length * 7.2 + 34, 0);
    const keyRow = title && 64 + String(title).length * 8.8 + keyW > W - 22 ? 1 : 0;   // a long title: the key moves to its own row
    const L = 64, R = 22, T = (title || model.layers.some(l => l.label) ? 58 : 26) + keyRow * 22, B = 54, pw = W - L - R - 8, ph = H - T - B - 8;
    const xs = [], ys = [];
    for (const l of model.layers) {
      if (l.pts) for (const [x, y] of l.pts) { xs.push(x); ys.push(y); }
      if (l.segs) for (const s of l.segs) { xs.push(s[0], s[2]); ys.push(s[1], s[3]); }
      if (l.bins) for (const [a, b, h] of l.bins) { xs.push(a, b); ys.push(0, h); }
      if (l.type === 'vline') xs.push(l.x);
      if (l.type === 'hline') ys.push(l.y);
      if (l.type === 'mark') { xs.push(l.x); ys.push(l.y); }
      if (l.type === 'box') { xs.push(...l.q, ...(l.out || [])); ys.push(-1, 1); }
      if (l.cells) for (const c of l.cells) { xs.push(c[0], c[1]); ys.push(c[2], c[3]); }
    }
    const boxOnly = model.layers.length && model.layers.every(l => l.type === 'box');
    const anyBars = model.layers.some(l => l.type === 'bars' || l.type === 'area');
    const [x0, x1] = extent(xs, model.x && model.x.range, model.layers.some(l => l.type === 'curve' || l.type === 'area') ? 0 : 0.06);
    const [y0, y1] = boxOnly ? [-1.6, 1.6] : extent(ys, model.y && model.y.range, 0.08, anyBars || (model.y && model.y.zero));
    const sx = x => L + 4 + (x - x0) / (x1 - x0) * pw, sy = y => T + 4 + ph - (y - y0) / (y1 - y0) * ph;
    const clipY = y => Math.max(T + 4, Math.min(T + 4 + ph, y));
    const path = pts => pts.filter(([x, y]) => Number.isFinite(x) && Number.isFinite(y)).map(([x, y], i) => `${i ? 'L' : 'M'}${r2(sx(x))} ${r2(clipY(sy(y)))}`).join('');
    let g = '';
    const xt = ticks(x0, x1, Math.max(3, Math.round(pw / 90))), yt = boxOnly ? [] : ticks(y0, y1, Math.max(3, Math.round(ph / 60)));
    for (const v of xt) g += `<path class="gr" d="M${r2(sx(v))} ${T + 4}V${T + 4 + ph}"/>`;
    for (const v of yt) g += `<path class="gr" d="M${L + 4} ${r2(sy(v))}H${L + 4 + pw}"/>`;
    let body = '', legend = [];
    for (const l of model.layers) {
      const cls = l.cls || 'blue';
      if (l.type === 'region') for (const [a, b, c, d, k] of l.cells) body += `<rect class="${k}" shape-rendering="crispEdges" x="${r2(sx(a))}" y="${r2(sy(d))}" width="${r2(sx(b) - sx(a) + 1.5)}" height="${r2(sy(c) - sy(d) + 1.5)}"/>`;
      if (l.type === 'area' && l.pts.length) { const base = l.base || 0; body += `<path class="area" d="${path(l.pts)}L${r2(sx(l.pts[l.pts.length - 1][0]))} ${r2(sy(base))}L${r2(sx(l.pts[0][0]))} ${r2(sy(base))}Z"/>`; }
      if (l.type === 'bars') l.bins.forEach(([a, b, h], i) => {
        body += `<rect class="${l.hot && l.hot.includes(i) ? 'hotf' : 'barf'}" x="${r2(sx(a) + 1)}" y="${r2(sy(h))}" width="${r2(Math.max(1, sx(b) - sx(a) - 2))}" height="${r2(sy(0) - sy(h))}"/>`;
        if (l.labels && l.labels[i] !== undefined) body += `<text class="s ink" x="${r2((sx(a) + sx(b)) / 2)}" y="${r2(T + ph + 26)}" text-anchor="middle">${esc(l.labels[i])}</text>`;
      });
      if (l.type === 'box') {
        const [mn, q1, md, q3, mx] = l.q, cy = sy(0), hh = Math.min(40, ph / 4);
        body += `<path class="k" d="M${r2(sx(mn))} ${r2(cy)}H${r2(sx(q1))}M${r2(sx(q3))} ${r2(cy)}H${r2(sx(mx))}M${r2(sx(mn))} ${r2(cy - hh / 2)}V${r2(cy + hh / 2)}M${r2(sx(mx))} ${r2(cy - hh / 2)}V${r2(cy + hh / 2)}"/>`;
        body += `<rect class="sh" x="${r2(sx(q1) + 4)}" y="${r2(cy - hh + 4)}" width="${r2(sx(q3) - sx(q1))}" height="${r2(2 * hh)}"/><rect class="hotf" x="${r2(sx(q1))}" y="${r2(cy - hh)}" width="${r2(sx(q3) - sx(q1))}" height="${r2(2 * hh)}"/>`;
        body += `<path class="k" d="M${r2(sx(md))} ${r2(cy - hh)}V${r2(cy + hh)}" style="stroke-width:4"/>`;
        for (const o of l.out || []) body += `<circle class="pt2" cx="${r2(sx(o))}" cy="${r2(cy)}" r="5"/>`;
        [['min', mn], ['Q1', q1], ['median', md], ['Q3', q3], ['max', mx]].forEach(([n, v], i) => { body += `<text class="m soft" x="${r2(sx(v))}" y="${r2(cy + hh + 18 + (i % 2) * 14)}" text-anchor="middle">${n} ${esc(fmt(v))}</text>`; });
      }
      if (l.type === 'segs') for (const [a, b, c, d] of l.segs) body += `<path class="${l.cls || 'res'}" d="M${r2(sx(a))} ${r2(sy(b))}L${r2(sx(c))} ${r2(sy(d))}"/>`;
      if (l.type === 'curve') { body += `<path class="${cls}" d="${path(l.pts)}"/>`; if (l.label) legend.push([cls, l.label, 'line']); }
      if (l.type === 'points') { for (const [x, y] of l.pts) if (Number.isFinite(x) && Number.isFinite(y)) body += `<circle class="${l.cls === 'red' ? 'pt2' : 'pt'}" cx="${r2(sx(x))}" cy="${r2(sy(y))}" r="5.5"/>`; if (l.label) legend.push([l.cls === 'red' ? 'pt2' : 'pt', l.label, 'dot']); }
      if (l.type === 'vline' && Number.isFinite(l.x) && l.x >= x0 && l.x <= x1) { body += `<path class="${l.cls || 'dash'}" d="M${r2(sx(l.x))} ${T + 4}V${T + 4 + ph}"/>`; if (l.label) body += tag(sx(l.x), T + 14, l.label); }
      if (l.type === 'hline' && Number.isFinite(l.y) && l.y >= y0 && l.y <= y1) { body += `<path class="${l.cls || 'dash'}" d="M${L + 4} ${r2(sy(l.y))}H${L + 4 + pw}"/>`; if (l.label) body += tag(L + 4 + pw - 70, sy(l.y) - 14, l.label); }
      if (l.type === 'mark' && Number.isFinite(l.x) && Number.isFinite(l.y)) { body += `<circle class="mk" cx="${r2(sx(l.x))}" cy="${r2(clipY(sy(l.y)))}" r="7"/>`; if (l.label) body += tag(sx(l.x), clipY(sy(l.y)) - 24, l.label); }
    }
    function tag(x, y, text) {
      const w = String(text).length * 7.4 + 14, xx = Math.max(L + 6, Math.min(L + 4 + pw - w, x - w / 2));
      return `<rect class="lab" x="${r2(xx)}" y="${r2(y - 11)}" width="${r2(w)}" height="20"/><text class="m ink" x="${r2(xx + w / 2)}" y="${r2(y + 3)}" text-anchor="middle">${esc(text)}</text>`;
    }
    let axes = `<path class="ax" d="M${L + 4} ${T + 4}V${T + 4 + ph}H${L + 4 + pw}"/>`;
    if (!model.layers.some(l => l.type === 'bars' && l.labels)) for (const v of xt) axes += `<text class="m ink" x="${r2(sx(v))}" y="${T + ph + 24}" text-anchor="middle">${esc(fmt(v))}</text>`;
    for (const v of yt) axes += `<text class="m ink" x="${L - 2}" y="${r2(sy(v) + 4)}" text-anchor="end">${esc(fmt(v))}</text>`;
    if (model.x && model.x.label) axes += `<text class="s ink" x="${L + 4 + pw / 2}" y="${H - 14}" text-anchor="middle">${esc(model.x.label)}</text>`;
    if (model.y && model.y.label && !boxOnly) axes += `<text class="s ink" transform="translate(18 ${T + 4 + ph / 2}) rotate(-90)" text-anchor="middle">${esc(model.y.label)}</text>`;
    let leg = '', lx = W - R;   // the key sits in the title row, right-aligned, never over the data
    for (const [cls, text] of [...legend].reverse()) {
      const w = String(text).length * 7.2 + 34; lx -= w; const y = keyRow ? 58 : title ? 34 : 16;
      leg += cls.startsWith('pt') ? `<circle class="${cls}" cx="${r2(lx + 10)}" cy="${y - 4}" r="5"/>` : `<path class="${cls}" d="M${r2(lx)} ${y - 4}h20"/>`;
      leg += `<text class="s ink" x="${r2(lx + 26)}" y="${y}">${esc(text)}</text>`;
    }
    const id = esc(opt.id || 'plot'), desc = esc(opt.desc || title);
    return `<svg class="uxp" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="${id}-t ${id}-d"${opt.theme ? ` data-theme="${opt.theme}"` : ''}>` +
      `<title id="${id}-t">${esc(title || 'Chart')}</title><desc id="${id}-d">${desc}</desc>${STYLE}<rect class="bg" x="0" y="0" width="${W}" height="${H}"/>` +
      (title ? `<text class="t ink" x="${L}" y="34">${esc(title)}</text>` : '') +
      `<rect class="sh" x="${L + 8}" y="${T + 8}" width="${pw}" height="${ph}"/><rect class="box" x="${L + 4}" y="${T + 4}" width="${pw}" height="${ph}"/>` +
      `<svg x="${L + 4}" y="${T + 4}" width="${pw}" height="${ph}" viewBox="${L + 4} ${T + 4} ${pw} ${ph}" overflow="hidden">${g}${body}</svg>${axes}${leg}</svg>`;
  }
  return { svg, ticks, fmt };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = PLOT;
