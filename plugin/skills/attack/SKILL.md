---
name: attack
description: Use after writing or changing an Understudy chapter, or when the person says a chapter lost them. Reads the chapter as six readers (first-timer, reviser, expert, examiner, phone reader, friend with no AI), lists where each would stop, and turns the findings into fixes and, where possible, new automatic checks.
---

# Attack: read the chapter as the people who will use it

The measured part of this (beginner and expert reads, verified findings, computed scores) is now the **review**
skill: use it for scores. This skill keeps the quick human-eye passes (step 4) and the rule of three (step 7).

1. Run `us chapter <book> chN` and `us lint <book> chN` first: fix what the programs already found, so the reader
   spends its tokens only on what needs judgement.
2. Launch **one cheap sub-agent** (Sonnet, or Haiku for short chapters) with only the chapter file, and this brief:
   *"Read `<path>` as a reader who knows only `<book.toml assumed>` and this book's earlier chapters, on a phone, in
   English that may not be their first language. First read `plugin/skills/write-section/traps.md`. Give a score out
   of 10 for 'this reader could follow every line on a phone' (strict). List at most 20 places they would stop, with
   line number, exact words, type (UNDEFINED WORD, JUMP, LONG, AMBIGUOUS, WRONG, QUESTION-UNFAIR, CLAIM) and a
   one-line fix; then every technical claim you believe is false or overstated. Under 700 words. Read-only."*
   Directives (`:::`), `{= =}` and `::: run` are explained in the write-section skill; tell the agent that `{= =}` is
   a computed number (Python) and runs show real output it cannot see. Save the findings to `docs/attack-chN.md`.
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
6. **Re-score after the fix** (cheap): a second reader gets the chapter and `docs/attack-chN.md`, checks each finding
   is fixed, reads for new faults, and gives a new score. Target: 7.5 for a first draft, 8.5 after the fix. Below 8:
   one more fix pass on what is left, no more. Record both scores in `docs/findings-log.md`.
7. **Errors become checks.** Tag each verified finding with its class in `docs/findings-log.md`. A class found in
   three chapters becomes a rule in `understudy/lint.py` (with a test) or, if a program cannot see it, a line in
   `traps.md`. This is how the system gets better without spending more tokens per chapter.
8. If the person sends "Lost me here" notes (an exported JSON file), treat each note as a finding at that section.
