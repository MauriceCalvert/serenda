---
id: 400
slug: bound-keyboard-hands-plan-in-the-union-band
severity: medium
disposition: implemented
scope: weave
rules: [L004, R014]
blocked_by: []
---

## Problem

A consort that binds the two hands of one keyboard to two voices (`flute_harpsichord`: flute + harpsichord
right hand + left hand, docs/Tier3_Design/consort_hand_binding.md) plans BOTH hands in the keyboard's
UNION planning band. `Scoring.voice_planning_band` groups by body (#0079), so the right hand and the left
hand both get [41, 84], centre 62. The woven sinfonia reads that band in its episodes and strettos:
`weave_episode._seat` seats the weaving bass cells nearest centre 62, and `weave_dwell.dwell_candidates`,
with no previous dwell, takes the LOWEST consonant tone of the dwell voice's band. The deployed episode
weaves voices (0, 2) over a voice-1 dwell (`weaver_episode`), so the right hand holds a low dwell (F2, G2,
A2) UNDER the left hand's tenor-register cells (E4-G4): hand identity is lost for bars at a time.

Entries are unaffected: they seat to the per-voice apex (`seat_to_apex`), and a hand-bound voice's apex is
its own hand's (78 right, 60 left).

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre sinfonia --home-key C --seed 1000 --subject prize_C_1010_13 --consort flute_harpsichord --no-pdf --out output\sinfonia_flute_harpsichord
```

Checker: 0 errors, 7 warnings -- `voice_crossing` (the voice-1 "bass" label is the right hand) at bars 5-6,
8-9, 11-12, 12-13, 20-22, 25-27 and `voice_unison` at bar 22-23. `.note`: track 1 holds A2/G2/F2 half notes
in bars 5-6 while track 2 plays E4-G4.

## Coverage

Any woven (3-voice imitative) genre through a consort binding two hands of one keyboard. The same union
applies to the one-keyboard form (`harpsichord3`), which the sinfonia does not use.

## Impact

The checker tiers it as a warning (the 2026-08-28 demotion), so it does not gate an audition. On one
harpsichord timbre the crossing is heard as a re-voicing, not as two crossing lines; physically it is a
sustained hand-crossing. Whether the obbligato hands should keep their own registers is an ear and design
question.

## Fix sketch

Not a scoring knob: the planning band a STATICALLY bound hand plans in is register-authority work
(register_authority.md §6.8). Options to rule on: (a) a hand-bound voice plans in its own hand's tessitura
while its compass stays the body union; (b) the weave's episode seat and dwell read the per-voice apex, as
entries already do. Needs an operator ruling first.

## Resolution

Option (a), on the operator's ruling of 2026-09-16 (uncommitted, branch `s/consort-flute-harpsichord`).
`Instrument.planning_body` names the group `Scoring.voice_planning_band` unions over; it is empty for the
keyboard pair's wandering hands (so every all-keyboard consort keeps the union band) and, for a hand a voice
is bound to for the whole piece, its own name. `driver_capability.hand_instrument(plans_alone=True)` sets it,
and only `driver_scoring._bound_voice_instrument` (the mixed-consort path) asks for it. The COMPASS still
groups by physical body, so a hand may still reach into the other's keys -- only the planning frame narrows.

Measured on the repro above (`--out output\sinfonia_fh_handband`), before -> after:

| | before (union [41, 84]) | after (right [53, 84], left [41, 65]) |
|---|---|---|
| checker | 0 errors, 7 warnings | **0 errors, 0 warnings** |
| right hand sounding below the left | 7.625 whole-notes, bars 5, 6, 8, 11, 12, 19-22, 25, 26 | 0.562, bar 19 only |
| left hand range / median | [40, 71] / 55 | [40, 59] / 48 |
| right hand range / median | [41, 79] / 65 | [50, 84] / 65 |
| flute's largest leap | 27 semitones | 19 |

The bars 19 residue is the stretto, where the left hand takes the subject up into the right hand's register
for half a bar; the checker no longer flags it. Bob, reading the recomposed score blind (2026-09-16), no
longer reports the lower voices merging through bars 8-23 nor the inner line in the cellar; he reports the
MIRROR instead -- the dwell floats to the band's ceiling and sits above the lead in bars 17-22. That is the
same dwell law's other failure mode, filed as #0410, not a regression of this finding. He still fails the
piece, on faults outside this change (no accidentals, no prepared dissonance, two-bar sequences, a literal
recapitulation). Byte identity: `invention` C/1000 through `harpsichord` is
identical to master in `.note`, `.mid` and `.human.mid`; `keyboard_scoring` keeps the union band at 2, 3 and
4 voices (`tests/hand_planning_band_test.py`), and every shipped consort's scoring still equals the
pre-change oracle. A 3-voice keyboard COMPOSE could not be compared: `sinfonia` through `harpsichord3`
refuses identically on both sides ("S10: registers overlap at bar 2") at seeds 1000-1003, and every other
3-voice genre is a canon.
