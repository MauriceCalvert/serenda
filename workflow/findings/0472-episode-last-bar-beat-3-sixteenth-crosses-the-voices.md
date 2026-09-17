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
