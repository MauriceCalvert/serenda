## 2026-07-12 (10:29) — Fortspinnung convergence (#0152): bounded shared-spine

Converged the two figuration planners onto one shared spine (#0152), operator
scope = "bounded" (not the full balloon). Branch s/fs-converge off master@8024c34.

WHAT
- New first-class `continuous` FigurationSpec (common.domain_plan): a
  through-composed span whose harmony lives in the HarmonicGrid, not a per-bar
  progression. __post_init__ asserts continuous => empty progression, so the
  pre-#0152 (1,)*N placeholder LIE cannot return.
- fortspinnung_sections.figurations now emits ONE honest continuous span
  (progression=(), continuous=True) instead of (1,)*total_bars.
- Unified render: FigurationModel.render_body is idiom-agnostic -- a continuous
  span renders via new render_continuous_section (tower events over the grid), a
  bar-tiled span via the shared figure engine. FortspinnungModel.render_body
  retired to an unreachable guard; the tower model contributes PLANNING seams only.
- Defensive: _figuration_bar_proto asserts not continuous.

WHY BOUNDED (Chaz): the two note generators are genuinely different idioms (tower =
perpetual 5/16 head-rider; figure engine = bar-tiled cells). Fusing them changes
pitches, so a single fused planner is impossible byte-safely. The canonical
convergence is a shared SPINE with the tower's logic first-class behind the
continuous-section boundary; the balloon (hoist tower logic into the figure engine
+ Fraction-grained checker sections) was declined -- high cost, zero audible
payoff, byte-risk on a severity-low refactor.

VERIFY: C/42 note-stream sha1 unchanged pre/post (62d5c0c7...) = the ear-approved
fortspinnung_C_42; 537 notes / 27 bars / 0 shared cadences / 70 grid slots / 6
faults; fig[0].continuous=True, progression=(). Spread (G/42,F/42,A/43,Am/43,C/43,
D/1000) all compose to well-formed continuous plans. Tests: 51 fortspinnung/periodic
+ 101 broader pass; lawcheck clean on all touched files; validate.py OK. New
falsifiable fixtures in fortspinnung_model_test.py.

#0152 flipped to implemented (+ Resolution). #0123 untouched (ear-gated,
pitch-changing, out of scope).

SEPARATE REGRESSION FLAGGED (not fixed here): master@60b2478 (#0150/#0159) added an
UNCONDITIONAL reseat_cadence_seams call (driver.py:254) that does
max(plan.cadences) with no empty-guard (driver_cadence_reseat.py:122) -> crashes
compose_fortspinnung (0 shared cadences). Absent from this branch's base
(8024c34); it will bite when this branch merges the new master. One-line fix:
early-return when plan.cadences is empty. Flagged to operator; not filed into this
branch (would describe a bug not present in it).
