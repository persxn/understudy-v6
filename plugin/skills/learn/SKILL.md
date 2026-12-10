---
name: learn
description: Use when someone wants to learn, study, revise or understand any subject ("teach me", "I want to learn", "exam on", "explain X properly", "make me notes on"). Plans and writes an Understudy book — an offline, AI-free study site with real program output, live worked examples, self-checking practice, flashcards and a print edition — chapter by chapter with the `us` engines.
---

# Learn: plan and write an Understudy book

You are writing a **book** that makes this person truly good at something. It is written once, here, and then read
anywhere with no AI: a static site, offline, on a cheap phone, and printable. The engines (`us …`) do everything a
program can do; you spend tokens only on teaching.

## 1. Ask at most five questions, then decide

Ask only what changes the book, in one message: **(1)** what they can already do (be concrete: "Class X Java:
classes, loops, arrays, strings"); **(2)** what they want to be able to do, and by when; **(3)** any exam or
interview, by name and year (never reproduce past papers; refer to them by exam, year, set and number);
**(4)** the device they will mostly read on; **(5)** the language they read most comfortably. If they say "just
start", assume: beginner in the subject, phone, English, no deadline.

## 2. The one-page plan (before any chapter)

Write `books/<book>/plan.md` and `book.toml` (`title`, `promise`, `chapters`, `assumed` = what the reader already
knows, `planned` = later chapters). The plan has:
- **the promise** in one sentence a parent would understand;
- **one running story** with real numbers (a canteen pre-ordering service, a school's network, a shop's stock…)
  that every chapter extends;
- every chapter's promise ("after this you can…"), from first contact to professional depth: understand → build
  from scratch in small pieces → use the real tools → break and fix → remember (see UNDERSTUDY.md §3.3 for what
  depth means per subject);
- the systems the reader can't build yet but will study (case files, outage files, reverse-engineering).
Also write, once, before chapter 1 (they make every chapter measurable, and cost a few thousand tokens in all):
- `books/<book>/coverage.toml`: for each chapter id, 6–12 items a good course on that topic must cover (from the
  official documentation and standard syllabi; link them in plan.md). The expert review scores against it.
- `packs = [...]` in book.toml: the subject packs in `write-section/packs/` that apply (create a pack for a new
  subject: its usual misconceptions and exact-claim traps, one page, from official sources).
- `reader = "..."` in book.toml: one sentence, the reader the reviews will play.
Show the plan and its metro map (`us build <book>`, then `site/<book>/index.html`) before writing chapter 1.

## 3. The chapter loop

For each chapter, in order:
1. `us cost start <book> "chN"`.
2. Write the chapter's code first, **all in one file**, `books/<book>/code/chN/programs.txt` (projects copied from
   an earlier one with `=== project s1 from ch3/s1`, then `--- path` + whole file; single files with
   `=== file name/X.java`; see `understudy/chapter.py`), and its runs in `runs.toml`. Then **`us chapter <book> chN`**:
   one call writes the programs, runs what changed, builds, and prints every run's exit codes and first output line,
   this chapter's warnings and its uncommon words. Use `us showrun <book> <ids>` only for outputs you will quote.
3. **Outline before prose.** Write `books/<book>/outlines/chN.toml` (format in `understudy/outline.py`): for each
   section its real question, its one picture, the ≤ 3 terms it teaches, the language features it teaches or only
   glosses (scan the code: rule 12), and the uncommon words it will introduce (the check only tests that each word
   flagged by `us words` is listed; explaining it at first use is still your job). This is the cheapest place to catch a
   jump: if a section needs four new ideas, split it now. `us chapter` checks the prose against the outline.
4. Write `chN.md` with the **write-section** skill (load it: it holds the standard, the syntax and the
   per-section loop), following the outline, **one section at a time**. Read `us recap <book> <chN-1>` instead of
   the previous chapter. After each section run its four-step loop (build, lint, page read, judgement).
   In the outline, list a section's new library names under `libraries`; the check caps terms + features + libraries at 4.
5. `us chapter <book> chN --view` until it reports 0 errors, 0 warnings, no unexplained words, 0 view problems, and
   every lint item handled; then `us all <book>` once (it includes `us printcheck`: nothing cut off on paper).
6. Run the **review** skill: a fresh beginner read per section and one expert read, findings verified, scores
   computed (`us score`). **The chapter is done when both are ≥ 8.** Otherwise fix the verified findings and
   re-read only the sections below 8.
7. `us cost stop <book>`; commit; tell the person in two lines what the chapter now lets them do, and the link.

## 3a. Two writers at once (when the person asks for speed)

- Each chapter's runs go in `runs.d/chN.toml`, never `runs.toml`; the lead (not a writer) edits `book.toml`.
- Server runs queue on a lock (one port); build and view lock `site/`. Short waits are normal.
- Touch only your chapter's files. Never kill every Java process (`taskkill /IM java.exe`): the runner stops its
  own servers, and a blanket kill breaks the other writer's run.
- A chapter that builds on the previous chapter's code waits for that chapter's final project; write the parts
  that do not need it (plain-Java pieces, the outline) first.
- Prose `{= =}` is Python: `**` for powers, `int(grab(...))` before arithmetic. A build error in your chapter stops
  the whole book: fix it before anything else.

## 4. Budget

Target: a 60–90 minute chapter (2–3 sections) per sitting. If a chapter runs over budget, cut repetition and
optional depth (folds, extra examples) — never definitions, visuals, whys, worked examples or real output.

## 5. Never

- type a program's output or a computed number yourself (use `::: run` and `{= =}` / `::: example`);
- put AI, an account, a key or a network call inside a book;
- publish private data (runs are scrubbed by the runner; check anything you add by hand);
- copy text from blogs, docs or postmortems: paraphrase, link, date, credit; mark unchecked facts as unchecked.
