---
id: 0019
slug: extend-grid-kills-dotted-snap
severity: medium
disposition: implemented
scope: episode/episode_renderer.py, episode/rhythm_transform.py
rules: [L006, D005]
blocked_by: []
---

# _extend_grid stretches the short of a dotted pair: tresillo, not dots

## Repro

output/v1_3/invention_C_13.note bar 8 (operator-flagged "curious
rhythm", fourth listening 2026-06-11): voice 0 sounds 3/16 + 3/16 +
1/8 + 1/4 + 1/4 (onsets at beats 1, 1.75, 2.5, 3, 4) -- a 3+3+2
sixteenth grouping (a tresillo) crossing the beat, distinctly
un-baroque. A dotted figure is LONG-short (3/16 + 1/16); two longs
in a row is the dot without its snap.

## Cause (medium confidence -- mechanism matches, schedule unverified)

The dotted diminution transform emits 3/16 + 1/16 pairs;
episode_renderer._extend_grid then "snaps to the next beat" by
STRETCHING THE LAST POSITION of the repetition grid -- when that
last position is the 1/16 short of a dotted pair, it stretches to
3/16 and the figure degenerates. The stretch rule predates the
dotted transforms and assumes the last note is a plain tail.

## Proposed resolution (for ratification)

_extend_grid should append a new beat-filling position (or extend
only notes >= 1/8) instead of stretching a dotted-pair short;
alternatively the dotted transform marks its shorts and the
extender refuses to stretch marked positions.

## Resolution

Implemented 2026-06-11 (v1_4_plan M4, OD-5 ruled marked shorts).
The medium-confidence cause above was the WRONG mechanism for the
repro bar: tracing seed 13 bar 8 showed the 3/16+3/16 came from
`_subdivide_equal` halving a DOTTED base duration (3/8 -> two
dotted halves) inside the diminution transform — the dot without
its snap by construction, with the following 1/8 completing the
3+3+2 tresillo. Two fixes, both at source:

1. rhythm_transform._subdivide_note: an "equal" n=2 split of a
   numerator-3 duration now yields the long-short pair (3/8 ->
   1/4+1/8, 3/16 -> 1/8+1/16) — the only baroque halving of a dot.
2. TransformedGrid gains `dotted_short_mask` (the OD-5 mark): the
   dotted/reverse-dotted/undot subdivisions mark their snaps, the
   mask survives _truncate_grid, and episode_renderer._extend_grid
   refuses to stretch a marked short — it appends a beat-filling
   free position instead (the originally-diagnosed secondary path,
   also covered).

Verification: seed 13 bar 8 renders 1/4+1/8+1/8 (snap intact, beat
restored). Mutation fixtures in tests/episode_renderer_test.py
cover the equal-halving case, the extender refusal, and the
unmarked-tail stretch that must keep working. Suite 388 green.