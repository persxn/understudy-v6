"""`us lint <book> [chN]`: the mechanical faults that reader attacks kept finding, caught for free (no model).

Each item: line, code, message. Codes (see plugin/skills/write-section/traps.md for why each exists):
  ACRONYM   capital-letter short name (CSRF, BOLA) at its first use in the book, not explained there
  JARGON    a word with an everyday meaning used in its technical sense (bit, token, cookie) before it is explained
  COUNT     "three things:" followed by a list of a different length
  ABSOLUTE  never / nobody / cannot / always / impossible / the only ...: soften it, or give the reason in the sentence
  POWER     `^` inside a prose {= =}: Python reads it as XOR; write **
  AHEAD     a question or "Your turn" uses a word this chapter teaches only in a later section
  FORWARD   the text points to a later section of this chapter (outside the opening and the chapter-end parts)
  SHELL     a command that only works in Git Bash, in a section that never says "Git Bash"
  WIDE      inline code longer than 38 characters: it overflows a phone
  DENSE     one paragraph brings in more than 4 new code names
  POINTER   "Piece 58", "chapter 8's line": a pointer to code the reader cannot see here; name it and show the line
  LONGSENT  a sentence of more than 30 words (one idea per sentence, rule 11)
  LIST      five or more items packed into one sentence: make it a list
  SYNONYM   a word the outline bans in this chapter because another word names the same idea (outline `synonyms`)
An item is a question to the writer, not always a fault: fix it, or leave it and know why.
"""
import re, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# words with an everyday meaning that a 15-year-old will read in the everyday sense (subject-neutral computing set)
JARGON = """bit byte token cookie session authority principal thread socket stream buffer cache kernel shell flag argument
parameter instance field scope context proxy handler payload endpoint schema query index key salt hash heap stack
pool lock commit branch merge deploy container image volume cluster node replica shard bean component profile
property dispatch servlet interceptor aspect advice chain filter claim scope grant realm digest cipher nonce
encode decode serialize literal annotation reflection generic lambda stream callback promise future""".split()

ACRO_OK_DEFAULT = {"OK", "I", "A", "TV", "PC", "USB", "PIN", "ID", "PDF", "AM", "PM", "UK", "USA", "IST", "CPU", "RAM", "OS", "IT", "Q", "FAQ", "NOT", "AND", "OR"}
ABSOLUTE = re.compile(r"\b(never|nobody|no one|impossible|always|guarantees?|guaranteed|for sure|the only|nothing can|every single|completely safe|100%)\b", re.I)
NUMWORD = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
COUNTED = re.compile(r"\b(two|three|four|five|six|seven|eight|nine|ten|[2-9])\s+(?:\w+\s+){0,2}?(things|steps|parts|rules|ways|changes|reasons|mistakes|lines|questions|kinds|jobs|checks|layers|places|facts|ideas|words|files|methods|rows|cases|filters|problems|holes|fixes)\b[^.]*:\s*$", re.I)
BASH_ONLY = [(re.compile(r"(^|[;&|]\s*)[A-Z_][A-Z0-9_]*=\S+\s+\w"), "VAR=value before a command"),
             (re.compile(r"\|\s*tee\b"), "| tee"), (re.compile(r"\$\("), "$( )"), (re.compile(r"(^|\s)export\s+\w+="), "export"),
             (re.compile(r"\\\s*$"), "\\ line continuation"), (re.compile(r"\bgrep\b|\bwc -l\b|\bsed\b|\bhead -"), "grep / wc / sed / head")]
NOT_PROSE = {"code", "src", "run", "svg", "widget", "readiness", "seq", "frames", "figure", "explore", "piece"}
END_KINDS = ("## Lab", "## Field", "## Your piece", "## The whole", "## Reference", "## Practice", "## Cheat")


def strip_code(s):
    return re.sub(r"`[^`]*`", " ", s)


def strip_calc(s):
    return re.sub(r"\{=.*?=\}", " ", s)


def sentences_with(line, rx):
    for sent in re.split(r"(?<=[.!?])\s+", line):
        if rx.search(strip_code(sent)):
            yield sent.strip()


def load(book):
    bdir = ROOT / "books" / book
    meta = tomllib.loads((bdir / "book.toml").read_text(encoding="utf-8"))
    return bdir, meta


def walk(text):
    """Yield (lineno, line, stack, section_index, section_heading, in_fence)."""
    stack, fence, sec, head = [], False, 0, "intro"
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("```"):
            fence = not fence; yield n, line, stack, sec, head, True; continue
        if fence:
            yield n, line, stack, sec, head, True; continue
        m = re.match(r"^\s*:::\s*([\w-]+)", line)
        if m:
            stack = stack + [m.group(1)]; yield n, line, stack, sec, head, False; continue
        if re.match(r"^\s*:::\s*$", line):
            stack = stack[:-1]; continue
        if line.startswith("## "):
            head = line[3:].strip()
            if not line.startswith(END_KINDS):
                sec += 1
        yield n, line, stack, sec, head, False


def explained(line, word):
    """A first use counts as explained when the word is bold, is followed by a bracket, or the sentence says what it is."""
    w = re.escape(word)
    return bool(re.search(rf"\*\*{w}s?\*\*|{w}s?\*\*|\b{w}s?\b\s*\(|\(\s*{w}\b|\b{w}s?\b[^.]{{0,40}}\b(means|is a|is an|is the|are|stands for|short for|is what|is Spring's word)\b|"
                          rf"\b(called|named|known as)\s+(an?\s+|the\s+)?\**{w}", line, re.I))


def lint(book, only=None):
    bdir, meta = load(book)
    chapters = meta.get("chapters", [])
    acro_ok = ACRO_OK_DEFAULT | set(meta.get("acronyms_ok", []))
    jargon = set(JARGON) | set(meta.get("jargon", [])); jargon -= set(meta.get("jargon_ok", []))
    seen_acro, seen_jargon, seen_code, items = set(), set(), set(), {}
    # words a definition or a gloss makes known
    known = set()
    for ch in chapters:
        p = bdir / f"{ch}.md"
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        out = items.setdefault(ch, [])
        mine = ch == only or only is None
        # sections: what each teaches (for AHEAD), in order
        teach = {}
        for k, m in enumerate(re.finditer(r"^\{id=\S+.*?teaches=([\w,-]+)", text, re.M), 1):
            teach[k] = [t.replace("-", " ") for t in m.group(1).split(",") if t]
        defined_here = {}
        for m in re.finditer(r"^::: define (\S+)\s*\nterm: (.+)", text, re.M):
            defined_here[m.group(2).strip().lower()] = text[:m.start()].count("\n") + 1
        para, para_new, para_start, prev_count = [], set(), 0, None
        banned = {}
        op = bdir / "outlines" / f"{ch}.toml"
        if op.exists():
            for group in tomllib.loads(op.read_text(encoding="utf-8")).get("synonyms", []):
                for b in group[1:]:
                    banned[b.lower()] = group[0]
        for n, line, stack, sec, head, fence in walk(text):
            top = set(stack)
            is_end = head.startswith(END_KINDS)
            if fence or (top & NOT_PROSE):
                if mine and (fence or "code" in top) and not is_end:
                    for rx, what in BASH_ONLY:
                        if rx.search(line):
                            out.append((n, "SHELL?", f"{what}: {line.strip()[:60]}"))
                            break
                continue
            if line.startswith(("{id=", "+++", "num =", "title =", "promise =", "time =")) or not line.strip():
                if mine and len(para_new) > 4:
                    out.append((para_start, "DENSE", f"{len(para_new)} new code names in one paragraph: {', '.join(sorted(para_new))[:90]}"))
                para_new, para_start = set(), 0
                continue
            if re.match(r"^\s*([-*]|\d+\.)\s", line):        # each list item is its own paragraph
                if mine and len(para_new) > 4:
                    out.append((para_start, "DENSE", f"{len(para_new)} new code names in one paragraph: {', '.join(sorted(para_new))[:90]}"))
                para_new, para_start = set(), 0
            if not para_start:
                para_start = n
            body = line
            # COUNT: "three things:" then a list
            if prev_count:
                want, start, got = prev_count
                if re.match(r"^([-*]|\d+\.)\s", line):
                    prev_count = (want, start, got + 1)
                elif got and line.startswith((" ", "\t")):
                    pass                      # the item goes on, on the next line
                else:
                    if mine and got and got != want:
                        out.append((start, "COUNT", f"says {want}, the list after it has {got}"))
                    prev_count = None
            m = COUNTED.search(strip_code(line))
            if m:
                w = m.group(1).lower()
                prev_count = (NUMWORD.get(w, int(w) if w.isdigit() else 0), n, 0)
            if not mine:
                # still learn what earlier chapters introduced
                for a in re.findall(r"\b[A-Z]{2,6}s?\b", strip_calc(strip_code(body))):
                    seen_acro.add(a.rstrip("s") if a.endswith("s") and a[:-1].isupper() else a)
                low = strip_code(body).lower()
                for w in jargon:
                    if re.search(rf"\b{w}s?\b", low):
                        seen_jargon.add(w)
                seen_code.update(re.findall(r"`([^`]+)`", body))
                continue
            prose = strip_calc(strip_code(body))
            # POWER
            for calc in re.findall(r"\{=(.*?)=\}", body):
                if "^" in re.sub(r"r?\"[^\"]*\"|r?'[^']*'", "", calc) and "example" not in top:
                    out.append((n, "POWER", f"`^` in {{={calc.strip()[:40]}=}} is XOR in Python: write **"))
            # ACRONYM
            for a in re.findall(r"\b[A-Z][A-Z0-9]{1,5}s?\b", prose):
                base = a[:-1] if a.endswith("s") and a[:-1].isupper() else a
                if base in acro_ok or base in seen_acro or base.isdigit() or not re.search(r"[A-Z]{2}", base):
                    continue
                seen_acro.add(base)
                if not explained(prose, base) and base.lower() not in defined_here:
                    out.append((n, "ACRONYM", f"{base}: first use in the book, not explained here"))
            # JARGON
            low = prose.lower()
            for w in sorted(jargon):
                if w in seen_jargon or not re.search(rf"\b{w}s?\b", low):
                    continue
                seen_jargon.add(w)
                if not explained(prose, w) and w not in defined_here and not any(w in t for ts in teach.values() for t in ts):
                    out.append((n, "JARGON", f"'{w}': first use in the book, everyday word in a technical sense; say what it means here"))
            # ABSOLUTE
            for s in sentences_with(prose, ABSOLUTE):
                out.append((n, "ABSOLUTE", s[:110]))
            # AHEAD: a question or "your turn" using a word taught later in this chapter
            if top & {"q", "turn", "question"} and sec in teach:
                for later in range(sec + 1, max(teach) + 1 if teach else 0):
                    for t in teach.get(later, []):
                        if re.search(rf"\b{re.escape(t)}s?\b", low):
                            out.append((n, "AHEAD", f"'{t}' is taught in section {later}, after this question"))
            # FORWARD: "9.4" in a section before 9.4 (not the opening, not the chapter-end parts)
            num = meta_num(text)
            if num and sec >= 1 and not is_end and not top & {"open", "fold", "hood"}:
                # only a sentence that leans on the later section: "as in 9.4", "the table in 9.4", "see 9.4"
                for m2 in re.finditer(rf"\b(?:as (?:in|seen in|shown in)|like in|see|the \w+ (?:in|of)|from) {num}\.(\d)\b", prose):
                    if int(m2.group(1)) > sec:
                        out.append((n, "FORWARD", f"points ahead to {num}.{m2.group(1)} from section {num}.{sec}"))
            # POINTER, LONGSENT, LIST, SYNONYM
            for m3 in re.finditer(r"\b(?:the rules of |in |from |see )?Piece (\d+)\b(?!\s*[:,]?\s*`)", body):
                around = body[max(0, m3.start() - 40):m3.end() + 40]
                if "`" not in around and not body.lstrip().startswith("::: "):
                    out.append((n, "POINTER", f"'{m3.group(0).strip()}' alone: say what it holds (its class or file name), not only its number"))
            for m3 in re.finditer(r"\bchapter \d+'s (?:line|code|loop|method|check|class|file|test|rule)s?\b", prose, re.I):
                out.append((n, "POINTER", f"'{m3.group(0)}': show the line here, do not point at it"))
            if not top & {"q", "cards", "cheat", "reference", "paper"} and not line.lstrip().startswith("|"):
                for sent in re.split(r"(?<=[.!?])\s+", prose):
                    words_ = sent.split()
                    if len(words_) > 30:
                        out.append((n, "LONGSENT", f"{len(words_)} words: {sent.strip()[:70]}…"))
                    if sent.count(",") >= 5 and not re.search(r"\d,\d", sent):
                        out.append((n, "LIST", f"{sent.count(',') + 1} items in one sentence: {sent.strip()[:60]}…"))
            for b, chosen in banned.items():
                if re.search(rf"\b{re.escape(b)}s?\b", low):
                    out.append((n, "SYNONYM", f"'{b}': this chapter calls it '{chosen}'"))
            # WIDE
            for c in re.findall(r"`([^`]+)`", body):
                if len(c) > 38 and " " not in c[:38]:
                    out.append((n, "WIDE", f"`{c[:40]}…` ({len(c)} characters) overflows a phone"))
            # DENSE
            for c in re.findall(r"`([^`]+)`", body):
                if re.match(r"^[@A-Za-z_][\w.@()]*$", c) and c not in seen_code:
                    para_new.add(c)
                seen_code.add(c)
        # SHELL only matters if the section never names Git Bash
        if mine:
            out[:] = [it for it in out if not (it[1] == "SHELL?" and section_says(text, it[0], "Git Bash"))]
            out[:] = [(a, "SHELL" if b == "SHELL?" else b, c) for a, b, c in out]
    return items


def meta_num(text):
    m = re.search(r"^num = (\d+)", text, re.M)
    return m.group(1) if m else None


def section_says(text, lineno, phrase):
    lines = text.split("\n")
    start = max(i for i in range(lineno) if i == 0 or lines[i - 1].startswith("## "))
    end = next((i for i in range(lineno, len(lines)) if lines[i].startswith("## ")), len(lines))
    return phrase in "\n".join(lines[start:end])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print(__doc__); return 2
    book, only = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    items = lint(book, only)
    total = 0
    for ch, its in items.items():
        if only and ch != only:
            continue
        counts = {}
        for _, code, _ in its:
            counts[code] = counts.get(code, 0) + 1
        total += len(its)
        print(f"lint {ch}: {len(its)} item(s)" + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) + ")" if its else ""))
        for n, code, msg in sorted(its):
            print(f"  L{n} {code} {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
