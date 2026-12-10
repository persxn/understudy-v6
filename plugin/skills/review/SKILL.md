---
name: review
description: Use to measure an Understudy chapter or section — after writing a section, before calling a chapter done, or when someone asks how good a chapter is. Runs a fixed beginner read (computed reader score) and an expert read (coverage and accuracy) on the page as the reader sees it, verifies every finding, and reports two scores that mean the same thing every time.
---

# Review: two readers, verified findings, computed scores

A score is only useful if it means the same thing every time. Free-form "out of 10" scores sat at 6 whatever the
writing was (docs/findings-log.md). So: the reader sees the real page, lists every stop, every stop is verified,
and the score is computed by `us score` on a scale fixed in advance. Never edit the briefs per chapter.

## 1. The page, not the source
`us text <book> <chN> <section-id>` writes `build-text/<book>/<chN>-<section-id>.txt`: the section with every code
file, real output, animation step list and widget default, folds open. Reviewers read only this file.
One section per reader: 3,000–5,000 words, small context, cheap, and nothing is skipped for length.

## 2. Beginner read (layman-friendliness), one cheap sub-agent per section
Sonnet (or Haiku for sections under 3,000 words). Prompt = the text of `brief-beginner.md` (beside this file) with
`{FILE}`, `{READER}` (book.toml `reader`, or "a 15-year-old who knows <assumed> and this book's earlier chapters,
reading on a phone, English not their first language") and `{SEC}` filled in. Output: findings lines only, saved to
`docs/review/<chN>-beginner.txt` (append per section).

## 3. Expert read (coverage and accuracy), one sub-agent per chapter
Prompt = `brief-expert.md`, with the chapter's coverage list from `books/<book>/coverage.toml` (written at planning:
what a good course on this chapter's topic must cover, from official docs and standard syllabi). Output: coverage
lines and WRONG findings, saved to `docs/review/<chN>-expert.txt`.

## 4. Verify, then score
For every finding, check it against the page, the runs (`us showrun`) and the sources; set the last field to `ok`
(real) or `no` (the reader was wrong: say why in the fix field). A reviewer is sometimes wrong; an unverified
finding counts against the chapter. Then:
- `us score <book> docs/review/<chN>-beginner.txt` → per-section and chapter reader score;
- coverage score = 10 × (covered + 0.5 × thin) / required, from the expert file.
**Done = both ≥ 8.** Below 8, one round per section: a fixer verifies AND fixes in one pass (it marks each line
`ok`/`no` as it works, and fixes the `ok` ones), then a FRESH reader reads the new `us text`, an independent verifier
marks its lines, and `us score` decides. Spot-check two `no` verdicts per round (verifiers drift lenient). Measured:
one round took ch10 10.1 from 7.4 to 9.4.
Record both scores in `docs/findings-log.md`, and tag each verified finding's class there (rule of three: a class
seen in three chapters becomes a `us lint` rule or a line in `write-section/traps.md`).

## Cost
Per chapter: about 3–4 section reads (≈6k tokens in, 1k out each) + one expert read + verification. The lint and
the text render are free. This replaces whole-chapter attacks and repeated fix rounds.
