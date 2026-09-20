---
id: 502
slug: a-one-bar-dominant-prep-is-reachable-and-the-episode-solver-refuses-it
severity: medium
disposition: implemented
scope: episode.render_grids_tile (the directed free tail's grid)
rules: [L021]
blocked_by: []
---

# Three constants disagree about the shortest episode, and the solver throws on the difference

## Problem

`common/constants_form.py` sets

```
DOMINANT_PREP_BARS_FINAL: int = 2
DOMINANT_PREP_BARS_INTERMEDIATE: int = 1
MIN_EPISODE_BARS: int = 2
```

and `entry_planner_spans._recap_bar` returns
`min(max(tonic_return, standard_slot), latest_slot)` where
`latest_slot = final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE`. So whenever the tonic
return pushes the peroration past `standard_slot`, the dominant preparation is left **one** bar --
below `MIN_EPISODE_BARS`, and below what the episode solver will accept:

```
src/episode/solver_path.py:917
    assert len(rhythm_grid) >= 2, f"rhythm_grid must have >= 2 positions, got {len(rhythm_grid)}"
```

A 1-bar prep therefore does not render a shorter episode -- it **throws and the seed is lost**.
The refusal is correct behaviour (L021: refuse, never pad); the defect is that the placer is
allowed to create a window the renderer cannot fill.

Observed while widening a delayed entry's footprint (#0500 step 2): the peroration claimed bars
33-34 instead of 33, leaving `L2 Episode bars 35-35 C -> C device=dominant_prep`, and the compose
refused with the assertion above. That route reached it through a bar-wide entry, but
`latest_slot` reaches the same 1-bar prep on master with no entry change at all -- it is
arithmetic in the placer, not a consequence of that work. No 1-bar episode appears in the ~25
traces composed on master during that session, so the route is reachable-by-construction rather
than observed-in-the-wild.

## What must be settled

Which of the three is wrong?

1. `DOMINANT_PREP_BARS_INTERMEDIATE = 1` is a placement the engine cannot render, and should be 2
   (the shortest episode) -- in which case `latest_slot` collapses into `standard_slot` and the
   constant goes.
2. Or a 1-bar episode IS renderable and the solver's floor is the bug -- in which case
   `MIN_EPISODE_BARS` and the `rhythm_grid` assert both want the same answer, and a 1-bar
   dominant preparation is a real musical shape (it is: a single bar of dominant before a PAC is
   entirely idiomatic).
3. Or the placer must refuse to leave a sub-minimum gap at all, and say so where it places.

(2) is the musically obvious one and the biggest change; (1) is the smallest. Either way the three
constants must be made to agree in one place, because today they disagree silently and the
disagreement costs a whole seed.

## Repro

Not reproducible on master by a plain seed sweep (see above). It reproduces immediately with the
#0500 step-2 change in the tree:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key C --seed 1000 --subject prize_C_24_1000
```


## Resolution (2026-09-20)

**None of the three options in the section above was taken.** Operator ruling: *"the number of
bars before/after is irrelevant. the solution must be canonical for N-bar episodes."* Counting
bars -- reserving one more, moving the peroration, raising a constant -- would have made the
symptom go away at one call site and left the same hole open at every other window size.

The defect is not the episode's LENGTH. It is that the directed free tail's grid collapses to one
position when its window is shorter than one tile:

```
src/episode/render_grids_tile.py  _tiled_tail_grid
    while onset < episode_end:
        dur = pattern[i % len(pattern)]
        if onset + dur > episode_end:
            dur = episode_end - onset      # <- one truncated tile, and the loop ends
```

A tail is a PATH -- it departs an opening and arrives at a target -- so its grid must carry a
departure and an arrival. One position is not a path, which is why the solver refuses it
(`solver_path.solve_episode_voice` asserts `len(rhythm_grid) >= 2` and `len(knots) >= 2`), and
rightly: a single note cannot be directed anywhere.

**The canonical rule, stated once and holding for any window:** tile the transform's pattern
across the window; if it yields fewer than two positions, DIMINISH the pattern -- halve it,
keeping its proportions and so its rhythmic identity -- and tile again, until it does. A window
of any size then renders, and the episode's length stops being the tiler's business. Diminution
is the musical operation for the same figure in less time, so the tail keeps its identity rather
than flattening to two equal notes.

Bounded and terminating: each halving doubles how many tiles a fixed window holds, so two
positions are reached in `ceil(log2(pattern / window))` steps; the cap is a runaway guard, not a
knob, and the assert past it names the caller that opened a tail with no time for it.

Measured: a long window tiles exactly as before (pinned as a control fixture), so no existing
tail changes -- the three blind inventions compose **byte-identical**, same bars, same note
counts, same faults. 7 fixtures in `tests/free_tail_tile_test.py`, both directions.

The three constants (`DOMINANT_PREP_BARS_INTERMEDIATE = 1`, `MIN_EPISODE_BARS = 2`, the solver's
`>= 2`) are left alone deliberately: they no longer disagree about anything renderable, because
a 1-bar dominant preparation now renders.
