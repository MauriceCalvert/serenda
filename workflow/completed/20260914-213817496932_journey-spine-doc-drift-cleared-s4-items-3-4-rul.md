## 2026-09-14 (21:38) — Journey-spine doc drift cleared; S4 items 3+4 ruled not-to-wire

Triggered by an operator note claiming the harmonic-journey spine was "design-in-progress,
not the live path". Half stale.

LIVE since 0c83e858 (ruling 2026-08-15 retiring `use_journey_spine`): `plan_journey` +
`journey_vocabulary` + `as_key_journey` compose the key journey on every prelude compose,
through `device_schedule_spine` called from `device_schedule_model.plan_spine` /
`build_spans`. Gate is data-driven: `has_journey_spine` is true iff
`data/mined/<schedule_type>/*_journey.yaml` exists. `prelude` -> motion_preludes,
`prelude_arch` -> preludes. `data/mined/inventions/invention_journey.yaml` is unreachable
(no genre declares schedule_type `inventions`), so the invention keeps the dominant walk.

Five stale status headers fixed, no behaviour change:
- journey_planner.py:5 "nothing wires it into compose yet" -- false since 0c83e858.
- journey_plan.py:6 "the journey SETS the length" -- false; the spine RESCALES phase
  boundaries onto a piece length `piece_total_bars` decides.
- journey_plan.py:10 planners "are built once the prelude-slice analysis lands" -- built.
- harmonic_journey_spine.md "Status: DESIGN ... awaiting operator approval before code" --
  now PARTLY LANDED, with the three unbuilt items named. Its two named layer inputs
  (peer-rhythm binding, far-point repeat-checker) both arrived; body_max_root_run is live.
- interior_cadence_confirmation.md "on `s/audible-modulation`, awaiting ... commit" --
  landed in 3afd3a65; branch integrated and gone. Ear gate left marked open.

NOT stale, verified and left alone: journey_progression.py:11 "Nothing calls this yet";
and the closing paragraph of harmonic_journey_spine.md S4 (device-tiling/phase alignment).
`required_boundaries` only SPLITS a device chunk into same-device sub-blocks at a phase
boundary (device_schedule_geometry.tile); the device walk still self-sizes over the whole
piece rather than tiling inside each phase, so the paragraph stands.

Design verdict on the two unbuilt S4 items -- neither should be wired:
- Item 4 (`journey_to_progression`) is SUPERSEDED, not merely unwired. `plan_phrased_body`
  (phrase_plan.py:215) already walks each phrase in its own local key off the same
  key_journey, and additionally carries `max_root_run` (the S2.1 no-repeat rule, prelude
  passes 1) and the terminal-home contract (#0053). journey_to_progression has neither.
  Wiring it is a regression; the honest action is to delete it.
- Item 3 (journey sets total_bars) is BLOCKED on mining. journey_planner's own T3 marks
  `_TOTAL_BARS_MIN/MAX` 16..32 as provisional and the length distribution as un-mined
  (S6 pending). Handing piece length to that constant is worse than today's linear
  rescale, which preserves the mined station bar-proportions.
- The §2.2 "areas never confirmed" defect routes to interior_cadence_confirmation.md
  (the elided seam pivot), not to the progression fill. Already on for the prelude
  (`pivot_seams=True`), and landed for the invention in 3afd3a65.

Gate: 34 targeted journey/spine tests green, lawcheck exit 0, validate.py OK (356 findings).
No compose run -- docstring and markdown only, zero behaviour change.
