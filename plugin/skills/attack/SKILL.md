---
name: attack
description: Use after writing or changing an Understudy chapter, or when the person says a chapter lost them. Reads the chapter as six readers (first-timer, reviser, expert, examiner, phone reader, friend with no AI), lists where each would stop, and turns the findings into fixes and, where possible, new automatic checks.
---

# Attack: read the chapter as the people who will use it

1. Run `us build <book>` and read `build-report.txt` and `plainword-report.txt` first: fix what the programs already
   found.
2. Launch **one cheap sub-agent** (Sonnet, or Haiku for short chapters) with only the chapter file, and this brief:
   *"Read `<path>` as a reader who knows only `<book.toml assumed>` and this book's earlier chapters, on a phone, in
   English that may not be their first language. List at most 30 places they would stop, with line number, exact
   words, type (UNDEFINED WORD, JUMP, LONG, AMBIGUOUS, WRONG, QUESTION-UNFAIR) and a one-sentence fix. Then the 3
   biggest problems. Under 900 words. Read-only."* Directives (`:::`), `{= =}` and `::: run` are explained in the
   write-section skill; tell the agent that `{= =}` is a computed number and runs show real output.
3. **Verify every finding before applying it.** Sub-agents are sometimes wrong (for example, about what a program
   prints). Check against the code and the real run.
4. Then read the chapter yourself as the other five readers, quickly:
   - **reviser the night before**: can they find the rule, the trap and the layout in seconds (Keep it, cheat sheet)?
   - **expert**: does every section have something new under "Under the hood"?
   - **examiner**: is every worked example in the form that earns full marks, ending with **Final:**?
   - **phone reader**: `us view <book>` must report 0 problems; look at one screenshot (`us shot`) of the densest part;
   - **friend with no AI**: does anything need a key, an account or a network?
5. Apply fixes with a small script **saved as a file** (write it with your file-writing tool, then run it) of exact
   `(old, new)` pairs that refuses to write unless each matches once (see `books/spring-boot/fixes/` for examples).
   Do not pass code through shell heredocs: backslashes and `$` get changed on the way, silently.
6. **Errors become checks.** For every class of mistake found twice, add a check to `understudy/build.py` or
   `plainword.py` and a test in `tests/`, so it cannot happen again.
7. If the person sends "Lost me here" notes (an exported JSON file), treat each note as a finding at that section.
