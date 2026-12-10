# State (update before every stop)

**Status:** WORKING on the build phase. Deliverable 1 done (docs/REVIEW-1.md); Deliverable 2 done (docs/PRODUCT-PLAN.md); W1, W2, W3-core, W4, W5, W8 pilot done.
**Next step (owner, 2026-12-10 22:00; quality first, the owner studies Spring Boot from this):**
0. Landing page (site/index.html, the shelf) looks AI-generated (owner's phone screenshot: emoji book icons, generic
   cards). Replace it with a professional neobrutalist LOADING SCREEN: a welcome header (big Space Grotesk wordmark,
   thick frame, hard shadow, a short progress/loader animation that respects reduced motion), which then OPENS INTO THE
   GRAPH VIEW (the map of the book, or a book-to-book map if several books). No emoji. Test at 360/390/768/1280/1920.
1. Map UI: best readability on every viewport (see us view + screenshots at each width).
2. Print engine in the browser: "Print chapter" button + "Print book" page; widgets/animations at default values print.
3. Full-chapter flashcard deck per chapter (all cards + memory hooks), printable cut-out cards; built, no tokens.
4. Printable cheat sheet per book and per chapter (A4, black and white) with a print button.
5. Push (Pages redeploys https://persxn.github.io/understudy-v6/).
6. ch7 verified fix pass, then chapters 8-12 one at a time (write -> independent review -> fix), Sonnet sub-agents,
   never two writers at once (they share runs.toml and book.toml). Weekly budget: 79% at 22:00; each chapter about
   3-5 week points, so stop at 98% may land before ch12: report which chapters are done.

## Environment
- Repo: C:\Users\Calamity\understudy. JDK: C:\Users\Calamity\understudy-tools\jdk-25.0.5.1+2 (Temurin 25 LTS, portable).
- Spring Boot current release per start.spring.io on 2026-12-10: 4.2.0 (Java options 17/21/25/27). Maven comes via the project's wrapper.

## Usage protocol (owner instruction, 2026-12-10)
- Check `python understudy/usage.py` between work chunks. Exit 1 (5-hour window >= 95%): update this file, then
  CronCreate a one-shot resume at the "resume" time it prints (reset + 5 min), then stop.
- Exit 2 (weekly >= 98%): update this file, CronDelete every Understudy cron, stop.
- A recurring hourly heartbeat cron (minute 27) resumes work if the session is idle.
- Owner decision 2026-12-10: run to 98% weekly (overrides the 20% budget in §7) and do NOT wait at review
  gates: after each deliverable, write its review notes to docs/REVIEW-n.md and go straight on.

## Log
- 2026-12-10: repo created, JDK installed, usage checker written.
- 2026-12-10: tools (run/build/check_view/shot), runtime, ch1 and ch2 written, built, checked at 4 widths x 2 themes: 0 problems.
- 2026-12-10: ch3; print PDFs with answers; smoke, offline tests; term autolinks + early-use check; REVIEW-1.md. Deliverable 1 complete.

## Published preview
- Private artifact: https://claude.ai/artifact/Qt3CGzceDboHJc1M3x7G6w (slug c162794b-20b8-45ea-ba98-afd449862714, version 1796918356-5790; spring-boot ch1-7 + networks pilot, UI v2, map v2). Republish with publish_files + base_version from get_artifact.
- 2026-12-10: W1 (package, `us` CLI, tests); studies of JojoCode + v5.3 folded into PRODUCT-PLAN; Class X attack on ch1 fixed (39 edits).
- 2026-12-10: W2 (uxl ported, Python/JS parity 582 cases) and W3 core (`::: example` re-solvable worked examples + regenerating practice questions).
- 2026-12-10: W5 (`us cost`), W8 networks pilot (books/networks/ch4.md, bar widget): 9 window points on Opus.
- 2026-12-10 14:55: W4 figure engine (Sonnet port of v5.3 us_draw, 2564 lines, tests pass) wired as `::: figure`.
- 2026-12-10 15:20: W9 part: cheatsheet.html, shortcuts.html, mixed.html per book (smoke 11/11).
- 2026-12-10 15:30: W10 ready: Pages workflow (builds from committed sources + cached runs) and `us zip <book>` (tested offline from a folder). Pushing to GitHub waits for the owner (outward-facing).
- 2026-12-10 15:40: writer skills added (plugin/). RUNNING: a Sonnet sub-agent writes spring-boot ch4 from the skills only; `us cost` is open for it (stop it with `us cost stop spring-boot` when the agent reports). Then: review its chapter (attack), commit, record the Sonnet cost in PRODUCT-PLAN section 1, improve the skills from its report.
- 2026-12-10 16:05: Sonnet sub-agent wrote spring-boot ch4 from the skills: all checks pass; cost 15 window points, 2 week points (PRODUCT-PLAN section 1). Reader-attack on ch4 running.
- 2026-12-10 16:40: ch4 reader-attack 5/10 -> fix pass -> 6/10 -> third pass (11 edits). Full chapter cost ~29 window points. Plan section 1 updated; next features W13 (one-call chapter build), W14 (feature-before-taught check).
- 2026-12-10 16:55: W14 done (language-feature-before-taught check; spring-boot declares where each feature is taught).
- 2026-12-10 17:05: W13 done (`programs.txt` + `us chapter <book> chN [--view]`); learn skill uses it.
- 2026-12-10 17:10: RUNNING: Sonnet sub-agent writes spring-boot ch5 (skills v2 + us chapter); `us cost` open ("ch5 by a Sonnet sub-agent"). When it reports: us cost stop spring-boot (needs a fresh snapshot), reader-attack score, compare with ch4 (15 write / 5 of 10 first score).
- 2026-12-10 18:00: ch5 first draft 6/10 (ch4 was 5/10) at 11 points; fix pass RUNNING (us cost open "ch5 fix pass"). Next after it: us cost stop, us all, commit, then the outline-before-prose step (plan section 1) as the next lever.
- 2026-12-10 18:10: ch5 fix pass done (3 points); whole ch5 ≈17 points vs ch4 ≈29. Next: outline-before-prose step (plan section 1).
- 2026-12-10 18:25: outline-before-prose step built (`us outline`, checked by `us chapter`; learn skill step 3). ch5 outline drafted.
- 2026-12-10 17:00: W12 MCP server done (understudy/mcp_server.py, MCP SDK 2.3 MCPServer). One-shot cron at 19:55 starts the ch6 measurement in the fresh window.
- 2026-12-10 17:10: W11 part: `us gif` (any stepper -> GIF, buttons hidden, ~70 KB).
- 2026-12-10 17:35: owner asked for PDFs per chapter with widget previews: `us pdf --illustrated` (widgets/animations/charts photographed with default values); 6 PDFs in C:/Users/Calamity/Desktop/understudy-pdfs/. Fixed print tables shrinking pages; pdf now warns if wider than paper.
- 2026-12-10 17:40: owner: pause until 7:55 PM. Hourly heartbeat removed; the 19:55 one-shot recreates it, then starts the ch6 measurement. (Crons are session-only: keep this Claude session open.)
- 2026-12-10 19:56: resumed. Heartbeat recreated. RUNNING: Sonnet sub-agent writes spring-boot ch6 outline-first; `us cost` open ("ch6 by a Sonnet sub-agent"). After: us cost stop (fresh snapshot), reader-attack score, compare with ch4/ch5.
- 2026-12-10 20:30: ch6 written outline-first (29 window points, 64 calls, 86 KB); tooling friction fixed (project refresh, no-chapter guard, honest stop label, needs= hint). Reader-attack score running.
- 2026-12-10 20:40: ch6 first draft 6/10 (outline step did not raise it). Fix pass RUNNING (us cost open "ch6 fix pass"). Next: per-section attack while writing + a build cap of 4 new things per section (plan section 1).
- 2026-12-10 21:10: ch6 fix pass 13 points (whole ch6 ~46). Build + outline cap: 4 new things per section. Skills: per-section self-check list from the faults found in ch4-6.
- 2026-12-10 21:15: RUNNING: Sonnet sub-agent writes spring-boot ch7 (Configuration) with per-section self-check + cap; `us cost` open ("ch7 by a Sonnet sub-agent"). After: us cost stop (fresh snapshot), reader-attack score vs 6/10.
- 2026-12-10 22:00: ch7 written with per-section self-check (16 window points, 65 calls, ~16 self-catches). Reader score running. Owner asked: UI upgrade (fonts, desktop + phone layout) with preview; engines status; remaining chapters plan.
- 2026-12-10 22:30: UI v2 (bundled fonts Atkinson Hyperlegible Next / Space Grotesk / JetBrains Mono; desktop sticky contents sidebar; progress bar; phone Contents button; two-column home). ch7 first draft 6/10. View 0 problems, smoke 11/11.
- 2026-12-10 23:20: map v2 (chapter columns of section cards, routed connectors, list view, detail strip; inspired by the old reader frontend only). view 0 problems, smoke 11/11.
- 2026-12-10 21:50: GitHub repo persxn/understudy-v6 (public), Pages live: https://persxn.github.io/understudy-v6/ (deploys on every push to main via .github/workflows/pages.yml).
- 2026-12-10 22:15: dark mode on Catppuccin Mocha (runtime/us-dark.css, generated by fixes/catppuccin.py); light unchanged.
- 2026-12-11 01:20: library page = neobrutalist loading screen -> graph of books and chapters (understudy/shelf.py, runtime/shelf.js/css; shelf.json per book).
- 2026-12-11 01:50: print engine in the browser (Print chapter / Print book; widgets + animations print at default values), full flashcard deck per chapter (deck-chN.html), cheat sheet per chapter (cheat-chN.html); print typography fixed; ch1 netstat shows LISTENING only.
- 2026-12-11 02:10: ch7 fix pass done (19 findings). RUNNING: Sonnet writes spring-boot ch8 (us cost open "ch8 write"). Then: reader-attack score -> verified fix -> commit/push -> ch9, ch10 until 98% weekly.
- 2026-12-11 02:25: DOUBLE BUFFER (owner): two writers at once. Safety: runs.d/<ch>.toml per chapter, lock on port 8080 for server runs, lock on site/ for build/view. RUNNING: ch8 writer + ch9 writer (ch9 bases Spring code on ch8 final project). Pipeline: when a writer finishes -> reader attack -> verified fix -> commit/push; start the next chapter writer (ch10, ch11...) to keep two in flight, until 98% weekly.
- 2026-12-11 03:00: ch8 written (19 runs; self-check caught 7). Week 87%: ch10 NOT started (would run past 98%). In flight: ch9 writer, ch8 reader attack. Then ch8 fix, ch9 attack+fix.
- 2026-12-11 02:15 IST(local): ch8 reader attack 6/10 (20 findings; #8 2^31 invalid, renders 2147483647). RUNNING: ch8 verified fix pass + ch9 writer. Next: commit ch8 fix; ch9 attack + fix.
- 2026-12-11 (night): OWNER: finish up to ch9, commit, call it a night. ch8 fixed + committed (2^31 now 2**31; prose {= =} is Python, ^ is XOR there). ch9 draft committed (4 sections, 54 runs, base ch8/s3). Heartbeat cron deleted. ch9 reader attack running -> findings to docs/attack-ch9.md; one-shot cron 05:55 does the ch9 fix pass, commits, schedules nothing more. After that: chapters 10-15 in a new session after weekly reset (Sun 13 Dec 01:30), two writers at once.
- 2026-12-11 03:20: OWNER: upgrade skills, trial one chapter on Opus 5.5 medium, review it, harden skills, then generate chapters with the new skills. DONE: us lint + traps.md + skills (lint per section, re-score, rule of three, two-writer rules), docs/findings-log.md; usage reader now trusts raw % (status line showed 1% as 100%). Usage had reset (week 1%). RUNNING: ch9 fix (Sonnet, findings docs/attack-ch9.md) + ch10 writer (Opus 5.5 medium). Next: ch9 re-score; ch10 attack (same Sonnet reader) -> compare Opus draft vs Sonnet drafts (6, 6, 6.5) and token cost -> harden skills from what ch10 shows -> pick writer model -> ch11, ch12 two at once.

## 2026-12-11 04:45 — NEW PIPELINE (owner: every book >= 8/10 layman-friendly AND coverage; production-ready skills; token-efficient)
Built: `us text` (page as seen) · `us brief` (fixed review prompts) · `us score` (computed reader score, scale.toml anchored on
Think Python 2e = 7) · `us vocab` · `us recap` · `us printcheck` (in `us all`) · lint POINTER/LONGSENT/LIST/SYNONYM ·
review skill (beginner per section + expert per chapter vs coverage.toml, verified findings) · subject packs · coverage.toml.
Print: long code/output no longer clipped; tall boxes break; seq labels haloed. 32 print pages, 0 problems.
Calibrated (docs/findings-log.md): ch10.1 7.4 (Opus draft), ch9.1 7.0, ch8.1 6.4; anchor 7.0.
RUNNING: proof of loop on ch10.1 (fixed 8 verified stops -> fresh read round2 -> verify -> score).
NEXT, in order:
1. Finish the proof; if ch10.1 >= 8, record; if not, find what blocks it and fix the skill.
2. Finish ch10 (end parts) with the new per-section loop; expert read vs coverage.toml ch10.
3. Add 1-2 anchors (e.g. MDN "An overview of HTTP", CC-BY-SA) to narrow scale variance (9.5 vs 2.9 per 1,000 now).
4. Rework ch1-ch9 section by section with the page-read loop until each section >= 8 (budget across windows).
5. Then ch11+ with the new loop; two writers at once allowed.
- 2026-12-11 05:00: proof done (ch10 10.1: 7.4 -> 9.4, one round). Window 85%: resume one-shot set for 07:45. NEXT = step 2
  (finish ch10 end parts with the per-section loop; expert read vs coverage.toml ch10), then steps 3-5 above.
