# State (update before every stop)

**Status:** WORKING on Deliverable 1 (three Spring Boot chapters).
**Next step:** write the one-page guide plan, then chapter 1. Include the Metro map (D5) built from the three chapters' needs/teaches, with its viewport tests.

## Environment
- Repo: C:\Users\Calamity\understudy. JDK: C:\Users\Calamity\understudy-tools\jdk-25.0.5.1+2 (Temurin 25 LTS, portable).
- Spring Boot current release per start.spring.io on 2026-12-10: 4.2.0 (Java options 17/21/25/27). Maven comes via the project's wrapper.

## Usage protocol (owner instruction, 2026-12-10)
- Check `python tools/usage.py` between work chunks. Exit 1 (5-hour window >= 95%): update this file, then
  CronCreate a one-shot resume at the "resume" time it prints (reset + 5 min), then stop.
- Exit 2 (weekly >= 98%): update this file, CronDelete every Understudy cron, stop.
- A recurring hourly heartbeat cron (minute 27) resumes work if the session is idle.
- Owner decision 2026-12-10: run to 98% weekly (overrides the 20% budget in §7) and do NOT wait at review
  gates: after each deliverable, write its review notes to docs/REVIEW-n.md and go straight on.

## Log
- 2026-12-10: repo created, JDK installed, usage checker written.
