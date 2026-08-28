---
id: 338
slug: register-campaign-owed-test-fixtures
severity: medium
disposition: implemented
scope: tests
rules: [E007, E008]
blocked_by: []
---

## Problem

The register campaign's test debt clusters at exactly the seams the campaign calls load-bearing.
Three gaps confirmed by the 2026-08-28 multi-agent adversarial review (two independently
verified):

1. **Per-rung ladder fixtures absent** (spec-mandated, §4.4b: "a fixture per rung transition — a
   violation that rung k resolves and rung k-1 cannot"; repeated in the §10 manifest). Rungs 2
   (breath) and 3 (exchange-drop) have ZERO behavioural coverage; the figuration best-effort
   terminal is untested despite the file docstring claiming it. CONFIRMED. This is also why the
   #337 gate/ladder event mismatch is unreachable by any current test.
2. **The S2 carrier thread has no functional test on either side.** `walk_targets`/`walk_window`
   appear in NO test file (repo-wide grep); no test references `spun_seat._bar_bases`; the
   existing spun_peer tests never pass the `window` kwarg, so the scripted branch is never
   exercised. The campaign's sole render seam was verified only by the unrepeatable manual Bb
   battery — and E008 bars a golden replay as its replacement, so a unit fixture on each side
   (stamp side: `attach_register_plan` produces the dedicated pair; read side: `_bar_bases`
   seats from it, the never-seat-at-0 assert fires on an uncovered bar) is owed. CONFIRMED.
3. **Rung-0 frame feasibility has no must-reject fixture** (E007: "a checker that has never
   rejected a fixture proves nothing"). This is exactly how #335's dead apex check went
   unnoticed. (Reported, consistent with #335's confirmed evidence; not separately verified.)

## Repro

Greps as above; `tests/register_ladder_test.py:54` (no rung-2/3 fixture),
`tests/register_wiring_test.py` (text-scan only, no functional carrier test),
`tests/register_ledger_test.py` (no rung-0 must-fire).

## Coverage

This finding IS the coverage gap.

## Impact

The campaign's refusal architecture (ladder + Q1 gate) and its one render seam are unpinned:
#335/#336/#337 are all latent defects that live fixtures would have caught or would catch on
regression.

## Fix sketch

Unit fixtures, no golden files (E008): per-rung transition fixtures (violation rung k resolves,
rung k-1 cannot); a red Q1 gate test (a walk plan that must throw); stamp-side and read-side
carrier tests; a rung-0 must-reject frame. Land alongside the #335/#336/#337 fixes where
natural.

## Smaller test items (same session)

- Q1 plan-time gate never fires red in any test (`register_driver_step.py:73`).
- Renderer-import gate omits `src/cadence` (the S5 render area) from its blacklist walk
  (`tests/register_wiring_test.py:47`).
- Spec-named `late_singleton` apex reject fixture missing; that validator branch uncovered
  (`tests/register_ledger_test.py:104`).
- DP brute-force check far narrower than its named contract; the event-target cost term is
  untested; one vacuous assert (`tests/register_dp_test.py:41`).

## Doc-drift riders (pure text, drain in the same session)

- ~~`src/driver.py:249` — comment still says the walk seat is stamped onto `bass_targets` (the
  exact overload the Chaz S2 review vetoed) and omits the close-handover stamp.~~ **DONE
  2026-08-28** (now names the dedicated `walk_targets`/`walk_window` pair + the close handover).
- ~~`tests/register_wiring_test.py:5` — docstring names the retired `bass_targets`/`bass_window`
  carrier.~~ **DONE 2026-08-28** (both docstrings now name `walk_targets`/`walk_window`).
- ~~`src/planner/register_trace.py:6` — docstring claims the REALIZED columns are stamped;
  `trace_realized_register` is unwired (deferred per §13.8 — say so, or unwire the claim).~~
  **DONE 2026-08-28** (docstring now says the columns WOULD be stamped but `trace_realized_register`
  is UNWIRED, no production caller, deferred per S13.8 — verified: no source caller).
- ~~`register_authority_specs.md` §6 banner (~L498) still says Phase 2 "not built" after it was
  BUILT & SHELVED (§13.11).~~ **DONE 2026-08-28** (banner now reads "BUILT & SHELVED 2026-08-28 —
  see §13.11").
- `register_authority_specs.md` §12.0 item 4's "S1 records the ruling in laws.md E010" never
  happened and was never retracted.
- `docs/Tier1_Normative/vocabulary.md` — campaign terminology (walk voice, register frame,
  register script, gather, seat/home) absent; quantitative "register" use sits in tension with
  the canonical qualitative definition.
- `data/register/expected_faults.yaml:7` — header still predicts "The gate CODE amendment lands
  at S2" (deferred per §13.8).
- `docs/Tier3_Design/planner_authority.md` — "the live design" carries no status pointer to the
  register-authority campaign.

## Partial progress (register-review drain, 2026-08-28)

Fixtures landed alongside the paired code fixes; this finding stays OPEN for the remainder.

- **Item 3 (rung-0 frame must-reject): DONE** with #0335 --
  `register_frame_test.check_draw_frame_throws_when_the_apex_is_unattainable` (+ the live-check
  `check_feasibility_flags_an_over_ceiling_apex`).
- **Item 1 (per-rung ladder fixtures): PARTIAL** -- rung 2 DONE with #0337
  (`register_ladder_test.check_rung_2_breath_resolves_what_rung_1_cannot`); **rung 3 (exchange-drop)
  still owed** (needs a chain carrying an exchange event whose drop resolves a residual rungs 1-2
  cannot).
- **Q1 red gate: DONE** (the #0337 driver fix-guard
  `check_run_register_plan_gates_the_post_ladder_chain_not_the_pre_ladder_events` drives
  `run_register_plan` through a firing ladder and was verified red on the pre-fix code).
- **Also landed** en passant: `register_dp_test.check_voice_candidates_throws_when_no_root_octave_seats`
  (#0336 must-reject).
- **Item 2 STAMP side: DONE** (2026-08-28, `s/register-carrier-fixtures`) --
  `tests/register_carrier_thread_test.py`: `_walk_targets` reads the solved script per SPUN bar and
  leaves TACET / non-spun / off-span bars at the `(0, whole-compass)` sentinel
  (`check_walk_targets_reads_the_script_per_spun_bar_and_leaves_the_rest_at_the_sentinel`,
  `check_walk_targets_skips_a_non_spun_span_entirely`); `_stamp_walk` writes the dedicated
  `walk_targets`/`walk_window` pair and leaves `register_targets` + the gait `bass_targets` untouched
  (`check_stamp_walk_writes_the_dedicated_pair_and_preserves_its_neighbours`) and refuses a spec with
  no gait_variant, L021 (`check_stamp_walk_refuses_a_spec_with_no_gait_variant`). These are
  deterministic units (no draw/solve/gate) -- `run_register_plan` itself is covered by
  `register_ladder_test` + `register_wiring_test`. The two CARRIER doc-drift riders landed with them:
  `driver.py:249` (the `bass_targets` overload comment + missing close-handover) and
  `register_wiring_test.py` docstrings (retired `bass_targets`/`bass_window`, x2).
- **Item 2 READ side: STILL OWED** -- `realizer.spun_seat._bar_bases` seats from `walk_targets` and
  fires the never-seat-at-0 assert on an uncovered bar; needs the full seat instrumentation
  (`HarmonicSlot`, `SpanRoles`, fig/support instruments), so it is a heavier fixture, deferred.

**Still owed:** item 2 READ side (`spun_seat._bar_bases`), item 1 rung-3, the "Smaller test items",
and the remaining "Doc-drift riders" (all but the two carrier ones above).

## Resolution

Implemented 2026-08-28 (`s/register-defect-drain`). Every remaining item landed; the finding's
whole coverage gap is closed.

- **Item 1 (per-rung ladder fixtures) — COMPLETE.** rung 2 was already done (#0337); added
  `register_ladder_test.check_rung_3_exchange_drop_resolves_what_rungs_1_and_2_cannot` (an interior
  `exchange` seam that rung 1's trim and rung 2's breath cannot clear -- the exchange event sorts
  before the co-onset breath so `_seam_type` keeps it typed `exchange`, bound 1 -- and only rung 3's
  exchange-drop resolves) and `check_figuration_path_returns_best_effort_when_rungs_exhaust` (the
  rung-5 terminal SPLIT: the figuration path returns a best-effort script where the committed path
  refuses L030).
- **Item 2 (S2 carrier thread) — COMPLETE.** READ side added in
  `register_carrier_thread_test.py`: `check_bar_bases_seats_the_support_from_walk_targets_and_leaves_the_figure`
  (a lower walk seat drops the support octave; the figure base is independent) and
  `check_bar_bases_refuses_a_zero_walk_seat_on_the_scripted_path` (the never-seat-at-0 assert).
- **Item 3 (rung-0 frame must-reject) — was already DONE** (#0335).
- **Smaller test items — COMPLETE.** Q1 plan-time gate RED:
  `register_ladder_test.check_run_register_plan_gates_red_when_the_figuration_plan_cannot_be_proved`
  (an impossible bound exhausts the ladder and `validate_register_plan(report_only=False)` raises).
  Renderer-import gate: `src/cadence` added to `check_no_renderer_reaches_the_script`'s blacklist
  walk (the S5 render area was omitted). `late_singleton` apex reject:
  `register_ledger_test.check_late_singleton_above_apex_inside_range_is_exempt` +
  `_outside_range_is_reported` (both branches of the singleton carve-out). DP event-target cost term:
  `register_dp_test.check_event_target_pulls_the_seat_and_matches_bruteforce` (pins the term
  DIRECTLY -- the brute oracle reuses the DP's own cost helpers, so it cannot independently catch a
  cost-term bug -- and confirms DP == brute with the term live).
- **Doc-drift riders — COMPLETE.** `register_authority_specs.md` §12.0.4 and
  `data/register/expected_faults.yaml` header corrected: the E010 gate-code amendment and the
  `laws.md` E010 recording were both DEFERRED (S2 landed byte-identical per §13.8, so no stage yet
  produces an expected fault to gate). `planner_authority.md` gained a live-extensions pointer to the
  register-authority campaign and the N-voice readiness charter. `vocabulary.md` §6 gained a
  design-layer note distinguishing the campaign's quantitative register terms from the canonical
  qualitative locator (promotion to normative vocabulary is R2 work, gated on Gate R1a -- not a
  drift edit).

Verification: `register_ladder_test`, `register_carrier_thread_test`, `register_dp_test`,
`register_ledger_test`, `register_wiring_test` -- 37 passed.
