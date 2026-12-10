# Understudy: the product plan (Deliverable 2)

Written 2026-12-10 after Deliverable 1 (`docs/REVIEW-1.md`). Per D4 the owner does not need to approve before
work continues; the order below is what the build follows unless the owner changes it.

## 1. What a measurement says

| | Cost |
|---|---|
| Deliverable 1: tooling + 3 chapters + checks (Opus, Max 5x) | ≈ 50 points of one 5-hour window ≈ 7% of the week |
| The writing itself (3 chapters ≈ 270 KB of source) | ≈ 75k output tokens, plus planning and fixes |

**The honest gap.** §7 asks for six to seven chapters per five-hour window on the $20 Pro plan with Sonnet. A
Pro window is far smaller than a Max 5x window, so at today's cost one Deliverable-1-sized chapter would take
most of a Pro window. Two things must close that gap, and the plan is built around them:

1. **The model writes less.** Everything mechanical in a chapter (code pieces, runs, steppers, worked-example
   arithmetic, question variants, figures, cards, cheat sheets, the whole picture's term order) moves into
   engines fed by short specs. Target: a section's source shrinks from ~15 KB of prose-and-markup to ~6 KB of
   prose plus specs.
2. **A "chapter" is sized to the reader, not to a fixed shape.** The 14-part order stays, but a section that
   has no numerical side does not invent one. Deliverable 1's chapters are 4-hour sittings; the plan targets
   chapters of 60–90 minutes (2–3 sections), which is also kinder on a phone.

The cost of every chapter is logged from now on (feature W5), so this is re-measured, not guessed.

**First re-measurement (W8 pilot, Opus):** a complete 4-section, maths-heavy chapter with re-solvable examples,
regenerating questions, a live widget and real checker output cost **9 points** of a 5-hour Max 5x window and
1 point of the week (vs ≈51 for Deliverable 1 with its tooling). Per KB of source: ≈0.2 window points, about
five times cheaper than Deliverable 1. Next measurement: the same kind of chapter written with Sonnet.

**Second re-measurement (Sonnet sub-agent, skills only, 2026-12-10):** Spring Boot chapter 4 (3 sections, about
2 hours of reading, 77 KB of source, 31 real runs including 8 Maven builds, every check passing) cost **15 points**
of a Max 5x 5-hour window and **2 points** of the week, in 21 minutes (240k sub-agent tokens, 136 tool calls).

What it means for §7. A Pro window is roughly a fifth of a Max 5x window, so this chapter would use most of a
Pro window: about **one 2-hour chapter per Pro window, against a target of six or seven**. Three levers, in order of
size:
1. **Fewer round trips.** 136 tool calls each re-send the growing context. A `us chapter <book> <n>` command that
   creates the projects, runs, builds and checks in one call (from a spec of the chapter's programs) should cut this
   several times. This becomes feature **W13** (**done** 2026-12-10: `programs.txt` + `us chapter`).
2. **Smaller chapters.** At the 60–90 minute size the `learn` skill now asks for, the same cost covers about twice
   as many chapters.
3. **Less reading.** The sub-agent read a whole earlier chapter for conventions; the skills now carry the conventions,
   so that read can go.

Even with all three, six or seven *full-standard* chapters per Pro window is unlikely; the plan's honest target is
**2–3 chapters of 60–90 minutes per Pro window**, measured, not assumed.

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
- **A check can catch the biggest class of fault.** W14 (**done** 2026-12-10: `[features]` in book.toml, `code=`/`code_glosses=` per section): a per-book list of the subject's features taught so far
  (for Java: records, inheritance, generics, lambdas, threads…) and a build check that flags code shown before its
  feature is taught, the same way terms are checked today.
- **Honest position on §7:** full standard on a Pro plan today is about **one 60–90 minute chapter per Pro
  window**. W13 (one-call chapter builds), W14, and skills that make the first draft better are the path to 2–3.

**Third re-measurement: the same kind of chapter after the changes (2026-12-10).**

| | Chapter 4 (skills v1) | Chapter 5 (skills v2 + W13 + W14) |
|---|---|---|
| Size | 3 sections, 77 KB, 31 runs | 3 sections, 74 KB, 20 runs |
| Writer's tool calls | 136 | **35** |
| Writing cost (Max 5x window points) | 15 | **11** |
| First-draft Class X score | 5/10 | **6/10** |
| Fix pass (points) | 7 | **3** (all 20 findings real; 2 texts corrected to match real output) |
| Whole chapter: write + attack + fix | ≈ 29 | **≈ 17** |

The changes cut writing cost by about a quarter and tool calls by three-quarters, and raised the first draft by a
point. Most of what remains is the text itself (≈ 75 KB per chapter): at the 60–90 minute size the `learn` skill asks
for, a chapter is roughly half that. The remaining first-draft faults are the same kind as before (features in
one-line table rows, a few names before their definition), so the next lever is a **pre-writing outline step**: the
writer lists each section's new words and features and where each is introduced, and the build checks the outline
against the text before the prose is written. (**Built** 2026-12-10: `us outline`, checked inside `us chapter`.)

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
features *and* new library names, so 6.3-style overload is caught by a program.

Chapter 6's fix pass cost **13 points** (73 tool calls: section 6.3 had to be restructured, not just reworded), so the
whole chapter came to **≈ 46 points**, against ≈ 17 for chapter 5. The cost of a chapter is dominated by how much the
first draft has to be restructured; that is what the 4-new-things cap and per-section review are meant to prevent.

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
must be stated for that loop: on Max 5x, about **20–30 points per 2-hour chapter**; on a Pro window, under one.

## 2. The product

```
understudy/
├── UNDERSTUDY.md, CLAUDE.md          the system prompt, and the pointer to it
├── plugin/                           installable into any Claude Code session (marketplace manifest)
│   └── skills/                       the writer (§3)
├── understudy/                       the engines, one Python package, one CLI: `us`
│   ├── run/  build/  check/  figure/  motion/  maths/  practice/  sheets/  print/  publish/  mcp/
├── runtime/                          the reader: one CSS, one JS core, widget modules (no AI, no network)
├── books/<book>/                     sources: book.toml, plan.md, chNN.md, specs, code/, runs/
├── site/                             built output → GitHub Pages (or a zip, or a folder)
└── docs/  tests/
```

**How a person uses it.** Install the plugin once (`/plugin install understudy`). Then, in any session, say
what you want to learn. Claude asks at most five questions (level, goal, deadline, exam, device), shows a
one-page plan with its metro map, and writes chapter by chapter, running `us all <book>` after each. The book
is published to the person's GitHub Pages (or zipped). Friends open the link; no AI anywhere in it.

## 3. The writer (skills)

| Skill | Triggers on | Does |
|---|---|---|
| **learn** | "teach me", "I want to learn", "exam on", "help me understand" | the interview, the plan, the chapter loop; keeps `STATE.md` for the book |
| **write-section** | loaded by *learn* | the teaching standard as a short checklist with the reference examples (N \| S \| H, the ₹ bytes) and the spec formats; a per-section token budget |
| **attack** | after each chapter | runs the reader-attack pass with a cheap model as the six readers of §2; turns findings into edits; logs owner-reported errors as new checks (§6 rule 9) |
| **lab-and-field** | loaded by *learn* for labs and field studies | sandbox-first safety rules; the sources rule (paraphrase, link, date, "not checked" marks) |
| **from-notes** | "here are my Lost-me-here notes" | maps exported notes to sections and rewrites those spots |
| **private-papers** | "here is my exam paper" | ingests a learner's own papers privately (never committed), maps questions to sections, never reproduces text from memory |

The skills are short. Rules a program can check live in the engines, not in the skills (§6 rule 9).

## 4. The engines: features, order and cost

Cost is in % of one week of the owner's Max 5x plan, from the Deliverable 1 measurement.

| # | Feature | What it gives the reader / the writer | Cost |
|---|---|---|---|
| **W1** | **Package and CLI**: `tools/*.py` → `understudy` package, `us run/build/check/pdf/view/smoke/all`, tests | one command, one line per stage; installable; tested | 2% · **done** |
| **W2** | **Maths engine**: one safe expression language implemented identically in Python and JS, with a shared test file | "your own numbers" boxes and sliders that compute exactly what the book computed | 1.5% (reuse v5.3 uxl) · **done**: 582 parity cases, caps, condition rule |
| **W3** | **Worked-example specs**: a worked example written once as variables + steps (`what \| why`, with `{= =}`) → the printed example, a "re-solve with your numbers" widget, and **fresh practice questions** with computed answers and matched mistakes | kills hand arithmetic; every question has a worked twin by construction; endless practice | 3% · **core done**: `::: example` + `::: q from=`; sliders/plots (v5.3 explore) next |
| **W4** | **Figure engine**: small specs (bars and zones, boxes and arrows, stacks, layered message diagrams, tables of bits) → SVG that lays out at 360 px and prints in black and white with patterns | the one picture of each section, without hand-written SVG | 2% (reuse v5.3 us_draw) · **done**: `understudy/figure.py`, `::: figure`, 39 figure tests, docs/FIGURE-SPEC.md |
| **W5** | **Cost log and budget guard**: per-chapter usage from the status-line snapshot; warns when a section runs over its budget | §7 measured, not hoped | 0.5% · **done** (`us cost`) |
| **W6** | **Code-trace stepper**: a program + an input → a recorded trace (line, variables, arrays, call stack, output) by running it instrumented; rendered as a stepper (and GIF) | "watch it work" for every algorithm, from real execution | 4% |
| **W7** | **Code pieces from one file**: one annotated final program → piece files, diffs, "try it first" stubs, runs of each piece, the file map | Deliverable 1's hand-made piece folders, generated | 2% |
| **W8** | **Second subject pilot**: Computer Networks, subnetting chapter (the N \| S \| H reference), using W2–W4 | proves the system beyond Java; maths-heavy | 5% · **done**: `books/networks/ch4.md`, 9 window points (Opus) for 44.5 KB |
| **W9** | **Sheets**: book cheat sheet, formula book (every formula linked to its derivation), method cards, "which tool when" tables, glossary and index, mixed reviews and a final exam assembled from the chapters | §4.3 complete | 2% · **part done**: book cheat sheet, shortcuts page, mixed practice; formula book and final exam next |
| **W10** | **Publish**: GitHub Pages workflow, shelf page with a book-to-book map, one-file zip per book | "send the link to a friend" | 1.5% · **ready**: `.github/workflows/pages.yml`, `us zip`; needs the owner to create the GitHub repo |
| **W11** | **Motion extras**: GIF export of any stepper (Pillow), Manim templates (equation rewrite, point on a curve, limit) with an SVG-frames fallback when Manim is absent | shareable animations; 3Blue1Brown-style maths where it pays | 3% · **GIF done** (`us gif`); Manim templates next |
| **W12** | **MCP server**: `run`, `build`, `check`, `figure`, `trace` as tools for Claude desktop and web | Understudy outside Claude Code | 1.5% · **done**: `python -m understudy.mcp_server` (8 tools, stdio, tested with an MCP client) |
| | **Total** | | ≈ 28% |

### 4a. What the two studies changed (JojoCode, old Understudy v5.3)

Both were read by sub-agents with tight briefs; the old skills, rules and writing instructions were not opened.
Both repositories belong to the owner (v5.3 is MIT, © persxn), so code can be reused.

| Source | Take | Into | Effect |
|---|---|---|---|
| v5.3 `uxl` (Python + JS twins, ≈570 cross-checked cases, ≈90 functions incl. distributions, matrices, `substitute` for printed working) | **reuse the code**, add work caps, fix one Python/JS truthiness difference, add units | W2 | W2 cost 3% → **1.5%** |
| v5.3 `explore.js` + `plot.js` + `us_explore.py` (spec → sliders, live outputs, "check your working", static SVG chart, Python cross-check of the JS numbers) | **reuse the code** as the widget half of W3 | W3 | W3 cost 4% → **3%** |
| v5.3 `us_draw` + `us_render` (text spec → SVG for flow, tree, layers, sequence, memory, graph; overlap and contrast checks; auto alt text) | **reuse the code**, raise its arbitrary caps, add the 360 px and black-and-white rules, drop Linux-only exporters | W4 | W4 cost 3% → **2%** |
| v5.3 `us_motion` (frames → GIF under 1.5 MB) and the pool/index frame format | reuse the GIF path; keep the idea | W11 | – |
| v5.3 jargon check's "decoded within two sentences" rule | add to `us words` as a second pass | W1 follow-up | small |
| v5.3 A4 panel cheat-sheet layout | the idea | W9 | – |
| JojoCode **scenes**: objects with a base state + steps of sparse changes + a caption; `resolveAt` replays patches; plain SVG + CSS transitions; "all steps as text" | **reuse the data format**; one generic scene stepper replaces our separate `seq` and `frames` and prints as a list | W6 | one stepper for everything |
| JojoCode **trace format** (line, event, stack delta, heap patches, stdout per step; golden Python traces) and its `sys.settrace` tracer | reuse the format; record Python traces at build time; Java via JDI later | W6 | W6 stays 4% |
| JojoCode **quiz grader**: exact-set multi-select MCQ, "predict the output" questions graded leniently, seeded per-reader option shuffle, plain-text authoring shorthand, checkpoint pass marks | port to plain JS; **predict-the-output answers come from our real runs** | W3 | new question type for free |
| JojoCode Catppuccin tokens, Markdown parser, streaks, ratings, Docker judge | not needed (our look is neobrutalist; judging code needs a server) | – | – |

Revised total: **≈ 28%** of a week (from ≈ 31.5%).

**Order and why.** W1 first (everything after builds on it). W2 → W3 next: they remove the most model tokens
per section and make the "fresh questions" promise real. W4 and W5 before the pilot, so W8 measures the new
cost honestly. W6–W7 make programming books cheap. W9–W10 make a book complete and shareable. W11–W12 last:
valuable, not blocking.

## 5. One level beyond the prompt

- **Parametric practice by default**: every numeric question regenerates with fresh numbers on each attempt, so
  "Show solution" never spoils the next try.
- **Error-driven review**: wrong answers are tagged with the matched mistake; the review page builds a cold quiz
  from the reader's own mistake types a week later.
- **Diff-aware rebuilds**: a changed program re-runs only its runs; a changed section rebuilds only its page.
- **Run on Linux too**: the runner can run each program in WSL or a container and show the Linux output beside
  the Windows one where they differ (ports, line endings, error texts).
- **Teacher mode**: a teacher can export a class's progress files and see which sections lose people.
- **Accessibility pass as a check**: contrast, focus order and screen-reader labels tested like overflow is.

## 6. Risks

- **Token cost** is the risk that decides the product's promise; W3/W4/W7 are the mitigation and W5 the
  measurement.
- **Explain-question marking** by key points can be fooled; keep it generous, and keep "Ask any AI" as the
  fallback.
- **External facts go stale** (versions, outage details): every fact carries its check date; a `us facts`
  report lists the oldest.
