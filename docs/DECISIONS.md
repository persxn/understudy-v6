# Decisions

**D1 (2026-12-10) Java 25 LTS + Spring Boot 4.2.0.** Latest LTS and current Boot release (start.spring.io). A
beginner starting today should learn what they will meet at work; older versions only where the reader meets
them in the wild (noted in "Under the hood").

**D2 (2026-12-10) Portable JDK outside the repo.** No system install, nothing to undo but one folder.

**D3 (2026-12-10) Auto-resume by cron, gated by usage snapshot.** The status line already writes
rate-limit data to ~/satyameva-recon/usage.json; tools/usage.py reads it. Precise one-shot at reset+5 min
when the 5-hour window reaches 95%, plus an hourly heartbeat as a safety net. Cron jobs are session-only:
closing this Claude session ends them.

**D4 (2026-12-10, owner) Budget and gates.** Build until weekly usage reaches 98% (replaces §7's 20% cap). Do not
stop at the §8 review gates; leave the review notes in docs/REVIEW-n.md and continue.

**D5 (2026-12-10, owner asked) Dependency view = "the Metro map".** Options weighed: force-directed graph (the old
one; tangles and overflows on phones), collapsible tree (fits phones but a concept can have two parents, so
it lies), game skill tree (pretty, but wide), metro map (chosen), focus view (chosen as its partner).
- Metro map: each chapter is a coloured line, each concept a station, shared concepts are interchanges.
  Layered layout (longest-path layers, barycentre crossing reduction, 45-degree routed lines) computed at BUILD
  time by an engine, so it is deterministic and testable; no physics in the browser. Runs top-to-bottom on
  narrow screens, left-to-right on wide. Same component for the shelf (book needs book) and inside a book.
- Focus view: one station in the middle, "needs" above, "unlocks" below, as big tappable cards. Default on
  phones; the map is one tap away.
- Station fill shows the reader's state (not started / learning / solid / due for review); "ready" stations
  glow. Route planner: pick a destination, it lights the shortest path through what you do not know yet,
  with a time estimate.
- Plain list equivalent for screen readers and print; print uses patterns, not colour.
- One source: each section declares needs/teaches; the same graph drives the map AND the "term used before
  it is taught" check, and a cycle is a build error.
- No UI bugs by test: headless browser at 360/390/768/1280/1920 px, light and dark; asserts no page scrolls
  sideways, no overlapping stations or labels, taps >= 44 px, pinch/pan/fit work, keyboard reaches every station.

**D6 (2026-12-10) Book source = Markdown + `:::` directives + `{= =}` computed numbers.** Options weighed: raw HTML
(precise but ~3x the tokens), JSON/YAML specs only (machine-friendly, unreadable prose), Markdown with directives
(chosen: cheap to write, readable in Git, every structure the checks need is explicit). Numbers from real output
via `out()`/`grab()` inside `{= =}`.

**D7 (2026-12-10) Metro map v1 = one trunk + dependency arcs (amends D5).** A 2-D layered map needs pan/zoom and
still crowds at 360 px. One vertical trunk (stations = sections, chapter-coloured segments, interchanges as
pills) with arcs in a fixed 66 px gutter can never overflow, keeps full-width labels, and is measured from the
real rows after layout. The 2-D map remains a candidate for the bookshelf level (book-to-book) in Deliverable 2.

**D8 (2026-12-10) Real output is captured once, cached by hash, scrubbed, committed.** `books/<b>/runs/*.json`
are committed so a book builds without Java; a changed program or spec makes its run stale and the build says so.

**D9 (2026-12-10) Print = the same page with a print stylesheet; PDF made by the browser's own print engine.**
Folds open before printing; answers collected at the end; widgets hidden; steppers print as lists.
