---
id: 0019
slug: extend-grid-kills-dotted-snap
severity: medium
disposition: open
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