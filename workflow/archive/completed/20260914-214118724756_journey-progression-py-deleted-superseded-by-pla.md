## 2026-09-14 (21:41) — journey_progression.py deleted -- superseded by plan_phrased_body

Operator approved the deletion proposed in the preceding entry (same commit).

Removed `src/planner/journey_progression.py` and `tests/journey_progression_test.py`.
The module was a standalone v1 adapter for harmonic_journey_spine.md S4 wiring item 4
(per-bar root degrees, each phase walked in its own local key). It had NO caller, and it
was not merely unwired -- it was superseded. `planner.phrase_plan.plan_phrased_body`
(phrase_plan.py:215) takes the same `key_journey`, cuts the body into phrases that each
close in a named key, and walks each phrase in that key, additionally carrying
`max_root_run` (the S2.1 no-repeat rule; the prelude passes 1) and the terminal-home
contract (#0053). The deleted v1 fill had neither, so wiring it would have regressed both.
S8's own always-on bullet already recorded this ("`plan_phrased_body` then derives the
progression from that key journey automatically"); only the S4 wiring list and the S8
bridges bullet had not caught up.

Doc drift cleared in the same commit, three sites in harmonic_journey_spine.md: the status
header (item 4 is RETIRED, not pending), the S4 wiring list item 4 (rewritten to name
plan_phrased_body and record the deletion), and the S8 "both pipeline bridges are built"
bullet (marked superseded; the first bridge `as_key_journey` stays live).

Gate: 51 targeted journey/spine tests green, lawcheck exit 0, validate.py OK (356 findings).
Confirming check instead of a compose -- the module had no importer, so the engine could not
reach it and a compose can confirm nothing a compose did not already confirm: all 76
`planner` modules import, `journey_progression` is absent, `device_schedule_spine` and
`device_schedule_model` import and the spine gate is callable.
