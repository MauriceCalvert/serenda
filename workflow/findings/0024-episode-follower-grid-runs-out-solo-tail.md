---
id: 24
slug: episode-follower-grid-runs-out-solo-tail
severity: high
disposition: implemented
scope: episode
rules: [D008, A007]
blocked_by: []
---

# Episode follower grid runs out before the boundary: bars-long solos

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/v1_5
# invention_C_42: voice 0 falls silent from offset 8.5 to 13.0 —
# 4.5 bars of unaccompanied voice 1 inside episode 5-13
```

Operator report before the sixth listening: "v1_5 invention_C_42
bars 10-13 solo is too long. this happens more or less in all the
pieces." Measured longest one-voice spans across output/v1_5:
C_42 4.5 bars, C_13 3, C_7 2.5, Am_2026 2.5 (Am_99's 2 bars is the
exposition's solo subject statement — by design).

## Root cause

Asymmetric grid preparation in episode_renderer. The LEADER's grid is
always `_extend_grid`-ed to its span's end; the FOLLOWER's grid was
only `_truncate_grid`-ed to its material's natural length — in the
free tail (`follower_free_grid`) and in every repetition. Wherever
the span outlives the lower material — the free tail (common since
N4's cadence demotions made tails long) and the last repetition
without a tail (rep_end = episode_end) — the follower simply ran out
of grid and fell silent while the leader played on.

## Resolution

`_follower_rep_grid` (M005, shared by the main follower path and both
soft fallbacks) extends the follower's repetition grid with
beat-aligned free positions to rep_end when the span closes the
episode, then truncates; the free-tail follower grid is extended to
episode_end exactly like the leader's. Both voices now carry every
span to its boundary; mid-episode breathing gaps (diminution
repetitions shorter than the statement span) are untouched.

Fixture: episode_renderer_solo_test.py renders a free-tail episode
and asserts both voices sound within a beat of the episode end
(falsifiable: reverting the extension fails it). Batch re-cut
verified: longest non-exposition solo back under a bar.
