---
id: 426
slug: episode-rep-anchors-a-swapped-line-an-octave-off-its-bounds
severity: medium
disposition: implemented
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


## Resolution (2026-09-20)

**The anchor is now the octave the bounds were measured in, carried once on `_RepSlice`.**
`_build_rep_slice` calls `_pl_range_and_octave` instead of `_compute_pl_range` (which discards the
octave, and whose own docstring says that is correct only for callers whose planned octave is always
the chosen one) and sets `leader_base_pos` / `follower_base_pos` from it. The same two octaves are
read by the three other consumers the finding names, so nothing downstream can disagree with the
frame:

* `render_repetition_store._finalise_repetition` (the seated opening octave),
* `render_repetition_solve._pedal_clears_leader` (the crossing test, which explicitly reads "the
  SAME seated anchor the emit path stores"),
* `render_repetition_boundary` (the next rep's leader/follower MIDI).

### The measured case had moved, and the sweep found the live one

C/1000's prep zone -- this finding's worked example -- no longer mismatches: at bar 34 the planned
and chosen octaves now AGREE, and the piece is **byte-identical** before and after. The geometry has
moved under it (#0481, #0490, W1/W2, #0505), exactly as #0472 records for its own repro.

Instrumenting the STORE (the transform/joint path, the only one that reads this anchor -- the
certified carriers take their register elsewhere) over invention C/G/Am/Dm x seeds 1000-1009:
**2 of 40 seeds reach it, Am/1003 and Am/1006, once each.** The other 38 are byte-identical by
construction, and C/1000 was diffed to confirm it.

Both are the symptom this finding describes, and both are corrected:

| seed | bar | before | after |
|---|---|---|---|
| Am/1003 | 12, soprano | A3 G3 A3 (57, 55, 57) | **A4 G4 A4** (69, 67, 69) |
| Am/1006 | 22, bass | A2 D3 A2 (45, 50, 45) | **A3 D4 A3** (57, 62, 57) |

The soprano's band there is (61, 75): A3 was four semitones under its floor. Am/1003 also **loses a
warning** as a consequence -- `bar 12: chord_not_stated -- the VII of A minor plans D G B, but G
never sounds` -- because the re-anchored line sounds the G. No fault is gained in either piece.

### What this does NOT fix, stated plainly

Both pieces still carry one pre-existing `unwarranted_chromatic` ERROR, untouched and in other bars
(Am/1003 bar 35, the close's G#3 in a iv slot, which is **#0406**'s class; Am/1006 bar 2, an A#4 in
the tonic slot). So neither is audition-fit under E010, and this change was judged on the register
measurement and the fault diff rather than by ear.

`render_free_tail_prep` still calls `_compute_pl_range` and so carries the same latent assumption
for the directed free tail. It was NOT changed here: no case was measured for it, and widening this
change to an unmeasured caller is the scope creep the method forbids.

Test: `tests/episode_rep_anchor_test.py`, whose reject fixture asserts BOTH ends -- the bounds stay
inside the band when realised from the returned octave, and leave it when realised from the
planner's, which is what the rep slice did before.
