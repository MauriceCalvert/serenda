# The parts-based N-voice core: the staged build plan

**Status: planned 2026-09-28 (Phase C); BUILT 2026-09-28 to 2026-10-07 (status corrected 2026-12-07).** Stage 0,
K0-K12 (K12c included), W, WS, WS2, M1-S, M1h, M2, BR, M1w, M1c, A3b and M4 are built, each card below recording its
"as built"; T1, T2, O and R4 landed dark; T3 stopped at Bob 2026-10-03; M1p and M3 closed 2026-10-06; KB3 and KB4 were
ruled WONTFIX 2026-10-06, KB3's dark code deleted 2026-10-07 (`882635460`). The design's status line and §10.2 rows
carry the per-stage outcome and the later moves (the praeludium deleted 2026-11-25; the keyboard consorts layouts
since 2026-11-22). The companion of `nvoice_parts.md` ("the design",
cited §n). The design says WHAT the core is and in which ORDER it lands (its §10: the rules, the stage table, the
coordination, the decisions); this document says, stage by stage, what each commit touches, how its gate is run,
which tests and documents it carries, and who owns every loose end. Where the two disagree, the design wins and
this file is fixed.

**Binding on every stage:** `workflow/way_of_working.md` (a written prediction, then ONE confirming compose; a
surprise, a follow-on fault or a second recompose on one change is a hard stop), CLAUDE.md § Testing (targeted
tests at the gate only, never the full suite; E008: no golden files and no new-versus-old assertion in `tests/`),
§ Git (worktree, ff into master, approval before a commit), and the design's §10.0.

---

## 1. How every stage runs

### 1.1 Before the stage

1. **Rebase** the stage's branch onto master (`git rebase master`, the tree clean). Master moves daily.
2. **Re-read the stage's sites** at the new tip. A site's line number is a lead, never a fact (design §9).
3. **Read the coordination state** (design §10.5): #0527, the cello-bow lane, A3b (cello C4 was shelved 2026-10-05).
4. **Write the prediction** into the stage's working notes (`output/nvoice_parts/<stage>/prediction.md`,
   gitignored): every file expected to differ in the Q1 compose, and why; every refusal expected; every published
   piece the stage moves; for a note-moving stage, which pieces move and what the listener will hear.

### 1.2 The Q1 read (the gate's one compose)

The same sets are composed in the tree BEFORE the stage and the tree AFTER it, in the PERFORMED mode (it writes
`.note`, `.mid` and `.human.mid`, a superset of a mechanical compose's outputs), then diffed byte for byte:

```
.venv\Scripts\python.exe tools\q1.py compose <scratch>\before <SETS> --tree <before-checkout> --performed
.venv\Scripts\python.exe tools\q1.py compose <scratch>\after  <SETS> --tree <after-checkout> --performed
.venv\Scripts\python.exe tools\q1.py diff <scratch>\before <scratch>\after
.venv\Scripts\python.exe tools\q1.py published <scratch>\after
```

- **The before tree** is a second checkout of the branch's parent commit (a detached worktree made for the read,
  pruned after it). Never `git stash` in a worktree.
- **`<SETS>`** is "all sets" (design §10.0): N2, B, P, A, AA, I, X, CN, CS, C, V, S, P13, R, L, T, T5, K. The
  dances are never composed (shelved); the five periodic machinery tests are their gate at every stage that
  touches code the periodic Form runs (K1, K3, K6, K9, K11). A CN (canon) move is a hard stop at every stage.
- **An undeclared difference is a stop** (design §11). A declared difference that does not appear is a stop too.
- **Q1's folders** live in the scratchpad and are deleted after the read; nothing in `tests/` compares new with
  old (E008).

### 1.3 The witness (restatement stages K1-K12 and W only)

Before a stage switches a call site from a rank read to a part read, the part function runs BESIDE the rank one on
every call, asserting they agree, over the plan-only mirror (`tools/research/nvoice_plan_read.py`, 82 plans), over the
stage's Q1 composes, and (K11) inside the periodic machinery tests. **It is transient scaffolding:** written, run,
and removed before the stage's commit. A witness firing on any keyboard formation is a hard stop.

### 1.4 The gate, in order

1. The witness (restatement stages), then removed.
2. The Q1 read (§1.2).
3. The stage's targeted tests (its card names them), each new checker with its must-reject fixtures (E007).
4. Lawcheck on every new or edited `.py` (`workflow/tools/lawcheck/lawcheck_run.py <files>`), and **M008 measured
   directly** on each (`check_m008._statement_lines`; the hook's `gitdate` gate can fail open).
5. `workflow/tools/validate.py`.
6. **A note-moving stage only:** the checker's `error_count` at zero on every moved piece (E010), then Bob (blind,
   with the FORMATION line from `tools/print_formation_line.py`, K1 on, through the multi-part read protocol), reading
   each moved piece BESIDE its pre-stage piece under the same prompt (the S1 method, `prelude_voices.md` §5.5): a
   fault present in both is inherited -- reported, never ending the stage; only a fault the stage introduced
   refuses it. Bob is asked the rubric's standing questions, in the same words, of every piece read (design §8.3).
   Then Chaz. The operator hears renders only for what Bob cannot read (timbre, pan, same-family following), as
   an asynchronous veto. E011's 2% screen binds no ruled or listener-named move (design §10.2, §10.6). **The M1
   exception (ruling item 3, 2026-09-28):** after Bob and Chaz, the operator RE-AUDITIONS figure memory's moved N2
   pieces and 006 himself (B alone, the WIP condition), an asynchronous veto; so do M1h, M1w, M1c and M1p.
7. **Log** (`.venv\Scripts\python.exe workflow\tools\log.py "title"`, body on stdin).
8. **Commit, then ff master per `git_sop.md`.** Since 2026-09-30 the operator delegates this for every remaining
   stage of the lane ("Build, commit and ff each stage"; /goal "unlimited permissions, including to commit, merge,
   ff, prune"); he still runs Q1 himself (§1.2), and rulings only he can make still stop the stage. *(Under his
   /goal of 2026-10-01 -- "continue unattended as far as possible ... if you need musical opinion, ask Bob. Make
   sensible decisions yourself." -- the session runs Q1 itself while the delegation holds: design §10.6 item 199.)*

### 1.5 Doc drift

Each stage rewrites, in its own commit, every passage its change makes false: the design's text of that stage,
`prelude_voices.md` §0.1's row and the passage it points at, the Tier-1 terms it touches, the data readmes, the
module docstrings. The grep for the old name is part of the gate.

---

## 2. Stage 0 (P0): the census, Q1, and the normative text

**What it commits** (nothing under `src/`):
- **The parts census.** `tools/research/nvoice_parts_census.py` (M008 opt-out: a reporting tool) and its siblings
  `nvoice_parts_{address,fusion,homes,lead,pairs,piece,source}.py`, `nvoice_part_{facts,map,map_load,propose}.py`,
  `nvoice_formation.py`, `nvoice_formation_load.py`, `nvoice_legacy_read.py`; `tools/research/nvoice_parts_census_test.py`;
  data `data/selection/formations.yaml`, `data/selection/part_map.yaml` (the reviewed map),
  `data/mined/nvoice/parts_census/{census.yaml,part_map_proposed.yaml}`; the spec
  `docs/Tier4_Specs/nvoice_parts_census.md`.
- **Q1.** `tools/q1.py` (with the performed pass, `--performed`, and a compose item's optional `consort`),
  `q1_sets.py`, `q1_diff.py`, `tools/q1_test.py`; the sets `data/selection/q1_sets.yaml` (sets CN and CS added). Harvested from the paused `nvoice-s1` worktree's
  untracked `output/q1.py`, per `git_sop.md`'s harvest clause.
- **`tools/publish_folder.py`** `_PASSED_KEYS` gains `subject_library`, with its test in
  `tests/publish_folder_test.py` (published 003 re-composes against its own imported library).
- **The normative text** (Phase B step 1 and the critique's fixes): `nvoice_perceptual_target.md` §1.1-§1.4, §2,
  §5 amended; `workflow/bob.md` (the FORMATION line, part-based multi-voice checks); `vocabulary.md` §4-§5;
  `definitions.md` §10 and Lead Voice; `axes.md`'s lead row; `ontology.md`; `laws.md` L004 and M011 (proposed
  text); `register_authority.md` §4.2; `nvoice_readiness.md`'s amendments; `prelude_voices.md` Revisions 11-12 (§0.1
  and the markers) and §9 "Ruled 2026-09-28"; `metric_parallels.md` §5 and its C2 status;
  `data/consorts/recorder_trio.yaml`'s comment.
- **The design and this plan:** `docs/Tier3_Design/nvoice_parts.md`, `docs/Tier3_Design/nvoice_parts_build.md`;
  and the harvested S2 plan as a record, `docs/Tier3_Design/prelude_voices_s2_plan.md` (the only specification of
  the S2 items the core harvests).
- **`workflow/todo.md`:** the humaniser rubato drift and the edit-guard false positive ("todos for later").

**Gate:** lawcheck and M008 on every new or edited `.py`; `validate.py`; the targeted tests
`tools/research/nvoice_parts_census_test.py`, `tools/q1_test.py`, `tests/publish_folder_test.py`. No compose: nothing under
`src/` changes, so no note can move.

**P1, then:** rebase onto master; re-run the site scan (design §9.4); re-take every set's baseline; re-read set B
against the bundles and N2 against the approved referent; report to the operator which master commit moved what.
Known at writing (design §9.4): 007 refuses on master (its brief names the renamed `sinfonia_trio`); 010 is new;
`46703295d` plausibly moved 004, 005 and the approved invention C/1000.

---

## 3. The stage cards

Each card adds to the design's §10.2 row: **Tests** (targeted, at the gate), **Docs** (rewritten in the commit),
**Coordination**, and anything the row leaves implicit. "All sets" and the performed pass are §1.2's.

### K0 Formation data, dark
- **Tests:** `tests/formation_load_test.py` (every refusal of design §2.2, each with its must-reject fixture);
  `tests/formation_consorts_test.py` (every consort names a formation whose part count equals its row count, and
  no consort row carries `actuator:` on a `band: body` part yet); the M011 lint's fixtures in `lawcheck_test.py`.
- **Moved to K1 (as built, 2026-09-28):** every instrument file's required `label:` and the loader's refusal of a
  file without one. The instrument schema refuses a key nothing reads (#0380); its one reader is K1's
  `tools/print_formation_line.py`.
- **Docs:** `data/formations/_readme.md`; `data/consorts/_readme.md`; `data/lawcheck/_readme.md`;
  `grammar.md` (the formation and consort productions); `laws.md` M011 "Enforcement, owed" -> the lint (K0) and the
  swap test (K12).
- **Coordination:** the cello-bow lane edits `flute_cello.yaml`, `violin_cello.yaml` and `data/consorts/_readme.md`:
  land after it where they overlap.

### K1 Bodies and scoring from the formation
- **Tests:** the scoring tests that construct scorings (`tests/*scoring*_test.py`, `consort_hand_binding_test`,
  `consort_mix_test`, `instrumentation_playability_test`); the `consort_actuators` refusal re-scoped (a `band: own`
  double binding still refused, a `band: body` shared seating admitted); `tools/formation_line_test.py` (the design
  §8.3 literal lines read from a DATA fixture, character for character, and the tool run on every shipped
  consort); the engraved-label and brace-group tests (`output` tests reading `instrument_label`); every instrument
  file carries `gm_program` and `label:`, and the loader refuses a file without `label:` (moved from K0); the kept tools' tests (`census_nvoice_seats_test`, `nvoice_finals_census_test`); the
  five periodic machinery tests; the lint (allow-list shrunk).
- **Witness:** over EVERY consort file (design §10.0).
- **Docs:** `prelude_voices.md` §4.10 (its §0.1 row); `consort_hand_binding.md` (the scoring path);
  `src/common/_readme.md`; `data/instruments/_readme.md` (`label:`); `workflow/runbook.md` gains the MULTI-PART blind-read protocol (design §8.3; the solo
  protocols untouched); each instrument file given `gm_program: 6` flags it as data debt.
- **Split first:** `driver_pipeline.py` (76 statements) before the default-binding branch.

- **As built (2026-09-29):** in a second worktree (`serenda-wt\nvoice-parts-k1`) while the lane's tree composed
  the baseline on master `2a76d8471` (#0527 had landed: its 50 moved preludes/toccatas are master's, not K1's).
  `scoring_from_formation` replaces the four builders; `driver_capability.part_instrument` is the one Instrument
  builder; `mix.consort_loader` returns the `FormationBinding` (the one consort parse); `driver_resolve` holds the
  scoring resolution (the M008 split); the formation types are tuples (hashable, for `register_admits`' cache);
  `Instrument` gains required `stem`, `body` and `gm_program`; S91 done. The decisions the build made are design
  §10.6 items 18-27; the witness (item 27) found 0 of 21 scorings different.
- **Test builders:** `src/common/testing/scoring_builders.py` (`a_keyboard_scoring`, `a_consort_scoring`,
  `a_lines_scoring`) replace the retired builders in about forty test files; the pre-change oracle in
  `consort_hand_binding_test` is deleted (E008: the transient witness took its role).

### K2 Owners are parts
- **First:** the S2.4 byte-inert splits (`common/domain_owner_schedule.py`, `planner/owner_clock.py`), their own
  Q1 read.
- **Tests:** `device_schedule_owner_test`, `owner_schedule_same_tree_test`, `texture_plan_test`,
  `texture_trace_test`, the preset loader tests; the kept tools' tests (`tools/research/nvoice_plan_blocks_test.py`,
  `texture_grammar_test.py`, `nvoice_s2_clock_test.py`).
- **Deliverable:** `tools/research/nvoice_parts_ours.py` (the census ruler on our plans, through the plan mirror) and its
  every-part and mark REPORT over N2, to the stage log (Chaz and the operator; never Bob).
- **Coordination:** #0527 must have landed (or been dropped) first (design §10.5).

- **As built (2026-09-29):** the S2.4 splits (`common/domain_owner_schedule.py`, `planner/owner_clock.py`);
  `OwnerTurn.owner` a part index with `co_owner` and `mark`, `lead_by_bar()`; the owner laws over the
  preset's rotation of SELECTORS; the device, pedal, develop, spin, migration and solo owners by selector
  (`Formation.first_in_order` / `select`); `Scoring.formation` carries the formation; the gather's
  genre list became the preset key `pre_cadence_gather` (S95); `tools/research/nvoice_parts_ours.py` and its test.
  S58/A35 (`lead_part`) moved to K3. A new Q1 set, SD, composes the spun Forms on duo_2. Decisions: design
  §10.6 items 28-33.

### K3 Roles from the texture plan
- **Tests:** `texture_plan_test`, `solo_tacet_test`, `span_render_loop` tests, the mix resolve tests; the harvested
  S2.14 fixture (a texture whose runner differs from what `span_roles` would derive renders on the texture's); the
  five periodic machinery tests (the mix module they run).
- **Docs:** `prelude_voices.md` §2 (its §0.1 row); `render_mix.md` §4.1 (the lead source).
- **Carried from K2 (design §10.6 item 29):** S58/A35 -- the span's owner part (`lead_part`) replaces
  `FigurationSpec.lead_role` as the spans become parts, and `lead_role_of` (the K2 bridge) is deleted with it;
  `lead_voice` and `annotation/build_running.py` still wait for K9 (S85).
- **As built, K3a (2026-09-29):** K3 is cut in two halves, one Q1 read each (design S10.6 item 34). K3a: the
  dead code (A32, A33 and `anchor_bar`, S77, A15's carrier token, the dead RealizeRoles / LineRoles fields); A24's
  rename; `FigurationSpec.lead_part` in place of `lead_role` (None where no owner schedule is planned), the ISA
  spending parts with a foundation-aware pedal guard, `span_roles` ranking the part by its seat, the trace naming
  parts by `Formation.label_of`; the mix reading the owner schedule (`owner_timeline`, S80) and refusing A26's
  voice-0 default. Q1 identical (every set plus SD, performed), the chromatic probe identical. Decisions: design
  S10.6 items 34-40. **K3b next:** `SpanTexture` over parts, the render, events and lanes reading it (S2.14's
  guard and fixture); `texture_plan`'s runner-voice assert is unreachable since K3a and goes with it.
  `partner_side` (S13-S18, S76) moved to K5/K7.
- **As built, K3b (2026-09-29):** `Formation.principal_of` (S4.5 before the home windows); the texture keyed by
  part (`SeatRole.part`, `tacet_parts`, `sounding_secondaries`) and planned as the owner part plus the formation's
  principal; `span_frame.texture_roles` read by the render and the post-texture planner (the four pre-texture
  readers keep `span_roles` on `lead_part`); S2.14's render guard and fixture; A9's key per seated part; the
  binding types split to `common/domain_formation_binding.py` (M008). Witness over the plan mirror (82 plans),
  the Q1 compose and the chromatic probe: 0 firings. Q1 identical. Decisions: design S10.6 items 41-44. K3 is
  complete; K4 next.

### K4 Seat targets by part · K5 Pair policy by class · K6 Foundation and closes by part
- **K4 tests:** `figure_register_trajectory` tests, the preset loader (the `seat_targets` key refused for a part
  the formation lacks); the kept tools that imported `BASS_LED_SUPPORT_LIFT` (`census_nvoice_seats`,
  `plan_census_arch`), re-pointed to the preset's `principal_lift`.
- **K4 as built (2026-09-29):** `data/seat_targets/ear_approved_2v.yaml` (64 / 52 by owner selector, lift 12),
  named by the three spun presets (`seat_targets:`) and the chromatic probe; `span_frame.seat_target(seats, part,
  runner)`; the targets carried on the texture's seats (`SeatRole.target`) and handed to the figure trajectory;
  `SpanRoles` without targets; `fig_register_target`'s unreached fallback refused; the rank-keyed constants and
  `BASS_LED_SUPPORT_LIFT` deleted (the gait's 52 and 67 stay for K11). Witness 0 firings; Q1 identical. Decisions:
  design S10.6 items 45-51.
- **K5 split first:** `register_script_costs.py` (80) by S2.4's `DPSpan` and imitative-span moves, and
  `register_ledger_build.py` (69). **Tests:** `register_ledger_test`, `plan_invariants_register` tests,
  `spun_peer_test`, the families' side tests. `SpanRoles` retired, its tests removed with it.
- **K5 as built (2026-09-29):** `Formation.partner_side` (body order within a body; part order across bodies until
  K7), stamped on the texture (`SpanTexture.runner_above`); `SpanRoles` retired (readers take `texture_of` or
  `lead_part`); `figure_is_bass` split into `runner_is_foundation` / `figure_below`; order rows from `order_pairs()`;
  S35's shared-only gate DEFERRED to K7 (it would move SD). The S2.4 split was not needed (count-neutral). Witness 0
  firings; Q1 identical. Decisions: design S10.6 items 52-60.
- **K6 tests:** `root_pin` tests (master's `episode_root_pin_test` included), `final_seat_test`,
  `close_coverage_guarantee_test`, `cadence_retrieval_test`; the five periodic machinery tests.

- **K6 as built (2026-09-29):** `common/close_order.py` (one close order for the draw and the render); the
  loader requires the foundation last; the root pins, the close floor and the template close read the
  foundation and the first part; `plan_root_pins` deleted. Witness 0 firings; Q1 identical. Decisions: design
  S10.6 items 61-67.

### K7 Frame homes by part
- **Tests:** `register_frame_test` (the re-keyed artefacts, every value equal field by field), the rung-0 redraw
  kept (a fixture whose first draw fails feasibility composes from its sub-seed).
- **Docs:** `data/mined/_readme.md`; `register_authority_specs.md`'s rank-row schema; the re-keyed writer's header.

- **As built (2026-09-29):** the register artefacts keyed by row name (values unchanged; the first row carries the
  apex span and quantile fields); the frame draw by each part's declared `artefact_row` (salt = part index;
  clearance over `order_pairs()`); duo_2 / one_player_2 declare `artefact_row` homes (restating SD's draw since
  K2); the engine off `constants_rank`; the 3-row fields split to `register_rows_inner.py`; A22 moved to K8; the
  window work named T1's and S35's gate M4's (design S10.6 item 68). Witness: 6000 frame draws HEAD vs new
  identical; the artefacts value-equal field by field; Q1 identical. Decisions: design S10.6 items 68-76.

### K8 The S2 removal commit
- **Tests:** `register_frame_test`, the S0 census tools' tests that read the 3-rank artefact
  (`census_nvoice_seats_test`, `nvoice_finals_census_test`), each through the tools-side reader (design §9.1 S43).
  `R8_HAND_SPAN` stays in `constants_texture` until KB3 (no formation carries a hand span before it).
- **Docs:** `prelude_voices.md` §9 item 8 marked EXECUTED; §4.3 RegisterFrame; `harpsichord.yaml`'s reach header.

- **As built (2026-09-29):** the S2.2 rank machinery removed from the engine (the 3-row inner fields, phi, the
  rank floors, `RegisterFrame.inner` / A22); the 3-row artefact split mechanically, values unchanged, into the
  production rows and the staged `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` read by the tools-side
  `tools/research/register_frame_ranks_load.py`; `playability_inner_seat` became `body_reach(instrument, hand_span)`
  (`R8_HAND_SPAN` stays until KB3). Witness: 907 fields value-equal; 6000 frame draws and both censuses identical
  HEAD vs new; Q1 identical. Decisions: design S10.6 items 77-83.

### K9 Output by part
- **Tests:** the checker kinds' must-reject and must-pass fixtures (BWV 1039/2 bars 6-15 must pass); the
  `pair_default` callers' verdicts unchanged on their existing tests (`certify`, `certify_slice`,
  `episode_exchange`, `entry_planner`, `weave_gate`, the subject statement gate); `tools/bob_sheet_test.py`; the
  staff layout and stereo tests; the five periodic machinery tests.
- **Calibration first:** the new kinds on Bach through the census part map (design §5.4), before their tier (the two
  note-read kinds at K9d; the plan-versus-surface pair moved to T1, design §10.6 item 102).

- **K9a as built (2026-09-29):** the required `check_piece` pair input (`checker/pair_scope`: the formation's scope at the
  final gate, `PAIR_DEFAULT` for the scoring-free callers); the crossing order by body order; names and the legend from
  labels; the thematic lead from `lead_part`; staff homes by body order (`output/part_staff.py`); A27 deleted. Q1
  identical; witness 0. Decisions: design S10.6 items 84-96. **Next: K9b** (performance), **K9c** (new outputs).
- **K9b as built (2026-09-29):** stereo, the keyboard seat and the balance by `PartSpec.body` in formation order;
  the humaniser's melody a STYLE selector (`melody: first_in_order`) resolved on the formation by the caller; the
  default humanise profile from `_defaults.yaml`'s rows (`HUMANISATION_DEFAULT_STYLE`; with no consort an explicit
  "instrument/style" stays verbatim); the test builders name no instrument (M011 allow-list down to two, K10). Q1
  identical; witness 0. Decisions: design S10.6 items 97-101. **Next: K9c** (the `.formation` sidecar and
  `tools/bob_sheet.py`), **K9d** (`part_fusion`, `part_collision`, calibrated on Bach first).
- **K9c as built (2026-09-29):** the FORMATION line has one builder (`formation_line_of_binding`); the driver writes
  it as `<stem>.formation` beside every composed `.note`; the published bundle carries it; `tools/bob_sheet.py`
  assembles the multi-part blind read from it. Q1: one new `.formation` per piece and no other byte; every sidecar
  equals `print_formation_line.py` on its `.brief`. Decisions: design S10.6 items 103-106. **Next: K9d.**
- **K9d as built (2026-09-29):** `part_fusion` and `part_collision`, WARNINGS on distinct-body pairs, read on the census's
  slice clock by each part's top, their bounds from the formation, their thresholds in `data/formations/_pair_relations.yaml`
  (the census reads them there, echo byte-equal); the spec was reviewed adversarially before any code. Calibrated on
  Bach first (`tools/research/nvoice_part_kinds_calibration.py`): trio sonatas 1.01 / 1.14 and obbligato sonatas 0.93 / 1.31 per
  100 bars; the BWV 1039/2 hard check passes. Q1: exactly the three predicted CS pieces moved (`.trace` and logs only).
  Decisions: design S10.6 items 107-116. **K9 is complete. Next: K10.**

### K10 Imitative path by part, restated
- **K10 decided before building (design S10.6 items 117-131; site map `wf_9ae7d8ad-e67`, 4 mappers + a critic):**
  the owner-turn EMISSION, its causes, item 39's mix precedence, the report tool's imitative proof and the
  `assert_voice_coverage` fold MOVE TO T1 (no consumer before it; the fold would weaken a hard check); K10 keeps
  the ORDER conversions, the `lead:` block (`strategy` only, onto the unchanged `lead_strategy` field), the
  N-branches, the one companion / episode lead / follower (`common/imitative_parts.py`,
  `EpisodeSpec.follower_voice`), the episode crossing gates by formation, and M011's last two sites (the list
  empty). Five design rows were not faithful as written (S65-S68/A36 "within a body", S59-S63/A6
  "`order_pairs()`", S73 "home-group and order pairs", S71 "the part's own actuator band"): each is restated
  over part order across bodies, or the default binding's first row, and the within-body restriction joins M4.
  One declared PLAN-level difference: A7 at N=3 (the sinfonia's unread `exchange_at`).
- **K10 tests:** `entry_planner` tests, `plan_invariants_checks` tests (`assert_voice_coverage` unchanged), the
  `lead:` block's loader refusals, `brief_resolver` tests for the block.
- **K10 as built (2026-09-29):** `common/imitative_parts.py` (infra, A009: the episode planner is executor-layer) --
  `lead_cycle`, `companion`, `episode_lead`, `vertical_order`; `EpisodeSpec.follower_voice` (and `pair_other`),
  planned once and read by the register events, the episode render and the recover; the entry planner, the
  episode plan and render, the exordium and the compass overlap by part (ACROSS bodies: the within-body
  restriction is M4's); the episode crossing gates on `pair_scope.episode_scope`, built once per episode;
  `is_woven` and the arch gate on the complex's own line count (`GeneratedSubjectPair.line_count`,
  `WEAVE_LINE_COUNT`); the exordium's shared-body frame from the default binding (`shared_body_frame`, 53-84); the
  M011 allow-list EMPTY; the `lead:` block (`brief/brief_resolver_lead.py`: optional on every genre, validated
  whenever stated, a brief's `lead_strategy` overriding it, `lead_strategy` refused in a genre FILE by name); dead
  code deleted (`SEED_FORM_VARIES_VOICE_ORDER` and its salt, `other_outer`, `lead_for_gap`, `bodies_scope` and the
  `_check_voice_*` wrappers, `WOVEN_VOICE_COUNT`, the `_WEAVE_VOICE_FLOOR` duplicates, the `SUBJECT_MIDI_*` frame, the
  dead parameters). Spec reviewed adversarially before any code (`wf_0c2f531e-fe4`: 9 material findings stood,
  folded) and the built diff reviewed for what the byte gate cannot see (`wf_031d3aac-876`; its fixes applied).
  Master moved during the build (the Philharmonia cello landing, `0b52a7ca0`): the tree was patch-rebased and the
  gate re-taken on the new master. Witness: 39 sites, 0 firings over the Q1 compose, the plan mirror and the
  chromatic probe; Q1 1622 files identical (performed pass, exit lines identical) before and after the strip;
  the declared A7 plan-level difference did not occur; 171 targeted test files green. Decisions: design S10.6
  items 117-131. **K10 is complete. Next: K11** (the periodic Form by part: tests only).

### K11 The periodic Form by part, restated (the dances, shelved)
- **K11 decided before building (design S10.6 items 132-139; site map `wf_396dcec7-065`, 4 mappers + a critic):**
  one parts resolver, `gait/gait_parts.gait_parts(scoring) -> (melody, bass)`: the formation's first part and its
  foundation, each with its instrument and its seat from `data/seat_targets/gait_2v.yaml` (owner selectors
  `first_in_order: 67`, `foundation: 52`, `principal_lift: 0`), named by `gait.gait_parts.SEAT_TARGETS`, the
  resolver's module constant (its one reader); the gait and the drone read the resolver. `GAIT_MELODY_TARGET_MIDI`
  and `FIGURATION_LOWER_TARGET_MIDI` deleted (with the readerless `GAIT_MELODY_CORE_COUNT_RANGE`); their only other
  reader, `melody_skeleton`'s per-bar default, is REPLACED BY THE RULED ASSERT (every bar carries a register and a
  bass target; `planner_authority_specs.md` S17 item 5), with a must-reject fixture. A25 restated: the refusal
  stays unconditional (the gait's interval frame). Dead code deleted: A34's branches and their constants, the
  development frame and span, `_seam_bass_position` (A3's gait half discharged). The `FigurationSpec.lead_voice`
  FIELD moves to K12: the gait is not its last reader (`melody_skeleton` is). The `tools/allgenres.py` shelf hole
  fixed: it composed the shelved dances; it now skips and reports them.
- **Gate:** no dance is composed. The five machinery tests
  (`tests/{gait,periodic,render_outputs,tempo_term,assembly}_test.py`), the witness inside them (three of them,
  `gait`, `periodic` and `render_outputs`, execute K11 code): the `# K11-WITNESS` sites are
  `composition_model/periodic.render_model_body` (after its one `gait_parts` call: the bass part, the two seats,
  `pair_class == shared`), `render_gait` (the melody part == `spec.lead_voice`) and the bass search (the
  first-beat target); `gait_parts` carries none. `gait_parts`' own tests use a duo_2 consort and a formation built
  past the loader with `tests/formed_scoring.with_foundation` (keyboard_3_rh, the foundation moved to part 1),
  with its must-reject fixtures (no formation; the first part the foundation). The surface tests run the
  skeleton's new assert, its accept path and its must-reject. PLUS one Q1 read (all sets, performed pass) with
  the plan mirror and the chromatic probe beside it, predicted identical, because K11 edits
  `common/constants_figuration` and the `common.constants` facade, `melody_skeleton` (a module every compose
  imports) and a docstring in the closed `canon/canon_bass.py`.
- **K11 as built (2026-09-30):** as decided (items 132-139). Spec reviewed adversarially before any code
  (`wf_0e131042-813`: 17 material findings stood, folded -- the witnesses moved out of `gait_parts`, whose own tests
  would have tripped them; the skeleton's default became the ruled assert; the past-the-loader fixture built with
  `with_foundation`; the name grep word-bounded); built by three parallel writers on disjoint files and an
  integrator (`wf_195a06a0-729`); the built diff reviewed (`wf_f618c559-61a`: two doc sentences fixed). Master moved
  twice during the stage (`1f2bd51e9`, `de4eef35e`): the tree was patch-rebased each time and the baselines re-taken.
  Witness: 0 firings over the five machinery tests (62 passed: the 2 deleted seam checks) and the new tests. Q1 62
  items identical on `1f2bd51e9` (witnessed, and after the strip) and on `de4eef35e` (1636 files, exit lines
  identical); the plan mirror and the chromatic probe identical; pyflakes 0 new; the deleted-name grep empty;
  lawcheck clean; targeted tests green. `_emit_gait_bars` 16 -> 14 parameters. **K11 is complete. Next: W** (the
  weave by part).

### W The weave by part, restated (the sinfonia; the woven path)
- **W decided before building (design S10.6 items 140-147; site map read inline, no agent, under his 2026-09-30
  ruling "parallelise means parallelise cpu"):** the owner-turn half of the W row (station leads emitting owner
  turns; the stretto's parts read from the schedule) MOVES TO T1 -- the woven plan has no owner schedule before
  T1 (item 117), and reading the planned stretto lead would move published 010, whose bar-20 stretto is planned on
  part 1 but has always sounded on the foundation and the first part over part 1's dwell (reported to him). What W
  keeps: ONE parts resolver, `weave/weave_parts.py` (`WeaveParts(order, first, foundation)`, `weave_parts(scoring)`
  over `imitative_parts.vertical_order`), carried as the REQUIRED `WeaveComplex.parts`; the stretto's parts by
  function in one rule for the station and the probe (superseded at the station by `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S25, the plan's lead;
  `weave_stretto.stretto_parts`: the foundation leads, the
  first part follows, the part between them dwells); every side (`support_side`, the march's pair, the stretto's
  upper subject), the episode table's two seats, the support rotation's tessitura roles
  (`weave_parts.TESSITURA_ROLES`) and the rest pass's targets by the parts' vertical order; the test-only
  `place_stack` deleted (S75); the arch gate routed through `weave_register.register_dicts` (§3.4's K1 promise, never
  built); the episode-model memo keyed on the seats it reads (a latent #0379-class defect, fixed). The gather seats
  (S48) and the home group (S74) are T1's: no woven formation draws homes or groups before it. Not converted: the
  reads of `range(n)` as the SET of parts (the orbit's permutations, the displacement table's voice loop, the band-clear),
  `weave_plan.compose_example_a`'s authored roles and `weave_measure_roles`; and one kept REGISTER read, the home order (part i holds
  line i, the orientation the level, repair and displacement tables certify), identical while the order is part order,
  T1's (item 142).
- **Gate:** the `# W-WITNESS` sites (each conditional on the dense parts, so the new tests with a past-the-resolver
  `WeaveParts` run beside them; unconditional at the seam, `weave_register.complex_from_scoring`, and at the arch
  gate): the station's and the probe's stretto parts, `stretto_notes`' upper subject and dwell-between assert, the
  episode table's two seats, `support_side`, the march's weaving pair, the support rotation's parts and the rest
  pass's targets; `weave_parts` and `stretto_parts` carry none (K11's lesson). The witnessed smoke: the weave's
  tests (`tests/weave_*_test.py`, `tests/weaver_search_test.py`, `tests/driver_weave_test.py`,
  `tests/subject_source_register_admits_test.py`); `weave_parts`' own
  tests (trio_3 and obbligato_1 consorts; `formed_scoring.with_foundation`; must-reject: no formation,
  `with_bodies_reversed`, a complex whose parts are not its voices); the pure site rules (`stretto_parts`,
  `support_side`, the rest pass's targets, the march's pair) on a `WeaveParts` ordered bottom part first. PLUS one
  Q1 read (all sets, performed pass; X's sinfonia, 010 and the two CS sinfonias are the woven pieces) with the plan
  mirror and the chromatic probe beside it, predicted identical. Working notes: `output/nvoice_parts/w/`
  (`prediction.md`, `spec.md`).
- **W as built (2026-09-30):** as decided (items 140-147), with his two rulings mid-stage (items 148-149: the
  WS stage for 010's stretto mix; more agents in this lane). Site map read inline; ONE spec reviewer
  (`wf_e5e2df9a-531`: 3 material -- two witnesses compared a tuple with a list and would have refused every woven
  compose, `transposed` left imported, the T1 row lacking W's handoff -- and 8 minor, all folded into spec v2);
  built by three parallel code writers and a docs writer on disjoint files (`wf_e4ec112e-7e2`); the built diff
  reviewed (`wf_8ebccad2-29c`: 3 material -- the kept home order undeclared, the wiring spec's invariant
  contradicting its own correction, four converted sites untested on an out-of-order `WeaveParts` -- and 11 minor,
  all folded by two writers, `wf_51e55004-900`, and the session: `tests/weave_site_parts_test.py` proves each site
  reads the order; `weave_line.transposed`, left with no caller by `place_stack`'s deletion, deleted too). Master
  moved once before the build (`5951f3389`, no Q1 file moved); baselines on `18a3f9824`. Witness: 12 lines at 10
  sites, 0 firings over 18 weave test files (170 passed) and the Q1 compose. Q1 1633 identical + 3 files differing
  only by the checkout path inside 007's pre-existing refusal (exit lines identical), then 1636 of 1636 identical
  after the strip and again after the review's fixes; the published reads unchanged (010 IDENTICAL); the plan
  mirror and the chromatic probe identical; pyflakes 0 new; the deleted-name grep empty; M008 within caps
  (`weave_place` 80 -> 71); lawcheck `--new-only` clean; targeted tests 40 files, 550 passed. Master moved again before the commit (`84b1672fe`, the entry seam, no shared file): the tree was patch-rebased and the before/after Q1 re-taken side by side there (1633 identical + the same 3 path-only files; mirror, probe and published reads identical; targeted tests 550 passed). **W is complete.
  Next: WS** (010's stretto mix), then K12.

### WS The stretto's sounding parts in the mix (his ruling 2026-09-30: "Fix mix after W")
- **Why:** published 010's bar-20 stretto sounds on the bassoon (lead) and the flute (answer) over the bass
  recorder's one held note, but its plan names the bass recorder as the entry's lead, and the mix reads the plan
  (`lead_timeline`, `entry_lead_intervals`): the recorder stays forward and the two parts stating the subject are
  ducked (design S10.6 items 140, 148).
- **What:** designed at WS's start. The weave decides at placement whether a planned stretto deploys (on
  `weave_stretto.stretto_parts`) or substitutes a statement (on the planned lead; since his R1, 2026-10-05: a device station yields its device or nothing, plan_fidelity_spec.md S22,
  it refuses the subject instead), so the plan alone cannot name the
  sounding parts; the mix must read what the weave realised. Notes unchanged.
- **Decided (design S10.6 items 150-153):** the search records each deployed stretto (`DeployedStretto` in `weave/weave_deployed.py`,
  returned in a `WovenBody`); the driver writes it onto the planned entry as `EntrySpec.sounding_parts` (lead, follower), read
  only by the mix (the phrase leader and both parts exempt from the duck); one `L2w Stretto` trace line each;
  `weaver_search` split first for M008. The duetto/invention stretto duck is put to him, not changed.
- **Gate:** Q1 all sets, performed pass: every `.note` identical; the DECLARED moves are the four woven pieces'
  `.trace` (one `L2w Stretto` line each) and the `.human.mid` of 010, X's sinfonia and CS `recorder_trio` (every
  deployed woven stretto ducked its answering part; CS `flute_harpsichord`'s flute never ducks, so its mix stays). Bob cannot read a mix: the render goes to him in the audition folder (asynchronous
  veto). Republishing 010 is his call.
- **WS as built (2026-09-30, under his /goal):** as decided (items 150-153). Spec reviewed first
  (`wf_a8d654aa-861`: `common/domain_plan.py` sits at M008's 80, so `EntrySpec` takes the field only and its shape
  is asserted in the mix's reader; the declared moves reconciled across the records; the stretto coordinate carries
  its parts; `_try` tested on backtracking; the module named `weave_deployed`); built by three parallel writers
  (`wf_3bc5f05b-c79`); the built diff reviewed (`wf_951aacb5-f31`). Master moved twice (`53e05f81f`, the WTC-II-keys
  canonical swap with every N-voice artefact re-stamped; `97ee94c72`, docs): patch-rebased, baseline composed at
  `53e05f81f`. Q1: exactly the declared files moved (3 `.human.mid`, 4 `.trace` by one line each); every `.note` and
  `.mid` identical; mirror and probe identical; 23 weave/mix/driver test files 249 passed, targeted 54 files 746
  passed; M008 within caps (`weaver_search` 79 -> 65). His ear APPROVED the render (2026-09-30, "WS_010_stretto_mix approved"); republishing 010 stays his call. The render of 010 at `d:\downloads\serenda\WS_010_stretto_mix\`.
  Pre-existing drift fixed: `grammar.md`'s non-empty entries rule, `EntrySpec.delay`'s unit (whole notes). **WS is
  complete. Next: K12.**

### K12 Close-out
- **K12 decided (design S10.6 items 154-161; site map `wf_6fdbcdee-757`, 3 mappers + a critic; his ruling on the
  surface package, asked in chat 2026-09-30: "Keep it, convert"):** the surface package STAYS (#0372 and the todo
  trigger stand), `melody_skeleton`'s two rank reads convert to the formation; the rank API's FOUR periodic-path reads
  and nine more importers convert (the template close by `spec.octaves`' insertion order, the mix carrier by the
  threaded formation), `PairScope.names` keeps its rank WORDS; `FigurationSpec.lead_voice`, `Scoring.preferences` and
  the `instrumentation:` key path (its readers first, on `FormationBinding.single_line_stems`) deleted; `_DEFAULT_RANGE`
  from the default binding; the swap test MOVED TO T1 (item 162, his ruling; the muddy-bass floor is an instrument
  range, T1's note-move). Cut in two: K12a (conversions, witnessed, every byte identical) and
  K12b (deletions, the declared `.brief` lines only).
- **Tests (restated by items 154-162):** each conversion's own tests with its must-rejects, the falsifiers K12a's
  witnesses could not share written after the strip (spec B5); NO swap test (item 162: T1's); the dormant surface
  package STAYS, so no `surface: null` line moves; the prediction DECLARES K12b's only `.brief` diff (the 83
  consort-less `.brief`s lose `instrumentation: null`). Spec `output\nvoice_parts\k12\spec.md` v2 (section V first).
- **K12a as built (2026-09-30).** Five parallel writers on spec 0.8's lanes (a-e), then the session: 36 tagged lines
  (20 witnesses at the A12 table's sites, their witness-only imports, `_DEFAULT_RANGE`), 0 firings over the
  witnessed smoke (203 test files, 0 failed), the plan mirror (82 plans, identical) and the chromatic probe (32
  files, identical); Q1 all sets performed: 1633 files identical + 007's 3 path-only logs, witnessed AND after the
  strip; pyflakes 0 new, lawcheck clean, M008 within the caps (`_select_row` 30 -> 22 via `_consort_pool`,
  `cadence_render_pipeline` 80 net 0, `spun_gesture` 75 net 0), `validate` OK; one built-diff reviewer: nothing
  material, four doc drifts folded. Beyond the spec, all byte-inert: the doc lines describing K12a's conversions
  moved from B8 into K12a's commit (render_mix, compose_pipeline, cadence_renderer, playability, piece_checker,
  consort_hand_binding, canon_engine_specs, brief_resolver, prelude_voices' `voice_full`, annotation, the guide's
  source `digests.json` regenerated, the default binding's reader lists); `staff_home_planned`'s refusal says "a rank
  order"; `canon_compass`'s and the pool test's expected stems read from the consort data. The first witnessed Q1
  was starved of memory by other sessions (23 MemoryErrors, one compose hung 70 minutes) and discarded; the gate
  runs were re-taken at `--budget 10`, and `tools/q1_guard.py` (its own commit) now kills a hung item and refuses a
  starved run. Master then moved to `81c25ea7b` (the countersubject close, no shared file): re-proved there, a fresh
  baseline in the main checkout against the fast-forwarded worktree -- Q1 1633 identical + 007's 3 path-only logs,
  the plan mirror and the chromatic probe identical, the targeted tests green.
- **K12b as built (2026-09-30).** Lanes f (B1 `FigurationSpec.lead_voice`, 12 src writers, 32 test sites; the closed
  canons' licensed lines only; it also took B3's edits in the three shared files), g (B2, the `instrumentation:`
  group atomic: `InstrumentResolution.instrumentation`, `_instrument_is_keyboard`, `_refuse_instrumentation`,
  `ResolvedBrief.instrumentation`, `brief_dump`'s pop and `driver_resolve`'s assert gone; the key a retired knob in
  `_RETIRED_KNOBS`, refused even null; `suite_composer` refuses any mapping key but `consort` and `movements`), h (B3
  `Scoring.preferences`, and the Tier-1 `Scoring` BNF) and k (B8 docs) in parallel, then i (B4: `common/voice_layout.py`
  and its test deleted LAST; B5: the SK, RK3, RK5 and N1 falsifiers). NO swap test (item 162). Gate: the
  `lead_voice` and `preferences` AST scans at 0 sites (every remaining `.lead_voice` read an EntrySpec, EpisodeSpec
  or SurfaceFrame); the deleted-name grep leaves only the exempt `nvoice_finals_census.py:278`; 276 targeted test
  files green; the plan mirror and the chromatic probe identical; pyflakes 0 new, lawcheck clean, M008 held or shrank;
  Q1 (run by him, 2026-09-30) against K12a: 1550 identical, exactly the 83 declared `.brief` files each lose only
  `instrumentation: null`, 007's 3 path-only logs. One built-diff reviewer: nothing material; seven minor folded
  (the retired-knob message now says V.9's fix, never publish.cmd; the M011 texts point the swap test at T1;
  definitions.md, `brief_dump`, `mix/consort.py`, `suites.yaml` wording). Beyond the spec: `instrument.md` marked
  SUPERSEDED (it specified modules that never existed); the runbook's heredoc recipe made a script file.
  Reported to him: duo_2 and one_player_2 are non-keyboard formations on keyboard `artefact_row` homes (D018 debt,
  T1's swap test decides); a pre-K12 consort-less `.brief`, published 003's included, is refused as DIRECT input
  (the retired key), and every published piece stays recomposable through `publish_folder`'s projection.
  **K12 is complete.**
- **From K11 (design S10.6 items 132, 138; restated by items 154-156: `melody_skeleton` is CONVERTED at K12a and
  kept, so the field goes at K12b with no reader left, not "with register/melody_skeleton"):** the `FigurationSpec.lead_voice` FIELD and all its literals are
  deleted here with `register/melody_skeleton` (its last reader, in the surface package): every writer is edited
  (`figuration_span_plan`, `prelude_arch`, `device_schedule_device_isa`, `solo_line_walk_grid`,
  `chromatic/panel_render`, `dto_builders`, the closed canons' `canon_spans` / `canon_engine_model`, and about 38
  test literals in 22 files), byte-inert by analysis and proved by K12's all-sets Q1 (a CN move a hard stop)
  and the chromatic probe. The rank-API deletion also converts the three shared rank reads K11 leaves on the
  periodic path (`cadence/cadence_render_pipeline.py`'s template-close layout, `annotation/build_header.py`'s
  score lines, `checker/pair_scope.PairScope.names` on the scoring-free path): K12's grep, not K11, proves none
  is left.

### WS2 The imitative stretto's sounding parts in the mix (his ruling 2026-09-30, design S10.6 item 163)
- **Why:** on the block path (duetto, invention) a stretto's answering part -- its companion, the second key of
  `EntrySpec.octaves` -- is ducked, because the exemption reads only the planned `lead_voice` (measured at WS, item
  151). Give it WS's treatment: the entry names both sounding parts.
- **Decided (design S10.6 items 164-168; his two answers at WS2's start, 2026-09-30: "Whole answer, all paths",
  "Yes, both strettos"):** `driver._render_body_stages` returns the block plan through
  `entry_renderer.rendered_strettos` (each `stretto` / `mirror_stretto` entry's `sounding_parts = (lead, companion)`,
  read through `common.imitative_parts.entry_parts`, the one seating rule the renderer and the checker's attests read) -- where the body is realised, beside WS's `sounded_strettos`,
  never in the planner (which plans woven pieces too). The exemption spans each entry's SOUNDING window, one
  statement in `common/entry_window.entry_window` read by the renderer, the checker's span grid and the mix, on both
  paths: every Q1 stretto's answer runs past its claimed bars (half the answer in the Q1 duetti), and the old
  window stepped it down mid-statement (010's flute already did). No trace line.
- **Gate:** Q1 all sets, performed pass (run by him): exactly the 13 `.human.mid` of item 166 differ, each on its
  answering part's channel inside its entry's window -- the ride, and the role's velocity and played length
  (published 004, 005, 010; X's duetto and sinfonia; CS `clavichord`, `florence`, `flute_cello`, `organ`,
  `piano`, `recorder_duo`, `violin_isolation`, `recorder_trio`); every other byte identical; the plan mirror and the
  chromatic probe identical. The spec review (`wf_69e7ad4e-89c`) corrected the first draft's 11 files in CC7
  alone: the role sets velocity and length too. The keyboard CONSORTS duck (the prompt said they did not): 004
  and 005 move. Bob cannot read a mix: the renders of CS `flute_cello`'s duetto and of 010 go to him, B alone.
  Republishing is his call (010 stays unpublished).
- **WS2 as built (2026-09-30, session b1108bf7).** Design first: measured every Q1 stretto's overhang (the answer
  runs past its claimed bar; half the answer in the Q1 duetti) and the keyboard consorts' ride, then asked him two
  questions (window, mirror stretto). The code by the session; the tests and the docs by two parallel writers
  (`wf_f485e460-5f0`); the stale remainder of `entry_renderer.md` restated by a third (`wf_0025a0f5-bb9`). The spec
  review (`wf_69e7ad4e-89c`) reproduced every Q1 consort item and simulated the mix: its one material finding (13
  files moving in the role, not 11 in CC7) and its minors folded (`entry_parts` into `common.imitative_parts`, the
  attests reading it; M008 counts; the gate's held-value comparison). Gate: targeted tests 74 files, 0 failed (a
  first 16-process run lost 9 processes silently under other sessions' load; re-run at 8, all green; the attest's
  must-reject now matches the shared message); lawcheck, pyflakes-vs-HEAD and `validate` clean; M008 within the
  caps (`driver_spans` 79, `device_attest_recover` 79, `domain_plan` 80 by comments); the plan mirror and the
  chromatic probe identical. Q1 (his, `D:\q1\ws2` against `D:\q1\k12b`): exactly the 13 declared `.human.mid`,
  1623 files identical, every differing event on its declared channel inside its window (the gate script); the
  published `.note`s identical. Renders to `d:\downloads\serenda\WS2_duetto_flute_cello_stretto_mix\` and
  `WS2_010_stretto_mix\`. Beyond the spec: `domain.md`'s treatment count and delay invariant (stale since
  2026-09-15), the renderer's `tie_suspensions` comment (it repeated a claim the function's docstring refutes).
  One built-diff reviewer (`wf_54b39ebb-f43`): nothing material; its minors folded (the window's start read from
  `entry_window` in `entry_attest._entry_lines` and the exordium's `entry_starts` too; wording; the new tests on
  `dto_builders.a_plan`; the seating message names its fix). **WS2 is complete. Next: M1.**

### K12c The checker holds no instrument (a K12a defect; his answer 2026-09-30: "Checker has no default")
- **Why:** K12a (item 159) read PAIR_DEFAULT's range in the checker through `driver_capability.part_instrument`, which
  put an instrument builder in the DCP subject sweep's import closure; `tests/sweep_no_instrument_test.py` (the
  guard of `counterpoint_solver_legal_set.md` sec 20, 2026-09-17) went red on master and K12's targeted selection
  missed it. Reported by the subject-quality session (2026-09-30). The sweep never READ the range (its checks pass
  explicit unbounded ranges): no subject was ever sized by an instrument.
- **Built (item 159 restated), in its own worktree `serenda-wt\checker-default` (M1 runs in `nvoice-parts`):**
  `PairScope.default_range` deleted, `range_of` refuses a voice its caller leaves unbounded; the compass moves to
  `driver_capability.default_voice_ranges(notes)`, read by the corpus proof, four tools (`bach_finals_gates`,
  `check_piece_cli`, `nvoice_checker_calibration`, `probe_retrieved_chromatic`) and the tests (19 checker partials
  through `tests/scoring_free_faults.py`, which keeps a caller's own pair input and ranges); the exchange lift and
  `certify_slice.slice_faults` (register-abstract: fixed anchor octaves) bound their voices by `FULL_MIDI_RANGE`
  (`slice_faults` / `is_clean` lose a `voice_ranges` parameter no production caller passed); every other engine
  caller already bounded every voice. Beyond the stage: `driver_capability`'s two pre-existing pyflakes findings.
- **Gate:** the guard green; targeted 124 files, 0 failed; lawcheck, pyflakes-vs-HEAD, M008 and `validate` clean; the
  plan mirror and the chromatic probe identical; Q1 (his, `D:\q1\k12c` against `D:\q1\ws2`): 1633 files
  identical, 007's 3 refusal logs differing only by the checkout path, as predicted; the published `.note`s
  identical. **K12c is complete.**

### M1 Figure memory (ruled note-move; designed in `figure_memory.md`, critiqued twice; landed as M1-S, without the carry, item 197)
- **Design:** `docs/Tier3_Design/figure_memory.md` (FM), decisions design S10.6 items 169-196, FM Appendix A. The
  design commit carries FM, this card, the design's M1/M1h/M1p rows and items, and two drift fixes that describe
  today's behaviour (`vocabulary.md`'s snap and weave exceptions; `planner_authority_rejected.md`'s pedal
  `low_seat` exception).
- **M1.0 -- Bach, measured and committed** (FM S2.1; its own commit, no `src/` change, no compose):
  `tools/research/mine_figure_memory.py` (+ one module per item, `# lawcheck: M008` analysis marker) and
  `data/mined/nvoice/figure_memory/` (`preregistration.yaml` first, one artefact per item, `provenance.json`
  last); the `m1_pilot` population added to `data/selection/populations.yaml`. Items F1-F8. Gate: the tool's
  must-reject tests, lawcheck, M008 measured, `validate.py`; F1 reproduces the pilot's 11 rows and F4 the archive's
  weak-attack report exactly (else a stop). Only then may M1.2 delete `serenda-wt\_archive\beat-parallels\`.
- **M1.1 -- the planners and the dark reporter, NEVER committed** (FM S3-S7): fill 1 (`planner/spun_runner_plan.py`
  with LINE and CHORALE), the door (`common/domain_line_plan.py`, `planner/spun_line_door.py`), fill 2
  (`planner/spun_lines.py`), the kernel (`planner/line_kernel.py`, `line_kernel_solve.py`), the per-onset family
  factoring, and `tools/research/figure_memory_report.py`. The old render path stays beside them until M1.2. In order:
  the 55 baseline compose times (FM R23); (a) equals `D:\q1\k12c`; (a0) reproduces every spun window; (a'1)-(a'3)
  one declared change each; the forward pass on the deepest histories; (b0) equals (a0) on every praeludium; (b)
  with its registered predictions and stops written to `output/nvoice_parts/m1/prediction.md` first; (b') equals
  (b); (c). Any miss, surprise or stop ends the attempt (FM S11).
- **M1.2 -- the ruled move, the stage's one commit** (FM S6, S8): the render conversion and every deletion; his Q1
  read (the command in FM S8.2); the diff and `published`; the plan mirror (its new `lines` line) and the chromatic
  probe; targeted tests; lawcheck with M008 on the M1.2 tree; `validate.py`; E010; Bob, 13 pieces and 28 reads
  (FM S8.5); Chaz by the layers; his re-audition (§1.4 step 6); log; commit; ff.
- **M1.1 and M1.2 as built** (`output/nvoice_parts/STATUS.md`; FM status line, S3.5 module map, S6 "As built", S7.6
  "As built"): M1.1 ran in three waves behind a layer switch (`common/m1_switch.py`, scaffolding). Wave A
  (`wf_cfac6fed-b3a`) built the types, the door, the presets and the kernel, and factored the families IN PLACE
  over their per-onset functions, byte-inert (112 of 112), instead of keeping the old loops beside them. Wave B
  (`wf_8af66a21-6aa`) built both fills, echo, the trace and the mirror: (a0) reproduced every spun `.note`.
  Wave C (`wf_6c94e6ab-16b`) built the reporter and walked the layers to (c). Decided on its measurements: A.0 R31
  and R32 (the carry's, M1c's now) and R33/R33b (L judges the sounding surface; departures spelling-neutral). M1.2's
  first tree (attempt 1) deleted the switch with layer (c)'s features always on; Bob REFUSED its carried statement
  (FM S12.1), and his answer "Land without the carry" (design item 197) made the commit **M1-S**.
- **M1-S, the commit** (FM header, S0, S6 "As built", S8; `output/nvoice_parts/m1/m1s/spec.md`): every feature of
  layer (c) but the carry -- exactly the reporter's side layer a3l. Fill 1 plans TODAY's figure (the rotation, or
  the voice-led entry planned inside fill 1 by `planner/spun_runner_entry.py` over `planner/figure_entry_plan.py`),
  its notes built by `realizer/spun_bar.py` (restored whole) through `planner/spun_runner_geometry.py`; the preset
  key `figure_entry` stands, `handoffs` is parsed by `planner/texture_preset_handoffs.py`. LINE, CHORALE and their
  solver, the keys `figure_carry` / `opening_members` and `RunnerPlan.carry` are deleted from the tree and kept in
  `refs/snapshots/m1-carry-attempt1` (`7ce224cc`). Proof: the 57 spun composes byte-identical (`.note`, `.mid`) to
  a3l (`m1/m1_1/r33b_a3l`), `.trace` identical after the deleted `LINE` word; the non-spun composes identical to the
  base. Moves 8 of 55 spun `.note` against the base: D_7 (A1's planned seat), F_1007, Bb_1010, F_1014, F_1015,
  Eb_1016, C_1018, Bb_1021 (L's cures). Gate (FM S8.7, as run): E010 on every moved piece; Bob on the 8 beside their
  BEFORE, blind, same prompt (16 reads); Chaz; targeted tests; lawcheck with M008 measured directly; `validate.py`;
  rebase onto master; Q1 run by the session under his /goal delegation (item 199); the diff; log; commit; ff.
- **The lane after M1** (item 197): M1h -> M2 -> M1w -> M1c -> M1p, then M3.
- **M1h -- the held support's quality want** (item 188), its own stage right after M1: its prediction is made at its
  start from the plan mirror; its own Q1 read (BEFORE = M1's AFTER); Bob beside M1's pieces; commit.
- **M1h as built** (2026-10-01; FM S8.6; design and probes `output/nvoice_parts/m1h/`): one commit off M1-S. The
  held support wants the window's quality tones its planned figure does not sound and shrinks the want as it states
  them -- the peer's and the suspension's rule. `spun_request.unstated_quality` is the formula's one home (the peer
  and the suspension read it, byte-identical); the held support threads its own `spun_support.SupportState`
  (`support_start` / `support_advance`; `support_ordered` reads its want), `HeldState` stays the leaping bass's and
  the suspension's; the gesture adapter in `planner/spun_line_families.py` begins and steps on it; `_held_prefix`,
  the leaping bass and L unchanged. Predicted byte-inert from the plan mirror (30 held-support windows on Q1, the
  want empty in all 30; beyond Q1, 1,095 plans, 2 non-empty wants, 0 moves), so it lands as a byte-inert unification
  and Bob has nothing to hear. Gate: targeted tests (`tests/spun_support_want_test.py` new, its must-rejects planted
  and refused; `spun_line_families_test` extended), lawcheck with M008 measured directly, `validate.py`, one
  confirming compose (`prelude_Bb_8`), Q1 run by the session under item 199 (result in FM S8.6), Chaz on the diff,
  log, commit, ff. **Ran:** all 57 spun composes byte-identical to M1-S; Q1 2303 files identical; mirror identical;
  246 targeted tests green.
- **M2** follows M1h (item 198: "Forbid (09-28 stands)"); its card is below.
- **M2 as built** (2026-10-01, uncommitted until its gate; design, folds and probes `output/nvoice_parts/m2/`): the
  predicate `device_schedule_contract.admits_migration`; the break plan's keep step drops a drawn migration under a
  contract that admits none and keeps it, with every unbuilt kind, on `BreakPlan.dropped` (pool and member draw
  untouched); one formatter `break_plan.dropped_clause` on the BREAK node and the `L2b` line; the owner schedule's
  guard; the D.trade header's contract-read gloss (`device_gloss`); `device_schedule_tree.piece_tiling` (the tree's
  tiling, read by the real-plan ban check). The prediction re-taken at M2's start on `be684e121` was identical, and
  holds on the built tree at plan level (Q1, organ and harpsichord 1-90; `build/scratch/built_compare.out`). Gate:
  the design's S9 (items 200-203).
- **M1w -- the second voice's weak-beat choices** (item 197, his option (a); beyond item 190), its own stage after
  M2: DESIGN-FIRST -- designed and critiqued at its start from Bob's refusal of attempt 1 and FM S12's analysis (L's
  weak row, A.0 R37); fill 2 only, the runner untouched; its own Q1 read (BEFORE = M2's AFTER); Bob beside the
  BEFORE; commit.
- **M1w as built** (2026-10-01, branch `s/m1w`, uncommitted until its gate; design of record
  `output/nvoice_parts/m1w/design_c3.md` over `design_c.md` S2-S5, critique 2's probes folded in its S17). LIVE:
  the dialogue peer (the arches, the preludes, B_006) SOLVED once per span before G walks it
  (`planner/spun_line_{ahead,facts,runner,memo,tiers,gates,moves,solve_types,skeleton,problem,chain,peer,bass}.py`;
  FM S4.2 "M1w"); L's per-row prefixes and its `licence` / `apex_leap` units (`planner/line_kernel_part_units.py`;
  FM S4.3 items 13-14); the peer's rates keyed by the figure currency (`peer_rhythm_source.stamp_peer_grammar`,
  `PeerRhythmTable.currency_profile`); no second-voice onset over a breath's approach finer than the approach
  (`realizer/spun_approach_grid.py`). BUILT, NOT ENABLED: the praeludium's drawn bass
  (`tools/mine_leapbass_bar_rhythm.py` -> `data/mined/_corpus/leapbass_bar_rhythm.yaml`,
  `planner/leapbass_{table,rhythm}.py`, `common/domain_leapbass.py`, `planner/spun_line_bass.py`,
  `spun_leapbass.drawn_{onsets,onset,move}`, salts 743 and 751). Bob refused both blind preview reads (D_7, G_4,
  2026-10-01: a bar-by-bar patchwork of three models' rhythms; contours re-fitted into see-saws), so under the
  pre-registered separability rule `device_schedule_stamps` does not stamp it and EVERY praeludium keeps BWV 850's
  every-beat bass; it stays in the tree, tested, for its own redesign (one model per span with its consecutive
  bars; a population and fit that cannot turn octaves into see-saws). *(That redesign, design C, went live
  2026-10-02 (design §10.2's M1w row); the drawn bass and its `leapbass_*` modules and data were deleted with the
  praeludium genre 2026-11-25, `d762c8905`.)* Gate: `design_c3.md` S14 on BR.1's AFTER (BEFORE = BR.1's AFTER; Bob spot-checks 8 risk pieces + 2 Bach
  calibration reads; the praeludium's bass separable).
- **M1c -- figure memory, the carried statement** (item 197), its own stage after M1w. **LANDED 2026-10-02 as LINE
  only** (FM S3.0): LINE on the prelude and the praeludium, a0 deleted, the breath pins read b0; CHORALE built with
  his widened licence and REFUSED by Bob on the arch (FM A.0 R41, R42), the arch on `rotation`. Its design: LINE /
  CHORALE on top of M1w's
  second voice, re-designed at its start from FM S3.1-S3.3 (its design record), S12's analysis and the preserved
  attempt `refs/snapshots/m1-carry-attempt1` (`7ce224cc`); critiqued before build; the reporter's carry layers
  re-run on M1w's AFTER; gated like M1 (FM S8), with his re-audition (ruling item 3).
- **M1p -- the one-statement preludes read as a shape** (item 191, his D1). **CLOSED 2026-10-06 at its design stop
  (his ruling, "Stop M1p"; FM S3.6):** his arch answer (i) kept the arch on `rotation`; his route, LINE + a perfect
  fifth, was critiqued before any build -- a literal cell opened on the fifth outlines the chord a fifth higher
  (the dominant over the tonic; the upper part drops the third in an estimated 32 of 49 fifth bars), and CHORALE
  has no freedom on a one-statement window. Nothing built; CHORALE DELETED.

### BR Breath pauses for the spun genres (his note, design §10.6 item 205; his rulings R-1..R-8, items 206-213)
- **Its own stage after M2, before M1w's build** (item 205: "Breath pauses first"). Designed in
  `output/nvoice_parts/br/design.md` (revision 3, critiqued twice), its registered prediction `prediction.json` /
  `prediction.md` beside it, its reference simulation `scratch/br_sim4.py`; the design's "## Build card" is the
  stage's card in full. Two commits, BR.0 before any note moves. E011 does not bind (listener-named).
- **BR.0 -- the placement, printed** (every `.note` byte-identical): the constants (`common/constants_breath.py`,
  re-exported by `common.constants`), the event (`common/domain_breath.py`: `BreathSite`, `PhraseBreath`) and the
  plan's record (`common/domain_breath_plan.py`), the one clock (`theory/tempo_seconds.py`, L028's second
  sanctioned crossing, item 214) and the felt beat (`theory.tempo_notation.felt_beat_length`); the phrase ends, the
  suitability and tier, the geometry, the walk and the `L2br` lines (`planner/phrase_breath_{ends,suit,geometry,plan,
  trace}.py`); the plan call just before fill 1 in `device_schedule_stamps.stamp_spans` (the body's phrases, the
  blocks and the tracer passed in; the breath plan returned beside the spans) and in `prelude_arch.build_spans`; the
  plan carried on `PlanSpans.breath_plan` -> `FormalPlan.breath_plan`; the device tree's plan line and BREATH nodes
  (`device_schedule/device_schedule_plan_tree_breath.py`). Gate: the targeted tests with their must-rejects;
  `validate.py`; lawcheck with M008 measured directly; Q1 AFTER against `D:\q1\br_before` -- every file identical
  but the spun `.trace`s, which gain only the `L2br` lines and BREATH nodes -- and D/23 on organ; **the proof**,
  `output/nvoice_parts/br/gate/br0_placement.py`, every `L2br` line parsed against `prediction.json` exactly per
  compose (the breaths: bar, tier, landing beat, kinds, seconds, preferred-over bar; every phrase end: bar, kinds,
  chord, suitable, tier, why, seconds). No Bob, Chaz or render (no note moves).
- **BR.0 as built** (2026-10-01; item 216): the placement re-taken from the built tree's plan mirror on all 58 jobs
  (`output/nvoice_parts/br/build0/`): 56 exact, the 2 predicted refusals refused at their predicted stage (the one
  that plans, `prelude_C_1_violin_cello`, exact against `scratch/raw4`). Beyond the card, each recorded in item 216:
  the plan's record and its carrier (tree mode drops the flat lines), the trace module, `PhraseBreath` as an
  extension of `BreathSite`, the approach rhythms deferred to BR.1, the device tree's close node split out (M008),
  and the two close names promoted to `common.constants_phrase_grammar` (L017).
- **BR.1 -- the notes**: as the design's Build card (fill 1 builds the breath windows at source, fill 2 lands with
  them, `assert_breathed`, the breath report); D017's sentence; Bob (14 reads, the arch separable), Chaz, the renders.
- **BR.1 as built** (2026-10-01, built in waves, each self-checked against `scratch/raw4/*__after.json` on the plan
  mirror, `output/nvoice_parts/br/build1/`): fill 1 (`planner/phrase_breath_{seat,approach,clausula,comma,thinning,
  runner,held}.py`, `BreathTouch` and `PlannedWindow.breath`, the free entry bars) and fill 2 (the role table
  `realizer/spun_breath{,_segments,_filter,_veto}.py`, `planner/phrase_breath_line.py`, the fixed families' breath
  reads) each EXACT on all 58 jobs; the gesture's assert `planner/phrase_breath_{assert,assert_seat,parts}.py`
  (items 217-218: 80 breaths, 0 refused; every rule's must-reject verified by a killed mutant), called in
  `spun_lines.plan_spun_lines` after the principal door's `assert_filled`; the report-mode measurement
  `checker/breath_report{,_stops,_arrival}.py` with `tools/research/breath_census.py` (`docs/Tier4_Specs/breath_report.md`).
  D017's sentence adopted by the session under his /goal (item 217). The gate (the mirror, Q1 with E010, the
  `.note` diff against `prediction.json`, Bob, Chaz, the renders) is the card's, unchanged.
  Where the simulation and the design text disagree the design text was built (none occurs in Q1; the mirror is
  EXACT on all 58 jobs, both sides): a one-note plain upper approach not on its landing takes the clausula (the sim
  leapt); a thinning continuation holding the resolution alone is refused; the sim's soft-recorded misses (an
  off-key clausula, the residual across windows, an empty role filter, the shadow asked to carry or seated out of
  compass) are L030 refusals; the comma's leading tone opening its window is reached from the part's seed (the sim
  read the window only). A residual whose every cure a breath's held layer bars names `breath` (`Layer.breath`), the
  report line reaches tree-mode traces too (`PipelineTracer.trace_report`), and the role / segment / last-onset kinds
  and the shadow's seat octaves are `common.constants_breath`'s (38 statements against S9's 20, under the cap).
  One design sentence is NOT built: the admitted leading tone is appended after the family's own order, not ranked
  by the family's ranker (`spun_line_families` is at its M008 cap; it never occurs in Q1).

### M2 · M3 · A3b · M4 (the ruled note-moves)
- Each is designed at its start where the design says so (E001), with its own prediction and its dark reporter
  first. The design's rows carry the declared moves, published pieces included; each moved piece goes through §1.4
  step 6. **M2's instrument** is set T5 plus the plan census re-read at M2's start.

### T1 · T2 · T3 · KB3 · O · R4 · KB4
- As the design's rows. **T1 is designed at its start** (the `cross` mechanism under design §12 item 16's three
  constraints, the per-station role plan, the woven homes' draw before the subject draw and the arch gate's
  two-end rule, the `PresenceRest`); its dark census over trio seeds 1-24 comes before any trio compose. T1 also
  builds design §5.4's two plan-versus-surface checker kinds, `unmarked_handoff` and `part_never_leads`, with the
  planned marks and the `turns.every_part: hard` policy they read (moved from K9, design §10.6 item 102). From W
  (items 140, 144): the station leads' owner turns; a stretto's lead, follower and dwell from the per-station role
  plan, so a planned stretto led by a part other than the foundation is realised on its planned parts (a ruled
  move, the one named exception to T1's revert clause: published 010's bar 20 at W's reading); S48's gather seats
  and S74's home group with the drawn homes. **KB3**
  writes the voice-count ruling into `axes.md` §6/§8 and `vocabulary.md` §4, and moves `R8_HAND_SPAN` into
  `keyboard_3.yaml` -- **KB3.0 DONE (lane B, 2026-10-02, dark, Q1 byte-identical): `keyboard_3.yaml` lands unbound
  with `hand_span: 12`; `R8_HAND_SPAN` deleted, the census tools read `playability_body_reach.ruled_hand_span`.**
  The rest of KB3 waits on T1 (rotation law, hard every-part turns, secondaries by part; NP §11 order). *(KB3.1-KB3.8b
  then landed dark 2026-10-02; KB3 was ruled WONTFIX 2026-10-06 and its dark code deleted 2026-10-07, `882635460`;
  `keyboard_3.yaml` stays, unbound, for its ruled hand span. Design §10.2's KB3 row.)* **O** runs in
  two parts (`output/nvoice_parts/o/design.md`, lane D): **O.0 DONE (2026-10-02, dark, Q1 byte-identical)** -- the
  instrument `organ_two_manual` (manual_1, manual_2, pedal), the two_manual census re-read against it, the strict
  scope as data (`data/selection/mined_scope.yaml`), `tools/research/promote_part_homes.py` and
  `data/mined/nvoice/part_homes/two_manual.yaml`, `planner/part_homes_load.py`, the `mined` branch of
  `part_home_draw` (homes and gap, lane C's module, handed over), `organ_trio.yaml` loaded by name only. **O.1** (the
  consort, the woven organ trio composed, tenure and marks from the artefact, the ruler, Bob, the render) waits on T2.
  *(O.1 landed dark 2026-10-02 after T2 -- O.1d, `16d45a72a`: the organ trio composes, Bob FIT on seed 3. The pedal's
  actuator is named `pedalboard` since `50aea4f51`; the part keeps the name `pedal`.)* **KB4** first extends the S0 rank tools to N=4 (a 4-voice rank vocabulary, the trusted4 pin
  at its strict 79, preregistration and topic) before promoting `keyboard_4v`. *(KB4 was ruled WONTFIX 2026-10-06:
  four voices on the keyboard are the woven `fugue4`'s; nothing of it was built.)*

---

## 4. Coordination

The design's §10.5 is the authority (the #0527 overlap by file and stage; sets C and V, with C4 shelved; the cello-bow
lane's files). A content conflict in the same function is a stop: coordinate, never force.

---

## 5. The fates of S2 (ruled 2026-09-28, item 8, and the unbuilt plan)

The unbuilt items' specifications are the committed record `docs/Tier3_Design/prelude_voices_s2_plan.md`.

| Item | State | Fate |
|---|---|---|
| S2.0 `ca1b80b1b` | on master | KEEP: tools reusable; its rank-keyed data stays staged as keyboard-formation evidence (nothing reads it) |
| S2.1 `c53037a29` | on master | KEEP: the N=3 clock measurement is keyboard evidence; the `rotation` law does not read it |
| S2.1b `8a287f6c1` | on master | KEEP |
| S2.2 `1e40445de` | on master (removal EXECUTED at K8) | K8 REMOVES the three-rank frame's phi and rank floors and the "inner seat" framing of `playability_inner_seat`; KEEPS the tool ports, the renames, the slice check, the imputed flag; `R8_HAND_SPAN` stays in `constants_texture` until KB3 moves it into `keyboard_3.yaml`'s `hand_span` |
| S2.2b `dd44bf99f` | on master | KEEP as keyboard evidence |
| S2.3 | uncommitted (`nvoice-s1`) | NOT committed. Its generic `BackedOffTable` / `GrammarLevel` type and loaders are copied into this worktree's `output/nvoice_parts/harvest/s2_3/` (with `s2_3_reports.md` beside it) and harvested at T1, re-keyed by part and role; its rank-keyed tables are dropped |
| S2.4 (M008 splits) | unbuilt | HARVESTED at K2 (and its register splits before K5): byte-inert moves |
| S2.5 (preset schema, measured clock) | unbuilt | DROPPED: the N=3 clock is the `rotation` law with tenure-drawn turns; the preset's new fields are the design's (§4.1, §6.2) |
| S2.6 (R14 union inner seat) | unbuilt | DROPPED: replaced by `band: body`, the union Instrument of a hand-free part and `hand_of` (KB3) |
| S2.7 (3-rank frame draw, phi) | unbuilt | DROPPED: phi retires; the middle's frame is an `artefact_row` |
| S2.8 (secondary types, role draw) | unbuilt | RE-KEYED at T1/KB3: the types reusable; the draw's key (runner rank) becomes (runner part, principal role, device) |
| S2.9 (hold patterns, rhythms, entry offsets, quality owners) | unbuilt | RE-KEYED at KB3: role-based, keyed by part |
| S2.10 (pedal runner seat, runner lanes) | unbuilt | HARVESTED at KB3 (byte-inert extraction) |
| S2.11 (phi home, companion arcs) | unbuilt | phi DROPPED; the arcs RE-KEYED at KB3 from each part's own home |
| S2.12 (joint secondary DP nodes) | unbuilt | the node shape HARVESTED at KB3; its `companion_runner` (rank floors) and `a4` rows replaced by `order_pairs()` rows and `body_reach` |
| S2.13 (ledger, per-rank bounds, lanes, trace) | unbuilt | RE-KEYED at KB3 by part; `WindowLane.members` / `quality_owner` harvested |
| S2.14 (render reads SpanTexture) | unbuilt | HARVESTED at K3 |
| S2.15-S2.17 (dark reporter, `prelude3.yaml`) | unbuilt | REPLACED by KB3's dark plan check with `tools/research/nvoice_parts_ours.py`, and the prelude genre's `voice_counts` (design §2.5): no `prelude3.yaml` |

---

## 6. Loose ends and their owners

The design's §10.4 is the authority. In short: #0415 -> M1; the imitative seats' metric-parallels pricing -> M3;
the beat-parallels simulator -> M1; `archive/swell-lift`, `_archive\swell-lift` and the empty `swell-a3b` worktree
-> A3b; S2.3 -> T1 (harvest copied); `nvoice-s1` pruned when the operator closes the paused "Continue S2" session;
`_archive\cello-c2` -> deleted with cello C4 shelved (2026-10-05); the humaniser rubato drift and the edit guard -> `workflow/todo.md`;
the organ pedal actuator -> O; the voice-count ruling's Tier-1 text -> KB3, its owed items -> the first imitative
stage needing a second count; the `cross` mechanism -> T1's design; published 007's brief -> the operator.

---

## 7. Decisions, and what is left for the operator

**Ruled 2026-10-02: the duetto's showcase holds at every voice count.** *"duetto must behave
similarly in 3 and 4 voices"*: an imitative display genre at N=3/4 owes every certified device the
voice count admits (invertible counterpoint among every pair, stretto, mirror stretto). Any stage
that builds one carries it as a requirement (`duetto_genre.md`, top).

The design's §10.6 lists every owed question with its disposition under the operator's 2026-09-28 delegation.
Left for him: the recorder bass floor (R4, with Bob's read) *(decided at R4, 2026-10-02, under his delegation: a
great bass recorder in C, design §10.6 item 6)*. The three texts adopted under the delegation -- M011's
wording (with its `src/` lint scope and the swap test's scope, the keyboards exempted by name), the perceptual
target's 2026-09-28 readings, and `bob.md`'s multi-voice rewrite -- he RATIFIED on 2026-09-29. Kept under his
own ruling, with the conflict stated: fig13 (Q4) holds two doubtful or arranged movements. Everything he may overrule is marked "decided" there, with its
reason.
