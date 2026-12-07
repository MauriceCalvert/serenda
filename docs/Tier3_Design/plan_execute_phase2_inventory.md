# plan_execute phase 2 -- the woven fugue's search sites (inventory, 2026-10-11)

The read-only sweep `plan_execute.md` S7.3 asks for at the start of phase 2, re-run on master `5307a273e` + the phase 1
branch. Classes as section 3: **P** becomes a plan decision, **E** stays a local executor choice (best of its options,
its backtracking/budget/fallback removed), **X** scaffolding deleted. Paths under `src/` unless noted. Re-check the line
numbers before use: the code moves.

(Corrected 2026-12-07: rows 4-6, 8 and 9 were since deleted with the substitution walk (`plan_execute.md` S7.3.1):
`_weave_body_substituting` is now `driver_weave.weave_body`, `driver_weave_walk` and `driver_weave_attempt.attempt` /
`Substitute` are gone, `_NODE_CAP` went and `weave_search_budget` became `weave_varied_tally`, and `Unplaceable`
became the certificate's plan-time read (`weave_certificate`). The tests `driver_weave_walk_test.py` and
`weave_search_budget_test.py` went with them. The call graph below is the one of 2026-10-11; the remaining rows are
S7.3.2 step 5's list.)

**Beyond section 4.2's list:** the shorter-route recompose (`driver_route.shorter_route`, row 3), the stretto hold's
whole-hold fallback (row 23), and the supports' rests where no tone is lawful (`dwell_pair(clear=True)`, `free_support`,
`chord_support`: rows 21, 22, 24).

## Call graph

`tools/capriccio_fugue.py main` -> `assembly/suite_composer.compose_suite` -> `driver.compose`:
- `driver.py:376` -> `driver_weave.plannable` [walk A1] -> `driver_weave_attempt._own_plan` / `_redraw`; where nothing
  plans, `driver_route.shorter_route` -> `compose(shorter)` again (`driver.py:385`) [A2].
- `driver.py:132 _render_body_stages` -> `driver_weave._weave_body_substituting` -> `weave_against` ->
  `weave_realise.realise_notes` -> `weaver.weave` -> `weaver_search.weave_itinerary` -> `_assemble` <-> `_try` [B]
  over the streams `weaver_exposition.exposition_candidates`, `weaver_station.entry_candidates` (statements,
  inversions, `weaver_station_stretto.planned_stretto_candidates`), `weaver_episode.march_candidates` (`weave_march`,
  `weave_dwell`), `weave_stamp.stamp_candidates` (`weave_stamp_chord`), `weave_free.free_support`; then
  `weaver._demud` [C], `weave_rest_pass.grammar_rest_pass`, `weave_walk_fill.walk_episodes` ->
  `weave_ep_episode.compose_episode`, R16 (`weave_home_median.body_outliers`); on None ->
  `driver_weave_walk.first_woven` -> `attempt` (the whole chain again per substitute subject) [A3].

## Sites

| # | Site | Chooses | Judged by | On failure | Class |
|---|---|---|---|---|---|
| 1 | `driver_weave.plannable` (`_PLAN_WALK_CAP` 8) | the subject (draw offset) | the planner not raising (`_own_plan`'s try/except) | next offset; None after 8 | X -> P: certificate-ranked subject |
| 2 | `driver_weave.first_plannable`, `form_refusal` | -- | -- | assert | X |
| 3 | `driver_route.shorter_route` + `driver.py:378-385` | route length | `plannable` None | recompose one key shorter | P (route vs certificate); recompose X |
| 4 | `driver_weave._weave_body_substituting` (`_WEAVE_SUBSTITUTION_CAP` 256) | the subject that plays | `weave_against` not None | substitute walk | X |
| 5 | `driver_weave_walk.first_woven`, `_in_order`, `_speculative`, `_resolve` | first weaving offset (parallel) | `.wove` | next offset | X |
| 6 | `driver_weave_attempt.attempt`, `Substitute`, the RecordingTracer replay | -- | -- | -- | X |
| 7 | `weaver_search._assemble` / `_try` | one block per station | `_added_faults` (window `gate_faults` + `veto_faults` + dropped slots) via `SearchBudget.refuses` | next candidate, backtrack | X; the per-block pick becomes E |
| 8 | `_NODE_CAP` 1000, `weave_search_budget.SearchBudget` | -- | node count | None | X |
| 9 | `weaver_search_steps.Unplaceable`, `_try`'s novelty-blind `fixed` stream, `Fixed` | -- | empty blind stream | proves refusal | X -> a certificate fact |
| 10-11 | `weave_itinerary` refusal logging; `weaver.weave` None | -- | -- | propagates | X |
| 12 | `weaver_station._levels`, `_SUBSTITUTE_DELTAS` (0, +-1, +-2, +-3) | level | `level_feasible` (clean `check_piece`) | next delta | P (one certified level); ladder X |
| 13 | `weaver_station._statement`: `prefer_novel` x level x breath x seat (`_seat_candidates`: orbit, then a displacement) | level, breath, order, displacement | `fewest_collisions_first`; the gate in `_try` | next | P breath/order/displacement; E seat octave; double stream X |
| 14 | `statement_candidates` + `weave_variant_rank.deployed_first` (`_VARIANTS_OFFERED` 4) | variant | `level_feasible`, then `block_warnings` on the first deployed block; plain complex last | next variant, plain backstop | P (one screened variant); `deployed_first` and the backstop X |
| 15 | `inversion_candidates` / `_inversion`, `_INVERSION_AXES` | axis x level x seat; plain vs varied CS | `deployed_first`, collisions, gate | next | P (certified axis); loops X |
| 16 | `weaver_station_stretto.planned_stretto_candidates`: `prefer_novel` x `_levels` x followers | follower, level | `seatable`, `planned_stretto_notes`, `StrettoRoom.admits`, gate | next | P (follower, delay by certificate); X |
| 17 | `weaver_exposition.exposition_candidates`, `_exp_breaths` | breath subset per step | collisions, gate | next | P (breath) |
| 18 | `weave_expo_seat.joint_seats` (`min(product(...))`), `weave_place.home_seat` / `seat_to_apex` / `seat_octave_for` | seat octaves | crossings, unisons, join, centre | assert | E (already exact best-of) |
| 19 | `weaver_episode.march_candidates` (`_RANK_WINDOW` 6), `_march_stream` (novel x direction x seeded rotation), `_planned_marches` (novel, then parity backstop) | model, direction | `collision_cost`, `march_notes`, gate | next model; parity backstop | P (model, levels, support set per episode); X |
| 20 | `weave_march.march_notes` (support sets per copy), `copy_notes` | support set per copy | a dwell exists | next set; None refuses the model | P / E |
| 21 | `weave_dwell.dwell_note`, `_lawful`, `dwell_pair` | dwell pitch | nearest, `gate_faults` | next; None; `clear=True` rests the second support | E; the rest becomes an assert |
| 22 | `weave_free.free_support` / `_held` | free-part pitch per half bar | `held_clear` + `gate_faults` | rests | E; rest a plan fact or assert |
| 23 | `weave_stretto_hold.stretto_hold` | whole hold vs per-half re-strike | `_holds_through` | falls back to whole | E; fallback X |
| 24 | `weave_stamp_chord.chord_support` / `_first_clean` | chord-support pitch | triad order + `gate_faults` | `continue` (rests) | E; rest an assert |
| 25 | `weave_stamp.stamp_candidates` / `_seatings` | stamp octave | nearest previous; `thirdless_arrival` | next | E |
| 26 | `weave_stretto_plan.planned_stretto_notes` | -- | a dwell exists | None | E (assert) |
| 27 | `weaver._demud` | octave lift per sub-floor note | `fault_keys` - standing, `veto_faults` | lift skipped | E, or unneeded once register homes are planned |
| 28 | `weave_rest_pass._clip` / `_CLIPS` (1/8, 1/16) | breath clip | `clip_faults`, `veto_faults`, `_covered` | next clip; else unchanged | E (left to right already) |
| 29 | `weave_walk_fill._composed` | varied vs plain episode material | `compose_episode` not None | plain backstop | P / X |
| 30 | `weave_ep_episode.compose_episode` (walks best-first x `upper_paths`, `_accept` verify) | walk + uppers | DP order; `unmoved`, `walk_lawful`, `fr.reader.added` | next walk; None refuses the subject | E (an exact DP is plan-legal); verify-retry and refusal X |
| 31 | R16: `weave_realise.realise_notes:126-129` (`body_outliers`) | -- | home-median window | None -> substitute | X (homes planned so it holds by construction) |
| 32 | `weaver_tables.admissible` | -- | -- | dead | X |

Recording to retire once nothing substitutes: `weave_record_entry` (`DEVICE_SUBSTITUTED`, `LEVEL_SUBSTITUTED`),
`domain_deviation.py` (the substitution loop, R16).

## Tables recomputed per station key or variant (the certificate's candidates)

Stations transport the complex by `replace(cx, key=...)` (`weave_station_key.station_at_key`, `station_complex`) and
varied entries change `cx.lines` (`relevelled`), so each memo misses once per key and variant:
- clean levels: `weave_entry.level_feasible`, `_CLEAN_MEMO` keyed `(cx.key, metre, level, seating, lines)`, each a full
  `check_piece`;
- the orbit: `weaver_tables.orbit`, `_ORBIT_MEMO` (`cx.key`, lines); `orbit_for_lead` filters it;
- displacements: `weave_displace.displacements`, `_MEMO` (`cx.key`, lines);
- sequence models: `weaver_episode._models` (`_MODEL_MEMO`), `_planned_marches` (`_PLANNED_MEMO`), keys carrying
  `cx.key`, bands, centres, levels;
- not memoised: `block_warnings` per variant on every return to a station (`deployed_first`), `transposition_levels`,
  `seatable` / `can_seat`, `planned_stretto_notes` per follower and delay, the novelty-blind `Unplaceable` re-run.

## Tests that pin search behaviour (to rewrite as plan/executor tests)

`driver_weave_walk_test.py` (whole file); `driver_weave_test.py` 168-383 (substitution, plannable);
`driver_route_test.py`; `weave_search_budget_test.py`; `weaver_search_test.py` (Unplaceable, novelty, backtracking);
`weave_deployed_test.py:138`; `weaver_station_variants_test.py:35` (`deployed_first`, plain backstop);
`weave_level_table_test.py:55`; `weave_home_median_test.py:62,67` (R16 refusal); the give-ways in
`weave_dwell_pair_test.py:89`, `weave_free_test.py:85,114`, `weave_stretto_hold_test.py:32`, `weave_ep_uppers_test.py:55`,
`weave_home_apex_test.py:91`; `weave_rest_window_test.py:84`; `woven_fidelity_weave_test.py:82,110`. Re-check
`weave_demud_test.py`, `weave_march_four_part_test.py`, `weave_stamp_test.py`, `weave_walk_episode_test.py`,
`weave_stretto_parts_test.py`, `weave_site_parts_test.py`, `woven_real_plans.py`.
