---
name: write-section
description: Load before writing or editing any chapter or section of an Understudy book (books/<book>/chN.md). Holds the teaching standard (simple first, then deep; a why for everything; build before naming), the 14-part section order, and the exact source syntax the `us` engines read.
---

# Write a section to the Understudy standard

## The standard, in eleven rules

1. **Start from a real question with real numbers**, never a definition.
2. **Say it in one breath first**: two plain sentences a 15-year-old could follow.
3. **Find the one picture** from which the whole section can be worked out (subnetting: the address as one bar,
   N | S | H, N + S + H = 32). Teach the picture, not a list of cases.
4. **Build the thing before you name it.** Run the server before saying "servlet container". A term labels
   something the reader has already seen.
5. **Plain words, then the official name, then a full definition card.** At most **three new terms per section**.
   Every word that is neither common English nor already taught is explained at first use (`us words` lists them).
6. **Nothing without a why**: every formula derived from its smallest case; every rule shown failing without it;
   every constant with the pressure that set it; every step with its goal; every shortcut with why it works and
   when it fails, checked against the main method on the same numbers.
7. **Extend what the reader already has** (modulo-2 from ordinary addition; `PrintStream` from `System.out`).
8. **A fully worked example of every question type comes before any question of that type** (`kind=` enforces it).
   One operation per line, each with its goal; trial values show their trial rows; ends with **Final:**.
9. **Every question stands alone**, with every value in its own text.
10. **Every number comes from a run or a computation** (`::: run`, `{= =}`, `::: example`). Never type one.
11. **Shorter sentences than feel natural.** One idea per sentence; concrete before abstract. Your natural density
    is too high for a beginner: correct for it deliberately.
12. **Scan the code before you write a word of prose.** List every language feature your programs use that the
    reader has not met (`book.toml` `assumed` + earlier chapters): inheritance (`extends`, `super`), generics
    (`<T>`, `<?>`), lambdas, threads, `static` nesting, `.class`, varargs… Each one gets either a short
    plain-words preface with an everyday example where it first appears, or a rewrite of the code that avoids it.
    A one-line step that names a new feature is a jump, not an explanation. (The first Sonnet-written chapter
    scored 5/10 with a Class X reader mainly because of this.)
13. **Literal words, not idioms.** Many readers do not have English as a first language: "sails past", "has no
    business being", "plain sense" stop them. Say what literally happens.
14. **One meaning per word in a chapter.** If "gate" is the chapter's picture, do not use "gate" for anything
    else; if "bracket" means `( )`, say "curly braces" for `{ }`.

## The section, in this order

```
## 4.2 The bar, split: N | S | H
{id=nsh teaches=prefix-length,subnet-mask,host-bits needs=ip-address,octet time=35}
```
`teaches` (≤ 3 term ids, each with a `::: define` in this section), `needs` (term ids taught earlier, or listed in
`book.toml` `assumed`), `time` in minutes, and for programming books `code=<features this section teaches>` and
`code_glosses=<features only glossed here>` (feature names and patterns are in `book.toml` `[features]`; the build
warns when shown code uses a feature that is neither assumed nor taught yet — rule 12, enforced). Then these parts, each a `::: name … :::` block:

| # | Part | Directive | Notes |
|---|---|---|---|
| 1 | Already met this? | `::: already` | two lines + a jump link `[skip to 4.3](#subnets)` |
| 2 | The question | `::: question` | real problem, real numbers |
| 3 | In one breath | `::: breath` | two plain sentences |
| 4 | Build it in plain words | `::: build` | the picture, worked on real numbers; `::: analogy` with **where it stops being true** |
| 5 | Official names | `::: names` | one `::: define` per term |
| 6 | Watch it work | `::: watch` | `::: seq`, `::: frames`, `::: figure`, or a widget |
| 7 | Why it is what it is | `::: why` | derivations and reasons; a widget or `::: explore` on the reader's values |
| 8 | Worked examples | `::: example` (preferred) or `::: worked` | then `::: fast` for the shortcut |
| 9 | Your turn | `::: turn` | `::: q from=<example id>` first, then other questions |
| 10 | Change one thing | `::: change` | flip one condition, show the result (a real run if possible) |
| 11 | When it goes wrong | `::: wrong` | `::: trap` boxes with real error messages |
| 12 | Use it for real | `::: real` | a small task on the reader's own computer |
| 13 | Under the hood | `::: hood <title>` | folded; something new for an expert |
| 14 | Keep it | `::: keep` | 3-line recap, `::: hook` only for arbitrary facts, `::: cards` |

A chapter starts with `+++` front matter (`num`, `title`, `promise`, `time`) and an `::: open` block (the story,
the chapter's one picture, `::: readiness` lines `question || answer || skip-to-id`). It ends with sections
`{id=… kind=end}` holding `::: lab`, `::: field`, `::: project`, `::: whole` (350–650 words, official language,
every term once in bold, in order, ending with the one real thing that combines the chapter), `::: reference`,
`::: paper` (questions with `::: fold Model answer and marking`) and `::: cheat`.

## Syntax the engines read

**Definition** (all four fields when they apply):
```
::: define port
term: Port
plain: A number from 0 to 65535 that picks which program on a computer gets an incoming connection.
textbook: A port is a 16-bit number that identifies a communication endpoint on a host, …
letters: (expand any abbreviation)        read: (how to say it)        confused: (what it is mistaken for)
:::
```

**Worked example that re-solves with the reader's numbers, and its regenerating question:**
```
::: example id=ex-ports kind=port-count title="How many ports"
var: bits = 16 | 1..32
ask: A port number is stored in {bits} bits. How many different port numbers are there?
step: {bits} bits give 2^{bits} = {= 2^bits =} patterns. | Each new bit doubles the count.
final: {= 2^bits =} port numbers, from 0 to {= 2^bits - 1 =}.
practice: A made-up network stores its port numbers in **{bits} bits**. How many port numbers does it have?
try: bits = 3..20
start: bits = 12
answer: 2^bits
mistake: 2^bits - 1 => That is the *largest* port number. Counting starts at 0.
hint: Start small: 1 bit gives 2 numbers, 2 bits give 4. What happens each time you add a bit?
hint: {bits} bits give 2^{bits} numbers.
:::
```
Then, inside `::: turn`: `::: q from=ex-ports` + `:::`. `mistake:`, `hint:` and `practice:` lines may use `{name}` and
`{= expr =}` too; a mistake whose value equals the answer for some numbers is dropped automatically for those numbers. `{name}` shows a variable; `{= expr =}` computes in the
book's maths language (`+ - * / % ^`, `floor ceil log2 min max sqrt round sum mean …`, lists `[1,2]`, `seq(a,b,step)`);
`^{name}` and `^{= expr =}` are exponents (printed as superscripts). Every value is computed identically in print
and on the page.

**Plain worked example** (when it is not numeric): `::: worked kind=… title="…"` with `**Question.** …` and a
`::: steps` block of `what | why` lines ending with `**Final:** … |`.

**Questions:** `::: q type=number|text|choice|explain kind=<worked kind>` with `q:`, `answer:` (`=expr` to compute),
`accept:` (alternatives separated by `|`), `choice:` lines (answer is the 1-based number), `mistake: <value> =>
<message that names the misconception without giving the answer>`, at least two `hint:` lines, `solution:`. For
`explain`, `keys: label => regex | label => regex` (one per key point).

**Real output:** define the run in `books/<book>/runs.toml` (`cwd`, optional `start` + `ready` for a server,
`steps` for commands; `redact`/`drop` for private lines), run `us run <book>`, then `::: run <id>` (options
`show=server|steps`, `step=N` (1-based), `from="TEXT"` (output from the first match of TEXT, even mid-line),
`tail=N`, `cut=N` (the "… cut" marker counts as a line)). Numbers from runs in prose:
`{= grab("<id>", r"in ([\d.]+) seconds") =}` (third argument: a 0-based step index; default is the server log),
`{= out("<id>", 0).count(":jar:") =}` (step 0 = the first command). In `runs.toml`, put commands that contain both
quote kinds in TOML literal strings: `'''curl -d '{"a":1}' …'''`.

**Numbering:** code pieces and questions number on from the previous chapter (piece 15 in chapter 3 → piece 16 next).

**Code:** `::: code path/File.java from=path/Previous.java` (new lines highlighted); `::: piece Title` around a
`::: try` (`goal:`, `expect:`, three `hint:`) **whenever the reader could write the piece themselves** (skip it for
library set-up they cannot guess), the code, a `::: steps` line-by-line explanation, and its run. Chapters 1–4 of the
Spring Boot book predate `programs.txt`; their code is in plain folders.

**Pictures and motion:** `::: figure caption="…"` with a figure spec (see `docs/FIGURE-SPEC.md`: flow, tree,
layers, sequence, memory, graph); `::: seq` (lanes and messages: `lanes: A | B`, `A -> B: message // caption`,
`@ B: note // caption`, `A --x B: lost`); `::: frames` (frames separated by `---`); `::: explore id=… title="…"`
(`in: x = 3 [0..6 step 1] "label"`, `let:`, `out: y = expr "label"`, `plot: line|curve|scatter|bar …`, `check: y`);
`::: widget name` + JSON for book-specific widgets in `books/<book>/widgets.js` (they must compute exactly what the
book computes).

**Terms in text:** defined terms are linked automatically on first use in each later section. If a term must appear
before its section, explain it in plain words there and add `glosses=<term-id>` to that section's `{…}` line.

## Self-check after EVERY section (before writing the next)

Before the first section, read `traps.md` (beside this file): the faults independent readers found in chapters 4–9.

After each section, two steps, in this order:

**A. The machine (free).** `us lint <book> chN` and look only at items in the lines you just wrote. Fix each, or
leave it knowing why (an ABSOLUTE that is exactly true stays). It catches: unexplained capital-letter names and
everyday words used technically, "N things:" lists of another length, absolutes, `^` in `{= =}`, questions using a
term taught later, pointers to later sections, Bash-only commands, inline code too wide for a phone, crowded
paragraphs.

**B. Your judgement**, on what no program can see. Reread the section once against:
1. **Claims.** Every technical statement true *exactly*, for this version, as a run or a dated source shows. Name the
   condition ("with the default settings", "in practice", "Spring's rule, not HTTP's").
2. **Counts the lint cannot see.** "the other six", "the ninth request", "two mistakes": count from the run.
3. **Each question answerable** from what is above it, with every value in its own text.
4. **Features in one row.** A new Java or library feature explained in a single `::: steps` row gets its own sentence.
5. **Claims about changes.** "The controller does not change": check the diffs you show.
6. **Shown, not only told.** Every setting, property or command the text mentions is shown, with its real output.
7. **One meaning per word**, and no idioms (rules 13–14). Our own UI words ("fold") named as the page shows them.
8. **New things.** At most 4 per section (terms + language features + new library names); the build warns past that.

## Before you finish a section

`us chapter <book> chN`: 0 errors, 0 warnings, lint items in this section handled. Read `plainword-report.txt`. Every part present; every number from a
run or a computation; every question has a worked twin before it; every term has its card; every picture readable at
360 px (`us view <book>`).
