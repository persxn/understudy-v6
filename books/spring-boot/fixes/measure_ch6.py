"""Record the chapter-6 (outline-first) measurement and what it means."""
from pathlib import Path

P = Path(__file__).resolve().parents[3] / "docs" / "PRODUCT-PLAN.md"
s = P.read_text(encoding="utf-8")
anchor = "against the text before the prose is written. (**Built** 2026-12-10: `us outline`, checked inside `us chapter`.)"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """

**Fourth measurement: outline first (chapter 6, databases, 2026-12-10).** Writing cost **29 points** (64 tool calls,
86 KB, 21 runs) and the first draft scored **6/10** again. The outline step did not raise the first-draft score, and
the chapter cost more (part tool friction, since fixed; part a harder subject with a database and restarts). The
reviewer's findings were of the same kinds: one section carrying too many new ideas (6.3: transactions, proxy,
repository, entity, `Optional`, derived queries, JPA), forward references, counts that disagree, and overclaims.

**Conclusion so far.** With Sonnet writing, the first draft settles at about 6/10 whatever the extra planning; the
**review → verified fix** loop is what moves a chapter up, and it is cheap (3–7 points). So the product treats
*write + attack + fix* as one unit and budgets for it, and the next experiments target the review loop itself:
(1) run the attack **per section while writing**, not once at the end, so a jump is fixed before the next section
builds on it; (2) a hard cap the build enforces: at most **4 new things per section** counting terms *and* language
features *and* new library names, so 6.3-style overload is caught by a program.""")
P.write_text(s, encoding="utf-8", newline="\n")
print("plan updated")
