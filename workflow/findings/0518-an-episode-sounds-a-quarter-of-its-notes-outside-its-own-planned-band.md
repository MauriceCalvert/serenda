---
id: 518
slug: an-episode-sounds-a-quarter-of-its-notes-outside-its-own-planned-band
severity: medium
disposition: open
scope: episode (render_certified_arpeggio, render_grids_*, render_knots, render_free_tail -- whichever overflows), episode.episode_planner_register (the band they are given)
rules: [L003]
blocked_by: []
---

# 27% of an episode's notes sound outside the register band its own planner handed it

## Problem

`EpisodeSpec.register` is the band the episode's renderers seat into -- read by
`render_certified_arpeggio._register_frame`, `render_grids_register` and `render_seams`. Measured
against what those renderers actually emit, **27% of an episode's notes fall outside it**.

This is not about the register authority and it is not new: it is the existing engine measured
against its own bound, and it was invisible because nothing compared the two.

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002, on master `59cfc1a0`; per bar per
voice, the realised notes against the window the plan states for that bar:

| window under test | median width | realised span | notes outside |
|---|---|---|---|
| the authored `_DEFAULT_REACH` placeholder (what the register plan claimed) | 6 | 9 | **65%** |
| built from the SKELETON across its reps (#0515's first design -- refuted) | 5 | 9 | **63%** |
| the episode's own band, carried to the plan's chosen seat (what landed) | 12 | 9 | **35%** |
| the episode's own band, verbatim where the episode planner put it | 12 | 9 | **27%** |

The last row is this finding. The 35% above it is that 27% plus the disagreement between where
the episode planner seats the band and where the register plan would; S3 removes the second term,
and **27% is the floor no plan-time window can beat until this is fixed**.

For comparison, an ENTRY's window -- the subject's own exact extent -- sits at 32%, and every one
of those is the seat not yet reading the plan (#0466), not an overflow: the entry renderer seats
the line it was given.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --out output\f0518 --no-pdf --mechanical
```

Compare the `.note`'s per-bar per-voice pitches in the episode bars (the `.trace`'s
`L2 Episode bars X-Y` lines name them) against that episode's planned register. The register is
not in the trace today -- **that is part of the defect**: the one bound the episode renderers are
given is not written anywhere a reader can check it against the notes.

## Why its own session

Which renderer overflows, and by how much, is not yet apportioned -- the 27% is the aggregate over
certified arpeggios, grids, knots and free tails, and they have different seat gates (the arpeggio
has `rank_seated_refusing` with a hard `range` kind; the tiler has its own). Apportioning it is the
first step and it needs its own measurement. Two candidate roots, neither confirmed:

- the band is a SOFT hint (L003) to some of those seats and a hard bound to others, and nothing
  says which;
- the band is computed per EPISODE at its `start_bar` (`episode_planner_register._compute_register`
  interpolates the arc at one bar), while the episode may run six bars across a rising tension --
  so the band it is given may be the wrong one by the end.

## Blocks

`register_authority.md` **S3**. S3 makes the register authority place the episode's band and
`EpisodeSpec.register` derive from it -- which changes notes and goes to the ear. Placing a band
the renderers leave a quarter of the time would move the overflow, not remove it, and the ear
would be judging both changes at once.
