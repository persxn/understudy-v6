# State (update before every stop)

**Status:** WORKING on Deliverable 2 (product plan). Deliverable 1 is done: see docs/REVIEW-1.md.
**Next step:** Deliverable 2. Study JojoCode (C:\Users\Calamity\Desktop\jojocode) and the old Understudy v5.3
engines (find them; do NOT read the old skills, rules or writing instructions), then write docs/PRODUCT-PLAN.md.
Whole pipeline: `us all spring-boot` (one line per stage).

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
- Private artifact: https://claude.ai/artifact/Qt3CGzceDboHJc1M3x7G6w (slug c162794b-20b8-45ea-ba98-afd449862714). Republish with publish_files + base_version from get_artifact.
