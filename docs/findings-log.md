# Findings log: scores and fault classes per chapter

Scores are from an independent Sonnet reader (Class X student, phone, English not first language), strict.
Classes: WORD (undefined/jargon/acronym), MEANING (one word, two meanings), COUNT, REF (forward/ wrong kind),
CLAIM (false or overstated), QUESTION (unfair or ahead), SHELL, WIDE/DENSE (phone), FEATURE (feature in one row), NUMBER.

| Chapter | Writer | Draft score | After fix | Findings by class (draft) |
|---|---|---|---|---|
| ch7 | Sonnet | 6 | 6 (blind re-score 2026-12-11; usefulness 9/10; new findings: Git never taught, "deployment/shell/sandbox" undefined, wide log lines) | WORD 5, CLAIM 6, REF 3, MEANING 2, SHELL 1, FEATURE 2 |
| ch8 | Sonnet | 6 | 6 (blind re-score 2026-12-11; usefulness 9/10; new: dispatch, /dev/null, IPv6 undefined; double negative; 429 on menu revealed late) | CLAIM 7, WORD 4, MEANING 3, COUNT 3, DENSE 2, REF 2, QUESTION 1, NUMBER 1 (missed by lead) |
| ch9 | Sonnet | 6.5 | fix pass done (all 20 verified), not re-scored |
| ch10 (3 sections) | Opus 5.5 medium, new skills + lint | 6 (usefulness 8) | — | CLAIM 18, WORD 5, COUNT 4, QUESTION 2, SHELL 1, WIDE 1, REF 2, MEANING 2 |

Rule of three, applied 2026-12-11: WORD, COUNT, REF, SHELL, WIDE/DENSE, NUMBER became `us lint` rules; CLAIM and
MEANING patterns went to `plugin/skills/write-section/traps.md`.

## Finding (2026-12-11): fixing does not move the score
Blind re-scores of fixed chapters 7 and 8: phone 6/10 (unchanged), usefulness 9/10. A fresh reader finds a fresh
set of faults of the SAME classes (undefined words, two names for one idea, dense lines, wide lines, late reveals).
Fix passes remove instances; only prevention at writing time (lint, traps, writer quality) can move the score.
Open question: is 6 partly the reader's anchor? Test: score a chapter written with the new skills (ch10, Opus).

## Finding (2026-12-11): the ruler is flawed
Opus with the new skills drafted ch10 and scored 6, like every Sonnet draft. Every score sits at 6 whatever the writer
or the fixes: the measurement is anchored. Causes: (1) the reader reads the Markdown source, not the page: it cannot
see code files, runs or pieces, so "points at code not shown" findings are partly artefacts; (2) "list at most N
places" + "strict" always yields N places and a score near 6; (3) no verification before scoring; (4) no length
normalisation. Next: score from the rendered page text (`us text`), and compute the score from verified,
severity-weighted stops per 1,000 words, with the scale fixed in advance.
