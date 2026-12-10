"""uxl parity: the Python engine (books, PDFs) and the JS engine (the reader) give the same answers.

python tests/uxl_parity.py          generated cases + hand cases; compares with node, and with scipy when installed
"""
import json, math, os, random, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from understudy import uxl  # noqa: E402

HAND = [
    '1 + 2 * 3', '-2^2', '2^3^2', '(1 + 2) * 3', '7 % 3', '1 < 2 && 3 >= 3', '!0', '1 ? 2 : 3', 'if(0, 1, 2)',
    '[1, 2, 3] * 2', '[1, 2] + [3, 4]', 'sum([1, 2, 3, 4])', 'mean([2, 4, 4, 4, 5, 5, 7, 9])', 'sd([2, 4, 4, 4, 5, 5, 7, 9])',
    'psd([2, 4, 4, 4, 5, 5, 7, 9])', 'median([3, 1, 2])', 'median([4, 1, 3, 2])', 'mode([1, 2, 2, 3, 3])', 'quantile([1,2,3,4,5,6,7,8], 0.25)',
    'iqr([7, 15, 36, 39, 40, 41])', 'x = [1,2,3,4,5]; y = [2,4,5,4,5]; slope(x, y)', 'intercept([1,2,3,4,5], [2,4,5,4,5])', 'r2([1,2,3,4,5], [2,4,5,4,5])',
    'corr([1,2,3], [3,2,1])', 'inv([[4, 7], [2, 6]])', 'det([[1, 2], [3, 4]])', 'solve([[2, 1], [1, 3]], [3, 5])', 'matmul([[1,2],[3,4]], [[5],[6]])',
    'transpose([[1,2,3],[4,5,6]])', 'eig2([[2, 1], [1, 2]])', 'gini([5, 5])', 'entropy([9, 5])', 'sigmoid(0.5)', 'normal_cdf(1.96)', 'normal_inv(0.975)',
    't_cdf(2.1, 9)', 't_inv(0.975, 24)', 'chi2_cdf(3.84, 1)', 'chi2_inv(0.95, 3)', 'f_cdf(3.2, 2, 12)', 'f_inv(0.95, 3, 20)', 'binom_pmf(3, 10, 0.5)',
    'binom_cdf(3, 10, 0.5)', 'poisson_pmf(2, 3)', 'poisson_cdf(2, 3)', 'choose(10, 3)', 'fact(5)', 'round(2.5)', 'round(-2.5)', 'round(3.14159, 2)',
    'seq(0, 1, 0.25)', 'zscore([1, 2, 3])', 'cumsum([1, 2, 3])', 'min([3, 1, 2])', 'max(3, 1, 2)', 'sqrt([4, 9])', 'exp_cdf(1, 2)', 't_pdf(0, 5)',
    'chi2_pdf(2, 3)', 'f_pdf(1, 5, 10)', 'eye(2)', 'dot([1,2,3],[4,5,6])', 'len([1, 2, 3])', 'x = [5, 6]; x[2]', 'log(0)', 'sqrt(-1)', '1 / 0',
    'x[1]', '[] ? 1 : 2', 'if([1,2], 1, 2)', '![0]', 'fact(171)', 'eye(201)', 'binom_cdf(200000, 10, 0.5)', 'fact(170) > 1', 'inv([[1, 2], [2, 4]])', 'det([[1, 2], [2, 4]])', 'foo(1)', '[1, 2] + [1]', 'normal_inv(1)', '(-8)^(1/3)', '2 3',
]
SCIPY = [('normal_cdf(1.3)', 'norm.cdf(1.3)'), ('normal_inv(0.9)', 'norm.ppf(0.9)'), ('t_cdf(-1.7, 7)', 't.cdf(-1.7, 7)'),
         ('t_inv(0.995, 12)', 't.ppf(0.995, 12)'), ('chi2_cdf(11.07, 5)', 'chi2.cdf(11.07, 5)'), ('chi2_inv(0.99, 2)', 'chi2.ppf(0.99, 2)'),
         ('f_cdf(4.1, 3, 16)', 'f.cdf(4.1, 3, 16)'), ('f_inv(0.95, 2, 27)', 'f.ppf(0.95, 2, 27)'), ('binom_cdf(4, 12, 0.3)', 'binom.cdf(4, 12, 0.3)'),
         ('poisson_cdf(5, 2.5)', 'poisson.cdf(5, 2.5)'), ('t_pdf(1.2, 4)', 't.pdf(1.2, 4)'), ('f_pdf(2.2, 4, 9)', 'f.pdf(2.2, 4, 9)')]


def generated(n=500, seed=7):
    rnd = random.Random(seed)
    leaf = lambda: rnd.choice([f'{rnd.uniform(-5, 5):.3f}', f'{rnd.randint(1, 9)}', 'a', 'b', 'c'])
    fns1 = ['sqrt(abs({}))', 'exp({}/4)', 'log(abs({})+1)', 'sigmoid({})', 'normal_cdf({})', 'atan({})', 'round({}, 2)']
    fns2 = ['t_cdf({}, 1 + abs({}))', 'chi2_cdf(abs({}), 1 + abs({}))', 'max({}, {})', 'normal_pdf({}, 0, 1 + abs({}))']

    def expr(d):
        if d == 0:
            return leaf()
        r = rnd.random()
        if r < 0.45:
            return f'({expr(d - 1)} {rnd.choice(["+", "-", "*", "/"])} {expr(d - 1)})'
        if r < 0.7:
            return rnd.choice(fns1).format(expr(d - 1))
        if r < 0.85:
            return rnd.choice(fns2).format(expr(d - 1), expr(d - 1))
        return f'mean([{expr(d - 1)}, {expr(d - 1)}, {leaf()}])'
    cases = []
    for _ in range(n):
        env = {'a': round(rnd.uniform(-3, 3), 3), 'b': round(rnd.uniform(0.5, 4), 3), 'c': rnd.randint(1, 6) * 1.0}
        cases.append((expr(rnd.randint(1, 4)), env))
    return cases


def py_eval(src, env):
    try:
        e = uxl.run(src, env)
        return {'v': e['_'] if '_' in e else e[[k for k in e if k not in env][-1]]}
    except uxl.UxlError as err:
        return {'err': str(err)}


def js_eval(cases):
    js = os.path.join(ROOT, 'runtime', 'uxl.js')
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(cases, f)
    prog = f"""const U = require({json.dumps(js)}); const cases = require({json.dumps(f.name)});
console.log(JSON.stringify(cases.map(([src, env]) => {{ try {{ const e = U.run(src, env); const ks = Object.keys(e).filter(k => !(k in env));
return {{ v: '_' in e ? e._ : e[ks[ks.length - 1]] }}; }} catch (err) {{ if (!(err instanceof U.UxlError)) throw err; return {{ err: err.message }}; }} }})));"""
    out = subprocess.run(['node', '-e', prog], capture_output=True, text=True, check=True).stdout
    os.unlink(f.name)
    return json.loads(out)


def close(a, b, tol=1e-9):
    if isinstance(a, list) or isinstance(b, list):
        return isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main():
    cases = [(h, {}) for h in HAND] + generated()
    py = [py_eval(s, e) for s, e in cases]
    js = js_eval(cases)
    bad = []
    for (src, env), p, j in zip(cases, py, js):
        if ('err' in p) != ('err' in j) or ('v' in p and not close(p['v'], j['v'])):
            bad.append((src, env, p, j))
    errs = sum('err' in p for p in py)
    print(f'parity: {len(cases)} cases ({errs} expected errors), {len(bad)} disagree')
    for b in bad[:8]:
        print('  ', b)
    sci = 0
    try:
        from scipy import stats  # noqa: F401
        from scipy.stats import norm, t, chi2, f, binom, poisson  # noqa: F401
        for ours, theirs in SCIPY:
            a, b = uxl.calc(ours), eval(theirs)
            if not close(a, b, 1e-8):
                bad.append((ours, a, b))
                print('   scipy disagrees:', ours, a, b)
            sci += 1
        print(f'scipy: {sci} distributions checked')
    except ImportError:
        print('scipy: not installed, skipped')
    expect = {'-2^2': -4, '2^3^2': 512, 'round(2.5)': 3, 'round(-2.5)': -3, 'mean([2, 4, 4, 4, 5, 5, 7, 9])': 5, 'psd([2, 4, 4, 4, 5, 5, 7, 9])': 2,
              'median([4, 1, 3, 2])': 2.5, 'x = [1,2,3,4,5]; y = [2,4,5,4,5]; slope(x, y)': 0.6, 'det([[1, 2], [3, 4]])': -2, 'choose(10, 3)': 120,
              'x = [5, 6]; x[2]': 6, 'entropy([9, 5])': 0.9402859586706311}
    for src, want in expect.items():
        got = py_eval(src, {}).get('v')
        if got is None or not close(got, want, 1e-12):
            bad.append((src, got, want))
            print('   wrong:', src, got, want)
    print('OK' if not bad else 'FAILED')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
