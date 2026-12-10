"""Record chapter 4's full cost (write + attack + fix) and the quality scores in the product plan."""
from pathlib import Path

P = Path(__file__).resolve().parents[3] / "docs" / "PRODUCT-PLAN.md"
s = P.read_text(encoding="utf-8")
anchor = "**2–3 chapters of 60–90 minutes per Pro window**, measured, not assumed."
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """

**Quality, measured the same day.** The Sonnet chapter passed every automated check, but a Class X reader-attack
scored it **5/10**: new Java features (inheritance, generics, threads) arrived in one-line steps, names were used
before being explained, and idioms tripped non-native readers. A Sonnet fix pass (63 verified edits) raised it to
**6/10**; a third, short pass of 11 edits followed. Full cost of the chapter: ≈15 (write) + ≈4 (attack) + 7 (fix) +
≈3 (re-score) ≈ **29 points** of a Max 5x window and ≈ **4 points** of the week.

What follows for the product:
- **The attack loop is part of writing, not an extra.** A chapter is not done until a reader-attack scores it; the
  `learn` skill already says so, and the cost of a chapter must include it.
- **The skills now carry the lessons** (scan code for unmet language features; literal words; one meaning per
  word). The next Sonnet chapter is the test of whether they cut the attack-fix cost.
- **A check can catch the biggest class of fault.** W14: a per-book list of the subject's features taught so far
  (for Java: records, inheritance, generics, lambdas, threads…) and a build check that flags code shown before its
  feature is taught, the same way terms are checked today.
- **Honest position on §7:** full standard on a Pro plan today is about **one 60–90 minute chapter per Pro
  window**. W13 (one-call chapter builds), W14, and skills that make the first draft better are the path to 2–3.""")
P.write_text(s, encoding="utf-8", newline="\n")
print("plan updated")
