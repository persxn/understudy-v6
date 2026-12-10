"""Record the chapter-5 measurement (skills v2 + us chapter) beside chapter 4's."""
from pathlib import Path

P = Path(__file__).resolve().parents[3] / "docs" / "PRODUCT-PLAN.md"
s = P.read_text(encoding="utf-8")
anchor = "window**. W13 (one-call chapter builds), W14, and skills that make the first draft better are the path to 2–3."
assert s.count(anchor) == 1, s.count(anchor)
s = s.replace(anchor, anchor + """

**Third re-measurement: the same kind of chapter after the changes (2026-12-10).**

| | Chapter 4 (skills v1) | Chapter 5 (skills v2 + W13 + W14) |
|---|---|---|
| Size | 3 sections, 77 KB, 31 runs | 3 sections, 74 KB, 20 runs |
| Writer's tool calls | 136 | **35** |
| Writing cost (Max 5x window points) | 15 | **11** |
| First-draft Class X score | 5/10 | **6/10** |

The changes cut writing cost by about a quarter and tool calls by three-quarters, and raised the first draft by a
point. Most of what remains is the text itself (≈ 75 KB per chapter): at the 60–90 minute size the `learn` skill asks
for, a chapter is roughly half that. The remaining first-draft faults are the same kind as before (features in
one-line table rows, a few names before their definition), so the next lever is a **pre-writing outline step**: the
writer lists each section's new words and features and where each is introduced, and the build checks the outline
against the text before the prose is written.""")
P.write_text(s, encoding="utf-8", newline="\n")
print("plan updated")
