# Traps: what independent readers kept finding (every subject)

Read this once before writing a chapter. Each line is a fault that cost a chapter points. `us lint` catches the ones
marked (lint); the rest need your judgement. When a new fault is found in three chapters, it is added here or
becomes a lint rule (docs/findings-log.md).

## Words
- A technical word with an everyday meaning (bit, token, cookie, authority, session, principal, claim) read in the
  everyday sense. Say what it means here at first use. (lint: JARGON)
- Capital-letter short names (CSRF, TLS, BOLA, SHA) at first use: spell out and explain. (lint: ACRONYM)
- One word, two meanings in one chapter: "address" for the URL path and for the client IP; "window" for opening hours
  and for the counting period; "component" next to `@Component`; "method" for HTTP and for Java.
- Our own UI words the reader may not know ("the fold below"): name the box as the page shows it.
- "main method" for anything but `main`. "the school's version", "the computer person": vague, say who or what.

## Counts and references
- "two things" followed by three; "the other six" not matching the printed list; "the ninth request" never tied to
  which one. Count from the run, or compute it. (lint: COUNT, for "N things:" + a list)
- "the table in 9.2" when 9.2 has a run, not a table; "the first example" when there is one. (lint: FORWARD, partly)
- A question that needs a rule the chapter states only later. (lint: AHEAD, for taught terms)

## Claims (the most expensive class: an expert reader stops trusting the book)
- Absolutes: never, nobody, impossible, always, the only, for sure. True exactly, or narrowed ("no known practical
  way", "in practice", "with the default settings"). (lint: ABSOLUTE lists them; you decide)
- Whose rule is it? A standard's (name it: RFC, ISO, the language specification), a library's default, or this
  book's choice. Say which.
- `^` in prose `{= =}` is XOR (Python): write `**` for powers. Subject-specific claim traps live in `packs/`.
- "This is faster", "the same time", "keeps a burst in one window": only what the run shows, for the case it shows.
- Every claim about what a tool prints, what a version does, or what a standard says: a run, or a dated link.

## Code on the page
- Bash-only commands (`VAR=x cmd`, `| tee`, `$( )`, `grep`, `\` at line end) presented as working everywhere: say
  "in Git Bash", or give the PowerShell form beside it. (lint: SHELL)
- Inline code longer than about 38 characters in a sentence overflows a phone: put it in a block. (lint: WIDE)
- More than 4 new code names in one paragraph: split it, one idea per line or a short list. (lint: DENSE)
- A helper with the same name as another method on the page (`run` and `Layer.run`): rename one.
- A new language feature explained only inside one `::: steps` row: give it its own plain sentence (rule 12).
- Nested or recursive calls met for the first time: add a short hand trace of the calls.
- `grab()` returns text: `int(grab(...))` before any arithmetic.

## Pointing
- The reader sees this page only. "chapter 8's line", "Piece 58", "the rule above" with nothing shown: show the line,
  name the piece by what it holds. (lint: POINTER)
- "Here is the code" followed by an exercise box, not the code: keep the sentence next to what it introduces.

## Questions
- Asked before the reader has what it needs ("How long does that take on a laptop?" before any speed is known):
  ask for a guess and say so, or move it after the fact.
- The answer depends on something the question does not state: put every value in the question (rule 9).
