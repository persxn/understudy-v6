"""Record the chapter-7 measurement (per-section self-check + 4-new cap)."""
from pathlib import Path

P = Path(__file__).resolve().parents[3] / "docs" / "PRODUCT-PLAN.md"
s = P.read_text(encoding="utf-8")
anchor = "first draft has to be restructured; that is what the 4-new-things cap and per-section review are meant to prevent."
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """

**Fifth measurement: per-section self-check + 4-new cap (chapter 7, configuration).** Writing cost **16 points**
(65 calls, 83 KB, 28 runs); the writer's own self-check caught about 16 faults while writing; the outside reviewer
still scored the first draft **6/10** with 20 findings of the same kinds (forward references, overclaims, one wrong
count, an analogy not mapped to the things it stands for).

| | Ch 4 | Ch 5 | Ch 6 | Ch 7 |
|---|---|---|---|---|
| Method | skills v1 | + `us chapter`, W14 | + outline first | + self-check, cap |
| Writing (points) | 15 | 11 | 29 | 16 |
| First draft | 5/10 | 6/10 | 6/10 | 6/10 |

**Result.** Four method changes moved Sonnet's first draft from 5 to a stable 6, not beyond: a model reviewing its own
writing misses what a separate reader catches. Quality comes from the **independent review → verified fix** loop,
which is cheap when the draft's structure is sound (3 points for chapter 5) and expensive when it is not (13 for
chapter 6). The product's chapter loop is therefore *write → independent review → fix*, always, and §7's budget
must be stated for that loop: on Max 5x, about **20–30 points per 2-hour chapter**; on a Pro window, under one.""")
P.write_text(s, encoding="utf-8", newline="\n")
print("plan updated")
