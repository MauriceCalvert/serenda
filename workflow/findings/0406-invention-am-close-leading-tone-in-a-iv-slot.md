---
id: 406
slug: invention-am-close-leading-tone-in-a-iv-slot
severity: medium
disposition: open
scope: cadence / planner.harmonic_planner (the close's grid slots)
rules: [E010, R014]
blocked_by: []
---

## Problem

The plain invention in A minor at seed 1003 carries two checker ERRORS near its close, so it is not fit for
audition (E010). Both are `unwarranted_chromatic` in the bass at bar 35:

- beat 2: "the chromatic G#4 is unwarranted in the iv (PD) slot of A minor";
- beat 2.5: the same G#, an octave lower (G#2).

The rendered bass plays the leading tone where the harmonic grid still plans iv. So the grid's slot split of the
penultimate bars and what the cadence actually sounds disagree. That is #0393's family ("the cadence grid's harmonic
rhythm ignores the template"), whose fix (`c7ada6da`) made the template's bass state the cadence harmonic rhythm for
TRIPLE-metre minor closes. This piece is in 4/4. Suspected, not yet verified: read `result.plan.harmonic_grid` for bars
34-36 against the cadence template's bass before concluding.

## Repro

On master `a7a0b4ff`, identically with and without #0384's chord-quality draw:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1003 --out output\invention_am_1003
```

The `.trace` dashboard reports `Faults: 2 error(s)` with the two lines above.

## Coverage

Found 2026-09-16 while composing #0384's A/B (invention A minor, seeds 1000-1004). Of those five convention seeds on
master, 1000 and 1001 compose clean, 1003 carries these errors, and 1002 and 1004 are refused in their episodes (#0377's
class). Other keys, seeds and genres sharing the close are unmeasured.

## Why its own session

It is an error-level fault in a shipped genre's close, probably one of #0393's family in duple metre. It needs its own
reading of the grid against the template and its own confirming composes, apart from #0384's harmony A/B.
