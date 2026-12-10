# State (update before every stop)

**Status:** WORKING on the build phase. Deliverable 1 done (docs/REVIEW-1.md); Deliverable 2 done (docs/PRODUCT-PLAN.md); W1, W2, W3-core done.
**Next step:** W4 figure engine (port v5.3 scripts/us_draw.py + us_render.py from the unzipped copy in the scratchpad or
Downloads/understudy-v5.3-clean.zip; raise caps, add 360 px + B/W rules), then W5 cost log, then W8 networks pilot.
W3 follow-up: port v5.3 explore.js + plot.js for sliders and charts. Pipeline: `us all spring-boot`.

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
- Private artifact: https://claude.ai/artifact/Qt3CGzceDboHJc1M3x7G6w (slug c162794b-20b8-45ea-ba98-afd449862714, version 1796884990-7cdd). Republish with publish_files + base_version from get_artifact.
- 2026-12-10: W1 (package, `us` CLI, tests); studies of JojoCode + v5.3 folded into PRODUCT-PLAN; Class X attack on ch1 fixed (39 edits).
- 2026-12-10: W2 (uxl ported, Python/JS parity 582 cases) and W3 core (`::: example` re-solvable worked examples + regenerating practice questions).
