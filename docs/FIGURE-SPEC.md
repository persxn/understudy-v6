# Figure spec

`understudy.figure` turns a few lines of text into one inline `<svg>` for the study-book site. Standard library only.

```python
from understudy.figure import render, check, describe, FigureError
svg = render(spec)       # one <svg ...> string; role="img", aria-label = describe(spec)
check(svg)               # list of problems, [] when fine
describe(spec)           # the plain-language alt text: the title, then what the figure shows
```

`render(spec, fig_id="x")` names the figure; by default the id is a hash of the spec, so the same spec gives the
same bytes and two figures on one page never share an id. A bad spec raises `FigureError`: `line N: ...` and the fix.

## Language

One statement per line. `# ` starts a comment. Blank lines are ignored.

```
title: Text                  drawn top left (wraps)
kind: flow|tree|layers|sequence|memory|graph    inferred when left out
dir: down|right              flow, tree, graph; default down. A row too wide for a phone is turned down
hot: a b      shade: c       highlight (amber fill, heavy border) / secondary fill with a dashed border
color: blue a b              any palette colour: amber blue teal peach violet coral green (or 1 to 7)
```

Labels: an id is its own label; `` `code` `` is monospace; `\n` breaks a line; long labels wrap.

## Layouts

**flow** (`box` `round` `diamond` `store` `note`; arrows `->` `..>` dashed `=>` heavy `--` `<->`; chains allowed)

```
round go: start
diamond q: built in?
go -> q
q -> run: yes
q -> fork: no
fork ..> q: retry
```

**tree** (each box has one parent; a tree too wide for a phone becomes an indented outline)

```
kind: tree
root -> left: < 5
root -> right: >= 5
```

**layers** (bands top to bottom; `@` adds a side note; arrows join neighbouring layers)

```
layer user: User space @ high addresses
in user: sh = bash; ps = `ps -e`
layer kern: Kernel
in kern: tbl = process table
ps ..> tbl: reads
```

**sequence** (actors, then messages in time order; `note over a,b: text`)

```
actor sh: shell
sh -> k: `fork()`
k ..> sh: child pid
note over sh,k: wait
sh -> sh: loop
```

**memory** (`vars` one row of named cells, `@` an address; `row` an array; `frame` a labelled box)

```
frame swap: swap's frame
vars: a=1000@3000 b=1004@3008 | shade=b
frame main: main's frame
vars: x=3@1000 y=7@1004 | hot=x
row arr: 10 20 30 | at=1000 step=4 | hot=1 p=0
ptr a -> x: writes
ptr b -> null
```

`row` marks: `at=` first address, `step=` bytes, `hot=` `shade=` cell numbers (`2-3` ranges), `p=0` puts the label p
under cell 0. `index: 1` or `index: off` changes the index numbers. A `vars` row wider than a phone wraps down.

**graph** (automata and LR item sets; built-in layout, no Graphviz)

```
kind: graph
start: S0
accept: S2
S0 -> S1: a
S1 -> S1: b
S1 => S2: a
S2 -> S0: c
```

`start` gets an arrow from nowhere, `accept` a double ring, a self-loop is drawn at its state, parallel arrows
merge into one label. `shape: box` draws item sets: `node I0: E' → • E\nE → • E + T`, one item per line, the dot
large, and in `[E → E •, a/b]` the look-ahead in italics. `grammar: E → E + T | T` and `legend: amber = meaning`
are drawn under the figure. `family:` maps need the book plan and are not supported.

## Limits and checks

At most 30 boxes (60 cells), 6 lines per label, a viewBox at most 420 wide. At 420 the smallest text, 14.5 units,
shows at 11 px on a 320 px phone; `check` flags any `font-size * 320 / width < 11` and any font under 13. What does
not fit goes top to bottom: a row turns down, crowded labels narrow, a tree becomes an outline, bands stack their
items. A sequence of more than about four actors, or a flow with a very wide rank, is refused with a message.

`check(svg)` also reports text over a box border, labels on each other or on a box, an arrow through a box or
label, hard-coded black or white, a palette fill without dark text or print pattern, a missing `role`/`aria-label`.

## Theme and print

Page classes (the site styles them): `ink` text and dark fills, `stroke` lines, `paper` box backgrounds,
`soft` secondary fills. Text is `class="ink"` unless it sits on a palette fill, where it is `#141414`.

| class | fill | name | print pattern |
|-------|------|------|---------------|
| f1 | #ffbe0b | amber (hot) | hatching / |
| f2 | #74c0fc | blue | dots |
| f3 | #63e6be | teal | cross-hatching |
| f4 | #ffd8a8 | peach | horizontal lines |
| f5 | #b197fc | violet | vertical lines |
| f6 | #ff8787 | coral | hatching \ |
| f7 | #8ce99a | green | small squares |

Each figure carries `@media print { #id .f1 { fill: url(#id-p1) } ... }` and its `<pattern>` defs, all ids prefixed
with the figure id. Arrow kinds differ by line, not colour: solid, dashed, heavy.
