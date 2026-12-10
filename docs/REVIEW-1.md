# Review 1: three chapters of the Spring Boot guide

Delivered 2026-12-10. Per the owner's instruction (D4), work continues into Deliverable 2 without waiting; this
file is what the owner reviews whenever they choose.

## Where it is

- Source: `books/spring-boot/` (`plan.md`, `ch1.md`–`ch3.md`, `runs.toml`, `runs/`, `code/`, `widgets.js`).
- Build everything: `python tools/all.py spring-boot` → `site/` (open `site/index.html`, or serve the folder).
- Print editions: `site/spring-boot/print/ch1.pdf` (also ch2, ch3), or the "Print edition" link on each chapter.

## What is in it

- One-page plan of the 15-chapter guide (running story: Lunchbox, the school-canteen pre-order service).
- Chapters 1–3 in full: 16 lesson sections, each in the 14-part order; 44 official terms with full definition
  cards; 42 self-checking questions (hint ladder, matched mistakes, solution after an honest attempt, "Ask any
  AI" copy); 90 flashcards on a spaced schedule; 9 widgets; 17 step-through animations; a lab, field study,
  project piece, whole picture (350–650 words), reference, practice paper with marking, and cheat sheet per
  chapter; answers at the end of each print edition.
- 51 real runs: every program output, error, log line and header in the book came from running it on
  2026-12-10 (Java 25.0.5.1, Spring Boot 4.2.0, Tomcat 11.0.27, Jackson 3.1.8, curl 8.21.0, Edge headless).
  Every number in the text is computed (`{= … =}`), several straight from run output.
- The metro map (book home): every section a station, chapters as coloured trunk segments, dependency arcs,
  progress colours, "ready for you" glow, tap-a-station sheet (needs/unlocks/teaches), route planner.

## Checks that pass (automated)

- Build: every term linked is defined first; ≤3 new terms per section; every lesson has its core parts; every
  question type has a worked example before it; every worked example ends with `Final:`; every question has
  two hints and a solution; runs exist and are current; distinctive terms are never used before their
  definition unless glossed in plain words; the reader's JavaScript parses.
- Viewport: 10 pages × 360/390/768/1280 px × light/dark: no sideways scroll, no control under 44 px (36 for
  small buttons), no text under 12 px, no JavaScript errors.
- Click-through (phone size): hint ladder and mistake matching, choice and explain questions, term sheets,
  stepper, widgets computing the book's numbers, map progress and route planning, review queue, progress
  export, lost-me-here.
- Offline: after one visit over HTTP, chapter, review, glossary and shelf load with the network off.
- Privacy: run outputs are scrubbed of the author's user name, home folder, IP address and cookies before
  they are saved.

## What I am proud of

- **Build it before naming it, for real.** The reader writes a web server from a raw socket, then a router
  driven by their own annotation, then a 30-line dependency-injection container, before meeting Spring's
  versions. Spring then reads as "the thing I built, done properly", not magic.
- **Real failures as teaching material.** The ₹ sign cutting a reply mid-character (`Dosa �`), the missing
  transitive jar, the annotation that vanishes without `@Retention`, the silent 404 without `@RestController`,
  Spring's three wiring failures, the cycle that overflows our own container's stack: all real output.
- **Experts get something in every section:** four-number connection identity, fetch metadata headers,
  chunked transfer, Tomcat dropping reason phrases, UTF-16 `length()`, Maven's nearest-wins, parameter-name
  tie-breaking in Spring's "2 were found", early references and why Boot 2.6 refuses cycles.

## What I am unsure of

1. **Length.** Each chapter is roughly a 4-hour sitting and 26–29 printed pages. Is that the right grain, or
   should a chapter be smaller?
2. **Class X reach.** Reflection (`Class<?>`, `invoke`) and interfaces are taught from zero, but they are the
   steepest climbs. A real Class X reader's "Lost me here" notes would tell.
3. **Explain questions** are marked by key-point patterns. They catch the main ideas but can be fooled by a
   lucky phrase, and can miss an unusual correct wording; the "Ask any AI" button is the fallback.
4. **Print edition** is good but long; figures keep their colour fills (readable in grey, but not designed
   for black and white).
5. **The metro map is one trunk with arcs**, not the 2-D map D5 described (see D7). It is robust at every
   width; whether it is "creative enough" is the owner's call.

## What I learned about what the engines must do

Ranked by what hurt most to do by hand:

1. **Runner** (exists: `tools/run.py`): servers in the background, readiness by log line, clients in steps,
   caching by hash, private-data scrubbing. Needs: parallel runs, Linux/macOS runs (via WSL or CI) so outputs
   can be shown for each OS, and a timing-stable mode.
2. **Diagram engine**: the SVG pictures were hand-written. A small spec (boxes, zones, arrows, labels) that
   lays out for phone and print, with B/W patterns, would save the most tokens per chapter.
3. **Widget kit**: five of nine widgets were "simulate what the program does". A declarative "mirror this
   program" widget fed by the same runs/spec would guarantee book and widget agree.
4. **Code-pieces engine**: pieces are folders of full files; the diff highlighting is computed. Next: generate
   piece folders from one annotated final file, and run each automatically.
5. **Checks** to add: plain-word (jargon) list against a common-English dictionary plus taught terms; "every
   formula/rule has a why" heuristics; question stands-alone checks beyond the phrase list; reading-level
   per sentence; dead link check.
6. **Escaping**: four bugs this session came from writing code through shell heredocs. Every engine should
   take specs from files, never generate code through the shell.
