---
id: 499
slug: duetto-episode-fill-underfills-its-gap-at-seed-1004
severity: medium
disposition: open
scope: episode_planner_build._fill_schedule
rules: [L021]
blocked_by: []
---

# The duetto's episode planner leaves a short last statement, and the renderer refuses to pad it

## Problem

Composing the duetto over five seeds surfaced a hard refusal the engine raises against its own plan:

```
AssertionError: episode fill UNDERFILLS its gap: the last statement at 23 spans 3/4 but the episode
ends at 24. The renderer would pad the remainder with dead filler (the old grid-stretch noodling).
Fix the PLANNER, not the renderer: episode_planner_build._fill_schedule must leave any remainder to
the directed free tail, never a short last statement.
```

The assertion is correct and is doing its job (L021: refuse rather than pad). The defect is upstream,
where the message says it is: `_fill_schedule` placed a 3/4 statement into a gap that ends a quarter
later, leaving a remainder it neither absorbed nor handed to the free tail.

**PRE-EXISTING, not caused by the #0497 draw repair.** The repro below pins the subject that the
draw selected on master (`prize_C_17_27` at seed 1004), so it reproduces on master's own behaviour.
It is recorded here because the #0497 session surfaced it and it has no finding.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre duetto --home-key C --seed 1004 --subject prize_C_17_27 --out output\f0499
```

## Context: the duetto's seed yield

Five seeds, C major, composed on master's own draws (each pinned to the row master's `subjects:`-span
draw selects):

| seed | subject | result |
|---|---|---|
| 1000 | `prize_C_21_20` | 48 bars, 0 errors, 2 warnings |
| 1001 | `prize_C_57_21` | 51 bars, 0 errors, 6 warnings |
| 1002 | `prize_C_67_23` | 49 bars, 0 errors, 1 warning |
| 1003 | `prize_C_29_26` | 48 bars, 0 errors, 3 warnings |
| 1004 | `prize_C_17_27` | **FAILED** (this finding) |

The neighbouring failure mode -- `episode voice crossing survived the by-construction gates` -- is
#0472's class and is not re-filed here.
