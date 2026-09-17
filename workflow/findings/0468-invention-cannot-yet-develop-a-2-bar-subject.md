---
id: 468
slug: invention-cannot-yet-develop-a-2-bar-subject
severity: medium
disposition: open
scope: episode (free tail, crossing gate), planner.harmonic_planner (bar 29 chromatic), subject library 2-bar line frame
rules: [L030, L004, E010]
blocked_by: []
---

# The invention cannot yet develop a 2-bar subject: episodes refuse and a flattened seventh sounds in bar 29

## Problem

SG Session 3 recommends drawing the invention's subject length over 1-2 bars (fork 4 of
`docs/Tier3_Design/sg_engaging_subjects_solution.md`). Bach's measurable invention subjects (P1 windows, canonical.db)
span 0.5-2 whole notes. Rounded up to whole 4/4 bars that is 4 one-bar and 2 two-bar (BWV 773, 781). The subjects
of the accompanied openings (BWV 776-778, 780, 782-786) cannot be measured from the second entry.

A probe on branch `s/sg-2bar-invention` (2026-09-17, since pruned):
- swept a 2-bar LINE frame, `4-4_2bar_bar_2v_line`: `--length-bars 2 --harmonic-rhythm bar --invertible false`,
  85759 pairs, 4270 invertible, 0 grails;
- promoted it in the worktree only;
- composed `genre: invention`, `subject_length_bars: 2` in C, Am, Dm and G, seeds 1000-1001.

| piece | result |
|---|---|
| Am/1000 | REFUSED: `Episode free tail at bar 12: the directed tail could not be co-optimised as a clean two-voice texture` (L030) |
| Dm/1000 | REFUSED: `episode voice crossing survived the by-construction gates` |
| C/1000 | 2 errors: `unwarranted_chromatic` A#2 (bass) bar 29 beats 1.25, 3 |
| C/1001 | 1 error: `unwarranted_chromatic` A#5 bar 29 beat 4.25 |
| G/1000 | 2 errors: `unwarranted_chromatic` F3 bar 29 beats 1.25, 3 |
| G/1001 | 3 errors: `unwarranted_chromatic` F3/F4/F5 bar 29 |
| Am/1001, Dm/1001 | 0 errors (14 and 8 warnings) |

The 1-bar line frame's baseline (Am/Dm/Gm x 1000-1005 on master `c6715b4d`) is 1 refusal in 18, with 0-1 errors
per piece.

## Analysis (summary, not traced)

- **Bar 29, every major piece.** The same bar, both keys, both seeds, in V, vi and IV slots of the home key: a
  flattened seventh (B♭ in C, F♮ in G). That is a structural site, not a subject. Most likely a region planned for
  IV or a subdominant key whose flat seventh a 2-bar statement carries into home-key slots. The 1-bar form never
  reaches it.
- **The two refusals** are episode faults at bar 12 (free tail, crossing). A 2-bar subject's fragments are longer
  than the episode machinery's 1-bar-calibrated reps expect.
- **What's needed.** Read the plan (the `.trace` of C/1000 and Am/1000) before any change. Then decide whether the
  length draw is plumbed (a seeded draw from a mined subject-length table, the `resolve_metre` pattern; L029 governs
  `subject_length_bars`) after the invention develops a 2-bar subject cleanly.

## Repro

The 2-bar line frame is not committed. Sweep and promote it in a worktree first:

```
.venv\Scripts\python.exe tools\dcp_subject_search.py --seeds 100 --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --invertible false --out output\s3\line2\4-4_2bar_bar_2v_line
.venv\Scripts\python.exe tools\dcp_promote_subjects.py --src output\s3\line2
```

Then compose a brief `genre: invention`, `home_key: C`, `subject_length_bars: 2` with `--seed 1000`. The probe's
sweep and composes are kept in the main checkout: `output\pruned_worktrees\sg-2bar-invention\` and `output\sg2bar\`.

## Why its own session

It is the invention form, episodes and harmony plan meeting a subject twice as long as they were built around.
Several subsystems, and every fix is ear-gated.
