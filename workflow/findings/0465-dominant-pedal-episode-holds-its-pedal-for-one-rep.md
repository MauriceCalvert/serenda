---
id: 465
slug: dominant-pedal-episode-holds-its-pedal-for-one-rep
severity: medium
disposition: open
scope: episode.render_repetition_solve._prep_pedal_win, episode.render_seams._pedal_follower
rules: [D013]
blocked_by: []
---

# A dominant-pedal episode holds its pedal for one rep, then doubles its hands at the octave

## Problem

Invention E/1126 (composes since #0438, 0 errors; worktree `f0438-construction-asserts`), episode bars 38-39 over
V/V then V "prep" slots. The trace reads `L2e Episode bar 38: dominant pedal in voice 1 (prep zone, rep 0)`, so only
the first of four reps is a pedal. Blind Bob (2026-09-16):

- bar 38: the bass B2 holds two beats, then at beat 3 leaves for F#2-F#3-A#3-C#4. The pedal does not hold.
- bar 39: both voices sound nothing but a B major chord, in octaves on beats 1, 2 and 3 (B4/B3, B4/B3, B5/B2).
  Beats 2 to 3 are octaves in contrary motion, beat 1 is approached by an exposed octave, and the leading tone D#
  is doubled at 4.50. The "pedal" is B3 re-struck, not held.
- 37:4 into 38:1: parallel octaves, both voices falling 17 semitones (the stretto entry's seam into the episode).
- The dominant tension resolves at 40:1, and the close then cadences twice more.

## Analysis (summary, not traced)

A dominant pedal in Bach holds under the whole preparation, and the upper voice moves over it. Here the pedal is a
per-REP treatment (rep 0), and the remaining reps render as ordinary episode figures. So the "prep zone" spans two
bars but the pedal covers half a bar, and the later reps' two lines land on the same chord tones an octave apart.
Open questions: why the pedal is scoped to one rep; whether the later reps' certified exchange or arpeggio is judged
against the pedal at all; and whether the 37-38 parallel octave is the seam veto missing the pedal's first note.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key E --seed 1126 --out output\f0465 --no-pdf --mechanical
```
(Needs #0438's pedal seat. Before it, this seed refused.)
