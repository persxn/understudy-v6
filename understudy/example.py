"""W3: worked examples written once, as variables + template steps, rendered three ways:
the printed example (default numbers), a "try your own numbers" panel, and a practice question that
regenerates with fresh numbers and is solved by the same steps. Numbers come from uxl in Python here and
from uxl.js in the page: the same language, parity-tested.

    ::: example id=ports kind=port-count title="How many ports"
    var: bits = 16 | 1..32                 name = default | lowest..highest (whole numbers)
    ask: A port number is stored in {bits} bits. How many …?
    step: {bits} bits give 2^{bits} = {= 2^bits =} patterns. | Each new bit doubles the count.
    final: {= 2^bits =} port numbers.
    practice: A made-up network stores its port numbers in {bits} bits. How many port numbers does it have?
    try: bits = 4..20                       ranges for the practice question (default: the var range)
    start: bits = 12                        the first practice numbers (also the printed ones)
    answer: 2^bits
    mistake: 2^bits - 1 => That is the largest port number…
    hint: …   (two or more)
    :::
In templates, {name} shows a variable, {= expr =} a computed uxl value, ^{name} or ^12 an exponent.
"""
import html, json, re
from understudy import uxl

SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def fmt(v):
    """Book number format. Must match fmtNum in runtime/us.js."""
    if isinstance(v, list):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if abs(v - round(v)) < 1e-9 and abs(v) < 1e15:
        n = int(round(v))
        return f"{n:,}" if abs(n) >= 10000 else str(n)
    return f"{round(v, 4):g}" if abs(v) < 1e15 else f"{v:.4g}"


def parse(inner):
    spec = {"vars": [], "steps": [], "mistakes": [], "hints": [], "try": {}, "start": {}}
    for line in inner:
        m = re.match(r"^([a-z]+):\s?(.*)$", line)
        if not m:
            if spec["steps"] and line.strip():
                spec["steps"][-1] = spec["steps"][-1] + " " + line.strip()
            continue
        k, v = m.groups()
        if k == "var":
            name, rest = [x.strip() for x in v.split("=", 1)]
            default, _, rng = rest.partition("|")
            lo, _, hi = rng.strip().partition("..")
            spec["vars"].append({"name": name, "default": float(default), "lo": float(lo or default), "hi": float(hi or default)})
        elif k in ("try", "start"):
            for part in v.split(","):
                name, val = [x.strip() for x in part.split("=")]
                if k == "try":
                    lo, hi = val.split("..")
                    spec["try"][name] = [float(lo), float(hi)]
                else:
                    spec["start"][name] = float(val)
        elif k == "step":
            spec["steps"].append(v)
        elif k == "mistake":
            e, msg = v.split("=>", 1)
            spec["mistakes"].append([e.strip(), msg.strip()])
        elif k == "hint":
            spec["hints"].append(v)
        else:
            spec[k] = v
    return spec


def render_tpl(text, env, md):
    """Template → HTML with live spans: values shown are computed for `env` (what print and no-JS show)."""
    holds = []

    def hold(h):
        holds.append(h)
        return f"UXT{len(holds) - 1}Z"

    def expr(m):
        e = m.group(1).strip()
        v = uxl.calc(e, env)
        return hold(f'<span class="ux" data-x="{html.escape(e)}">{fmt(v)}</span>')

    def sup_expr(m):
        e = m.group(1).strip()
        return hold(f'<span class="ux sup" data-x="{html.escape(e)}">{fmt(uxl.calc(e, env)).translate(SUP)}</span>')

    text = re.sub(r"\^\{=\s*(.+?)\s*=\}", sup_expr, text)     # a computed exponent: 2^{= H =}
    text = re.sub(r"\{=\s*(.+?)\s*=\}", expr, text)
    text = re.sub(r"\^\{(\w+)\}", lambda m: hold(f'<span class="uv sup" data-v="{m.group(1)}">{fmt(env[m.group(1)]).translate(SUP)}</span>'), text)
    text = re.sub(r"\{(\w+)\}", lambda m: hold(f'<span class="uv" data-v="{m.group(1)}">{fmt(env[m.group(1)])}</span>'), text)
    text = re.sub(r"\^(\d+)", lambda m: m.group(1).translate(SUP), text)
    out = md(text)
    if out.startswith("<p>") and out.endswith("</p>") and out.count("<p>") == 1:
        out = out[3:-4]
    return re.sub(r"UXT(\d+)Z", lambda m: holds[int(m.group(1))], out)


def steps_html(spec, env, md):
    rows = []
    for s in spec["steps"]:
        what, _, why = s.partition("|")
        rows.append(f'<li><div class="st-what">{render_tpl(what.strip(), env, md)}</div>'
                    + (f'<div class="st-why">{render_tpl(why.strip(), env, md)}</div>' if why.strip() else "") + "</li>")
    if spec.get("final"):
        rows.append(f'<li class="st-final"><p><strong>Final:</strong> {render_tpl(spec["final"], env, md)}</p></li>')
    return f'<ol class="steps">{"".join(rows)}</ol>'


def render(spec, eid, md):
    env = {v["name"]: v["default"] for v in spec["vars"]}
    ask = render_tpl(spec.get("ask", ""), env, md)
    body = f'<p><strong>Question.</strong> {ask}</p>' + steps_html(spec, env, md)
    vars_json = html.escape(json.dumps(spec["vars"]))
    panel = (f'<details class="own" data-vars="{vars_json}"><summary>Try your own numbers</summary>'
             f'<div class="own-inputs"></div><p class="small">Every number in this example is worked out again from yours, '
             f'with the same formulas the book used.</p></details>')
    return f'<div class="example" id="{eid}">{body}{panel}</div>'


def practice(spec, qid, md):
    """The practice question's first instance (printed) and its generator (page)."""
    ranges = {v["name"]: spec["try"].get(v["name"], [v["lo"], v["hi"]]) for v in spec["vars"]}
    env = {v["name"]: spec["start"].get(v["name"], v["default"]) for v in spec["vars"]}
    q = render_tpl(spec["practice"], env, md)
    ans = fmt(uxl.calc(spec["answer"], env))
    sol = steps_html(spec, env, md)
    hints = [render_tpl(h, env, md) for h in spec["hints"]]
    gen = {"ranges": ranges, "answer": spec["answer"], "mistakes": spec["mistakes"], "start": env}
    return q, ans, sol, hints, gen
