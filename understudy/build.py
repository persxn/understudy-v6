"""Build a book into a static, offline, AI-free site.

  us build <book>        -> site/<book>/ (+ site/index.html shelf, site/assets/)

Source: books/<book>/book.toml and chNN.md. A chapter is Markdown with:
  +++ toml front matter +++
  ## Section title
  {id=wait teaches=server,client,port needs=class time=25}
  ::: name args            directives (nestable), closed by a line ':::'
  {= 600*30/60 =}          a computed number (never typed by hand)
  [[port]] [[port|ports]]  a link to a defined term (checked: must be defined at or before this point)
The build also checks the rules a program can check, and prints one line.
"""
import html, json, math, re, shutil, sys, tomllib, difflib, hashlib
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
RUNTIME = ROOT / "runtime"

PART_LABELS = {
    "already": "Already met this?", "question": "The question", "breath": "In one breath",
    "build": "Build it in plain words", "names": "Official names", "watch": "Watch it work",
    "why": "Why it is what it is", "worked": "Worked example", "fast": "The fast way",
    "turn": "Your turn", "change": "Change one thing", "wrong": "When it goes wrong",
    "real": "Use it for real", "hood": "Under the hood", "keep": "Keep it",
    "open": "This chapter", "lab": "Lab: break it and fix it", "field": "Field study",
    "project": "Your piece of Lunchbox", "whole": "The whole picture", "reference": "Reference",
    "paper": "Practice paper", "cheat": "Cheat sheet", "piece": "Code piece", "box": "",
    "note": "Note", "trap": "Trap", "analogy": "Everyday comparison", "hook": "Memory hook",
    "steps": "", "fold": "",
}

problems = []   # (severity, message)


def problem(msg, sev="error"):
    problems.append((sev, msg))


# ---------------------------------------------------------------- inline
SAFE = {k: getattr(math, k) for k in ("ceil", "floor", "log2", "log10", "sqrt", "pi")}
SAFE.update(abs=abs, round=round, len=len, int=int, min=min, max=max, sum=sum, str=str, pow=pow)


def calc(expr):
    if "^" in re.sub(r"""r?"[^"]*"|r?'[^']*'""", "", expr):
        problem(f"{{= {expr.strip()} =}}: `^` is XOR in a prose number; write ** for a power")
    v = eval(expr, {"__builtins__": {}}, SAFE)
    if isinstance(v, float):
        v = int(v) if v.is_integer() else round(v, 4)
    return f"{v:,}" if isinstance(v, int) and abs(v) >= 10000 else str(v)


class Book:
    def __init__(self, name):
        self.name = name
        self.dir = ROOT / "books" / name
        self.meta = tomllib.loads((self.dir / "book.toml").read_text(encoding="utf-8"))
        self.terms = {}        # id -> {term, plain, textbook, letters, confused, read, chapter, section}
        self.sections = []     # dicts: id, title, chapter, needs, teaches, time
        self.cards = []
        self.collect = {}
        self.qhtml = []
        self.glossed = set()
        self.features_taught = set()   # W14: language features taught so far   # terms explained in plain words before their full definition
        self.questions = []
        self.runs = {}
        rd = self.dir / "runs"
        for f in rd.glob("*.json") if rd.exists() else []:
            self.runs[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        # numbers taken from real runs: {= out("ch2-b1-tree").count(":jar:") =}
        def out(rid, step=0):
            r = self.runs[rid]
            return r["server"]["out"] if step == "server" else r["steps"][step]["out"]
        SAFE["out"] = out
        def grab(rid, rx, step="server"):
            m = re.search(rx, out(rid, step))
            if not m: problem(f"grab({rid!r}, {rx!r}) found nothing in the real output")
            return m.group(1) if m else "?"
        SAFE["grab"] = grab
        from understudy.run import load_specs
        self.run_specs = load_specs(self.dir)


# ---------------------------------------------------------------- java highlighting
JAVA_KW = set("""abstract assert boolean break byte case catch char class const continue default do double else enum
extends final finally float for goto if implements import instanceof int interface long native new package private
protected public return short static strictfp super switch synchronized this throw throws transient try void volatile
while var record true false null""".split())
TOKEN = re.compile(r'(?P<c>//[^\n]*|/\*.*?\*/)|(?P<s>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])\')|(?P<a>@\w+)|'
                   r'(?P<n>\b\d[\d_]*(?:\.\d+)?[lLdDfF]?\b)|(?P<w>\b[A-Za-z_]\w*\b)', re.S)


def hl_java(src):
    out, i = [], 0
    for m in TOKEN.finditer(src):
        out.append(html.escape(src[i:m.start()]))
        t, k = m.group(0), m.lastgroup
        e = html.escape(t)
        if k == "c": out.append(f'<span class="k-c">{e}</span>')
        elif k == "s": out.append(f'<span class="k-s">{e}</span>')
        elif k == "a": out.append(f'<span class="k-a">{e}</span>')
        elif k == "n": out.append(f'<span class="k-n">{e}</span>')
        elif t in JAVA_KW: out.append(f'<span class="k-k">{e}</span>')
        elif t[0].isupper(): out.append(f'<span class="k-t">{e}</span>')
        else: out.append(e)
        i = m.end()
    out.append(html.escape(src[i:]))
    return "".join(out)


def hl(src, lang):
    if lang in ("java",):
        return hl_java(src)
    if lang in ("xml", "html"):
        s = html.escape(src)
        s = re.sub(r"(&lt;/?)([\w.:-]+)", r'\1<span class="k-k">\2</span>', s)
        return re.sub(r"(&lt;!--.*?--&gt;)", r'<span class="k-c">\1</span>', s, flags=re.S)
    if lang in ("properties",):
        return "\n".join(f'<span class="k-c">{html.escape(l)}</span>' if l.lstrip().startswith("#") else
                         re.sub(r"^([^=]+)=", r'<span class="k-k">\1</span>=', html.escape(l)) for l in src.split("\n"))
    return html.escape(src)


def code_block(src, lang="java", title=None, new_lines=(), start=1, cls=""):
    lines = hl(src.rstrip("\n"), lang).split("\n")
    rows = []
    for n, l in enumerate(lines, start):
        c = ' class="new"' if n in new_lines else ""
        rows.append(f'<span{c} data-n="{n}">{l or " "}</span>')
    t = f'<div class="code-title"><span>{html.escape(title)}</span><button class="wrap-btn" type="button" aria-label="Wrap long lines">wrap</button></div>' if title else ""
    return f'<figure class="code {cls}">{t}<pre tabindex="0"><code class="lang-{lang}">{"".join(rows)}</code></pre></figure>'


def lang_of(path):
    return {".java": "java", ".xml": "xml", ".properties": "properties", ".html": "html"}.get(Path(path).suffix, "text")


# ---------------------------------------------------------------- directives parsing
def parse_blocks(lines):
    """Return list of ('md', text) or ('dir', name, args, children)."""
    out, buf, i = [], [], 0
    while i < len(lines):
        m = re.match(r"^(\s*):::\s*([\w-]+)\s*(.*)$", lines[i])
        if m:
            if buf: out.append(("md", "\n".join(buf))); buf = []
            name, args, depth, j, inner = m.group(2), m.group(3).strip(), 1, i + 1, []
            while j < len(lines):
                if re.match(r"^\s*:::\s*[\w-]+", lines[j]): depth += 1
                elif re.match(r"^\s*:::\s*$", lines[j]):
                    depth -= 1
                    if depth == 0: break
                inner.append(lines[j]); j += 1
            if depth: problem(f"unclosed ::: {name}")
            out.append(("dir", name, args, inner))
            i = j + 1
        else:
            buf.append(lines[i]); i += 1
    if buf: out.append(("md", "\n".join(buf)))
    return out


def kv(lines):
    """key: value lines; a key with empty value collects following lines until the next key."""
    d, key = {}, None
    for l in lines:
        m = re.match(r"^([a-z][\w-]*):\s?(.*)$", l)
        if m and m.group(1) in KEYS:
            key = m.group(1)
            d.setdefault(key, []).append(m.group(2))
        elif key:
            d[key][-1] += "\n" + l
    return {k: [x.strip() for x in v] for k, v in d.items()}


KEYS = {"plain", "textbook", "letters", "confused", "read", "term", "q", "answer", "accept", "unit", "choice",
        "hint", "solution", "mistake", "kind", "keys", "card", "lanes", "goal", "expect", "front", "back",
        "after", "check", "say", "ask", "points", "marks", "model", "time", "promise", "skip", "story", "fix",
        "symptom", "undo", "title", "file", "from", "show", "src", "caption"}


def args_of(s):
    d, pos = {}, []
    for m in re.finditer(r'(\w[\w-]*)=("([^"]*)"|\S+)|(\S+)', s):
        if m.group(1): d[m.group(1)] = m.group(3) if m.group(3) is not None else m.group(2)
        else: pos.append(m.group(4))
    d["_pos"] = pos
    return d


# ---------------------------------------------------------------- renderer
class Chapter:
    def __init__(self, book, path):
        self.book, self.path = book, path
        txt = path.read_text(encoding="utf-8")
        m = re.match(r"^\+\+\+\n(.*?)\n\+\+\+\n", txt, re.S)
        self.meta = tomllib.loads(m.group(1)) if m else {}
        self.body = txt[m.end():] if m else txt
        self.num = self.meta.get("num")
        self.slug = f"ch{self.num}"
        self.cur_section = None
        self.worked_kinds = set()
        self.qcount = 0
        self.ph = []
        self.answers = []
        self.pending_gen = {}

    # placeholders keep generated HTML away from Markdown
    def hold(self, h):
        self.ph.append(h)
        return f"\n\nUSPH{len(self.ph) - 1}X\n\n"

    def inline(self, text):
        text = re.sub(r"\{=\s*(.+?)\s*=\}", lambda m: calc(m.group(1)), text)
        def term(m):
            tid, shown = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
            key = slug(tid)
            if key not in self.book.terms:
                problem(f"{self.slug}/{self.cur_section}: [[{tid}]] used before it is defined (or never defined)")
                return shown
            t = self.book.terms[key]
            href = f"#def-{key}" if t["chapter"] == self.slug else f"{t['chapter']}.html#def-{key}"
            return f'<a class="t" href="{href}" data-t="{key}">{shown}</a>'
        return re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", term, text)

    def md(self, text):
        h = markdown.markdown(self.inline(text), extensions=["tables", "fenced_code", "sane_lists", "md_in_html", "attr_list"])
        # fenced code becomes the same numbered, wrappable code box as program listings
        return re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>',
                      lambda m: code_block(html.unescape(m.group(2)), m.group(1) or "text"), h, flags=re.S)

    def render_blocks(self, lines):
        parts = []
        for b in parse_blocks(lines):
            if b[0] == "md":
                parts.append(b[1])
            else:
                parts.append(self.hold(self.directive(b[1], args_of(b[2]), b[3])))
        h = self.md("\n".join(parts))
        for _ in range(3):
            h = re.sub(r"<p>USPH(\d+)X</p>|USPH(\d+)X", lambda m: self.ph[int(m.group(1) or m.group(2))], h)
        return h

    def part(self, name, a, inner_html, title=None, extra=""):
        label = PART_LABELS.get(name, name)
        t = title or a.get("title") or " ".join(a["_pos"])
        head = ""
        if label or t:
            tag = f'<span class="tag tag-{name}">{label}</span>' if label else ""
            head = f'<h3 class="part-h">{tag}{(" " + html.escape(t)) if t else ""}</h3>'
        if name == "keep" and not extra: extra = f'id="{self.cur_section}-keep"'
        return f'<section class="part part-{name}" {extra}>{head}{inner_html}</section>'

    def directive(self, name, a, inner):
        fn = getattr(self, "d_" + name.replace("-", "_"), None)
        if fn:
            return fn(a, inner)
        if name in PART_LABELS:
            if name in ("hood", "fold"):
                t = " ".join(a["_pos"]) or ("Under the hood" if name == "hood" else "More")
                lab = '<span class="tag tag-hood">Under the hood</span> ' if name == "hood" else ""
                return f'<details class="part part-{name}"><summary>{lab}{html.escape(t if name == "fold" else (" ".join(a["_pos"]) or "the design, the real code, an edge case"))}</summary>{self.render_blocks(inner)}</details>'
            out = self.part(name, a, self.render_blocks(inner))
            if name in ("cheat", "fast", "hook"):
                self.book.collect.setdefault(name, []).append((self.slug, self.cur_section, getattr(self, "cur_title", ""), out))
            return out
        problem(f"{self.slug}: unknown directive ::: {name}")
        return self.render_blocks(inner)

    # -- definitions
    def d_define(self, a, inner):
        d = kv(inner)
        tid = a["_pos"][0] if a["_pos"] else slug(d.get("term", ["?"])[0])
        key = slug(tid)
        term = d.get("term", [tid])[0]
        for need in ("plain", "textbook"):
            if need not in d: problem(f"{self.slug}: definition '{term}' has no {need}:")
        rec = {"term": term, "chapter": self.slug, "section": self.cur_section,
               **{k: d[k][0] for k in ("plain", "textbook", "letters", "confused", "read") if k in d}}
        self.book.terms[key] = rec
        rows = []
        for k, lab in (("plain", "In plain words"), ("textbook", "Textbook definition"), ("letters", "The letters"),
                       ("read", "Say it as"), ("confused", "Often confused with")):
            if k in rec:
                rows.append(f'<div class="def-row def-{k}"><dt>{lab}</dt><dd>{self.md(rec[k])}</dd></div>')
        return (f'<article class="defcard" id="def-{key}"><h4><span class="tag tag-def">Definition</span> {html.escape(term)}</h4>'
                f'<dl>{"".join(rows)}</dl></article>')

    # -- worked examples
    def d_worked(self, a, inner):
        kind = a.get("kind")
        if kind: self.worked_kinds.add(kind)
        else: problem(f"{self.slug}/{self.cur_section}: worked example without kind=")
        body = self.render_blocks(inner)
        if "Final:" not in "\n".join(inner) and "<strong>Final:</strong>" not in body:
            problem(f"{self.slug}/{self.cur_section}: worked example '{a.get('title', '')}' has no Final: line")
        return self.part("worked", a, body)

    def d_example(self, a, inner):
        """W3: a worked example from variables + template steps (see understudy/example.py)."""
        from understudy import example as ex
        spec = ex.parse(inner)
        kind = a.get("kind")
        if not kind: problem(f"{self.slug}/{self.cur_section}: example without kind=")
        self.worked_kinds.add(kind)
        if not spec.get("final"): problem(f"{self.slug}/{self.cur_section}: example has no final:")
        eid = a.get("id") or f"ex-{self.cur_section}-{len(self.worked_kinds)}"
        try:
            out = self.part("worked", a, ex.render(spec, eid, self.md))
        except Exception as e:
            problem(f"{self.slug}/{self.cur_section}: example {eid} failed to compute: {e}")
            return ""
        if spec.get("practice"):
            self.pending_gen[eid] = (ex, spec, kind)       # placed later by `::: q from=<id>` in "Your turn"
        return out

    def gen_question(self, ex, spec, kind):
        self.qcount += 1
        self.sec_q = getattr(self, "sec_q", 0) + 1
        qid = f"{self.slug}-{self.cur_section}-q{self.qcount}"
        qlabel = f"Q{self.cur_num}.{self.sec_q}" if getattr(self, "cur_num", "") else f"Q{self.qcount}"
        q, ans, sol, hints, gen = ex.practice(spec, qid, self.md)
        if len(hints) < 2: problem(f"{qid}: needs two hints (hint ladder)")
        gen["mistakes"] = [[e, ex.render_tpl(m, gen["start"], self.md)] for e, m in gen["mistakes"]]
        data = {"id": qid, "type": "number", "answer": ans, "accept": [], "unit": "", "hints": hints, "solution": sol,
                "mistakes": [], "choices": [], "keys": [], "q": strip_tags(q), "gen": gen}
        self.book.questions.append({"id": qid, "section": self.cur_section, "chapter": self.slug})
        self.answers.append((qlabel, sol))
        qhtml = (f'<div class="q gen" id="{qid}" data-q="{html.escape(json.dumps(data, ensure_ascii=False))}">'
                f'<div class="q-text"><span class="qnum">{qlabel}</span>{q}</div>'
                f'<div class="ansrow"><input class="ans" type="text" inputmode="decimal" aria-label="Your answer"></div>'
                f'<div class="q-btns"><button class="btn check" type="button">Check</button>'
                f'<button class="btn ghost reveal" type="button">Show solution</button>'
                f'<button class="btn ghost newnums" type="button">New numbers</button>'
                f'<button class="btn ghost askai" type="button" title="Copy a ready prompt for any chatbot">Ask any AI</button></div>'
                f'<div class="q-fb" aria-live="polite"></div></div>')
        self.book.qhtml.append(qhtml)
        return qhtml

    def d_steps(self, a, inner):
        """One operation per row: 'what | why' lines."""
        rows = []
        for l in inner:
            if not l.strip(): continue
            if "|" in l:
                what, why = l.split("|", 1)
                rows.append(f'<li><div class="st-what">{self.md(what.strip())}</div><div class="st-why">{self.md(why.strip())}</div></li>')
            else:
                rows.append(f'<li class="st-final">{self.md(l.strip())}</li>')
        return f'<ol class="steps">{"".join(rows)}</ol>'

    # -- questions
    def d_q(self, a, inner):
        if "from" in a:
            if a["from"] not in self.pending_gen:
                problem(f"{self.slug}/{self.cur_section}: ::: q from={a['from']} names no example above it"); return ""
            return self.gen_question(*self.pending_gen.pop(a["from"]))
        d = kv(inner)
        self.qcount += 1
        self.sec_q = getattr(self, "sec_q", 0) + 1
        qid = f"{self.slug}-{self.cur_section}-q{self.qcount}"
        qlabel = f"Q{self.cur_num}.{self.sec_q}" if getattr(self, "cur_num", "") else f"Q{self.qcount}"
        typ = a.get("type", "text")
        kind = a.get("kind")
        if kind and kind not in self.worked_kinds:
            problem(f"{qid}: question of kind '{kind}' has no worked example before it")
        if not kind and typ in ("number",):
            problem(f"{qid}: numeric question without kind=")
        qtext = d.get("q", [""])[0]
        if re.search(r"\b(as above|the previous|that one|as before|same (question|example|numbers|values))\b", qtext, re.I):
            problem(f"{qid}: question may not stand alone (refers to 'same/above/previous')", "warn")
        spec = {"id": qid, "type": typ, "answer": d.get("answer", [""])[0], "accept": d.get("accept", []),
                "unit": d.get("unit", [""])[0], "hints": [self.md(h) for h in d.get("hint", [])],
                "solution": self.md(d.get("solution", [""])[0]),
                "mistakes": [m.split("=>", 1) for m in d.get("mistake", []) if "=>" in m],
                "choices": d.get("choice", []), "keys": [k.strip() for line in d.get("keys", []) for k in line.split(" | ")], "q": strip_md(qtext)}
        spec["mistakes"] = [[x.strip(), self.md(y.strip())] for x, y in spec["mistakes"]]
        if spec["answer"].startswith("="):
            spec["answer"] = calc(spec["answer"][1:]).replace(",", "")
        if len(spec["hints"]) < 2: problem(f"{qid}: needs two hints (hint ladder)")
        if not d.get("solution"): problem(f"{qid}: needs a solution")
        self.book.questions.append({"id": qid, "section": self.cur_section, "chapter": self.slug})
        self.answers.append((qlabel, spec["solution"]))
        if typ == "choice":
            opts = "".join(f'<label class="opt"><input type="radio" name="{qid}" value="{i}"> <span>{self.md(c)}</span></label>'
                           for i, c in enumerate(spec["choices"]))
            field = f'<div class="opts" role="radiogroup">{opts}</div>'
        elif typ == "explain":
            field = f'<textarea class="ans" rows="4" aria-label="Your answer"></textarea>'
        else:
            im = 'inputmode="decimal"' if typ == "number" else 'autocapitalize="off" autocomplete="off" spellcheck="false"'
            unit = f'<span class="unit">{html.escape(spec["unit"])}</span>' if spec["unit"] else ""
            field = f'<div class="ansrow"><input class="ans" type="text" {im} aria-label="Your answer">{unit}</div>'
        data = html.escape(json.dumps(spec, ensure_ascii=False))
        qhtml = (f'<div class="q" id="{qid}" data-q="{data}"><div class="q-text"><span class="qnum">{qlabel}</span>{self.md(qtext)}</div>{field}'
                f'<div class="q-btns"><button class="btn check" type="button">Check</button>'
                f'<button class="btn ghost reveal" type="button">Show solution</button>'
                f'<button class="btn ghost askai" type="button" title="Copy a ready prompt for any chatbot">Ask any AI</button></div>'
                f'<div class="q-fb" aria-live="polite"></div></div>')
        self.book.qhtml.append(qhtml)
        return qhtml

    # -- flashcards inside keep
    def d_cards(self, a, inner):
        items = []
        for l in inner:
            if "||" in l:
                f, b = [x.strip() for x in l.split("||", 1)]
                cid = "c" + hashlib.sha1((self.slug + f).encode()).hexdigest()[:10]
                self.book.cards.append({"id": cid, "f": self.md(f), "b": self.md(b), "section": self.cur_section, "chapter": self.slug})
                items.append(f'<li><details><summary>{self.md(f)}</summary>{self.md(b)}</details></li>')
        return f'<div class="cards"><h4>Flashcards <a class="small" href="review.html">(review them on schedule)</a></h4><ul class="cardlist">{"".join(items)}</ul></div>'

    # -- code
    def d_code(self, a, inner):
        """::: code path [from=otherpath] [title=..] [lines=a-b]  (inner = optional caption markdown)"""
        p = a["_pos"][0]
        src = (self.book.dir / p).read_text(encoding="utf-8")
        self.check_features(src, p)
        new = set()
        if "from" in a:
            old = (self.book.dir / a["from"]).read_text(encoding="utf-8").split("\n")
            sm = difflib.SequenceMatcher(a=old, b=src.split("\n"), autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag in ("replace", "insert"):
                    new.update(range(j1 + 1, j2 + 1))
        title = a.get("title") or p.split("/code/")[-1].split("/")[-1]
        cap = self.render_blocks(inner) if inner else ""
        legend = '<p class="legend"><span class="new-swatch"></span> new or changed lines</p>' if new else ""
        return code_block(src, lang_of(p), title, new) + legend + cap

    def check_features(self, src, where):
        """W14: every language feature the shown code uses must be assumed, or taught at or before this section."""
        feats = self.book.meta.get("features", {})
        if not feats:
            return
        known = set(self.book.meta.get("assumed_features", [])) | self.book.features_taught
        for name, rx in feats.items():
            if name not in known and re.search(rx, re.sub(r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\])*\"", " ", src, flags=re.S)):
                problem(f"{self.slug}/{self.cur_section}: code {where} uses '{name}' before any section teaches it "
                        f"(add code={name} to the section that explains it, or code_glosses={name} where it is only glossed)", "warn")
                self.book.features_taught.add(name)   # report each feature once

    def d_src(self, a, inner):
        if a["_pos"] and a["_pos"][0] == "java":
            self.check_features("\n".join(inner), "(listing)")
        """Inline code listing written in the chapter: ::: src java title=..."""
        lang = a["_pos"][0] if a["_pos"] else "text"
        return code_block("\n".join(inner), lang, a.get("title"))

    def d_run(self, a, inner):
        rid = a["_pos"][0]
        r = self.book.runs.get(rid)
        if not r:
            problem(f"{self.slug}: run {rid} has no result (not run)")
            return f'<div class="term notrun"><b>Not run.</b> This output could not be produced here; run it yourself.</div>'
        spec = self.book.run_specs.get(rid)
        if spec is None: problem(f"run {rid} is not in runs.toml")
        show = a.get("show", "both")
        cut = int(a["cut"]) if "cut" in a else None
        blocks = []
        def term(label, cmd_lines, cls=""):
            return f'<figure class="term {cls}"><figcaption><span>{label}</span><button class="wrap-btn" type="button" aria-label="Wrap long lines">wrap</button></figcaption><pre tabindex="0">{cmd_lines}</pre></figure>'
        def fmt(cmd, out):
            o = out
            if "from" in a and a["from"] in o:
                o = "… (earlier lines cut)\n" + o[o.index(a["from"]):]
            elif "from" in a:
                problem(f"run {rid}: from={a['from']!r} not found in the output")
            if "tail" in a:
                lines = o.split("\n")
                if len(lines) > int(a["tail"]):
                    o = "… (earlier lines cut)\n" + "\n".join(lines[-int(a["tail"]):])
            if cut and o.count("\n") > cut:
                o = "\n".join(o.split("\n")[:cut]) + "\n… (cut here; the rest is in the full log)"
            return f'<span class="prompt">$ </span><span class="cmd">{html.escape(display_cmd(cmd))}</span>\n{html.escape(o)}'
        if "server" in r and show in ("both", "server"):
            sv = r["server"]
            tail = "\n<span class=\"meta\">(server stopped here; on your computer, press Ctrl+C)</span>" if sv.get("stopped_by_runner") else ""
            blocks.append(term(a.get("label1", "Terminal 1 · the server"), fmt(sv["cmd"], sv["out"]) + tail, "t-server"))
        if show in ("both", "steps"):
            steps = r["steps"]
            if "step" in a: steps = [steps[int(a["step"]) - 1]]
            if steps:
                blocks.append(term(a.get("label2", "Terminal 2 · you" if "server" in r else "Terminal"),
                                   "\n\n".join(fmt(s["cmd"], s["out"]) for s in steps), "t-client"))
        stamp = f'<p class="stamp">Real output · run on {r["when"]}{(" · " + r["tools"]) if r.get("tools") else ""}</p>'
        return f'<div class="runs">{"".join(blocks)}{stamp}</div>'

    # -- try it first
    def d_try(self, a, inner):
        d = kv(inner)
        hints = "".join(f'<details class="hint"><summary>Hint {i}</summary>{self.md(h)}</details>' for i, h in enumerate(d.get("hint", []), 1))
        exp = f'<p class="small">Expected output:</p><pre class="expect">{html.escape(d["expect"][0])}</pre>' if "expect" in d else ""
        if len(d.get("hint", [])) < 3: problem(f"{self.slug}/{self.cur_section}: try-it-first needs a three-step hint ladder")
        return self.part("box", a, f'<p><span class="tag tag-try">Try it first</span> {self.md(d.get("goal", [""])[0])}</p><p class="small try-note">The finished code comes right after this box: try before you scroll.</p>{exp}<div class="ladder">{hints}</div>')

    # -- sequence animation (stepper)
    def d_seq(self, a, inner):
        d = kv([l for l in inner if l.startswith("lanes:")])
        lanes = [x.strip() for x in d["lanes"][0].split("|")]
        steps = []
        for l in inner:
            if l.startswith("lanes:") or not l.strip(): continue
            cap = ""
            if "//" in l: l, cap = l.split("//", 1)
            m = re.match(r"^\s*(.+?)\s*(->|--x|-->)\s*(.+?)\s*:\s*(.*)$", l)
            if m:
                steps.append({"from": lanes.index(m.group(1)), "to": lanes.index(m.group(3)), "kind": m.group(2),
                              "msg": m.group(4), "cap": self.md(cap.strip())})
                continue
            m = re.match(r"^\s*@\s*(.+?)\s*:\s*(.*)$", l)
            if m:
                steps.append({"at": lanes.index(m.group(1)), "msg": m.group(2), "cap": self.md(cap.strip())})
        spec = html.escape(json.dumps({"lanes": lanes, "steps": steps}, ensure_ascii=False))
        # print/no-JS fallback: the full list
        li = "".join(f'<li><b>{html.escape(lanes[s["from"]]) + " → " + html.escape(lanes[s["to"]]) if "from" in s else html.escape(lanes[s["at"]])}</b>: '
                     f'<code>{html.escape(s["msg"])}</code>{(" — " + strip_tags(s["cap"])) if s["cap"] else ""}</li>' for s in steps)
        title = a.get("title", "")
        return (f'<div class="seq" data-seq="{spec}" aria-label="{html.escape(title)}"><div class="seq-stage"></div>'
                f'<ol class="seq-fallback">{li}</ol></div>')

    def d_frames(self, a, inner):
        """Generic stepper: frames separated by '---'."""
        frames, cur = [], []
        for l in inner:
            if l.strip() == "---": frames.append(cur); cur = []
            else: cur.append(l)
        frames.append(cur)
        fs = "".join(f'<div class="frame">{self.render_blocks(f)}</div>' for f in frames)
        return f'<div class="frames" data-frames="{len(frames)}">{fs}</div>'

    def d_widget(self, a, inner):
        name = a["_pos"][0]
        cfg = "\n".join(inner).strip() or "{}"
        json.loads(cfg)
        return f'<div class="widget" data-widget="{name}" data-cfg="{html.escape(cfg)}"><noscript>This widget needs JavaScript.</noscript></div>'

    def d_figure(self, a, inner):
        """W4: a figure from a text spec (docs/FIGURE-SPEC.md); problems found by figure.check fail the build."""
        from understudy import figure
        spec = "\n".join(inner)
        try:
            svg = figure.render(spec)
        except figure.FigureError as e:
            problem(f"{self.slug}/{self.cur_section}: figure: {e}")
            return ""
        for p in figure.check(svg):
            problem(f"{self.slug}/{self.cur_section}: figure: {p}")
        cap = a.get("caption", "")
        return f'<figure class="fig">{svg}{("<figcaption>" + self.inline(html.escape(cap)) + "</figcaption>") if cap else ""}</figure>'

    def d_explore(self, a, inner):
        """W3 follow-up: sliders, live outputs and a chart (runtime/explore.js). The static chart for print is drawn by
        the same JS at build time; every value is computed again by the Python maths engine and must agree."""
        import subprocess
        from understudy import uxl
        text = "explore: " + " ".join(f'{k}="{v}"' if " " in v else f"{k}={v}" for k, v in a.items() if k != "_pos") + "\n" + "\n".join(inner)
        r = subprocess.run(["node", str(Path(__file__).parent / "explore_run.js")], input=json.dumps([{"text": text}]),
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            problem(f"{self.slug}/{self.cur_section}: explore failed: {r.stderr.strip()[:200]}"); return ""
        res = json.loads(r.stdout)[0]
        if "fatal" in res:
            problem(f"{self.slug}/{self.cur_section}: explore: {res['fatal']}"); return ""
        for e in res["errors"]:
            problem(f"{self.slug}/{self.cur_section}: explore {a.get('id')}: {e}")
        env = {i["name"]: i["def"] for i in res["spec"]["ins"]}
        for s in res["spec"]["lets"] + [o for o in res["spec"]["outs"] if o.get("expr")]:
            try:
                env[s["name"]] = v = uxl.calc(s["expr"], env)
            except uxl.UxlError as e:
                problem(f"explore {a.get('id')}: {s['name']}: {e}"); continue
            js = res["env"].get(s["name"])
            same = (isinstance(v, list) and isinstance(js, list) and len(v) == len(js) and all(abs(x - y) <= 1e-9 * max(1, abs(x)) for x, y in zip(v, js))) \
                or (not isinstance(v, list) and js is not None and abs(v - js) <= 1e-9 * max(1, abs(v)))
            if not same: problem(f"explore {a.get('id')}: {s['name']}: the page computes {js}, the book {v}")
        return (f'<figure class="fig explore-fig" data-explore="{html.escape(text)}">{res["svg"]}'
                f'<figcaption>{html.escape(res["caption"])}</figcaption></figure>')

    def d_svg(self, a, inner):
        cap = a.get("caption", "")
        return f'<figure class="fig">{chr(10).join(inner)}{("<figcaption>" + self.inline(html.escape(cap)) + "</figcaption>") if cap else ""}</figure>'

    def d_readiness(self, a, inner):
        """lines: question || answer || skip-target-id"""
        rows = []
        for l in inner:
            if "||" not in l: continue
            q, ans, tgt = [x.strip() for x in (l.split("||") + ["", ""])[:3]]
            rows.append(f'<li><details><summary>{self.md(q)}</summary>{self.md(ans)}{(f"<p><a class=\"btn small\" href=\"#{tgt}\">I knew that: skip to {tgt}</a></p>") if tgt else ""}</details></li>')
        return f'<div class="readiness"><h4>Check yourself</h4><p class="small">The first question checks what this chapter needs. The others are what you will be able to answer by the end; if you already can, the link skips you ahead.</p><ol>{"".join(rows)}</ol></div>'

    # -- sections
    def render(self):
        secs = re.split(r"(?m)^## ", self.body)
        intro, out, toc = secs[0], [], []
        self.cur_section = "intro"
        out.append(self.render_blocks(intro.split("\n")))
        for s in secs[1:]:
            lines = s.split("\n")
            title = lines[0].strip()
            meta = {}
            if len(lines) > 1 and lines[1].startswith("{"):
                meta = args_of(lines[1].strip("{} "))
                lines = lines[2:]
            else:
                lines = lines[1:]
            sid = meta.get("id") or slug(title)
            self.cur_num = title.split(" ")[0] if re.match(r"^\d+(\.\d+)+$", title.split(" ")[0]) else ""
            self.sec_q = 0
            self.cur_section = sid
            self.cur_title = title
            teaches = [slug(x) for x in meta.get("teaches", "").split(",") if x]
            needs = [slug(x) for x in meta.get("needs", "").split(",") if x]
            if len(teaches) > 3: problem(f"{self.slug}/{sid}: teaches {len(teaches)} terms (max 3)")
            new_feats = [x for x in meta.get("code", "").split(",") if x
                         and not any(x.rstrip("s") in t for t in teaches)]   # "annotations" taught as the term "annotation" is one idea
            if len(teaches) + len(new_feats) > 4:   # measured: overloaded sections are what costly fix passes restructure
                problem(f"{self.slug}/{sid}: {len(teaches)} terms + {len(new_feats)} language features = "
                        f"{len(teaches) + len(new_feats)} new things (max 4): split the section", "warn")
            kind = meta.get("kind", "lesson")
            if kind == "lesson":
                self.book.sections.append({"id": sid, "title": re.sub(r"^\d+(\.\d+)*\s+", "", title), "num": title.split(" ")[0],
                                           "chapter": self.slug, "teaches": teaches, "needs": needs, "time": int(meta.get("time", 20))})
            self.book.features_taught.update(x for x in (meta.get("code", "") + "," + meta.get("code_glosses", "")).split(",") if x)
            body = self.render_blocks(lines)
            self.book.glossed.update(slug(x) for x in meta.get("glosses", "").split(",") if x)
            body = autolink(self.book, body, sid, self.slug)
            if kind == "lesson":
                for t in teaches:
                    if t not in self.book.terms or self.book.terms[t]["section"] != sid:
                        problem(f"{self.slug}/{sid}: teaches '{t}' but has no definition card for it")
                present = set(re.findall(r'class="part part-(\w+)', body))
                for must in ("question", "breath", "build", "names", "why", "worked", "turn", "wrong", "keep"):
                    if must not in present: problem(f"{self.slug}/{sid}: missing part '{must}'", "warn")
            toc.append((sid, title, kind))
            out.append(f'<section class="sec sec-{kind}" id="{sid}" data-sec="{sid}"><h2><a href="#{sid}">{html.escape(title)}</a></h2>{body}'
                       + (f'<button class="lost" type="button" data-sec="{sid}">Lost me here</button>' if kind == "lesson" else "") + "</section>")
        return "\n".join(out), toc


SKIP_TAGS = {"a", "code", "pre", "h1", "h2", "h3", "h4", "svg", "figcaption", "summary", "dt", "article", "button", "label", "select", "textarea", "script"}


def distinctive(term):
    """Terms that cannot be ordinary English words: acronyms, hyphenated names, annotations."""
    return bool(re.search(r"[A-Z]{2,}|-|@|\d", term))


def autolink(book, body, sid, chslug):
    """Link the first use of each earlier-defined term in a section to its card; warn when a distinctive term
    appears before the section that defines it."""
    order = {s["id"]: i for i, s in enumerate(book.sections)}
    here = order.get(sid)
    if here is None:
        return body
    earlier = [(k, t) for k, t in book.terms.items() if order.get(t["section"], 10**6) < here]
    sec_pos = {sec: i for i, sec in enumerate(book.all_sections)}
    later = [(k, t) for k, t in book.term_index.items() if sec_pos.get(t["section"], -1) > sec_pos.get(sid, 10**6) and distinctive(t["term"]) and k not in book.glossed]
    parts = re.split(r"(<[^>]+>)", body)
    stack, done = [], set()
    for i, part in enumerate(parts):
        if part.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m and not part.endswith("/>"):
                tag = m.group(2).lower()
                if m.group(1):
                    if tag in stack:
                        while stack and stack.pop() != tag:
                            pass
                elif tag not in ("br", "img", "input", "hr", "path", "rect", "circle", "line"):
                    stack.append(tag)
            continue
        if not part.strip() or SKIP_TAGS & set(stack):
            continue
        for k, t in sorted(earlier, key=lambda kt: -len(kt[1]["term"])):
            if k in done:
                continue
            name = t["term"].lstrip("@")
            flags = 0 if distinctive(t["term"]) else re.I
            m = re.search(r"(?<![\w@/.-])(" + re.escape(name) + r")(?![\w-])", part, flags)
            if m:
                href = f"#def-{k}" if t["chapter"] == chslug else f"{t['chapter']}.html#def-{k}"
                part = part[:m.start()] + f'<a class="t" href="{href}" data-t="{k}">{m.group(1)}</a>' + part[m.end():]
                done.add(k)
        for k, t in later:
            if re.search(r"(?<![\w@/.-])" + re.escape(t["term"].lstrip("@")) + r"(?![\w-])", part):
                problem(f"{chslug}/{sid}: '{t['term']}' is used before section {t['section']} defines it", "warn")
                later = [x for x in later if x[0] != k]
        parts[i] = part
    return "".join(parts)


def strip_md(s):
    return re.sub(r"[*_`]|\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", lambda m: (m.group(2) or m.group(1) or ""), s)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def display_cmd(cmd):
    return re.sub(r"python \S*(?:tools|understudy)/browse.py (\S+)", r"(open \1 in a web browser)", cmd)


# ---------------------------------------------------------------- page shell
def page(book, title, body, rel="", extra_head="", cls="", data=None):
    data_tag = f'<script id="us-data" type="application/json">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script>' if data else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="color-scheme" content="light dark">
<link rel="stylesheet" href="{rel}../assets/us.css"><link rel="stylesheet" href="{rel}../assets/us-v2.css"><link rel="stylesheet" href="{rel}../assets/us-dark.css"><link rel="stylesheet" href="{rel}../assets/us-print.css">
<link rel="manifest" href="{rel}../manifest.webmanifest">
<link rel="icon" href="{rel}../assets/icon.svg" type="image/svg+xml">
{extra_head}</head>
<body class="{cls}" data-book="{book.name}">
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="brand" href="{rel}index.html"><span class="logo">U</span><span class="bt">{html.escape(book.meta['title'])}</span></a>
<nav class="topnav"><a href="{rel}index.html#map">Map</a><a href="{rel}review.html">Review</a><a href="{rel}glossary.html">Glossary</a>
<button class="btn ghost" id="menu-btn" type="button" aria-label="Settings and progress">⋯</button></nav></header>
<main id="main">{body}</main>
<div id="sheet" class="sheet" hidden><div class="sheet-card" role="dialog" aria-modal="true"><button class="sheet-x" type="button" aria-label="Close">×</button><div class="sheet-body"></div></div></div>
{data_tag}<script src="{rel}../assets/uxl.js"></script><script src="{rel}../assets/plot.js"></script><script src="{rel}../assets/explore.js"></script><script src="{rel}../assets/us.js"></script>{'<script src="widgets.js"></script>' if (book.dir / "widgets.js").exists() else ""}
</body></html>"""


def build(name):
    book = Book(name)
    out = SITE / name
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    (SITE / "assets").mkdir(parents=True, exist_ok=True)
    for f in RUNTIME.glob("*"):
        if f.is_file(): shutil.copy(f, SITE / "assets" / f.name)
    if (RUNTIME / "fonts").exists():   # bundled so a book looks the same offline (all OFL-1.1, via Fontsource 5.3.1)
        shutil.copytree(RUNTIME / "fonts", SITE / "assets" / "fonts", dirs_exist_ok=True)
    if (book.dir / "widgets.js").exists(): shutil.copy(book.dir / "widgets.js", out / "widgets.js")
    chapters = [Chapter(book, book.dir / f"{c}.md") for c in book.meta["chapters"] if (book.dir / f"{c}.md").exists()]
    # pre-scan: where is every term defined? (so a term used *before* its section can be caught)
    book.term_index, book.all_sections = {}, []
    for ch in chapters:
        cur = None
        lines = ch.body.split("\n")
        for i, l in enumerate(lines):
            if l.startswith("## "):
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                cur = args_of(nxt.strip("{} ")).get("id") if nxt.startswith("{") else slug(l[3:])
                book.all_sections.append(cur)
            m = re.match(r"^\s*:::\s*define\s+(\S+)", l)
            if m:
                term = next((x.split(":", 1)[1].strip() for x in lines[i + 1:i + 4] if x.startswith("term:")), m.group(1))
                book.term_index[slug(m.group(1))] = {"term": term, "section": cur}
    rendered = []
    for ch in chapters:
        body, toc = ch.render()
        rendered.append((ch, body, toc))
    # graph checks
    taught = {}
    for s in book.sections:
        for t in s["teaches"]: taught[t] = s["id"]
    order = {s["id"]: i for i, s in enumerate(book.sections)}
    for s in book.sections:
        for n in s["needs"]:
            src = taught.get(n)
            if src is None and n not in book.meta.get("assumed", []):
                close = difflib.get_close_matches(n, list(taught) + list(book.meta.get("assumed", [])), n=3)
                problem(f"{s['id']}: needs '{n}', which no section teaches and book.toml `assumed` does not list"
                        + (f" (did you mean {', '.join(close)}?)" if close else " (needs= takes term ids, as in teaches=)"))
            elif src and order[src] >= order[s["id"]]:
                problem(f"{s['id']}: needs '{n}', taught later in {src} (cycle or wrong order)")
    graph = {"sections": book.sections, "taught": taught, "chapters": [
        {"id": ch.slug, "num": ch.num, "title": ch.meta.get("title", ""), "colour": book.meta.get("colours", ["#ff5c39"])[i % 8]}
        for i, ch in enumerate(chapters)]}
    common = {"book": name, "graph": graph, "terms": book.terms,
              "cards": book.cards, "questions": book.questions}
    book_parts = []
    for ch, body, toc in rendered:
        nav = "".join(f'<li class="toc-{k}"><a href="#{sid}">{html.escape(t)}</a></li>' for sid, t, k in toc)
        i = chapters.index(ch)
        prev = f'<a class="btn ghost" href="{chapters[i-1].slug}.html">← Chapter {chapters[i-1].num}</a>' if i else '<span></span>'
        nxt = f'<a class="btn" href="{chapters[i+1].slug}.html">Chapter {chapters[i+1].num} →</a>' if i + 1 < len(chapters) else '<span></span>'
        head = (f'<div class="ch-head" style="--chc:{graph["chapters"][i]["colour"]}"><p class="kicker">Chapter {ch.num}</p><h1>{html.escape(ch.meta.get("title", ""))}</h1>'
                f'<p class="promise">{ch.md(ch.meta.get("promise", ""))}</p><p class="meta">About {html.escape(ch.meta.get("time", ""))} </p><p class="printrow"><button type="button" class="btn ghost small" data-print>Print chapter</button> <a class="btn ghost small" href="print-book.html">Print book</a> <a class="btn ghost small" href="deck-{ch.slug}.html">Flashcard deck</a> <a class="btn ghost small" href="cheat-{ch.slug}.html">Cheat sheet</a></p></div>'
                f'<details class="toc" open><summary>In this chapter</summary><ol>{nav}</ol></details>')
        answers = "".join(f'<li><b>{lab}</b> {sol}</li>' for lab, sol in ch.answers)
        foot = (f'<section class="print-only print-answers"><h2>Answers to "Your turn"</h2><ol class="ans-list">{answers}</ol></section>'
                f'<nav class="ch-nav">{prev}{nxt}</nav>')
        (out / f"{ch.slug}.html").write_text(page(book, f"{ch.meta.get('title')} · {book.meta['title']}", head + body + foot, data=common, cls="chapter"), encoding="utf-8")
        note = '<p class="print-note small">Print edition: press Ctrl+P (or Share → Print on a phone). Answers to every question are at the end. <a href="print/' + ch.slug + '.pdf">Ready-made PDF</a> if this chapter has one.</p>'
        (out / f"print-{ch.slug}.html").write_text(page(book, f"Print · {ch.meta.get('title')}", head + note + body + foot, data=common, cls="chapter print-edition"), encoding="utf-8")
        book_parts.append(f'<div class="book-part">{head}{body}<section class="print-only print-answers"><h2>Answers to "Your turn", chapter {ch.num}</h2><ol class="ans-list">{answers}</ol></section></div>')
        # the chapter's full flashcard deck (every card, every memory hook): cut-out cards when printed
        cards = [c for c in book.cards if c["chapter"] == ch.slug]
        hooks = [h for c, _, _, h in book.collect.get("hook", []) if c == ch.slug]
        deck = "".join(f'<li class="fc"><div class="fc-f"><span class="fc-n">{k}</span>{c["f"]}</div><div class="fc-b">{c["b"]}</div></li>' for k, c in enumerate(cards, 1))
        bar = (f'<div class="sheet-bar"><a class="btn ghost small" href="{ch.slug}.html">← Chapter {ch.num}</a>'
               f'<button type="button" class="btn small" data-print>Print</button><a class="btn ghost small" href="review.html">Review on a schedule</a></div>')
        (out / f"deck-{ch.slug}.html").write_text(page(book, f"Flashcards · chapter {ch.num}", bar +
            f'<h1>Flashcards: chapter {ch.num}</h1><p class="small">{len(cards)} cards: the whole chapter, front and back. On screen, tap a card to turn it. '
            f'Printed, each card is a strip: fold along the dashed line, question outside, answer inside.</p>'
            + (f'<section class="hooks"><h2>Memory hooks</h2>{"".join(hooks)}</section>' if hooks else "")
            + f'<ol class="fc-deck">{deck}</ol>', data=common, cls="chapter deckpage"), encoding="utf-8")
        cheat_html = "".join(h for c, _, _, h in book.collect.get("cheat", []) if c == ch.slug)
        (out / f"cheat-{ch.slug}.html").write_text(page(book, f"Cheat sheet · chapter {ch.num}", bar.replace("Review on a schedule", "Flashcard deck").replace('href="review.html"', f'href="deck-{ch.slug}.html"') +
            f'<h1>Cheat sheet: chapter {ch.num}</h1>{cheat_html or "<p>This chapter has no cheat sheet yet.</p>"}', data=common, cls="chapter sheetpage"), encoding="utf-8")
    # book home
    rows = "".join(f'<li class="chcard" style="--chc:{graph["chapters"][i]["colour"]}"><a href="{ch.slug}.html"><span class="n">{ch.num}</span><span><b>{html.escape(ch.meta.get("title", ""))}</b><br><small>{ch.md(ch.meta.get("promise", "")).replace("<p>", "").replace("</p>", "")}</small></span></a></li>' for i, (ch, _, _) in enumerate(rendered))
    planned = "".join(f'<li class="chcard planned"><span class="n">{i}</span><span><b>{html.escape(t)}</b><br><small>Planned</small></span></li>'
                      for i, t in book.meta.get("planned", []))
    home = (f'<div class="hero"><p class="kicker">A book by Understudy</p><h1>{html.escape(book.meta["title"])}</h1><p class="promise">{html.escape(book.meta.get("promise", ""))}</p>'
            f'<p><a class="btn big" href="{chapters[0].slug}.html">Start chapter 1</a> <a class="btn ghost big" href="plan.html">The plan</a></p>'
            f'<p class="booklinks"><a href="mixed.html">Mixed practice</a> · <a href="review.html">Flashcards</a> · <a href="cheatsheet.html">Book cheat sheet</a> · <a href="shortcuts.html">Shortcuts</a> · <a href="glossary.html">Glossary</a></p></div>'
            f'<section id="map" class="mapsec"><h2>The map</h2><p class="small">Each card is one section; each column is a chapter. Tap a card to see what it needs first and what it unlocks; plan a route to any section.</p><div class="metro" data-metro></div></section>'
            f'<section><h2>Chapters</h2><ol class="chlist">{rows}{planned}</ol></section>')
    (out / "index.html").write_text(page(book, book.meta["title"], home, data=common, cls="home"), encoding="utf-8")
    # plan page
    if (book.dir / "plan.md").exists():
        ptxt = re.sub(r"^---\n.*?\n---\n", "", (book.dir / "plan.md").read_text(encoding="utf-8"), flags=re.S)
        (out / "plan.html").write_text(page(book, "The plan", '<article class="prose">' + markdown.markdown(ptxt, extensions=["tables"]) + "</article>", data=common), encoding="utf-8")
    # glossary
    gl = "".join(f'<article class="defcard" id="{k}"><h4>{html.escape(t["term"])} <a class="small" href="{t["chapter"]}.html#def-{k}">({t["chapter"].replace("ch", "chapter ")})</a></h4>'
                 f'<dl>{"".join(f"<div class=def-row><dt>{lab}</dt><dd>{markdown.markdown(t[f])}</dd></div>" for f, lab in (("plain", "In plain words"), ("textbook", "Textbook definition"), ("letters", "The letters"), ("confused", "Often confused with")) if f in t)}</dl></article>'
                 for k, t in sorted(book.terms.items(), key=lambda kv: kv[1]["term"].lower()))
    (out / "glossary.html").write_text(page(book, "Glossary", f'<h1>Glossary</h1><p>Every official term in the book, A to Z. <input id="gl-filter" type="search" placeholder="Filter…" aria-label="Filter terms"></p><div class="glossary">{gl}</div>', data=common), encoding="utf-8")
    def collected(name, heading, intro):
        items = "".join(f'<section class="sheet-item"><p class="small"><a href="{c}.html#{sid}">{html.escape(t)}</a></p>{h}</section>'
                        for c, sid, t, h in book.collect.get(name, []))
        return f'<h1>{heading}</h1><p>{intro}</p>{items or "<p>None yet.</p>"}'
    (out / "cheatsheet.html").write_text(page(book, "Book cheat sheet", collected("cheat", "Book cheat sheet", "Every chapter's cheat sheet on one page; print it for revision (two columns, black and white). <button type=\"button\" class=\"btn small\" data-print>Print</button>"), data=common, cls="chapter sheetpage"), encoding="utf-8")
    (out / "shortcuts.html").write_text(page(book, "Shortcuts", collected("fast", "Every shortcut, with why it works and when it fails", "Each one is checked against the main method in its section: follow the link to see it worked."), data=common, cls="chapter"), encoding="utf-8")
    (out / "mixed.html").write_text(page(book, "Mixed practice", '<h1>Mixed practice</h1><p id="mixed-note" class="small"></p><div id="mixed">' + "".join(book.qhtml) + '</div>', data=common, cls="chapter mixedpage"), encoding="utf-8")
    (out / "print-book.html").write_text(page(book, f"Print · {book.meta['title']}",
        f'<div class="book-print-bar"><span>The whole book: {len(rendered)} chapters, laid out for paper. Widgets print with their default values.</span>'
        f'<button type="button" class="btn small" data-print>Print book</button></div>' + "".join(book_parts), data=common, cls="chapter print-edition bookprint"), encoding="utf-8")
    (out / "review.html").write_text(page(book, "Review", '<h1>Review</h1><div id="review" class="review"></div>', data=common, cls="reviewpage"), encoding="utf-8")
    # library page (loading screen -> graph of books and chapters), manifest, service worker
    from understudy import shelf
    (out / "shelf.json").write_text(json.dumps(shelf.summary(book, chapters, rendered, graph), ensure_ascii=False), encoding="utf-8")
    (SITE / "index.html").write_text(shelf.page(SITE), encoding="utf-8")
    (SITE / "manifest.webmanifest").write_text(json.dumps({"name": "Understudy", "short_name": "Understudy", "start_url": "./index.html", "display": "standalone",
                                                           "background_color": "#fffaf0", "theme_color": "#111111", "icons": [{"src": "assets/icon.svg", "sizes": "any", "type": "image/svg+xml"}]}), encoding="utf-8")
    files = sorted(str(p.relative_to(SITE)).replace("\\", "/") for p in SITE.rglob("*") if p.is_file() and p.name != "sw.js" and not p.suffix == ".pdf")
    ver = hashlib.sha1("".join(files).encode() + b"".join((SITE / f).read_bytes() for f in files)).hexdigest()[:10]
    (SITE / "sw.js").write_text(f"""const V='us-{ver}',F={json.dumps(files)};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>e.respondWith(caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request))));
""", encoding="utf-8")
    # every script the reader runs must at least parse (a broken widget file once slipped through)
    if shutil.which("node"):
        import subprocess
        for js in [RUNTIME / "us.js"] + ([book.dir / "widgets.js"] if (book.dir / "widgets.js").exists() else []):
            r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
            if r.returncode: problem(f"{js.name} does not parse: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else '?'}")
    errs = [m for s, m in problems if s == "error"]
    warns = [m for s, m in problems if s == "warn"]
    (ROOT / "build-report.txt").write_text("\n".join(f"{s.upper()}: {m}" for s, m in problems) or "clean", encoding="utf-8")
    print(f"build {name}: {len(chapters)} chapters, {len(book.sections)} sections, {len(book.terms)} terms, "
          f"{len(book.questions)} questions, {len(book.cards)} cards -> site/{name}/ | {len(errs)} errors, {len(warns)} warnings (build-report.txt)")
    return 1 if errs else 0


if __name__ == "__main__":
    from understudy.lock import Lock
    with Lock("site"):               # no build while another process reads or writes site/
        code = build(sys.argv[1])
    sys.exit(code)
