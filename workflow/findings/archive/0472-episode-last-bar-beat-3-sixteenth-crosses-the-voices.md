---
id: 472
slug: episode-last-bar-beat-3-sixteenth-crosses-the-voices
severity: medium
disposition: open
scope: episode (the seat that realises an episode's last bar)
rules: [L004, L030]
blocked_by: []
---

# An episode's last bar crosses the voices for a sixteenth on beat 3, and the invention refuses

## Problem

`episode.render_finalise._assert_no_episode_crossing` ("episode voice crossing survived the by-construction gates --
a seat produced a crossed vertical") refuses inventions again. #0438 closed its class 1 on 2026-09-16 with "no
sighting left to trace; the gate stays and will fire again if one returns". It has returned, three times in one
80-seed invention set (keys C, G, Am, Dm; seeds 1000-1009; 1- and 2-bar subjects), always the same shape: **the
soprano sounds below the bass for one sixteenth on beat 3 of the LAST bar of a two-bar episode.**

| piece | code | crossing | episode | drawn subject |
|---|---|---|---|---|
| invention Dm, 2-bar subject, seed 1000 | master `76961d91` | bar 20 beat 3 | bars 19-20 | `subject_Am_19_451` |
| invention Am, 1-bar subject, seed 1008 | `s/sg-register-neutral` | bar 26 beat 3 | bars 25-26 | `subject_Am_2_227` |
| invention C, 2-bar subject, seed 1009 | `s/sg-register-neutral` | bar 28 beat 3 | bars 27-28 | `subject_C_0_59` |

The last two composed cleanly on master. The register-neutral branch (counterpoint_solver_legal_set.md sec 20)
changed only the inversion entries' free counter-line (`counterpoint.inversion_counter`, which now keeps Bach's
countersubject span), and the episodes approaching and following those entries re-plan against it, so different
seeds reach the same defect. The defect itself is on master (the first row).

## Repro

From a checkout at or after the sec 20 merge (PowerShell). Invention length is pinned by a brief (`genre: invention`,
`home_key: <key>`, `subject_length_bars: <1|2>`):
```
.venv\Scripts\python.exe tools\compose.py <brief Dm 2-bar> --seed 1000 --no-pdf --out output\f0472
.venv\Scripts\python.exe tools\compose.py <brief Am 1-bar> --seed 1008 --no-pdf --out output\f0472
.venv\Scripts\python.exe tools\compose.py <brief C 2-bar> --seed 1009 --no-pdf --out output\f0472
```
The first reproduces on master before the merge too. Each writes its `.brief` and `.trace` (#0377).

## Coverage

3 of 80 invention seeds in that set (the duetto, which shares the entry planner, refused none on it). The fixed
position (an episode's last bar, beat 3, a sixteenth) points at one producing site rather than at chance.

## Impact

An invention that should compose refuses. Refusal is correct (L030: no degrade); the defect is the seat that
produced the crossing, which no by-construction gate sees.

## Fix sketch

Trace one repro to the seat that places the beat-3 sixteenth of the episode's closing bar: which rep, which pitch,
which gate should have seen it (#0438's note: the emit gate covers alone only "the post-seat pedal reps that no
by-construction gate sees"). Fix at the producing seat; never loosen the assert (D010).

## Further sighting: fingerprints W1/W2, 2026-09-19 (`s/fingerprints-s2`)

The same gate, the same shape, and the rate is UNCHANGED -- which is the useful part of this
sighting. Over invention keys C/G/Am/Dm x seeds 1000-1002:

| | master `b5c6baac` | W1+W2 |
|---|---|---|
| error-clean cells | 8 of 12 | 8 of 12 |
| hard aborts on this gate | 1 (Am/1000) | 1 (**C/1000**) |
| cells with errors | G/1002 (12), Am/1002 (1), Dm/1002 (1) | the same three, the same counts |

W1 changes which voice leads which episode (the hand-off replaces `gap_idx % 2`) and which bars
the episodes occupy, so a different seed reaches the defect -- exactly what this finding already
records for the register-neutral branch ("different seeds reach the same defect; the defect itself
is on master"). C/1000's crossing is in the dominant-preparation episode (bars 34-35 of 37), the
last bars of a two-bar episode, soprano below bass.

**Consequence for the fingerprints campaign:** invention C/1000 is the reference cell of the
matrix and it does not compose. The audition of W1/W2 is blocked on this finding, the way #0481
blocks the SG audition.

**SUPERSEDED WITHIN THE SAME SESSION -- the table above is a mid-session reading.** The abort moved
twice as W1's layout changed and was GONE by the commit: S2 shipped `d757106f` with error-clean 9 of
12 and **zero** aborts on this gate, not 8 of 12 with one. Session S2b re-ran the same matrix
(invention C/G/Am/Dm x seeds 1000-1002) after the episode-material and transform-ledger changes:
**9 of 12 error-clean, 0 aborts, the same three faulty cells at the same counts as master.** The
finding's substance is untouched -- the crossing seat is still unfixed and will fire again on some
seed -- but the rate claim ("UNCHANGED") was read off an intermediate build and must not be quoted.

## Further sighting: none in S2b (2026-09-19)

Twelve invention cells plus duetto G/1 and sinfonia C/1000 composed without this gate firing once.
The defect is seed-and-geometry dependent and both sessions moved the geometry, so its absence here
is no evidence that the producing seat is fixed. It is not.


## The first repro no longer fires (2026-09-20 drain)

`invention Dm, 2-bar subject, seed 1000` -- the row this finding calls "reproduces on master" --
composes clean on master `de0bf2cb`: 37 bars, **0 errors**, 6 warnings, no crossing. Between the
filing and now, #0481's seat clamp, #0490's carried arrivals, W1/W2's episode layout and #0505's
far-point pile have all moved the geometry, which is exactly the sensitivity this finding already
documents ("different seeds reach the same defect").

So the finding currently has **no live repro**, and the table above must not be read as one. That
does not close it: the producing seat is unfixed and the gate will fire again. Whoever takes it
should sweep first (the last sightings were 3 of 80 invention seeds) and work from a repro found
on the tip, not from these rows.
