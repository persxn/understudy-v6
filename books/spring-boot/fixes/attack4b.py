"""Follow-up to attack4.py: the Dosa/Dish picture must say it is made up (Lunchbox's Dish is a record, which cannot be extended).
Each pair must match exactly once; the script refuses to write if any does not."""
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent
EDITS = {
"ch4.md": [
(r"""**A small idea first: kinds of kinds.** Every `Dosa` is a `Dish`. In Java we write `class Dosa extends Dish`, and
`extends` means "is a kind of".""",
 r"""**A small idea first: kinds of kinds.** Every dosa is a dish. Imagine a made-up class `Dish` and a class `Dosa`
(Lunchbox's real `Dish` is a record, so it stays as it is). In Java we write `class Dosa extends Dish`, and
`extends` means "is a kind of"."""),
],
}


def main():
    for name, pairs in EDITS.items():
        p = BOOK / name
        s = p.read_text(encoding="utf-8")
        for old, new in pairs:
            n = s.count(old)
            if n != 1:
                raise SystemExit(f"{name}: expected 1 match, found {n}: {old[:70]!r}")
            s = s.replace(old, new)
        p.write_text(s, encoding="utf-8", newline="\n")
        print(f"{name}: {len(pairs)} edits")


if __name__ == "__main__":
    main()
