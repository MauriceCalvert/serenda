---
id: 93
slug: tier4-solver-spec-stale-return-and-weights
severity: low
scope: docs/Tier4_Specs/subject_generator
rules: [D014]
blocked_by: []
disposition: open
---

# Tier4 solver spec is stale on the return shape and ObjectiveWeights fields

## Repro

`docs/Tier4_Specs/subject_generator.md`, section `sg_solver.py`, predates
several solver changes and disagrees with `src/subject_generator/solver.py`:

- `solve_pitch_sequence` is documented as returning `list[int] | None`
  (line ~422). The code returns `tuple[list[int], list[int]] | None`
  (`(degrees, pitch_levels)`).
- The `ObjectiveWeights` code block (line ~405) lists `oblique_motion_bonus`
  (removed as a dead field in v1.7 Wave-1) and omits every live term added
  since: `span_bonus`, `leap_bonus`, `span_excess_penalty`/`span_soft_limit`,
  `stepwise_bonus`, `line_span_excess_penalty`/`line_span_soft_target`,
  `strong_beat_dissonance_penalty`, `continuity_weight`.
- The former `SolverContext.ascending_bias` and `allow_suspensions` fields are
  documented but no longer exist in the code.

## Scope note

This drift pre-existed the v1.7 Wave-3 `SolverContext` M004 decomposition. That
wave updated the `SolverContext`/`MelodicSpec`/`RegisterBounds`/`CounterpointSpec`
dataclass block and the `ctx.<group>.<field>` access references in this spec and
in `pitch_realization.md`, and left an inline NOTE pointing at this finding for
the remaining return-shape / `ObjectiveWeights` staleness (out of that wave's
file-ownership and change scope). Fixing it is a documentation-only pass over the
`solve_pitch_sequence` and `ObjectiveWeights` subsections to match current code.
