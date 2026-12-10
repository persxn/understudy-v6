/* ---- uxl: the small, safe math language of explores, plots and formula cards. A line-for-line twin of
   scripts/engines/uxl.py (same algorithms, same order), so the page and the printed book agree; tests/uxl proves it ---- */
const UXL = (() => {
  class UxlError extends Error {}
  const fail = m => { throw new UxlError(m); };
  const OPS = ['||', '&&', '==', '!=', '<=', '>=', '<', '>', '+', '-', '*', '/', '%', '^', '!', '(', ')', '[', ']', ',', '?', ':'];
  const isDigit = c => c >= '0' && c <= '9', isAlpha = c => /[A-Za-z_]/.test(c), isAlnum = c => /[A-Za-z0-9_]/.test(c);
  function lex(src) {
    const toks = []; let i = 0; const n = src.length;
    while (i < n) {
      const c = src[i];
      if (/\s/.test(c)) { i++; continue; }
      if (isDigit(c) || (c === '.' && i + 1 < n && isDigit(src[i + 1]))) {
        let j = i; while (j < n && (isDigit(src[j]) || src[j] === '.')) j++;
        if (j < n && 'eE'.includes(src[j]) && j + 1 < n && (isDigit(src[j + 1]) || ('+-'.includes(src[j + 1]) && j + 2 < n && isDigit(src[j + 2])))) { j += 2; while (j < n && isDigit(src[j])) j++; }
        toks.push(['num', parseFloat(src.slice(i, j))]); i = j; continue;
      }
      if (isAlpha(c)) { let j = i; while (j < n && isAlnum(src[j])) j++; toks.push(['name', src.slice(i, j)]); i = j; continue; }
      const op = OPS.find(o => src.startsWith(o, i));
      if (!op) fail(`unexpected '${c}' at ${i + 1}`);
      toks.push(['op', op]); i += op.length;
    }
    toks.push(['end', null]); return toks;
  }
  const BIN = [['||'], ['&&'], ['==', '!='], ['<', '<=', '>', '>='], ['+', '-'], ['*', '/', '%']];
  function parse(src) {
    const toks = lex(src); let pos = 0;
    const peek = () => toks[pos], is = (k, v) => toks[pos][0] === k && toks[pos][1] === v;
    const take = (kind, val) => { const t = toks[pos]; if ((kind && t[0] !== kind) || (val !== undefined && t[1] !== val)) fail(`expected ${val || kind}, found ${t[1] !== null ? t[1] : 'the end'}`); pos++; return t; };
    const ternary = () => { const c = binary(0); if (is('op', '?')) { take(); const a = ternary(); take('op', ':'); return ['if', c, a, ternary()]; } return c; };
    const binary = level => { if (level === BIN.length) return unary(); let left = binary(level + 1);
      while (peek()[0] === 'op' && BIN[level].includes(peek()[1])) { const op = take()[1]; left = ['bin', op, left, binary(level + 1)]; } return left; };
    const unary = () => { if (is('op', '-')) { take(); return ['neg', unary()]; } if (is('op', '!')) { take(); return ['not', unary()]; } return power(); };
    const power = () => { const base = postfix(); if (is('op', '^')) { take(); return ['bin', '^', base, unary()]; } return base; };
    const postfix = () => { let node = atom(); while (is('op', '[')) { take(); const idx = ternary(); take('op', ']'); node = ['index', node, idx]; } return node; };
    const list = close => { const items = []; if (!is('op', close)) { items.push(ternary()); while (is('op', ',')) { take(); items.push(ternary()); } } take('op', close); return items; };
    function atom() {
      const t = take();
      if (t[0] === 'num') return ['num', t[1]];
      if (t[0] === 'name') { if (is('op', '(')) { take(); return ['call', t[1], list(')')]; } return ['var', t[1]]; }
      if (t[0] === 'op' && t[1] === '(') { const e = ternary(); take('op', ')'); return e; }
      if (t[0] === 'op' && t[1] === '[') return ['list', list(']')];
      fail(`unexpected ${t[1] !== null ? t[1] : 'end of expression'}`);
    }
    const tree = ternary();
    if (peek()[0] !== 'end') fail(`unexpected ${peek()[1]} after the expression`);
    return tree;
  }

  /* special functions */
  const LANCZOS = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
  function gammaln(x) {
    if (x < 0.5) return Math.log(Math.PI / Math.abs(Math.sin(Math.PI * x))) - gammaln(1 - x);
    x -= 1; let a = LANCZOS[0]; const t = x + 7.5;
    for (let i = 1; i < 9; i++) a += LANCZOS[i] / (x + i);
    return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
  }
  const tiny = v => Math.abs(v) < 1e-300 ? 1e-300 : v;
  function gammainc(a, x) {
    if (x <= 0) return 0;
    if (x < a + 1) { let s = 1 / a, term = s, ap = a;
      for (let k = 0; k < 500; k++) { ap += 1; term *= x / ap; s += term; if (Math.abs(term) < Math.abs(s) * 1e-16) break; }
      return s * Math.exp(-x + a * Math.log(x) - gammaln(a)); }
    let b = x + 1 - a, c = 1e300, d = 1 / b, h = d;
    for (let i = 1; i < 500; i++) { const an = -i * (i - a); b += 2; d = tiny(an * d + b); c = tiny(b + an / c); d = 1 / d; const de = d * c; h *= de; if (Math.abs(de - 1) < 1e-16) break; }
    return 1 - Math.exp(-x + a * Math.log(x) - gammaln(a)) * h;
  }
  function betacf(a, b, x) {
    const qab = a + b, qap = a + 1, qam = a - 1; let c = 1, d = 1 / tiny(1 - qab * x / qap), h = d;
    for (let m = 1; m < 500; m++) {
      const m2 = 2 * m; let aa = m * (b - m) * x / ((qam + m2) * (a + m2));
      d = 1 / tiny(1 + aa * d); c = tiny(1 + aa / c); h *= d * c;
      aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
      d = 1 / tiny(1 + aa * d); c = tiny(1 + aa / c); const de = d * c; h *= de;
      if (Math.abs(de - 1) < 1e-16) break;
    }
    return h;
  }
  function betainc(a, b, x) {
    if (x <= 0) return 0; if (x >= 1) return 1;
    const bt = Math.exp(gammaln(a + b) - gammaln(a) - gammaln(b) + a * Math.log(x) + b * Math.log(1 - x));
    return x < (a + 1) / (a + b + 2) ? bt * betacf(a, b, x) / a : 1 - bt * betacf(b, a, 1 - x) / b;
  }
  const erf = x => { const p = gammainc(0.5, x * x); return x >= 0 ? p : -p; };
  const normal_cdf = (x, mu = 0, sd = 1) => 0.5 * (1 + erf((x - mu) / sd / Math.SQRT2));
  const normal_pdf = (x, mu = 0, sd = 1) => { const z = (x - mu) / sd; return Math.exp(-0.5 * z * z) / (sd * Math.sqrt(2 * Math.PI)); };
  function invert(cdf, p, lo, hi) {
    if (!(p > 0 && p < 1)) fail('a probability must be strictly between 0 and 1');
    while (cdf(lo) > p) lo = lo < 0 ? lo * 2 : lo - 1;
    while (cdf(hi) < p) hi = hi > 0 ? hi * 2 : hi + 1;
    for (let k = 0; k < 200; k++) { const mid = (lo + hi) / 2; if (cdf(mid) < p) lo = mid; else hi = mid; if (hi - lo < 1e-13 * Math.max(1, Math.abs(mid))) break; }
    return (lo + hi) / 2;
  }
  const t_cdf = (t, df) => { const tail = 0.5 * betainc(df / 2, 0.5, df / (df + t * t)); return t >= 0 ? 1 - tail : tail; };
  const t_pdf = (t, df) => Math.exp(gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * Math.log(df * Math.PI) - (df + 1) / 2 * Math.log(1 + t * t / df));
  const chi2_cdf = (x, k) => x > 0 ? gammainc(k / 2, x / 2) : 0;
  const chi2_pdf = (x, k) => x <= 0 ? 0 : Math.exp((k / 2 - 1) * Math.log(x) - x / 2 - (k / 2) * Math.log(2) - gammaln(k / 2));
  const f_cdf = (x, d1, d2) => x > 0 ? betainc(d1 / 2, d2 / 2, d1 * x / (d1 * x + d2)) : 0;
  const f_pdf = (x, d1, d2) => x <= 0 ? 0 : Math.exp(0.5 * (d1 * Math.log(d1 * x) + d2 * Math.log(d2) - (d1 + d2) * Math.log(d1 * x + d2)) - Math.log(x) - (gammaln(d1 / 2) + gammaln(d2 / 2) - gammaln((d1 + d2) / 2)));
  const choose = (n, k) => (k < 0 || k > n) ? 0 : Math.round(Math.exp(gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)));
  const binom_pmf = (k, n, p) => choose(n, k) * p ** k * (1 - p) ** (n - k);
  const poisson_pmf = (k, l) => l > 0 ? Math.exp(k * Math.log(l) - l - gammaln(k + 1)) : (k === 0 ? 1 : 0);

  /* vectors and matrices */
  const isvec = v => Array.isArray(v), ismat = v => Array.isArray(v) && v.length > 0 && Array.isArray(v[0]);
  const vec = (v, name = 'value') => { if (!isvec(v) || ismat(v)) fail(`${name} must be a list of numbers`); return v; };
  const mat = (m, name = 'value') => { if (!ismat(m)) fail(`${name} must be a matrix, a list of rows`); return m; };
  const sum = v => vec(v).reduce((a, b) => a + b, 0);
  const mean = v => sum(vec(v)) / v.length;
  const sorted = v => [...vec(v)].sort((a, b) => a - b);
  function variance(v) { vec(v); if (v.length < 2) fail('a sample variance needs at least two values'); const m = mean(v); return v.reduce((s, x) => s + (x - m) ** 2, 0) / (v.length - 1); }
  const pvar = v => { const m = mean(v); return v.reduce((s, x) => s + (x - m) ** 2, 0) / v.length; };
  function quantile(v, p) { const s = sorted(v), h = (s.length - 1) * p, lo = Math.floor(h); return lo + 1 >= s.length ? s[lo] : s[lo] + (h - lo) * (s[lo + 1] - s[lo]); }
  function mode(v) { let best = null, count = 0; for (const x of sorted(v)) { const c = v.filter(y => y === x).length; if (c > count) { best = x; count = c; } } return best; }
  function cov(x, y) { vec(x); vec(y); if (x.length !== y.length) fail('cov needs two lists of the same length'); const mx = mean(x), my = mean(y); let s = 0; for (let i = 0; i < x.length; i++) s += (x[i] - mx) * (y[i] - my); return s / (x.length - 1); }
  const corr = (x, y) => cov(x, y) / Math.sqrt(variance(x) * variance(y));
  const slope = (x, y) => cov(x, y) / variance(x), intercept = (x, y) => mean(y) - slope(x, y) * mean(x);
  const transpose = m => { mat(m); return m[0].map((_, j) => m.map(r => r[j])); };
  function matmul(a, b) { mat(a); mat(b); if (a[0].length !== b.length) fail('matmul: the columns of the first must equal the rows of the second');
    return a.map(r => b[0].map((_, j) => { let s = 0; for (let k = 0; k < b.length; k++) s += r[k] * b[k][j]; return s; })); }
  function gauss(a, b) {
    const n = a.length; if (a.some(r => r.length !== n)) fail('the matrix must be square');
    a = a.map(r => [...r]); b = b.map(r => [...r]); let det = 1;
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(a[r][c]) > Math.abs(a[p][c])) p = r;
      if (Math.abs(a[p][c]) < 1e-14) fail('the matrix is singular');
      if (p !== c) { [a[c], a[p]] = [a[p], a[c]]; [b[c], b[p]] = [b[p], b[c]]; det = -det; }
      det *= a[c][c]; const piv = a[c][c]; a[c] = a[c].map(x => x / piv); b[c] = b[c].map(x => x / piv);
      for (let r = 0; r < n; r++) if (r !== c && a[r][c] !== 0) { const f = a[r][c]; a[r] = a[r].map((x, i) => x - f * a[c][i]); b[r] = b[r].map((x, i) => x - f * b[c][i]); }
    }
    return [b, det];
  }
  const inv = m => { mat(m); return gauss(m, m.map((_, i) => m.map((_, j) => i === j ? 1 : 0)))[0]; };
  const det = m => { mat(m); try { return gauss(m, m.map(() => [0]))[1]; } catch (e) { if (/singular/.test(e.message)) return 0; throw e; } };
  const solve = (m, v) => gauss(mat(m), vec(v).map(x => [x]))[0].map(r => r[0]);
  function eig2(m) { mat(m); const [[a, b], [c, d]] = m, tr = a + d, dt = a * d - b * c, disc = tr * tr / 4 - dt; if (disc < 0) fail('the eigenvalues are complex'); const r = Math.sqrt(disc); return [tr / 2 + r, tr / 2 - r]; }
  const countsCheck = v => { vec(v); if (v.some(x => x < 0) || sum(v) === 0) fail('class counts must be non-negative and not all zero'); return v; };
  const gini = v => { countsCheck(v); const n = sum(v); return 1 - v.reduce((s, x) => s + (x / n) ** 2, 0); };
  const entropy = v => { countsCheck(v); const n = sum(v); return -v.reduce((s, x) => x > 0 ? s + (x / n) * Math.log2(x / n) : s, 0); };
  function seq(a, b, step = 1) { if (step === 0 || (b - a) / step > 100000) fail('seq: too many values'); const out = [];
    for (let k = 0; (step > 0 && a + k * step <= b + 1e-12) || (step < 0 && a + k * step >= b - 1e-12); k++) out.push(a + k * step); return out; }
  const round = (x, d = 0) => { const f = 10 ** d; return Math.floor(Math.abs(x) * f + 0.5) / f * (x >= 0 ? 1 : -1); };
  const cap = (n, top, what) => { if (n > top) fail(`${what} is limited to ${top} (got ${fmtG(n)})`); return n; };
  const cond = v => { if (isvec(v)) fail('a condition must be one number, not a list'); return v !== 0; };
  const fact = n => { if (n < 0 || n !== Math.trunc(n)) fail('fact needs a whole number'); cap(n, 170, 'fact(n)'); let r = 1; for (let i = 2; i <= n; i++) r *= i; return r; };
  const num = (x, name) => { if (isvec(x)) fail(`${name} needs numbers, not a list`); return x; };
  const range = (lo, hi, f) => { let s = 0; for (let i = 0; i <= Math.trunc(lo); i++) s += f(i); return s; };

  const SCALAR = {
    sqrt: [Math.sqrt, 1], exp: [Math.exp, 1], log: [Math.log, 1], log2: [Math.log2, 1], log10: [Math.log10, 1], abs: [Math.abs, 1],
    floor: [Math.floor, 1], ceil: [Math.ceil, 1], round: [round, [1, 2]], sin: [Math.sin, 1], cos: [Math.cos, 1], tan: [Math.tan, 1], atan: [Math.atan, 1],
    fact: [fact, 1], choose: [choose, 2], gammaln: [gammaln, 1], erf: [erf, 1],
    sigmoid: [z => 1 / (1 + Math.exp(-z)), 1], relu: [z => Math.max(0, z), 1],
    normal_pdf: [normal_pdf, [1, 3]], normal_cdf: [normal_cdf, [1, 3]], normal_inv: [(p, mu = 0, sd = 1) => mu + sd * invert(normal_cdf, p, -10, 10), [1, 3]],
    t_pdf: [t_pdf, 2], t_cdf: [t_cdf, 2], t_inv: [(p, df) => invert(t => t_cdf(t, df), p, -50, 50), 2],
    chi2_pdf: [chi2_pdf, 2], chi2_cdf: [chi2_cdf, 2], chi2_inv: [(p, k) => invert(x => chi2_cdf(x, k), p, 0, 100), 2],
    f_pdf: [f_pdf, 3], f_cdf: [f_cdf, 3], f_inv: [(p, a, b) => invert(x => f_cdf(x, a, b), p, 0, 50), 3],
    binom_pmf: [binom_pmf, 3], binom_cdf: [(k, n, p) => range(cap(k, 100000, 'binom_cdf k'), 0, i => binom_pmf(i, n, p)), 3],
    poisson_pmf: [poisson_pmf, 2], poisson_cdf: [(k, l) => range(cap(k, 100000, 'poisson_cdf k'), 0, i => poisson_pmf(i, l)), 2],
    exp_pdf: [(x, l) => x >= 0 ? l * Math.exp(-l * x) : 0, 2], exp_cdf: [(x, l) => x >= 0 ? 1 - Math.exp(-l * x) : 0, 2],
    betainc: [betainc, 3], gammainc: [gammainc, 2],
  };
  const LISTFN = {
    sum: [sum, 1], mean: [mean, 1], median: [v => quantile(v, 0.5), 1], mode: [mode, 1], var: [variance, 1], sd: [v => Math.sqrt(variance(v)), 1],
    pvar: [pvar, 1], psd: [v => Math.sqrt(pvar(v)), 1], quantile: [quantile, 2], iqr: [v => quantile(v, 0.75) - quantile(v, 0.25), 1],
    len: [v => v.length, 1], sort: [sorted, 1], cumsum: [v => { let s = 0; return vec(v).map(x => (s += x)); }, 1],
    cov: [cov, 2], corr: [corr, 2], slope: [slope, 2], intercept: [intercept, 2], r2: [(x, y) => corr(x, y) ** 2, 2],
    dot: [(a, b) => { vec(a); vec(b); let s = 0; for (let i = 0; i < Math.min(a.length, b.length); i++) s += a[i] * b[i]; return s; }, 2],
    transpose: [transpose, 1], matmul: [matmul, 2], inv: [inv, 1], det: [det, 1], solve: [solve, 2], eig2: [eig2, 1], gini: [gini, 1], entropy: [entropy, 1],
    seq: [seq, [2, 3]], zscore: [v => { const m = mean(v), s = Math.sqrt(variance(v)); return v.map(x => (x - m) / s); }, 1],
    min: [null, [1, 99]], max: [null, [1, 99]], if: [null, 3], eye: [n => Array.from({ length: cap(n, 200, 'eye(n)') }, (_, i) => Array.from({ length: n }, (_, j) => i === j ? 1 : 0)), 1],
  };
  const CONST = { pi: Math.PI, e: Math.E };
  function broadcast(op, a, b) {
    if (isvec(a) || isvec(b)) {
      if (ismat(a) || ismat(b)) fail(`'${op}' works element by element on numbers and lists; use matmul for matrices`);
      if (isvec(a) && isvec(b)) { if (a.length !== b.length) fail(`'${op}' needs two lists of the same length`); return a.map((x, i) => broadcast(op, x, b[i])); }
      return isvec(a) ? a.map(x => broadcast(op, x, b)) : b.map(y => broadcast(op, a, y));
    }
    switch (op) {
      case '+': return a + b; case '-': return a - b; case '*': return a * b;
      case '/': if (b === 0) fail('division by zero'); return a / b;
      case '%': return a % b;
      case '^': { const r = a ** b; if (Number.isNaN(r)) fail('a negative number to a fractional power'); if (!Number.isFinite(r)) fail('a power is out of range'); return r; }
      case '<': return +(a < b); case '<=': return +(a <= b); case '>': return +(a > b); case '>=': return +(a >= b);
      case '==': return +(a === b); case '!=': return +(a !== b); case '&&': return +(!!a && !!b); case '||': return +(!!a || !!b);
    }
  }
  function evaluate(t, env) {
    switch (t[0]) {
      case 'num': return t[1];
      case 'var': if (Object.prototype.hasOwnProperty.call(env, t[1])) return env[t[1]]; if (t[1] in CONST) return CONST[t[1]]; fail(`'${t[1]}' is not defined`);
      case 'list': return t[1].map(x => evaluate(x, env));
      case 'neg': { const v = evaluate(t[1], env); return isvec(v) ? v.map(x => isvec(x) ? broadcast('*', -1, x) : -x) : -v; }
      case 'not': return cond(evaluate(t[1], env)) ? 0 : 1;
      case 'if': return evaluate(cond(evaluate(t[1], env)) ? t[2] : t[3], env);
      case 'bin': return broadcast(t[1], evaluate(t[2], env), evaluate(t[3], env));
      case 'index': { const v = evaluate(t[1], env), i = evaluate(t[2], env); if (!isvec(v)) fail('only a list can be indexed'); if (i !== Math.trunc(i) || i < 1 || i > v.length) fail(`index ${i} is outside 1..${v.length}`); return v[i - 1]; }
      case 'call': {
        const [, name, args] = t;
        if (name === 'if') { if (args.length !== 3) fail('if needs (condition, then, else)'); return evaluate(cond(evaluate(args[0], env)) ? args[1] : args[2], env); }
        const vals = args.map(a => evaluate(a, env));
        if (name === 'min' || name === 'max') { const flat = vals.length === 1 && isvec(vals[0]) ? vals[0] : vals; if (!flat.length || flat.some(isvec)) fail(`${name} needs numbers or one list`); return Math[name](...flat); }
        const spec = SCALAR[name] || LISTFN[name];
        if (!spec || !Object.prototype.hasOwnProperty.call(SCALAR[name] ? SCALAR : LISTFN, name)) fail(`'${name}' is not a function uxl knows`);
        const [fn, ar] = spec, [lo, hi] = Array.isArray(ar) ? ar : [ar, ar];
        if (vals.length < lo || vals.length > hi) fail(`${name} takes ${lo === hi ? lo : `${lo} to ${hi}`} values, given ${vals.length}`);
        if (SCALAR[name]) {
          if (vals.length && isvec(vals[0]) && !ismat(vals[0]) && !vals.slice(1).some(isvec)) return vals[0].map(x => fn(num(x, name), ...vals.slice(1)));
          vals.forEach(v => num(v, name));
        }
        const r = fn(...vals);
        if (typeof r === 'number' && !Number.isFinite(r)) fail(`${name}: math domain error`);
        return r;
      }
    }
    fail('bad expression');
  }
  function run(src, env = {}) {
    env = { ...env };
    for (const line of src.split('\n').flatMap(p => p.split(';')).map(s => s.trim())) {
      if (!line || line.startsWith('#')) continue;
      const k = line.indexOf('='), name = k > 0 ? line.slice(0, k).trim() : '', rest = k > 0 ? line.slice(k + 1) : '';
      if (k > 0 && /^[A-Za-z_]\w*$/.test(name) && !rest.startsWith('=') && !/[<>!=]$/.test(line.slice(0, k))) env[name] = evaluate(parse(rest), env);
      else env._ = evaluate(parse(line), env);
    }
    return env;
  }
  const calc = (expr, env = {}) => evaluate(parse(expr), env);
  function names(t, acc = new Set()) { if (t[0] === 'var') acc.add(t[1]); for (const x of t.slice(1)) { if (Array.isArray(x) && typeof x[0] === 'string') names(x, acc); else if (Array.isArray(x)) x.forEach(y => Array.isArray(y) && names(y, acc)); } return acc; }
  /* Python's '{:.Ng}' */
  function fmtG(v, p = 4) {
    if (v === 0) return '0';
    const e = Math.floor(Math.log10(Math.abs(v))); let s;
    if (e < -4 || e >= p) { s = v.toExponential(p - 1).replace(/\.?0+e/, 'e'); const [m, x] = s.split('e'); const n = +x; s = `${m}e${n < 0 ? '-' : '+'}${String(Math.abs(n)).padStart(2, '0')}`; }
    else { s = v.toFixed(Math.max(0, p - 1 - e)); if (s.includes('.')) s = s.replace(/\.?0+$/, ''); }
    return s;
  }
  function substitute(expr, env, fmt = v => fmtG(v, 4)) {
    const toks = lex(expr).slice(0, -1), out = [];
    toks.forEach(([k, v], i) => {
      const nxt = toks[i + 1] || ['end', null];
      if (k === 'name' && !(nxt[0] === 'op' && nxt[1] === '(') && Object.prototype.hasOwnProperty.call(env, v) && !isvec(env[v])) { const x = env[v]; out.push(x < 0 ? `(${fmt(x)})` : fmt(x)); }
      else if (k === 'num') out.push(fmtG(v, 6));
      else out.push(String(v));
    });
    let s = '';
    for (const t of out) { const glue = !s || ',)]'.includes(t) || '(['.includes(s[s.length - 1]) || (t === '(' && /\w/.test(s[s.length - 1])); s += (glue ? '' : ' ') + t; }
    return s;
  }
  return { UxlError, lex, parse, evaluate, run, calc, names, substitute, fmtG, NAMES: [...Object.keys(SCALAR), ...Object.keys(LISTFN)].sort() };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = UXL;
if (typeof window !== 'undefined') window.UXL = UXL;
