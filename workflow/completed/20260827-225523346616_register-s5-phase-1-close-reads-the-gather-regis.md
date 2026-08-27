## 2026-08-27 (22:55) — register S5 Phase 1 -- close reads the gather register

S5 Phase 1: the retrieved final is seated toward the frame's gather register instead of the
instrument compass floor (register_authority_specs.md S13.9).

MATERIAL DISCREPANCY corrected: spec S6.1 / design S4.5 named close_context.py as the register
handover to "wire"; it is resolve_bar_context (a RHYTHM resolver, no tail/gather API) and the
register handover did not exist. S9.1 lists that module as a corpse pattern the campaign exists to
break. So Phase 1 BUILDS the handover, it does not wire a corpse. Docs corrected same commit
(S6 banner + S13.9; register_authority.md S4.5 note).

MECHANISM (3 edits, all additive, byte-inert off-path):
- CadenceSpec.gather_target: dict|None (new field, default None).
- register_driver_step._stamp_close_handover stamps frame.gather.target_by_voice onto the final
  RETRIEVED cadence (figuration path only; no-op on template finals / off-frame voices).
- cadence_gesture_render._octave_shift, given a gather target, centres the resolving sonority on
  the per-voice targets (one octave shift; gesture spacing is Bach's, fixed), with raise-only
  bass-floor + 0316 safeties. No target -> the former compass-floor rule, byte-identical.
Plan/render separation kept (renderer reads the stamped spec; wiring test green).

DEVIATION recorded: an octave-seat toward gather, NOT the S6.3 variant admission (reach-row
filter). reseat_cadence_seams NOT deleted (S6.4 deferred; template finals still use it).

RESULTS (Bb prelude 1-24, mechanical, git-archive A/B vs HEAD):
- 15/24 closes change; ALL 24 match baseline error+warning counts EXACTLY (zero regression).
- FIGURE + walk body byte-identical every seed (only the final cadence seat moves).
- Consistent one-octave RAISE toward the gather register: fixes octave-too-low closes
  (seed 8/12/13/20: top A#3->A#4, bass into home-7); seed 22 raises the soprano to A#5.
- 12 new tests (close_handover_register_test.py) + touched-path regression green; lawcheck clean;
  M008 measured (register_driver_step 72/80, _stamp_close_handover 13/30; cadence_gesture_render
  48/80, _octave_shift 15/30, render_retrieved 28/30).

OPERATOR EAR: A/B seeds 8/12/22 (.mid, d:\downloads\serenda\register-s5-close\). Verdict
KEEP-AS-IS -- accepted incl. seed 22 at A#5; the Bob floor-the-top refinement declined.

DEFERRED: Phase 2 (the lead-in gather WALK -- the drop as a prepared conclusion; the true
"flow into the cadence"), re-scope first. Also: variant-admission reach filter (S6.3); physical
delete of reseat_cadence_seams (S6.4); pre-existing dead close scaffolding (CloseShape.dominant_upper,
FormalPlan.close_plan, close_harmony/close_handover/CLOSE_TAIL_BARS dangling refs) -- own housekeeping.
