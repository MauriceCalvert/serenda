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

## Root, traced (2026-09-17, master `c6715b4d`)

**The repro has shifted.** After #0463's re-sweep and #0368, invention E/1126 still composes (41 bars, 0 errors), but
bars 38-39's four prep reps are all `realised by plain certified arpeggio` and no rep holds a pedal (no
`dominant pedal` trace line). The symptom is the same: bar 38 bass F#2 F#3 A#3 | F#2 F#3 A#3 C#4, and bar 39 both
hands on B-major chord tones only (B2 B3 B2 B3 B2 B3 D#4 under B4 D#5 F#5 ...), octaves on beats 1-3.

**Why a prep zone gets a pedal for at most the reps the arpeggio declines.**
- `render_repetition._realise_rep` tries the finding-0314 certified arpeggio FIRST, prep reps included.
- Its comment promises "the arpeggio rides the top while the bass HOLDS its pedal". The arpeggio does ride the
  leader on a prep rep (`render_certified_arpeggio`, `arpeggiate_leader = frame.is_prep_rep or ...`), but the other
  voice is `arpeggio_dovetail_candidates`' ordinary SUPPORT line, which steps through the chord. It is not a pedal.
- The held dominant pedal (`render_repetition_solve._prep_pedal_win` -> `_pedal_follower`) is reached only on the
  transform/joint-solve path, after the arpeggio has declined.
- So the old E/1126 held a pedal for rep 0, the one rep the arpeggio could not seat, and the new one holds none.

**What a fix needs first.**
- **Bach.** Over the inventions' dominant-preparation zones: does the bass hold one note through the whole zone, or
  re-strike it per half-bar or per beat? What does the upper voice do over it? `render_certified_arpeggio` cites
  BWV 779 b12.
- **Continuity.** A per-rep realisation re-starts at every rep boundary, so a pedal that holds across the zone must
  be a zone-level decision (the prep span), not a rep-level one.
- **Seam.** 37:4 -> 38:1 parallel octaves from the original report: re-check on a repro that sounds a pedal.

## Operator ruling 2026-09-21

**THE HOLD OWNS THE WHOLE STRETCH, AND THE BACH MEASUREMENT FOLDS INTO THE SAME SESSION.**

The device is currently offered bar-fragment by bar-fragment and loses to an ordinary figure almost
every time, so no long-held bass ever survives. The finding already establishes why that cannot be
repaired at the fragment level: a per-rep realisation restarts at every rep boundary, so a pedal
that holds across the zone must be a ZONE-level decision -- the prep span -- not a rep-level one.

So: the bass holds one note through the entire build-up and the upper hand moves over it. Mine what
Bach's bass actually does under a build-up (hold, or re-strike each beat) inside the SAME session
and let it shape the realisation -- do not split that into its own session, which only delays the
work by one hop. Ear check after, as verification.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
