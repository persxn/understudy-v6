"""`us score <book> <findings-file>`: a reader-friendliness score that means the same thing every time.

Why: free-form "score out of 10" from a strict reader sat at 6 for every chapter, whoever wrote it and however it was
fixed. A reader told to list "at most N" places always lists about N. This score is computed, not guessed:

  1. a reader reads `us text` (the page as seen), ONE SECTION AT A TIME, and lists EVERY place it would stop;
  2. each finding is verified (against the page, the runs, the sources) and marked `ok` or `no`;
  3. score = 10 - 3 x D / anchor, D = weighted verified stops per 1,000 prose words, anchor from
     plugin/skills/review/scale.toml (a published beginner textbook read the same way scores 7).

Weights: WRONG 3 · QUESTION-UNFAIR 2 · JUMP 2 · UNDEFINED 1 · AMBIGUOUS 1 · LONG 0.5 · NIT 0.
So 7 = as clear as a good published beginner textbook for this reader; 8 = two thirds of its stops; 10 = none.
This scale is fixed by calibration (scale.toml); do not move it to make a chapter pass.

Findings file format (one finding per line; the reader writes the first five fields, the verifier the last):
  <section-id> | L<line or ?> | <TYPE> | <exact words> | <fix> | ok|no|?
Lines starting with # are ignored. `?` (unverified) counts as `ok`: verify, or it costs you.
Prose words are counted from `build-text/<book>/<chN>[-<sec>].txt` without code, output and animation blocks.
"""
import re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEIGHT = {"WRONG": 3, "QUESTION-UNFAIR": 2, "JUMP": 2, "UNDEFINED": 1, "UNDEFINED WORD": 1, "AMBIGUOUS": 1, "LONG": 0.5, "NIT": 0}
BLOCK = re.compile(r"^\[(CODE|REAL OUTPUT|ANIMATION|INTERACTIVE WIDGET)[^\n]*\n.*?^\[END (CODE|OUTPUT|ANIMATION|WIDGET)\]", re.M | re.S)


def prose_words(path):
    t = Path(path).read_text(encoding="utf-8")
    return len(BLOCK.sub(" ", t).split())


def parse(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#") or "|" not in line:
            continue
        f = [x.strip() for x in line.split("|")]
        if len(f) < 5:
            continue
        typ = f[2].upper()
        verdict = (f[5].split()[0].lower().strip("()") if len(f) > 5 and f[5].strip() else "?")
        rows.append({"sec": f[0], "line": f[1], "type": typ, "words": f[3], "fix": f[4], "verdict": verdict})
    return rows


def scale():
    import tomllib
    return tomllib.loads((ROOT / "plugin" / "skills" / "review" / "scale.toml").read_text(encoding="utf-8"))


def score(weighted, words):
    if not words:
        return 0.0
    sc = scale()
    d = weighted * 1000 / words
    return round(max(0.0, min(10.0, 10 - sc["points_per_anchor"] * d / sc["anchor_density"])), 1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__); return 2
    book, fpath = sys.argv[1], Path(sys.argv[2])
    rows = parse(fpath)
    ch = re.match(r"(ch\d+)", fpath.stem.split("-", 1)[-1]) or re.search(r"(ch\d+)", fpath.stem)
    ch = ch.group(1)
    by = defaultdict(list)
    for r in rows:
        by[r["sec"]].append(r)
    tot_w, tot_words = 0.0, 0
    print(f"score {book} {ch} ({fpath.name}): weights {WEIGHT}")
    for sec, rs in by.items():
        txt = ROOT / "build-text" / book / f"{ch}-{sec}.txt"
        if not txt.exists():
            print(f"  {sec}: run `us text {book} {ch} {sec}` first"); continue
        words = prose_words(txt)
        kept = [r for r in rs if r["verdict"] != "no"]
        w = sum(WEIGHT.get(r["type"], 1) for r in kept)
        unverified = sum(1 for r in rs if r["verdict"] == "?")
        tot_w += w; tot_words += words
        print(f"  {sec}: {score(w, words)}/10  ({len(kept)} stops kept of {len(rs)}, weighted {w}, {words} prose words"
              + (f", {unverified} unverified" if unverified else "") + ")")
    sc = scale(); allowed = round((10 - 8) * sc["anchor_density"] / sc["points_per_anchor"] * tot_words / 1000, 1)
    print(f"  chapter: {score(tot_w, tot_words)}/10  (target 8: at most {allowed} weighted stops; now {tot_w})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
