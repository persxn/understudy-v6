# Findings log: scores and fault classes per chapter

Scores are from an independent Sonnet reader (Class X student, phone, English not first language), strict.
Classes: WORD (undefined/jargon/acronym), MEANING (one word, two meanings), COUNT, REF (forward/ wrong kind),
CLAIM (false or overstated), QUESTION (unfair or ahead), SHELL, WIDE/DENSE (phone), FEATURE (feature in one row), NUMBER.

| Chapter | Writer | Draft score | After fix | Findings by class (draft) |
|---|---|---|---|---|
| ch7 | Sonnet | 6 | 6 (blind re-score 2026-12-11; usefulness 9/10; new findings: Git never taught, "deployment/shell/sandbox" undefined, wide log lines) | WORD 5, CLAIM 6, REF 3, MEANING 2, SHELL 1, FEATURE 2 |
| ch8 | Sonnet | 6 | 6 (blind re-score 2026-12-11; usefulness 9/10; new: dispatch, /dev/null, IPv6 undefined; double negative; 429 on menu revealed late) | CLAIM 7, WORD 4, MEANING 3, COUNT 3, DENSE 2, REF 2, QUESTION 1, NUMBER 1 (missed by lead) |
| ch9 | Sonnet | 6.5 | pending | CLAIM 18, WORD 5, COUNT 4, QUESTION 2, SHELL 1, WIDE 1, REF 2, MEANING 2 |

Rule of three, applied 2026-12-11: WORD, COUNT, REF, SHELL, WIDE/DENSE, NUMBER became `us lint` rules; CLAIM and
MEANING patterns went to `plugin/skills/write-section/traps.md`.

## Finding (2026-12-11): fixing does not move the score
Blind re-scores of fixed chapters 7 and 8: phone 6/10 (unchanged), usefulness 9/10. A fresh reader finds a fresh
set of faults of the SAME classes (undefined words, two names for one idea, dense lines, wide lines, late reveals).
Fix passes remove instances; only prevention at writing time (lint, traps, writer quality) can move the score.
Open question: is 6 partly the reader's anchor? Test: score a chapter written with the new skills (ch10, Opus).
