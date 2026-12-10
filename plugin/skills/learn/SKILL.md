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
4. Write `chN.md` with the **write-section** skill (load it: it holds the standard and the syntax), following the
   outline, **one section at a time**: after each section, run its self-check (write-section) and fix it before the next.
   In the outline, list a section's new library names under `libraries`; the check caps terms + features + libraries at 4.
5. `us chapter <book> chN --view` until it reports 0 errors, 0 warnings, no unexplained words and 0 view problems;
   then `us all <book>` once.
6. Run the **attack** skill on the chapter, apply its fixes, rebuild.
7. `us cost stop <book>`; commit; tell the person in two lines what the chapter now lets them do, and the link.

## 4. Budget

Target: a 60–90 minute chapter (2–3 sections) per sitting. If a chapter runs over budget, cut repetition and
optional depth (folds, extra examples) — never definitions, visuals, whys, worked examples or real output.

## 5. Never

- type a program's output or a computed number yourself (use `::: run` and `{= =}` / `::: example`);
- put AI, an account, a key or a network call inside a book;
- publish private data (runs are scrubbed by the runner; check anything you add by hand);
- copy text from blogs, docs or postmortems: paraphrase, link, date, credit; mark unchecked facts as unchecked.
