"""Record the first Sonnet measurement in the product plan (section 1)."""
from pathlib import Path

P = Path(__file__).resolve().parents[3] / "docs" / "PRODUCT-PLAN.md"
s = P.read_text(encoding="utf-8")
anchor = "five times cheaper than Deliverable 1. Next measurement: the same kind of chapter written with Sonnet."
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """

**Second re-measurement (Sonnet sub-agent, skills only, 2026-12-10):** Spring Boot chapter 4 (3 sections, about
2 hours of reading, 77 KB of source, 31 real runs including 8 Maven builds, every check passing) cost **15 points**
of a Max 5x 5-hour window and **2 points** of the week, in 21 minutes (240k sub-agent tokens, 136 tool calls).

What it means for §7. A Pro window is roughly a fifth of a Max 5x window, so this chapter would use most of a
Pro window: about **one 2-hour chapter per Pro window, against a target of six or seven**. Three levers, in order of
size:
1. **Fewer round trips.** 136 tool calls each re-send the growing context. A `us chapter <book> <n>` command that
   creates the projects, runs, builds and checks in one call (from a spec of the chapter's programs) should cut this
   several times. This becomes feature **W13**.
2. **Smaller chapters.** At the 60–90 minute size the `learn` skill now asks for, the same cost covers about twice
   as many chapters.
3. **Less reading.** The sub-agent read a whole earlier chapter for conventions; the skills now carry the conventions,
   so that read can go.

Even with all three, six or seven *full-standard* chapters per Pro window is unlikely; the plan's honest target is
**2–3 chapters of 60–90 minutes per Pro window**, measured, not assumed.""")
P.write_text(s, encoding="utf-8", newline="\n")
print("plan updated")
