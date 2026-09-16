---
id: 426
slug: episode-rep-anchors-a-swapped-line-an-octave-off-its-bounds
severity: medium
disposition: open
scope: episode.render_repetition_frame, episode.render_grids_register
rules: [L017]
blocked_by: []
---

## Problem

An episode rep can realise its leader line an octave below the band it was planned in. Found by #0394's
analysis: invention C/1000's dominant-prep zone (bars 34-35) sits at median C4 against a v0 band of
(61, 75).

**How it happens.**
1. **The octave is planned per voice, for the orientation the planner chose.** `EpisodeSpec.opening_octave`
   gives the lead voice the skeleton's upper line and the other voice the lower line
   (`episode_planner_octaves._compute_octaves`).
2. **Some reps hand a line to the other voice.** An exchange rep does (`r >= exchange_at`). So does a
   dominant-prep rep, where `render_repetition_frame._build_rep_frame` swaps roles so the pedal rides the
   bass.
3. **The anchor keeps the voice's planned octave.** `_build_rep_slice` anchors the swapped line at
   `opening_octave[voice]`, an octave chosen for the OTHER line's opening degree.
4. **The bounds are measured from a different octave.** `render_grids_register._pl_range_and_octave`
   re-anchors that degree to an octave inside the band and measures the pitch-level bounds from it.
5. **That octave is thrown away.** `_compute_pl_range` discards it, although its own docstring says a
   caller that realises pitches from these bounds MUST anchor on it. The bounds are then applied an
   octave away from the frame they were measured in.

**Read on the objects for C/1000** (read-only wrappers from the since-pruned #0394 worktree, kept in the main
checkout: `output\pruned_worktrees\f0394-close-strata\f0394\analysis\trace_rep_solve.py`, `read_rep_anchor.py`).
- **The planned octave was for another degree.** Episode bars 34-35 has lead v1 and opening_octave
  {0: 4, 1: 3}. v0's octave 4 was chosen for the lower line's degree 3 (E4, in band).
- **The anchor lands under the band.** The prep swap gives v0 the upper line, degree 1. At octave 4 that
  is C4 (60), one semitone under the band floor.
- **The bounds are measured an octave higher.** `_pl_range_and_octave` re-anchors to octave 5 and returns
  pl [-6, +1] about C5 (D4..D5).
- **They are applied about C4.** The slice keeps base_pos 28 (octave 4), so the solo-solved pedal-path
  leader is bounded to [50..62] and realises 57-65.

## Repro

```
compose --genre invention --home-key C --seed 1000 --mechanical --no-pdf --out output\lab
```

`.note` bars 34-35: the treble runs C4 D4 C4 A3 ... over a held G3, where the episode's band is (61, 75),
the previous episode sat at median 67-72, and the close enters at E5/C5.

## Coverage

Measured over transform-loop reps only (`prep_zone_survey.py`, which wraps
`render_repetition_solve._transform_iteration`). Certified-carrier reps take their register elsewhere and
were not affected on C/1000.
- **Invention C, seeds 1000-1007.** Only 1000 mismatches, in all 4 prep reps, 4 to 9 semitones under the
  band centre.
- **Duetto C, seeds 1000-1008.** No transform-loop prep zone; one exchanged non-prep rep (1004) sits 9
  under.

On C/1000, 12 of 44 reps would mismatch if every rep took the transform loop (`read_rep_anchor.py`). The
certified carriers realised the non-prep ones in band.

## Why its own session

**The fix touches body bars.** Anchor on the octave the bounds were measured in, carried once on
`_RepSlice` and read by the solve, the store (`render_repetition_store`) and the pedal crossing test
(`_pedal_clears_leader`). That changes body bars wherever the two octaves differ, not the close.

**It needs its own ear gate,** kept apart from #0394's close change, which C/1000 also carries: an A/B
carrying both could not tell them apart.

**Check before building:**
- a re-anchored leader must not newly cross its pedal or follower;
- the three weaver anchors are unaffected: the sinfonia is woven, not episode-rendered, so they are
  predicted byte-identical.
