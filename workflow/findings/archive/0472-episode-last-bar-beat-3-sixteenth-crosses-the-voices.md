---
id: 472
slug: episode-last-bar-beat-3-sixteenth-crosses-the-voices
severity: medium
disposition: implemented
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

## Resolution (2026-09-21, `s/f0413-ep2`)

**Implemented. The producing seat is found, traced and fixed; both live repros now compose,
and the gate fires zero times over 22 cells.**

### The sweep this finding asked for

Two live repros on the tip, found before any code was written: `invention Am/1001` (bar 12
beat 3, one sixteenth) on master's own behaviour, and `invention E/1126` (bar 20 beat 1) once
this session's other work moved the geometry. Both are the documented shape -- the soprano
below the bass for exactly ONE grid position, at the opening of an episode's directed free tail.

### Root, traced. The first hypothesis was REFUTED by measurement, not by argument

The obvious suspect was the SEAT: the solve is handed an UNSEATED `base_pos` while the emit
stores `opening_octave + seat`, so two voices seated differently would be judged at pitches
they do not sound. A trace line added for the purpose -- and kept, `L2e Episode bar N: free
tail seats ...` -- shows **both seats are 0** at E/1126's bar-20 tail. Dead end, recorded so it
is not walked again.

The real seat is `render_free_tail_prep._free_tail_openings`, and it is two faults meeting:

1. **The tail re-derived its opening degree as `((open_deg - 1 + carried_pl) % 7) + 1` while
   keeping the repetition's OCTAVE** -- a third frame, neither the repetition's nor its own. The
   `% 7` throws away the octave part of the carried pitch level, so a voice whose level had
   walked past a seventh opened whole octaves from where it had just been -- **independently in
   each voice**. Two voices moved by different octaves can open on opposite sides of each other.
   The same expression also meant `target_pitch_level = (0, 0)`, documented as "settles near the
   final statement's own anchor", was not read in the statement's frame, so the tail was not
   aiming where the spec says it aims.
2. **Nothing downstream catches a crossed OPENING.** `solver_pair` seeds DP position 0 from the
   two voices' first knots (`cost_map[0][seed] = 0.0`) and tests no vertical there; its spacing,
   unison and crossing vetoes all live inside `for p in range(1, n)`. So the hard non-crossing
   veto runs from the SECOND position on, a crossed opening is accepted by construction, and the
   emit gate `_assert_no_episode_crossing` -- which correctly refuses to repair it -- rejects the
   whole piece. **That is why every sighting is exactly one grid position long**, and why the
   position moves with the geometry while the shape never does.

`render_knots_build._uncrossed_span_knots` states the guarantee that fails here: "the pair
solve's hard non-crossing veto refuses a crossed realisation, and the emit gate proves none
survives". It is true from position 1 on.

### What changed

`_free_tail_openings` takes the previous repetition's opening degrees unchanged, so **the tail
inherits the repetition's frame entire, octave and degree.** Its first knot is the carried pitch
level, and read in that frame the level realises the repetition's own last pitch, in both voices
-- so an uncrossed close is an uncrossed tail opening, by construction, and `target_pitch_level`
reads as written.

### Residual, stated and NOT repaired here

Fault 2 stands: the pair solve's DP seed is still untested by the solver's own vetoes, so any
other caller that hands it a crossed pair of opening knots produces the same breach. Repairing
it means pruning the seed inside `solver_pair.py` -- the one file every pair solve in the engine
goes through, and a change there is its own measured piece of work with its own yield sweep.
This session fixed the seat that PRODUCED the crossed seed, which is where all recorded
sightings sit, and leaves the general hole named rather than silent. The emit gate is untouched
(D010: never loosen the assert) and remains the proof.

### Confirming composes

`invention Am/1001`: was a hard refusal on this gate; now **37 bars, 0 errors**.
`invention E/1126`: **41 bars, 0 errors**.
Over invention C/G/Am/Dm x seeds 1000-1002 and duetto C seeds 1000-1009 -- 22 cells -- this gate
fires **zero** times.

Blind Bob read Am/1001 and refused the PIECE, for a cause outside this finding: at each of the
three lower-voice subject entries the countersubject has sunk into the subject's own octave and
strikes unisons with it, *"the two parts are being placed against a chord rather than against
each other"*. That is the entry/countersubject register, the #0466 class the register campaign
already owns, and it is what the piece owes next -- not this gate.
