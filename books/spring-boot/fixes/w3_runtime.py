"""W3 runtime: number formatting shared with understudy/example.py, live re-solving of worked examples,
and practice questions that regenerate with fresh numbers. Edits runtime/us.js and the page shell."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
JS = ROOT / "runtime" / "us.js"
BUILD = ROOT / "understudy" / "build.py"

js_edits = [
("  function initQ(box) {\n    const spec = JSON.parse(box.dataset.q);",
r'''  /* ---------- W3: numbers computed in the page with the same language the book used ---------- */
  const SUPD = "⁰¹²³⁴⁵⁶⁷⁸⁹";
  function fmtNum(v) {            // must match understudy/example.py fmt()
    if (Array.isArray(v)) return "[" + v.map(fmtNum).join(", ") + "]";
    if (Math.abs(v - Math.round(v)) < 1e-9 && Math.abs(v) < 1e15) { const n = Math.round(v); return Math.abs(n) >= 10000 ? n.toLocaleString("en-US") : String(n); }
    return String(parseFloat(v.toFixed(4)));
  }
  const sup = s => s.replace(/[0-9]/g, d => SUPD[d]).replace(/-/g, "⁻");
  function applyEnv(root, env) {
    $$(".uv", root).forEach(s => { const t = fmtNum(env[s.dataset.v]); s.textContent = s.classList.contains("sup") ? sup(t) : t; });
    $$(".ux", root).forEach(s => { try { s.textContent = fmtNum(window.UXL.calc(s.dataset.x, env)); } catch (e) { s.textContent = "?"; } });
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
    if (spec.gen) setupGen(box, spec);'''),
('''    $(".askai", box).addEventListener("click", () => {''',
r'''    const nn = $(".newnums", box);
    if (nn) nn.addEventListener("click", () => { box._newEnv(); st.tries = 0; save(); refresh(); fb.className = "q-fb"; fb.innerHTML = ""; $(".ans", box).value = ""; $(".ans", box).focus(); });
    $(".askai", box).addEventListener("click", () => {'''),
('''  /* ---------- sequence animation: lanes, travelling messages, stepper ---------- */''',
r'''  /* a generated question: fresh numbers on request; answer, mistakes, hints and solution all recomputed */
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

  /* ---------- sequence animation: lanes, travelling messages, stepper ---------- */'''),
('''    $$(".q").forEach(initQ);''', '''    $$(".q").forEach(initQ);
    $$("details.own").forEach(initOwn);'''),
]
build_edits = [
('''{data_tag}<script src="{rel}../assets/us.js"></script>''', '''{data_tag}<script src="{rel}../assets/uxl.js"></script><script src="{rel}../assets/us.js"></script>'''),
]

for path, edits in ((JS, js_edits), (BUILD, build_edits)):
    s = path.read_text(encoding="utf-8")
    for old, new in edits:
        if s.count(old) != 1:
            raise SystemExit(f"{path.name}: {s.count(old)} matches for {old[:60]!r}")
        s = s.replace(old, new)
    path.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path.name}: {len(edits)} edits")
