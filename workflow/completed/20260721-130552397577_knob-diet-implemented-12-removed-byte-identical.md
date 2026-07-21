## 2026-07-21 (13:05) — Knob diet IMPLEMENTED: 12 removed, byte-identical, tests green

Implemented the subject-generator knob diet on s/sg-knob-diet (docs/Tier3_Design/subject_generator_knob_diet.md). Removed 12 knobs, 23 survivors. Changes:

DEAD YAML/literals removed: kopfmotiv_quality_threshold, complementarity_min (live gate is COMPLEMENTARITY_MIN_FRACTION 0.7 in cells_types.py, a different constant), kopfmotiv_top_k, KOPFMOTIV_EXHAUST_LIMIT.

MODE-CONGRUENCE STEER removed wholly (weight 0.0 x habitat data that does not exist -> multiplies 0 at any setting): gesture_mode_congruence_weight knob+env, GESTURE_MODE_CONGRUENCE_WEIGHT, mode_congruence(), _minor_affinity(), GestureSeed.minor_affinity, congruence_by_name plumbing across kopfmotiv.py/kopfmotiv_search_pool.py/kopfmotiv_search_select.py/gestures*.py, and its 5 tests.

CROSSED-MINOR-2ND rejection hardened to UNCONDITIONAL (ear-settled 2026-06-20); reject_crossed_minor_second flag deleted; 2 test monkeypatches dropped.

WEIGHT VECTORS moved out of sg_tunables.yaml into subject_scorer.py as diagnostic-only literals (subject_scorer is imported only by subject_stats CLI, never composition); tunable_floats() deleted.

STEP LEVERS merged: subject_step_weight + stepwise_bonus -> one stepwise_weight (OD-2 'one lever, two voices', both 40).

SEED_COUNT=1 loop inlined (single burned randint draw, byte-identical); per-knob env overrides SERENDA_KM_MAX_NOTES_OFFSET / SERENDA_GESTURE_POOL_BIAS dropped (SERENDA_SG_TUNABLES whole-file redirect stays).

HARDENING: added assert_knob_invariants() (relaxation.py) + load-time call + 3 falsifiable fixtures (relaxation_test.py): span_soft_limit<subject_max_span; line_span_soft_target<safety_ceiling; kopfmotiv_span_{fugue,inv}>=km_leap_floor.

DOC DRIFT fixed same-commit: subject_generator/rules.md (PR-026 real behaviour + constants table), Tier4 subject_generator.md + subject_scorer.md.

LAB left pristine per operator 'ignore lab, it will be rewritten'; migration filed as finding 0178 (lab_core_test expected-red until rewrite).

VERIFICATION: byte-identical .note across fugue/invention/fortspinnung/prelude_fortspinnung x seeds 1000/2000 (8/8 identical, same checkout). Tests GREEN: sg_generate (28), sg_gestures, subject_scorer, relaxation (38 combined). lawcheck exit 0. validate.py OK (171). No audition needed - output provably unchanged.
