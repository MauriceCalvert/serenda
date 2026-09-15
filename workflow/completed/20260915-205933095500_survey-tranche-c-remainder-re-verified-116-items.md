## 2026-09-15 (20:59) — Survey tranche C: remainder re-verified (116 items), 10 no-ruling fixes, #0383 filed

Operator: "land it and continue" (2026-09-15, after tranche B landed at 19aa6373).

**Re-verification.** A read-only workflow (8 agents, one per survey section) re-checked all 116 survey
items against 19aa6373: 62 resolved, 19 partly resolved, 34 open, 1 no longer meaningful. Open or
partial ones by class: 10 fix-now (no ruling, no ear, no output change), 17 needing a ruling, 8 ear
gates, 12 owned by open findings or the paused subject-library session, 7 canon (closed). Table in
output/survey_c/triage.json (worktree, gitignored). Every fix below was re-checked against the code
before editing.

**Fixed (no output change):**
- pyproject.toml: `driver_weave` (added at e1651f4a) was missing from py-modules, so packaging_test
  was red again; green now.
- register_driver_step.py and domain_cadence.py comments, and #0357's Resolution: the close handover
  reaches only genres declaring `register_slice` (invention, prelude). Verified at 5b2b18ce: the
  duetto has none, so its close shift in #0357's table came from the #0347 re-mine in the same commit.
- data/genres/_readme.md and prelude.yaml: `development_journey_*` is read only by canon_engine's parked
  journey path; inert on every other Form.
- src/register/melody_skeleton.py: `melody_register_band` deleted (zero callers; the survey item's own
  evidence, left by the 09-15 prune).
- canon_engine_specs.md: the solver grows by onset (`span_at`), never `placement_order`.
- planner_authority_specs.md S4.2: three debt models (prelude_arch returned), ritornello out of case (a).
- tier_structure.md: subject_architecture.md marked superseded, pointing at the live authority.
- tools/compose_run.py: the --target/--publish refusal names the working route (--target --render).
- catalogue_agreement.cmd: exit 1 is a regression, not #0253's expected list. Ran the tool read-only
  from the main checkout: GREEN, but it projects movement-genre coverage 775 -> 754 at the next rebuild
  with no input changed since the build -> finding #0383.
- quality_layering.md: locally_complete_qualities lives in theory.locally_complete.
- canon_engine.md S11.13 records the 2026-09-14 canon-closure ruling (it lived only in session notes);
  canon_breathing_solution.md's audition set is marked closed by it.
- #0370 Coverage: the duetto's voice exchange has no attestation fixture.
- weaver_algorithm.md S12: operator verdict on the blind A/B, all four closes acceptable; anchors kept.

**Left alone, on purpose:** counterpoint_solver_legal_set.md's S11/S16 State lines and the subject-frame
readme (the paused subject-library session owns both files); #0375's prose and suites items; every canon
item (closed). Ruling and ear-gate items go to the operator in one round.

**Gate.** py_compile and lawcheck --new-only clean on the 4 touched .py; 51 targeted tests pass
(packaging, register_wiring, the compose_* CLI tests, surface_continuo); validate.py OK. No composition
output changed, so no compose.
