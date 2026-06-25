---
id: 93
slug: tier4-solver-spec-stale-return-and-weights
severity: low
scope: docs/Tier4_Specs/subject_generator
rules: [D014]
blocked_by: []
disposition: implemented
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

## Resolution

Pure doc-sync pass over `docs/Tier4_Specs/subject_generator.md` against the
source of truth (`src/subject_generator/solver.py` for the driver,
`src/subject_generator/solver_seam.py` for the dataclasses,
`src/subject_generator/countersubject.py` for the CS call site). No code change;
byte-identical (docs only). Changes:

1. **Return type.** `solve_pitch_sequence` now documented as
   `tuple[list[int], list[int]] | None`, returning `(degrees, pitch_levels)`
   (was `list[int] | None`). The prose and the Solve-step extraction text were
   corrected to match (`return (degrees, pitch_levels)`).

2. **`ObjectiveWeights` block** rewritten to the live core-melodic dataclass:
   `figure_weight`, `ascending_bonus`, `span_bonus`, `leap_bonus`,
   `span_excess_penalty`, `span_soft_limit`, `stepwise_bonus`,
   `line_span_excess_penalty`, `line_span_soft_target`, `continuity_weight`.
   Removed the dead `oblique_motion_bonus` field. The CS-only weights that had
   migrated off `ObjectiveWeights` onto the new `CounterpointWeights`
   (`contrary_motion_bonus`, `strong_beat_dissonance_penalty`,
   `suspension_individual_bonus`, `suspension_chain_bonus`) are now documented
   in a new `CounterpointWeights` subsection, and `SolverContext` gained its
   `counterpoint_weights: CounterpointWeights` field in the spec.

3. **Removed `SolverContext.ascending_bias` / `allow_suspensions`** — both gone
   from the code. The doc-drift NOTE block that flagged this finding was
   removed. The objective-terms prose, the suspension-support prose, and the
   `generate_countersubject` Strategy-B prose were re-synced: suspension support
   is now gated on `ctx.counterpoint.suspension_types` (non-empty) plus the
   `ctx.counterpoint_weights.suspension_*_bonus` weights, not a removed
   `allow_suspensions` flag.

Also fixed, within the same two subsections (per the finding's
fix-what-you-find-here discipline): stale flat `ctx.<field>` references that the
Wave-3 access-reference update missed in the model-construction prose
(`ctx.contour`→`ctx.melodic.contour`, `ctx.max_span_diatonic`→
`ctx.register.max_span_diatonic`, `ctx.suspension_types`→
`ctx.counterpoint.suspension_types`, `ctx.stretto_offsets`→
`ctx.counterpoint.stretto_offsets`); the dead "Oblique motion (CS only)"
objective term (no `_ObliqueMotionObj` contributor, no `oblique_motion_bonus`
weight) was dropped and the missing `strong_beat_dissonance_penalty` (#0036) and
`suspension_individual_bonus` objective terms documented; the Solve step's stale
`max_time_in_seconds`/`num_workers = 0` corrected to the deterministic
`max_deterministic_time`/`num_workers = 1` (#0020) the code actually sets.
