"""uxl: the small, safe math language that explores, plots, formula cards and the stats engine share.

The same language runs in the reader (reader/src/uxl.js) with the same algorithms in the same order, so a number
printed in a book and the number the page checks an answer against agree (tests/uxl/run.py proves it on generated
cases). No eval, no attribute access, no loops: numbers, vectors [1, 2], matrices [[1, 2], [3, 4]], names, calls.

    expression := ternary;  ops by precedence: || && ; == != < <= > >= ; + - ; * / % ; unary - ! ; ^ (right) ; postfix [i]
    indexing is 1-based (x[1] is the first value, as in the maths); a program is 'name = expr' lines.
Arithmetic broadcasts: number with vector, vector with vector of the same length, element by element.
"""
import math

# ---------------------------------------------------------------- lexer and parser
OPS = ['||', '&&', '==', '!=', '<=', '>=', '<', '>', '+', '-', '*', '/', '%', '^', '!', '(', ')', '[', ']', ',', '?', ':']


class UxlError(ValueError):
    pass


def lex(src):
    toks, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or (c == '.' and i + 1 < n and src[i + 1].isdigit()):
            j = i
            while j < n and (src[j].isdigit() or src[j] == '.'):
                j += 1
            if j < n and src[j] in 'eE' and (j + 1 < n and (src[j + 1].isdigit() or (src[j + 1] in '+-' and j + 2 < n and src[j + 2].isdigit()))):
                j += 2
                while j < n and src[j].isdigit():
                    j += 1
            toks.append(('num', float(src[i:j])))
            i = j
        elif c.isalpha() or c == '_':
            j = i
            while j < n and (src[j].isalnum() or src[j] == '_'):
                j += 1
            toks.append(('name', src[i:j]))
            i = j
        else:
            for op in OPS:
                if src.startswith(op, i):
                    toks.append(('op', op))
                    i += len(op)
                    break
            else:
                raise UxlError(f"unexpected '{c}' at {i + 1}")
    toks.append(('end', None))
    return toks


BIN = [['||'], ['&&'], ['==', '!='], ['<', '<=', '>', '>='], ['+', '-'], ['*', '/', '%']]


def parse(src):
    toks, pos = lex(src), [0]

    def peek():
        return toks[pos[0]]

    def take(kind=None, val=None):
        t = toks[pos[0]]
        if (kind and t[0] != kind) or (val is not None and t[1] != val):
            raise UxlError(f"expected {val or kind}, found {t[1] if t[1] is not None else 'the end'}")
        pos[0] += 1
        return t

    def ternary():
        c = binary(0)
        if peek() == ('op', '?'):
            take()
            a = ternary()
            take('op', ':')
            return ('if', c, a, ternary())
        return c

    def binary(level):
        if level == len(BIN):
            return unary()
        left = binary(level + 1)
        while peek()[0] == 'op' and peek()[1] in BIN[level]:
            op = take()[1]
            left = ('bin', op, left, binary(level + 1))
        return left

    def unary():
        if peek() == ('op', '-'):
            take()
            return ('neg', unary())
        if peek() == ('op', '!'):
            take()
            return ('not', unary())
        return power()

    def power():
        base = postfix()
        if peek() == ('op', '^'):
            take()
            return ('bin', '^', base, unary())     # right-associative; -x^2 is -(x^2)
        return base

    def postfix():
        node = atom()
        while peek() == ('op', '['):
            take()
            idx = ternary()
            take('op', ']')
            node = ('index', node, idx)
        return node

    def atom():
        t = take()
        if t[0] == 'num':
            return ('num', t[1])
        if t[0] == 'name':
            if peek() == ('op', '('):
                take()
                args = []
                if peek() != ('op', ')'):
                    args.append(ternary())
                    while peek() == ('op', ','):
                        take()
                        args.append(ternary())
                take('op', ')')
                return ('call', t[1], args)
            return ('var', t[1])
        if t == ('op', '('):
            e = ternary()
            take('op', ')')
            return e
        if t == ('op', '['):
            items = []
            if peek() != ('op', ']'):
                items.append(ternary())
                while peek() == ('op', ','):
                    take()
                    items.append(ternary())
            take('op', ']')
            return ('list', items)
        raise UxlError(f"unexpected {t[1] if t[1] is not None else 'end of expression'}")

    tree = ternary()
    if peek()[0] != 'end':
        raise UxlError(f"unexpected {peek()[1]} after the expression")
    return tree


# ---------------------------------------------------------------- special functions (same algorithms as uxl.js)
LANCZOS = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313,
           -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7]


def gammaln(x):
    if x < 0.5:
        return math.log(math.pi / abs(math.sin(math.pi * x))) - gammaln(1 - x)
    x -= 1
    a = LANCZOS[0]
    t = x + 7.5
    for i in range(1, 9):
        a += LANCZOS[i] / (x + i)
    return 0.5 * math.log(2 * math.pi) + (x + 0.5) * math.log(t) - t + math.log(a)


def gammainc(a, x):
    """Regularised lower incomplete gamma P(a, x)."""
    if x <= 0:
        return 0.0
    if x < a + 1:   # series
        s = term = 1.0 / a
        ap = a
        for _ in range(500):
            ap += 1
            term *= x / ap
            s += term
            if abs(term) < abs(s) * 1e-16:
                break
        return s * math.exp(-x + a * math.log(x) - gammaln(a))
    b = x + 1 - a   # continued fraction (Lentz) for Q, then P = 1 - Q
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-16:
            break
    return 1 - math.exp(-x + a * math.log(x) - gammaln(a)) * h


def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1e-300 if abs(d) < 1e-300 else d
    d = 1 / d
    h = d
    for m in range(1, 500):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1e-300 if abs(d) < 1e-300 else d
        c = 1 + aa / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1e-300 if abs(d) < 1e-300 else d
        c = 1 + aa / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-16:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    bt = math.exp(gammaln(a + b) - gammaln(a) - gammaln(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return bt * _betacf(a, b, x) / a
    return 1 - bt * _betacf(b, a, 1 - x) / b


def erf(x):
    p = gammainc(0.5, x * x)
    return p if x >= 0 else -p


def normal_cdf(x, mu=0.0, sd=1.0):
    z = (x - mu) / sd
    return 0.5 * (1 + erf(z / math.sqrt(2)))


def normal_pdf(x, mu=0.0, sd=1.0):
    z = (x - mu) / sd
    return math.exp(-0.5 * z * z) / (sd * math.sqrt(2 * math.pi))


def _invert(cdf, p, lo, hi):
    """Bisection then a few secant steps: the inverse of an increasing cdf on [lo, hi]."""
    if not 0 < p < 1:
        raise UxlError('a probability must be strictly between 0 and 1')
    while cdf(lo) > p:
        lo = lo * 2 if lo < 0 else lo - 1
    while cdf(hi) < p:
        hi = hi * 2 if hi > 0 else hi + 1
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-13 * max(1.0, abs(mid)):
            break
    return (lo + hi) / 2


def normal_inv(p, mu=0.0, sd=1.0):
    return mu + sd * _invert(normal_cdf, p, -10.0, 10.0)


def t_cdf(t, df):
    x = df / (df + t * t)
    tail = 0.5 * betainc(df / 2, 0.5, x)
    return 1 - tail if t >= 0 else tail


def t_pdf(t, df):
    return math.exp(gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * math.log(df * math.pi) - (df + 1) / 2 * math.log(1 + t * t / df))


def chi2_cdf(x, k):
    return gammainc(k / 2, x / 2) if x > 0 else 0.0


def chi2_pdf(x, k):
    if x <= 0:
        return 0.0
    return math.exp((k / 2 - 1) * math.log(x) - x / 2 - (k / 2) * math.log(2) - gammaln(k / 2))


def f_cdf(x, d1, d2):
    return betainc(d1 / 2, d2 / 2, d1 * x / (d1 * x + d2)) if x > 0 else 0.0


def f_pdf(x, d1, d2):
    if x <= 0:
        return 0.0
    return math.exp(0.5 * (d1 * math.log(d1 * x) + d2 * math.log(d2) - (d1 + d2) * math.log(d1 * x + d2))
                    - math.log(x) - (gammaln(d1 / 2) + gammaln(d2 / 2) - gammaln((d1 + d2) / 2)))


def choose(n, k):
    if k < 0 or k > n:
        return 0.0
    return round(math.exp(gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)))


def binom_pmf(k, n, p):
    return choose(n, k) * p ** k * (1 - p) ** (n - k)


def poisson_pmf(k, lam):
    return math.exp(k * math.log(lam) - lam - gammaln(k + 1)) if lam > 0 else (1.0 if k == 0 else 0.0)


# ---------------------------------------------------------------- vectors and matrices
def isvec(v):
    return isinstance(v, list)


def ismat(v):
    return isinstance(v, list) and len(v) > 0 and isinstance(v[0], list)


def vec(v, name='value'):
    if not isvec(v) or ismat(v):
        raise UxlError(f'{name} must be a list of numbers')
    return v


def mat(m, name='value'):
    if not ismat(m):
        raise UxlError(f'{name} must be a matrix, a list of rows')
    return m


def mean(v):
    v = vec(v)
    return sum(v) / len(v)


def var(v):
    v = vec(v)
    if len(v) < 2:
        raise UxlError('a sample variance needs at least two values')
    m = mean(v)
    return sum((x - m) ** 2 for x in v) / (len(v) - 1)


def pvar(v):
    m = mean(v)
    return sum((x - m) ** 2 for x in v) / len(v)


def quantile(v, p):
    """Linear interpolation between order statistics (numpy's default, R type 7): the position is 1 + (n - 1)p."""
    s = sorted(vec(v))
    h = (len(s) - 1) * p
    lo = math.floor(h)
    return s[lo] if lo + 1 >= len(s) else s[lo] + (h - lo) * (s[lo + 1] - s[lo])


def median(v):
    return quantile(v, 0.5)


def mode(v):
    best, count = None, 0
    for x in sorted(vec(v)):
        c = v.count(x)
        if c > count:
            best, count = x, c
    return best


def cov(x, y):
    x, y = vec(x), vec(y)
    if len(x) != len(y):
        raise UxlError('cov needs two lists of the same length')
    mx, my = mean(x), mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)


def corr(x, y):
    return cov(x, y) / math.sqrt(var(x) * var(y))


def slope(x, y):
    return cov(x, y) / var(x)


def intercept(x, y):
    return mean(y) - slope(x, y) * mean(x)


def r2(x, y):
    return corr(x, y) ** 2


def transpose(m):
    m = mat(m)
    return [[m[i][j] for i in range(len(m))] for j in range(len(m[0]))]


def matmul(a, b):
    a, b = mat(a), mat(b)
    if len(a[0]) != len(b):
        raise UxlError('matmul: the columns of the first must equal the rows of the second')
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _gauss(a, b):
    """Gauss-Jordan with partial pivoting: solve a x = b for every column of b; returns (x, det)."""
    n = len(a)
    if any(len(r) != n for r in a):
        raise UxlError('the matrix must be square')
    a = [list(r) for r in a]
    b = [list(r) for r in b]
    det = 1.0
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        if abs(a[p][c]) < 1e-14:
            raise UxlError('the matrix is singular')
        if p != c:
            a[c], a[p], b[c], b[p] = a[p], a[c], b[p], b[c]
            det = -det
        det *= a[c][c]
        piv = a[c][c]
        a[c] = [x / piv for x in a[c]]
        b[c] = [x / piv for x in b[c]]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
                b[r] = [x - f * y for x, y in zip(b[r], b[c])]
    return b, det


def inv(m):
    m = mat(m)
    n = len(m)
    return _gauss(m, [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])[0]


def det(m):
    m = mat(m)
    try:
        return _gauss(m, [[0.0] for _ in m])[1]
    except UxlError as e:
        if 'singular' in str(e):
            return 0.0
        raise


def solve(m, v):
    return [r[0] for r in _gauss(mat(m), [[x] for x in vec(v)])[0]]


def eig2(m):
    """Eigenvalues of a 2x2 matrix with real eigenvalues, larger first."""
    (a, b), (c, d) = mat(m)
    tr, dt = a + d, a * d - b * c
    disc = tr * tr / 4 - dt
    if disc < 0:
        raise UxlError('the eigenvalues are complex')
    r = math.sqrt(disc)
    return [tr / 2 + r, tr / 2 - r]


def counts_check(v):
    v = vec(v)
    if any(x < 0 for x in v) or sum(v) == 0:
        raise UxlError('class counts must be non-negative and not all zero')
    return v


def gini(v):
    v = counts_check(v)
    n = sum(v)
    return 1 - sum((x / n) ** 2 for x in v)


def entropy(v):
    v = counts_check(v)
    n = sum(v)
    return -sum((x / n) * math.log2(x / n) for x in v if x > 0)


def seq(a, b, step=1.0):
    if step == 0 or (b - a) / step > 100000:
        raise UxlError('seq: too many values')
    out, k = [], 0
    while (step > 0 and a + k * step <= b + 1e-12) or (step < 0 and a + k * step >= b - 1e-12):
        out.append(a + k * step)
        k += 1
    return out


def _num(x, name):
    if isinstance(x, list):
        raise UxlError(f'{name} needs numbers, not a list')
    return x


def _round(x, d=0):
    f = 10 ** d
    return math.floor(abs(x) * f + 0.5) / f * (1 if x >= 0 else -1)   # half away from zero, the same in JS


def _cond(v):
    if isvec(v):
        raise UxlError('a condition must be one number, not a list')
    return v != 0


def _cap(n, top, what):
    if n > top:
        raise UxlError(f'{what} is limited to {top} (got {n:g})')
    return n


def _fact(n):
    if n < 0 or n != int(n):
        raise UxlError('fact needs a whole number')
    _cap(n, 170, 'fact(n)')
    return float(math.factorial(int(n)))


SCALAR = {   # name: (function, number of args or (min, max))
    'sqrt': (math.sqrt, 1), 'exp': (math.exp, 1), 'log': (math.log, 1), 'log2': (math.log2, 1), 'log10': (math.log10, 1),
    'abs': (abs, 1), 'floor': (math.floor, 1), 'ceil': (math.ceil, 1), 'round': (_round, (1, 2)),
    'sin': (math.sin, 1), 'cos': (math.cos, 1), 'tan': (math.tan, 1), 'atan': (math.atan, 1),
    'fact': (_fact, 1), 'choose': (choose, 2), 'gammaln': (gammaln, 1), 'erf': (erf, 1),
    'sigmoid': (lambda z: 1 / (1 + math.exp(-z)), 1), 'relu': (lambda z: max(0.0, z), 1),
    'normal_pdf': (normal_pdf, (1, 3)), 'normal_cdf': (normal_cdf, (1, 3)), 'normal_inv': (normal_inv, (1, 3)),
    't_pdf': (t_pdf, 2), 't_cdf': (t_cdf, 2), 't_inv': (lambda p, df: _invert(lambda t: t_cdf(t, df), p, -50.0, 50.0), 2),
    'chi2_pdf': (chi2_pdf, 2), 'chi2_cdf': (chi2_cdf, 2), 'chi2_inv': (lambda p, k: _invert(lambda x: chi2_cdf(x, k), p, 0.0, 100.0), 2),
    'f_pdf': (f_pdf, 3), 'f_cdf': (f_cdf, 3), 'f_inv': (lambda p, a, b: _invert(lambda x: f_cdf(x, a, b), p, 0.0, 50.0), 3),
    'binom_pmf': (binom_pmf, 3), 'binom_cdf': (lambda k, n, p: sum(binom_pmf(i, n, p) for i in range(int(_cap(k, 100000, 'binom_cdf k')) + 1)), 3),
    'poisson_pmf': (poisson_pmf, 2), 'poisson_cdf': (lambda k, l: sum(poisson_pmf(i, l) for i in range(int(_cap(k, 100000, 'poisson_cdf k')) + 1)), 2),
    'exp_pdf': (lambda x, l: l * math.exp(-l * x) if x >= 0 else 0.0, 2), 'exp_cdf': (lambda x, l: 1 - math.exp(-l * x) if x >= 0 else 0.0, 2),
    'betainc': (betainc, 3), 'gammainc': (gammainc, 2),
}
LISTFN = {
    'sum': (lambda v: float(sum(vec(v))), 1), 'mean': (mean, 1), 'median': (median, 1), 'mode': (mode, 1),
    'var': (var, 1), 'sd': (lambda v: math.sqrt(var(v)), 1), 'pvar': (pvar, 1), 'psd': (lambda v: math.sqrt(pvar(v)), 1),
    'quantile': (quantile, 2), 'iqr': (lambda v: quantile(v, 0.75) - quantile(v, 0.25), 1),
    'len': (lambda v: float(len(v)), 1), 'sort': (lambda v: sorted(vec(v)), 1), 'cumsum': (lambda v: [float(sum(vec(v)[:i + 1])) for i in range(len(v))], 1),
    'cov': (cov, 2), 'corr': (corr, 2), 'slope': (slope, 2), 'intercept': (intercept, 2), 'r2': (r2, 2),
    'dot': (lambda a, b: sum(x * y for x, y in zip(vec(a), vec(b))), 2), 'transpose': (transpose, 1), 'matmul': (matmul, 2),
    'inv': (inv, 1), 'det': (det, 1), 'solve': (solve, 2), 'eig2': (eig2, 1), 'gini': (gini, 1), 'entropy': (entropy, 1),
    'seq': (seq, (2, 3)), 'zscore': (lambda v: [(x - mean(v)) / math.sqrt(var(v)) for x in vec(v)], 1),
    'min': (None, (1, 99)), 'max': (None, (1, 99)), 'if': (None, 3),
    'eye': (lambda n: [[1.0 if i == j else 0.0 for j in range(int(_cap(n, 200, 'eye(n)')))] for i in range(int(n))], 1),
}
CONST = {'pi': math.pi, 'e': math.e}
NAMES = sorted(set(SCALAR) | set(LISTFN))


def broadcast(op, a, b):
    if isvec(a) or isvec(b):
        if ismat(a) or ismat(b):
            raise UxlError(f"'{op}' works element by element on numbers and lists; use matmul for matrices")
        if isvec(a) and isvec(b):
            if len(a) != len(b):
                raise UxlError(f"'{op}' needs two lists of the same length")
            return [broadcast(op, x, y) for x, y in zip(a, b)]
        return [broadcast(op, x, b) for x in a] if isvec(a) else [broadcast(op, a, y) for y in b]
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '*': return a * b
    if op == '/':
        if b == 0:
            raise UxlError('division by zero')
        return a / b
    if op == '%': return math.fmod(a, b)
    if op == '^':
        try:
            r = a ** b
        except (OverflowError, ZeroDivisionError):
            raise UxlError('a power is out of range')
        if isinstance(r, complex):
            raise UxlError('a negative number to a fractional power')
        return float(r)
    t = {'<': a < b, '<=': a <= b, '>': a > b, '>=': a >= b, '==': a == b, '!=': a != b,
         '&&': bool(a) and bool(b), '||': bool(a) or bool(b)}[op]
    return 1.0 if t else 0.0


def evaluate(tree, env):
    k = tree[0]
    if k == 'num':
        return tree[1]
    if k == 'var':
        name = tree[1]
        if name in env:
            return env[name]
        if name in CONST:
            return CONST[name]
        raise UxlError(f"'{name}' is not defined")
    if k == 'list':
        return [evaluate(t, env) for t in tree[1]]
    if k == 'neg':
        v = evaluate(tree[1], env)
        return [-x if not isvec(x) else broadcast('*', -1.0, x) for x in v] if isvec(v) else -v
    if k == 'not':
        return 0.0 if _cond(evaluate(tree[1], env)) else 1.0
    if k == 'if':
        return evaluate(tree[2] if _cond(evaluate(tree[1], env)) else tree[3], env)
    if k == 'bin':
        return broadcast(tree[1], evaluate(tree[2], env), evaluate(tree[3], env))
    if k == 'index':
        v, i = evaluate(tree[1], env), evaluate(tree[2], env)
        if not isvec(v):
            raise UxlError('only a list can be indexed')
        if i != int(i) or not 1 <= i <= len(v):
            raise UxlError(f'index {i:g} is outside 1..{len(v)}')
        return v[int(i) - 1]
    if k == 'call':
        name, args = tree[1], tree[2]
        if name == 'if':
            if len(args) != 3:
                raise UxlError('if needs (condition, then, else)')
            return evaluate(args[1] if _cond(evaluate(args[0], env)) else args[2], env)
        vals = [evaluate(a, env) for a in args]
        if name in ('min', 'max'):
            flat = vals[0] if len(vals) == 1 and isvec(vals[0]) else vals
            if not flat or any(isvec(x) for x in flat):
                raise UxlError(f'{name} needs numbers or one list')
            return float(min(flat) if name == 'min' else max(flat))
        spec = SCALAR.get(name) or LISTFN.get(name)
        if not spec:
            raise UxlError(f"'{name}' is not a function uxl knows")
        fn, arity = spec
        lo, hi = (arity, arity) if isinstance(arity, int) else arity
        if not lo <= len(vals) <= hi:
            raise UxlError(f'{name} takes {lo if lo == hi else f"{lo} to {hi}"} values, given {len(vals)}')
        if name in SCALAR:
            if vals and isvec(vals[0]) and not ismat(vals[0]) and not any(isvec(v) for v in vals[1:]):   # maps over a list in its first place
                return [float(fn(_num(x, name), *vals[1:])) for x in vals[0]]
            vals = [_num(v, name) for v in vals]
        try:
            r = fn(*vals)
        except UxlError:
            raise
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            raise UxlError(f'{name}: {e}')
        return float(r) if isinstance(r, (int, float)) and not isinstance(r, bool) else r
    raise UxlError('bad expression')


def run(src, env=None):
    """Evaluate one expression, or a program of 'name = expr' lines (separated by newlines or ';'); returns env."""
    env = dict(env or {})
    for line in [s.strip() for part in src.split('\n') for s in part.split(';')]:
        if not line or line.startswith('#'):
            continue
        name, eq, expr = line.partition('=')
        if eq and name.strip().isidentifier() and not expr.startswith('='):
            env[name.strip()] = evaluate(parse(expr), env)
        else:
            env['_'] = evaluate(parse(line), env)
    return env


def calc(expr, env=None):
    return evaluate(parse(expr), env or {})


def names(tree, acc=None):
    """Every variable an expression reads (for dependency order and for 'which inputs does this output use')."""
    acc = set() if acc is None else acc
    if tree[0] == 'var':
        acc.add(tree[1])
    for t in tree[1:]:
        if isinstance(t, tuple):
            names(t, acc)
        elif isinstance(t, list):
            for x in t:
                if isinstance(x, tuple):
                    names(x, acc)
    return acc


def substitute(expr, env, fmt=lambda v: f'{v:.4g}'):
    """The expression with each known name replaced by its value: the working a reader sees under Check."""
    out, toks = [], lex(expr)[:-1]
    for i, (k, v) in enumerate(toks):
        nxt = toks[i + 1] if i + 1 < len(toks) else ('end', None)
        if k == 'name' and nxt != ('op', '(') and v in env and not isvec(env[v]):
            x = env[v]
            out.append(f'({fmt(x)})' if x < 0 else fmt(x))
        elif k == 'num':
            out.append(f'{v:g}')
        else:
            out.append(str(v))
    s = ''
    for t in out:
        glue = not s or t in ',)]' or s[-1] in '([' or (t == '(' and (s[-1].isalnum() or s[-1] == '_'))
        s += ('' if glue else ' ') + t
    return s
