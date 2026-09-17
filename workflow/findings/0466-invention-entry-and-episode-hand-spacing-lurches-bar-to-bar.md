---
id: 466
slug: invention-entry-and-episode-hand-spacing-lurches-bar-to-bar
severity: medium
disposition: open
scope: planner.entry_planner (entry octaves), episode.episode_planner_octaves, entry.entry_renderer.seat_into_compass
rules: [L004]
blocked_by: []
---

# An invention's entries and episodes each seat their register alone, so the hands' spacing lurches bar to bar

## Problem

Blind Bob, on bars 1-8 of `compose --genre invention --home-key Em --seed 1105` (branch `s/exposition-seat`, after
#0464; 1 error, #0406's close in bar 36), 2026-09-17. **Bars 1-2 (the exposition): FIT. Bars 3-8: NOT FIT.**

- The gap between the hands swings 32 -> 4 -> 28 -> 1 semitones, then a unison, over five bars:
  - bar 2 into bar 3: the right hand drops D5 -> E4 to restate the subject over the left hand's C4, a third below;
  - bar 4: back up to B5 over E3-G3;
  - bar 5: a left-hand leap C3 -> C#4, then E4 over D#4 struck together at beat 3.5.
- Bar 6, beat 4.5: the right hand falls onto the E4 the left hand holds, a unison that cuts the held note short.
- Bar 7, beat 2: B4 over C4, a struck major seventh that does not resolve.

His words: "Nothing keeps the gap between the hands steady ... I hear no plan in the register."

## Not caused by the exposition

Bars 3 onward are byte-identical across the two exposition registers #0464 tried: the whole exposition lowered
(subject E3) and the answer dropped instead (subject E4). The trace seats them independently of it:
- `L2d Entry bar 3: octaves={0: 4, 1: 3}` and `bar 6: octaves={1: 3, 0: 4}`, fixed per voice;
- the episodes at bars 4-5 and 7-8 are realised by certified arpeggio and exchange reps with their own octaves.

## Analysis (summary, not traced)

Each span (an entry, an episode rep) chooses its octaves on its own and is then compass-seated. Nothing carries the
hands' SPACING from one span to the next, so the ear hears register decided per span.
- The unison at bar 6 and the semitone at bar 5 are where two spans' independent seats meet in one register.
- The first question for the session: Bach's inter-hand spacing across entry/episode seams. What range, and how far
  does it move per bar? Read `data/mined` first.
- The second: whether the invention's register ledger (R2 in the trace; `R2 Register bar N`) is read by entries and
  episodes at all.
- #0435 (a lower-led entry seats its countersubject from the lead's first pitch alone) is one instance of the same
  per-span seating.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Em --seed 1105 --out output\f0466 --no-pdf --mechanical
```

Read bars 3-8 of the `.note`; the trace lines `L2d Entry` and `L2e Episode` give each span's octaves.

## Why its own session

It is the register plan across a whole invention body (entries and episodes), not the exposition. It needs a corpus
measurement of spacing across seams before any design, and it moves every invention, so it goes to the ear.

## Second repro: invention Dm/1000 (2026-09-17, after #0463)

Blind Bob, bars 1-8 of `compose --genre invention --home-key Dm --seed 1000` (0 errors). **Bars 1-2 FIT, bars 3-8 NOT
FIT**, and the faults are this finding's region:
- **Bar 3, the first development entry.** The upper hand drops a seventh (C5 -> D4) to restate the subject in bar 1's
  register, with the lower hand a third under it. The countersubject, moved to another interval, sounds a bare fourth
  (F4/C4) and a major seventh (A4/B♭3) that "resolves" only because the bass moves.
- **Bars 4-5, the episode.** One D-F-A-F-D-D figure twice, with ninth/tenth drops, and the bass chatters over the
  lead in bar 5.
- **Bar 7 beat 3.5:** F4/E3, a struck, held minor ninth.
- **Strong-beat octaves:** bar 4 beat 4 -> bar 5 beat 1 (C/C -> D/D) and bar 7 beat 4 -> bar 8 beat 1 (C/C -> B♭/B♭).

His root, medium confidence: "the counterpoint works at one inversion only, the octave ... wherever the counter-melody
moves to another interval, or the lines are free, there's no check on fourths, sevenths or octaves between the hands."
None of these is a checker error, so E010 lets them through.

## Third repro: invention Dm/1001, bars 8-22 (2026-09-17, after #0368)

Blind Bob: NOT FIT. The inversion entries are "the best bars in the passage"; the faults are between the spans:
- **Downbeats of bars 10-17**, eight in a row: an octave or double octave each time ("in two-part writing this
  sounds empty"). The bass doubles the treble's chord roots.
- **Bar 14 beat 4 -> bar 15 beat 1**, an entry seam: C5/C4 to E5/E4, parallel octaves in similar motion.
- **Bars 14 and 17, the episodes:** the bass rocks on neighbour notes (E-F-E-F, C-D-C-D, G-A-G-A) under the
  figure, striking tritones and ninths on the half-beats that neither prepare nor resolve. This is #0439/#0413's
  territory.
- **Struck minor ninths:** bar 16 beat 1.5 (C5/B3) and bar 21 beats 1.5 and 3 (B♭4/A3).
