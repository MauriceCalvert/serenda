# CP-SAT Solver Constraint Reference

All constraints are in `src/subject_generator/solver.py::solve_pitch_sequence`.
Variables: `d[k]` = diatonic degree (1-7) for note k, `pl[k]` = cumulative pitch level.

## Hard constraints (infeasibility = no solution)

### C01 — Prefix fixation
When `prefix_degrees` is set, `d[k] == prefix_degrees[k]` for k in 0..len(prefix).
**Applies to:** CS (fixes transformed kopfmotiv head).

### C02 — Junction step
When `preceding_degree` is set, `d[0]` must be reachable from `preceding_degree` within `max_leap_diatonic` steps. Repetition (distance 0) is excluded.
**Applies to:** fort, kad (zone boundaries).

### C03 — Strong-beat chord membership
For every strong-beat index k: `d[k]` must be a chord tone of the harmonic slot at that onset AND consonant with every fixed voice at that onset under the inversion distance. Tritones on strong beats are forbidden.
**Applies to:** all zones. This is the tightest constraint — it intersects chord tones, inversion consonance, and pairwise fixed-voice consonance into one allowed set. If the intersection is empty, the model is immediately infeasible (returns None before solving).

### C04 — Variable interval exclusion
On strong beats, intervals that appear in `variable_intervals` (intervals that change under inversion) are forbidden against fixed voice 0, unless the position is a suspension.
**Applies to:** CS with invertibility requirements.

### C05 — Weak-beat step resolution
Every weak-beat note must be within 2 diatonic steps of both its predecessor and successor. This means every weak-beat note is either a step or a repeated degree relative to its neighbours.
**Applies to:** all zones. For dense rhythms (many weak beats), this massively constrains the search space — each weak-beat note has at most ~12 allowed (prev, curr) pairs out of 49.

### C06 — Tonic recurrence cap
In non-kadenz zones, degree 1 may appear at most `tonic_max_recurrence` times.
**Applies to:** fort (cap=2). Kadenz and CS exempt (cap=99).

### C07 — Closing degree
The last degree `d[n-1]` must be in `closing_degrees`.
**Applies to:** kad (typically {2, 5} for major/minor).

### C08 — Max leap
Every consecutive pair `(d[k], d[k+1])` must satisfy `|degree_distance| <= max_leap_diatonic`.
**Applies to:** all zones.

### C09 — Contour
- `descending`: every step must be stationary or descending.
- `ascending`: `d[-1] >= d[0]`.
- `arch`: `d[0] <= d[mid]` and `d[mid] >= d[-1]`.
**Applies to:** fort uses brief's contour; kad forced to `descending`; CS uses `mixed` (no constraint).

### C10 — Span ceiling
`max(pl) - min(pl) <= max_span_diatonic`. Tracks cumulative pitch levels through a 4-tuple transition table. When `global_pl_bounds` is set, the span check includes prior zones.
**Applies to:** fort, kad (max_span_diatonic=14). CS (max_span_diatonic=7).

### C11 — Descent limit
`pl_min >= -max_descent_diatonic`. Prevents CS from descending too far.
**Applies to:** CS only (max_descent=3).

### C12 — Oscillation ban
`d[k] != d[k+2]` for all k. Prevents A-B-A neighbour-note patterns.
**Applies to:** fort, kad only (gated on `not allow_suspensions`).

### C13 — Repeated-degree ban
`d[k] != d[k+1]` for all k. Prevents consecutive identical degrees.
**Applies to:** fort, kad only (gated on `not allow_suspensions`).

### C14 — Parallel perfect interval avoidance
Between consecutive strong-beat pairs: if the vertical interval with a fixed voice is the same perfect interval (unison or fifth) at both beats and both voices move in the same direction, the pair is forbidden.
**Applies to:** CS against each fixed voice.

### C15 — Stretto parallel avoidance
Same as C14 but checked against an incoming subject entry at each stretto offset.
**Applies to:** CS when stretto is required.

### C16 — Suspension constraints (when `allow_suspensions=True` and `zone_tag` starts with `cs_`)
At strong-beat positions: optional bool `is_susp` gates preparation (d[k]==d[k-1]), resolution (d[k+1] steps down), dissonance requirement (interval with fixed voice is a 7th or 2nd), and resolution consonance.
**Applies to:** CS only. Currently zone_tag must start with `cs_` — but the CS zone_tag is `"cs"`, so the guard `ctx.zone_tag.startswith("cs_")` never matches. **Suspensions are effectively dead code.**

## Objective terms (soft — steer but don't cause infeasibility)

### O01 — Figure placement (weight: 100)
Reward placing the kopfmotiv's interval pattern (or its inversion) at each position. Each placement scores `figure_weight`.
**Applies to:** fort (kopfmotiv_intervals set). CS has kopfmotiv_intervals=None.

### O02 — Ascending bias (weight: 10)
Reward `d[k+1] > d[k]` per step.
**Applies to:** fort.

### O03 — Span bonus (weight: 30 for fugue, 0 for invention)
Reward `d_max - d_min` (degree-space, not pitch-level). Encourages melodic range.
**Applies to:** fort.

### O04 — Span excess penalty (weight: -40 per step above 10)
Penalise `max(pl) - min(pl)` exceeding `span_soft_limit` (10 diatonic steps).
**Applies to:** fort, kad (when max_span_diatonic is set).

### O05 — Leap bonus (weight: 20)
Reward `|d[k+1] - d[k]| > 1` per step.
**Applies to:** fort.

### O06 — Stepwise bonus (weight: 25)
Reward `|degree_distance(d[k], d[k+1])| == 1`.
**Applies to:** CS (via cs_weights).

### O07 — Contrary motion bonus (weight: 30)
At consecutive strong beats: reward CS moving opposite to the fixed voice.
**Applies to:** CS only.

### O08 — Harmonic direction bonus (weight: 25)
(Defined in ObjectiveWeights but not currently wired as an objective term in the solver.)

### O09 — Suspension individual bonus (weight: 0 currently)
Reward each active suspension bool.
**Applies to:** CS — but dead (see C16 note).

### O10 — Suspension chain bonus (weight: 0 currently)
Reward consecutive linked suspensions.
**Applies to:** CS — but dead (see C16 note).

## Context differences: subject zones vs CS

| Constraint | fort | kad | CS |
|------------|------|-----|----|
| C01 prefix | no | no | yes (transformed km) |
| C02 junction | yes | yes | no |
| C03 chord+consonance | yes | yes | yes (+ fixed voices) |
| C05 weak-beat step | yes | yes | yes |
| C06 tonic cap | yes (2) | no (99) | no (99) |
| C07 closing degree | no | yes | no |
| C09 contour | brief's | descending | mixed |
| C10 span | 14 | 14 | 7 |
| C11 descent limit | no | no | yes (3) |
| C12 oscillation ban | yes | yes | **no** |
| C13 repeated-degree | yes | yes | **no** |
| C14 parallel avoidance | no (no fv) | no (no fv) | yes |
| O01 figure | yes | no | no |
| O02 ascending | yes | no | no |
| O03 span bonus | yes | no | no |
| O04 span penalty | yes | yes | no |
| O05 leap bonus | yes | no | no |
| O06 stepwise | no | no | yes |
| O07 contrary motion | no | no | yes |

## Notes

1. The suspension mechanism (C16) is dead: `zone_tag="cs"` never matches `startswith("cs_")`.
2. C03 is the primary feasibility bottleneck for CS — the intersection of chord tones, inversion consonance, and fixed-voice consonance can be empty.
3. C05 (weak-beat step) is extremely restrictive for dense rhythms — a 14-note subject with 10 weak beats means 10 positions each constrained to <=2 steps from both neighbours.
4. The CS solver receives no span excess penalty (O04) — only subject zones do.
5. C10 for CS is fixed at 7 (SOLVER_MAX_SPAN_DIATONIC) regardless of the subject's span.
