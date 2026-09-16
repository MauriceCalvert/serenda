---
id: 347
slug: minor-three-voice-final-vocabulary-thin
severity: medium
disposition: implemented
scope: tools.extract_bach_finals
rules: [L030, D010]
blocked_by: []
---

## Problem

Every minor-4/4 three-voice piece (the woven sinfonia in a minor key) closes on the SAME retrieved
Bach final: BWV 578's open-fifth A-E-A, the only minor 4/4 final that survives the N-voice draw
(`cadence_retrieval_voices.draw_voices`). Measured 2026-09-01 on `data/cadences/bach_finals.json`
(537 finals):

| stage | minor 4/4 | major 4/4 |
|---|---|---|
| finals in the vocabulary | 71 | 173 |
| with >= 3 strictly monophonic voices | 38 | 114 |
| `_n_voice_appropriate` (surface <= 3/32, distinctness, soprano ambit) | 14 | 23 |
| survive the walk (1/32 grid + rooted full triad + fit + landing) | **1** | 8 |

Of the 13 minor finals refused in the walk, 11 fail `_closes_rooted_triad` and 4 fail the grid.
The `rooted` failures are DATA, not filter, defects:

* several stored closes do not end on the tonic in the reduced voices at all -- BWV 528 (organ trio
  sonata) `[7, 7, 7]`, BWV 1000 `[2, 4, 9]`, BWV 543 `[8, 2, 2]`, BWV 913 `[3, 6, 9]` (pitch classes
  relative to the stored `tonic_pc`): either the movement's `tonic_pc` is wrong, the two-bar window
  is not the movement's real close, or the register-sorted per-actuator "voices" are not the
  movement's voices;
* BWV 790 (Sinfonia 4 in D minor -- a REAL three-voice sinfonia final) reads `[None, 0, 0]`: the
  top voice has no note SOUNDING at the bass's last onset, so the "every voice sounding at the
  resolution" test refuses it. The stored per-voice durations are MIDI gate times on a voice's
  LAST note (`vNoteStrict.Duration` is an inter-onset interval, undefined for a final note), so a
  soprano that in the score holds its final D can read as silent when the bass restrikes after its
  release. The same pattern hits BWV 531, 794, 1079 in major.

The two relaxations the Stage 3 handoff proposed were measured and DO NOT help: biasing
`_reduce_to_n_voices` toward the inner voice carrying the third admits **0** extra minor finals (no
other inner-voice choice makes any refused final rooted; 578's own third-carrying voice fails
`_lines_fit`); dropping the running-surface ceiling admits only chorale/aria/tutti closes at 8th-note
or slower motion (BWV 56, 636, 1041, 588, 905, 945, 956), the texture rupture that filter exists to
stop (operator ruling 2026-08-21). A tolerance of 2.0 (instead of 1.5) would admit the four at
1/8-note median (636, 1041, 905/1642, 956) and also move the two-voice pool -- ear-gated, the
operator's call, and NOT the root.

## Repro

From a worktree, with the module's own filters:

```
.venv\Scripts\python.exe -c "from fractions import Fraction; from cadence import cadence_retrieval as cr, cadence_retrieval_voices as crv; sub=Fraction(1,16); appr=[e for e in cr._library() if e['mode']=='minor' and tuple(e['metre'])==(4,4) and len(crv._monophonic_voices(e))>=3 and crv._n_voice_appropriate(e, mode='minor', metre=(4,4), subdivision=sub)]; print(len(appr), [e['bwv'] for e in appr if crv._closes_rooted_triad(crv._reduce_to_n_voices(crv._monophonic_voices(e),3), mode='minor', tonic_pc=e['tonic_pc'])])"
```

prints `14 ['578']`.

## Coverage

Every minor 4/4 three-voice close; the same mechanism thins the major pool (23 appropriate -> 8)
and would thin any 4-voice pool.

## Impact

Medium: the minor sinfonia's close is seed-invariant (the identical-close defect), and the
vocabulary silently under-represents Bach's own three-voice sinfonia finals (790 refused; 795
refused for an off-grid ornament) -- the very pieces the genre imitates.

## Fix sketch

In `tools/extract_bach_finals.py` (needs `canonical.db`, main checkout): (1) for each voice's LAST
note in the window, store the notated length (hold to the window end, or to the movement's last
release) instead of the MIDI gate time, so a held final chord reads as sounding; (2) validate the
window: assert the reduced outer frame lands on `tonic_pc` and drop (and count) the windows that do
not, naming the movement -- the miner's legality gate (#0343) checks counterpoint, not tonal
arrival; (3) re-mine and re-measure the table above. Only then, if the minor pool is still thin, put
the surface-tolerance question to the operator's ear.

## Addendum (2026-09-02): the bare-octave close, confirmed by an independent perceptual read

An isolated perceptual read (Bob, fed only the `.note`) of the three approved sinfonia anchors
independently flagged the FINAL SONORITY on both C-major anchors as "bare octaves (C-C-C) with no
fifth, feels thin given three independent voices were available" / "unison/octave doubling only,
missing the third." Verified: both C anchors draw BWV 553's `[0, 0, 0]` close (all three voices on
the tonic), and both are BYTE-IDENTICAL to the operator-approved Stage-2 references, so this is a
pre-existing trait, not a Stage 3 change.

The mechanism is a SEPARATE defect from the thin-minor-pool one above, in the SAME draw
(`cadence_retrieval_voices`): `_closes_rooted_triad` says in its docstring "together they root a
tonic triad" but only checks that EACH voice's final pitch class is a triad member
(`all((m - tonic_pc) % 12 in triad ...)`). `[0, 0, 0]` passes -- three roots are each "in the
triad" -- so an all-root bare-octave close is admitted as a "full rooted triad." A three-voice
close that reads as full needs the THIRD (and ideally the fifth) actually PRESENT, not three
doublings of the root.

MEASURED (major 4/4, the rich pool): of the 8 finals that survive the walk, 7 land with the third
present (`[0,4,0]`: BWV 787, 789, 854, 858; `[0,7,0]`: 862; etc.) and 1 is the bare octave (BWV 553,
`[0,0,0]`). So a draw that PREFERRED a survivor sounding a third over one that does not would fix the
hollow major close outright -- 7 of 8 already qualify -- WITHOUT changing the admitted set (a
ranking, not a filter). For minor it changes nothing (578 is the only survivor either way), which is
why the "bias toward the third" option measured as 0-extra above: it is a RANKING improvement for the
already-rich modes, not an admission widener for the thin ones.

Fix sketch (additive to the above): in `draw_voices`, among the STAMPABLE/FIT/LANDING survivors,
prefer one whose resolution sounds a third (and fifth) -- a full triad -- over a bare octave, keeping
the seeded index only as the tiebreak within each tier (the same "seed demoted to a tiebreak over an
already-fitting set" discipline `cadence_retrieval` uses). Ear-gated; the operator has approved the
bare-octave anchors, so this is an improvement to offer, not a regression to fix.

## Resolution (2026-09-05) — the miner deleted the final chord, it did not shorten it

**Root, sharper than the Problem section stated.** `vNoteStrict.Duration` is NULL wherever
`durationDoubt` is set, and the miner's `where ... Duration is not null` did not give those notes a
truncated length — it **removed them from the query**. Measured: **399,068 of the 2,007,005 notes**
in Bach's final-cadence movements (20%), touching **987 of 1077** movements. In BWV 528, BWV 1000 and
BWV 543 *every voice of the final chord* carries a doubtful duration, so the closing window was built
with the final sonority missing entirely and the stored close reported whatever sounded before it.
That is the whole explanation for `[7,7,7]`, `[2,4,9]` and `[8,2,2]`.

BWV 913 is the second sub-case: no doubt, but the final notes' `Duration` is itself derived from the
MIDI gate when a voice never attacks again (measured: gate 110 ticks at ppq 480 -> the stored
0.0625), so a held final chord reads as a sixteenth and the voices release at four different offsets.

### Fix (items 1 and 2 of the sketch)

`tools/bach_finals_window.py` (new; M008 split off the miner):

- **`sounding_rows`** re-admits a doubtful note only where its absence is the defect — when it is
  still sounding at the movement's **last onset**, i.e. it belongs to the final chord. Its gate
  answers only that yes/no question and is **never stored as a length**: a first attempt that stored
  gate-derived durations put off-grid values into the window and `is_dyadic` then rejected whole
  gestures, costing **305 of 537** entries. The stored length is notational and runs to the close.
- **`_hold_final_chord`** extends to the window end every voice sounding at the window's last attack.
  A voice that dropped out earlier is left alone, which the >=3-voice draw depends on.
- **`_arrives`** (item 2) refuses, counts and names any final whose frame bass is off the tonic.
  These were never usable — `_appropriate` already requires `final_pc_lo == tonic_pc` for every voice
  count — but the N-voice path never checked it, which is how finals whose stored "final" was simply
  the wrong sonority were surviving the walk. D010: the miner prevents, it does not leave the draw to
  detect. 210 dropped, named in the run output.

### A defect this uncovered in #0352's own change, fixed here

`distinctness` was `sum(1 for a, b in zip(hi, lo) if a[2] != b[2]) / len(hi)`. Since #0352 the strata
rejoin held notes **per line**, so `hi` and `lo` have different lengths — zipping them paired
unrelated positions and divided by the wrong denominator. Miner-only (the draw reads the stored
value), so no composed piece was ever affected, but this re-mine would have baked it in. It is now
measured per attack off the verticals, which is coalescing-independent.

### Re-mined once, and the result

| | before | after |
|---|---|---|
| library size | 537 | **405** |
| minor 4/4, >=3 voices, surviving the walk | **1** (`578`, always) | **3** (`578`, `599`, `639`) |
| major 4/4, same | 8 | **10** |

The minor sinfonia's close is no longer seed-invariant, which was this finding's headline.

### Addendum (the bare octave) — a RANKING, as specified

`draw_voices` now walks its survivors twice: first requiring `_sounds_a_third`, then without it. The
admitted set is unchanged, so no pool can be emptied, and the seeded index stays the tiebreak within
each tier. Measured on the re-mined library, 3-voice 4/4 at subdivision 1/16: **every major variant
now sounds the third** (BWV 553's `[0,0,0]` no longer drawn; variant 2 gives a full `[0,4,7]`), and
minor falls to the second tier because none of its three survivors sounds one.

### What the re-mine exposed, and did not cause

The re-mine changes which final is drawn, and on `invention C/1000` the new draw was seated onto the
compass floor (C4/G1, below the body). That is **not** a vocabulary problem and **not** a frame-span
problem — Bach's own two-part invention finals span 24-45 semitones and the offending close spans 29.
It is [[0357-close-handover-gated-on-figurations]]: the close handover was skipped for every imitative
genre. Fixed there; with it, the same close seats at C5/G2.

Item 3 of the sketch (put the surface-tolerance question to the operator's ear) is **not needed**: the
minor pool tripled without touching the tolerance.

## Follow-up 2026-09-05 — the re-mine surfaced a missing ceiling on the seat

The wider vocabulary regressed `prelude Bb/22` to **1 error**: `bar 25: range (soprano) -- G6 is
outside this voice's range F1-F6`. Confirmed mine by A/B (the old library recomposes the same seed at
0 errors, 1 warning), so it was fixed at once rather than filed.

Not a vocabulary defect. `cadence_gesture_render._octave_shift` carried two **RAISE-only** safeties
(bass floor, and #0316's soprano-not-into-the-bass) and no ceiling, while the gather centring aims the
**resolving sonority** at the target and never looks at the gesture's **peak**. A final whose soprano
climbs above where it resolves could therefore be seated over the top voice's compass with nothing
able to bring it down; the old vocabulary happened to contain no such final for this seed.

A third safety now LOWERS by whole octaves while the peak breaches `sounding_high`, and only while
that does not push the bass back under its floor -- a gesture too wide for the compass to hold at all
is left where it is for the checker to report (D015), never squeezed. `prelude Bb/22` returns to
**0 errors, 0 warnings** with the close soprano at 58-79, inside the body's own 62-82; `invention
C/1000` and `duetto G/1000` recompose **byte-identical**. Fixtures in
`tests/close_handover_register_test.py`, including the two must-rejects: a final already inside the
compass must be seated exactly as before, and the bass floor must win over the ceiling.
