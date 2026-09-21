---
id: 468
slug: invention-cannot-yet-develop-a-2-bar-subject
severity: medium
disposition: implemented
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

## Resolution (2026-09-17, branch `s/sg-2bar-subject`)

**Root of the bar-29 errors: two readers of the development grid disagreed.**
- `entry_planner_alignment` snapped key arrivals onto `range(dev_start, recap, period)`. That list includes a start
  whose statement cannot end by the recap (bar 29 for a 2-bar subject before a recap at 30), and it misses the start
  the entry loop abuts onto the recap.
- C/1000's home return landed on 29, where no entry is placed. The Dm->C episode (bars 27-29) then sounded D minor's
  B-flat in C major's bar-29 slots.
- **The woven sinfonia C/1000 had the 1-bar variant.** Home landed at 25 while the entry loop abutted its last start
  to 26, so C arrived inside the Dm->C episode (bars 23-25).

**Fix, one grid.**
- `entry_planner_grid.development_starts`, with `abutted`, is the grid `_append_development_entries` walks: each
  statement ends by the recap, and the last abuts the recap where a shorter gap would strand an episode.
- The alignment snaps only onto those starts and the recap. `DEVELOPMENT_EPISODE_GAP_BARS` moves with it (M008).
- **Byte-identical** on invention C/1000, G/1, Am/1000, Gm/1003 and duetto C/1000, Dm/1001.
- **Sinfonia C/1000 changes:** it returns home at 22, an entry start, instead of inside an episode. 0 errors,
  0 warnings.
- **2-bar C/G x 1000/1001:** error-free, with the home return at the recap entry (bar 30).

**The two refusals are one subject, and they predate everything today.** `subject_Am_19_451`, drawn by seed 1000 in
Am and Dm, refuses in an episode at bar 12 on the pre-#0368 tree too:
- Am: the directed free tail targets degree 2 in both voices at the seam into the entry, so every follower window is
  vetoed by unison or crossing;
- Dm: an episode seat crosses.

L030 rejects a subject its episodes cannot develop, by design.

**Rates, invention C/G/Am/Dm x seeds 1000-1005:**

| subject | composed | refused | error-clean | errors |
|---|---|---|---|---|
| 1 bar | 24 | 0 | 15 | 11 |
| 2 bars | 22 | 2 | 18 | 4 |

The 2-bar pieces' 4 errors are #0406's class (a leading tone in the close's iv slot), which the 1-bar pieces carry
too.

**Ear, delegated to Bob.** Two blind pairs, order swapped, bars 1-12:
- C/1000: he chose the 2-bar piece ("a real imitative opening ... one idea passed between the hands three times"; the
  1-bar subject "melts into the texture"). Both were not fit, for local faults.
- G/1005: he chose the 2-bar piece, FIT ("four statements, passed between the hands"). The 1-bar piece was NOT FIT
  ("a subject stated only in one hand, and gone by bar 4, is not a subject").

**The length is drawn.** `invention.yaml` names `subject_length_source: inventions`.
- `brief_resolver_subject_length` draws `subject_length_bars` per seed (salt `SEED_SUBJECT_LENGTH_SALT`) from
  `data/mined/inventions/subject_length.yaml`: Bach's measurable subjects, 4 one-bar and 2 two-bar.
- A brief that states `subject_length_bars` pins it.
- The 2-bar line frame `4-4_2bar_bar_2v_line` is promoted (85759 pairs, 1306 invertible at all three distances).
- Seeds 1000 and 1002-1009 draw one bar and 1001 draws two. Invention C/1000 is byte-identical to master, and C/1001
  is byte-identical to the pinned 2-bar compose.

**Tests.**
- `tests/key_arrival_alignment_test.py`: the old grid's bar 29 and bar 25 are the preconditions it rejects.
- `tests/subject_length_draw_test.py`: a pinned brief, a genre without a source, determinism, and malformed mines and
  escaping sources refused.
- Targeted gate: 999 passed. Its 2 failures were already red on master and are fixed here: `driver_refusal` was
  missing from `pyproject.toml`, and #0438's pedal seat typed `(0, 127)` instead of `FULL_MIDI_RANGE`.

## Superseded mechanism (2026-09-19, fingerprints W1)

The resolution above is intact as HISTORY and its premise is gone: `entry_planner_grid`
(`development_starts` / `abutted` / `DEVELOPMENT_EPISODE_GAP_BARS`) and
`entry_planner_alignment.align_journey_to_entries` are DELETED. There is no density grid to snap
a key arrival onto, so the class of defect this finding names -- an arrival landing on a start no
statement fits -- cannot recur by that route.

What replaces it: the journey's arrivals are BOUNDED at the draw
(`ImitativeModel.journey_bounds` -> `key_planner_arrival_jitter`), so an area is at least one
subject plus the shortest renderable episode; the development is laid out per arrival SEGMENT
(`planner.development_tiler`), so every arrival BEGINS a block and is stated by its first entry;
and `plan_invariants_development.EveryArrivalStated` refuses a plan where one is not.
