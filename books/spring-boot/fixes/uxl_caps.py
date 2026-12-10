"""W2 fixes to the reused maths language (both engines, so they stay in step):
1. a condition must be one number: a list as the condition of `?:`, `if()` or `!` is an error in both
   (Python treated [] as false and JS as true);
2. work caps: fact(n) n <= 170, eye(n) n <= 200, binom_cdf / poisson_cdf k <= 100000."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PY = ROOT / "understudy" / "uxl.py"
JS = ROOT / "runtime" / "uxl.js"

py_edits = [
    ("def _fact(n):\n    if n < 0 or n != int(n):\n        raise UxlError('fact needs a whole number')",
     "def _cond(v):\n    if isvec(v):\n        raise UxlError('a condition must be one number, not a list')\n    return v != 0\n\n\n"
     "def _cap(n, top, what):\n    if n > top:\n        raise UxlError(f'{what} is limited to {top} (got {n:g})')\n    return n\n\n\n"
     "def _fact(n):\n    if n < 0 or n != int(n):\n        raise UxlError('fact needs a whole number')\n    _cap(n, 170, 'fact(n)')"),
    ("'binom_cdf': (lambda k, n, p: sum(binom_pmf(i, n, p) for i in range(int(k) + 1)), 3),",
     "'binom_cdf': (lambda k, n, p: sum(binom_pmf(i, n, p) for i in range(int(_cap(k, 100000, 'binom_cdf k')) + 1)), 3),"),
    ("'poisson_cdf': (lambda k, l: sum(poisson_pmf(i, l) for i in range(int(k) + 1)), 2),",
     "'poisson_cdf': (lambda k, l: sum(poisson_pmf(i, l) for i in range(int(_cap(k, 100000, 'poisson_cdf k')) + 1)), 2),"),
    ("'eye': (lambda n: [[1.0 if i == j else 0.0 for j in range(int(n))] for i in range(int(n))], 1),",
     "'eye': (lambda n: [[1.0 if i == j else 0.0 for j in range(int(_cap(n, 200, 'eye(n)')))] for i in range(int(n))], 1),"),
    ("        return 0.0 if evaluate(tree[1], env) else 1.0", "        return 0.0 if _cond(evaluate(tree[1], env)) else 1.0"),
    ("        return evaluate(tree[2] if evaluate(tree[1], env) else tree[3], env)",
     "        return evaluate(tree[2] if _cond(evaluate(tree[1], env)) else tree[3], env)"),
    ("            return evaluate(args[1] if evaluate(args[0], env) else args[2], env)",
     "            return evaluate(args[1] if _cond(evaluate(args[0], env)) else args[2], env)"),
]
js_edits = [
    ("  const fact = n => { if (n < 0 || n !== Math.trunc(n)) fail('fact needs a whole number');",
     "  const cap = (n, top, what) => { if (n > top) fail(`${what} is limited to ${top} (got ${fmtG(n)})`); return n; };\n"
     "  const cond = v => { if (isvec(v)) fail('a condition must be one number, not a list'); return v !== 0; };\n"
     "  const fact = n => { if (n < 0 || n !== Math.trunc(n)) fail('fact needs a whole number'); cap(n, 170, 'fact(n)');"),
    ("binom_cdf: [(k, n, p) => range(k, 0, i => binom_pmf(i, n, p)), 3],",
     "binom_cdf: [(k, n, p) => range(cap(k, 100000, 'binom_cdf k'), 0, i => binom_pmf(i, n, p)), 3],"),
    ("poisson_cdf: [(k, l) => range(k, 0, i => poisson_pmf(i, l)), 2],",
     "poisson_cdf: [(k, l) => range(cap(k, 100000, 'poisson_cdf k'), 0, i => poisson_pmf(i, l)), 2],"),
    ("eye: [n => Array.from({ length: n },", "eye: [n => Array.from({ length: cap(n, 200, 'eye(n)') },"),
    ("      case 'not': return evaluate(t[1], env) ? 0 : 1;", "      case 'not': return cond(evaluate(t[1], env)) ? 0 : 1;"),
    ("      case 'if': return evaluate(evaluate(t[1], env) ? t[2] : t[3], env);",
     "      case 'if': return evaluate(cond(evaluate(t[1], env)) ? t[2] : t[3], env);"),
    ("return evaluate(evaluate(args[0], env) ? args[1] : args[2], env); }",
     "return evaluate(cond(evaluate(args[0], env)) ? args[1] : args[2], env); }"),
]

for path, edits in ((PY, py_edits), (JS, js_edits)):
    s = path.read_text(encoding="utf-8")
    for old, new in edits:
        if s.count(old) != 1:
            raise SystemExit(f"{path.name}: {s.count(old)} matches for {old[:60]!r}")
        s = s.replace(old, new)
    path.write_text(s, encoding="utf-8", newline="\n")
    print(f"{path.name}: {len(edits)} edits")
