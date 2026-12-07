# HARVESTED RECORD: the S2 build plan of the prelude-voices lane (as written 2026-09-25)

**Status: RECORD, not a live plan.** This is the FINAL S2 build plan of the paused "Continue S2" session, copied
verbatim from its worktree (`serenda-wt\nvoice-s1\output\s2_plan.md`) on 2026-09-28 and committed so no later stage
depends on a gitignored copy. S2 is SUPERSEDED by the parts-based N-voice core (`nvoice_parts.md`); the fate of
every item below is `nvoice_parts_build.md` §5. The items the core HARVESTS or RE-KEYS -- S2.4 (the M008 splits,
at K2), S2.8-S2.13 (secondary types and draws, the pedal runner seat, the arcs, the joint DP node, the ledger and
lanes: at T1 and KB3, re-keyed by part) and S2.14 (the render reads `SpanTexture`: at K3) -- are specified here
and nowhere else; everything rank-keyed below (phi, the rank floors, the union inner seat, the rank-keyed
tables, `prelude3.yaml`) is dropped. Read it as a specification of those items, never as instructions.
*(Corrected 2026-12-07: KB3 itself was ruled WONTFIX on 2026-10-06 and its dark code deleted on 2026-10-07
(`nvoice_parts_build.md`, the KB3 row): the owner rotation, the secondary seats and role draw, the joint
secondary nodes and companion ledger rows, the 3v preset and `harpsichord3_free` are gone. The live survivors
of the harvest are `planner/register_rank_bounds.py`, `planner/register_frame_floors.py`,
`planner/register_companion_floors.py`, the 3-row frame loader and `planner/owner_clock.py`. The prelude is
two-voice (`data/genres/prelude.yaml`, `voice_counts: [2]`). The praeludium named below was deleted on
2026-11-25.)*

---

# S2 build plan (FINAL): the three-voice prelude (`prelude3`), planned but not rendered

**Verdict.** S2 can be built on the one N-voice path in 18 small commits. Every commit is predicted byte-identical on every N=2 confirming set. Six things stand in the way that the rev-7 text of §10 S2 does not address:

1. **The staged data cannot all be promoted as it stands.**
   - The companion profile never records the rhythm rates of the pool R10 ruled on.
   - The clock rows are per-piece rates, but the law draws a period. Bach's rates also count a lone-middle owner (.12 of lone-owner bars) and drop "none" bars (.412). prelude3 can produce neither.
   - The role tables carry R′ and T, which no plan option can hold. §8 item 4 lists R′ as NOT addressed, so R′ is excluded and counted, never folded into C.
   - The hold exchange mixes legal and illegal tie positions. The design's own articulation table, `attack_given_tie_legality`, is not in the draft's promotion list at all.
   - The frame reader refuses the 3-rank artefact. Three S0 tools import the reader that has to retire.
2. **The secondary DP node is a joint node per (bar, window).** The solver prices an edge only between adjacent spans (`register_script_solve.solve_placements`, `zip(spans, spans[1:])`). With the design's separate secondary nodes, a principal-only node would sit between the secondary's last window of bar b and its first window of bar b+1. That cuts the secondary's own cross-bar tie, approach and parallel edges. The design's shape does keep the principal's chain intact (the draft said it did not, and was wrong).
3. **Two of the draws read the harmonic grid before the gather rewrites it.** `stamp_spans` runs at `device_schedule_model.py:361` and `apply_gather` at `:369`. The gather replaces the gather bars' `chord_pcs`, `root_pc` and `raised_natural_pcs`. So tie legality, quality slots and allocation are drawn post-gather, in `formal_planner._finalize_plan`. The role draw stays pre-gather in the stamp chain, because it needs the block device labels that only `build_spans` holds, and it reads no chord.
4. **"Zero L030" conflicts with the census, and the harness would deadlock on it.**
   - The census admits a middle in .803 to .96 of windows. That is HEAD's principal pick at the low end and any A1-clearing principal with the leash off at the high end. The arc displacement lowers it further. So with the reach hard, as §4.5 states it, most seeds are expected to refuse.
   - `tests/solo_tacet_test.py:36,72` runs `attach_register_plan` over every spun-path genre at seeds 1-24. A committed `prelude3.yaml` whose register step refuses therefore turns the roster red and cannot pass its own gate.
   - The reporter cannot plan a genre whose file is uncommitted: the draw-path scan covers all of `data/` (`nvoice_code_state.py:18,48`).
   - **Resolution:** the reporter plans `prelude` under a registered prelude3 OVERLAY, which is `plan_read`'s overlay (`nvoice_plan_read.py:16-20,124`, S1.1a's precedent). `prelude3.yaml` lands last, and only if no seed refuses. The reach question goes to the operator at the START of S2, not at the end.
5. **R14, the union inner seat, comes forward from S3, for a narrower reason than the draft gave.** The frame's home band reads the voice's own `planning_low/high()` (`register_frame_draw.py:119-121`). Under `keyboard_scoring` that is the right hand's tessitura, so building R14 at S3 would redraw every S2 plan's middle home. The draft's other reason is wrong: the census's middle compass is already the keyboard union (`census_nvoice_seats.py:236`, `voice_compass()[1]`), so R14 does not change which census column applies.
6. **The R8 span needs one production home.** The span was ruled at 12 (R8). `harpsichord.yaml:18,31` says `span: 10`, and only the census overrides it (`nvoice_corpus.R8_HAND_SPAN`). A plan that tested A4 at 12 would admit voicings that the S3 render's `body_can_hold` refuses.

Everything else is new modules. They are reached only when a texture seats a secondary, a clock has measured rows, a preset declares `inner_seat`, or an artefact has three ranks. No N=2 genre has any of these.

**Checked in the source and data at `31c6f9325`:**
- **M008, measured with `check_m008._statement_lines`:**

  | Module | Statements |
  |---|---|
  | domain_span_texture | 80 |
  | register_script_costs | 80 |
  | register_rank_rows | 77 |
  | domain_register | 76 |
  | driver_pipeline | 76 |
  | register_script_solve | 73 |
  | register_frame_load | 70 |
  | realize_span | 69 |
  | register_ledger_build | 69 |
  | device_schedule_model | 69 (`build_spans` 29 of 30) |
  | plan_invariants_register | 65 |
  | register_frame_draw | 65 |
  | register_driver_step | 63 |
  | device_schedule_owner | 62 |
  | formal_planner | 59, grandfathered |
  | spun_gesture | 58 |
  | device_schedule_gather | 54 |
  | companion_state | 52 |
  | register_trace | 49 |
  | axis_artefact | 40 |
  | texture_plan | 40 |
  | texture_preset_load | 38 |
  | driver_capability | 38 |
  | constants_texture | 36 |
  | domain_register_ledger | 34 |
  | spun_plans | 33 |
  | spun_dialogue | 31 |
  | constants_planner_axes | 30 |
  | span_frame | 30 |
  | span_render_loop | 30 |
  | domain_texture_preset | 28 |
  | register_later_windows | 24 |
  | register_lanes | 24 |
  | brief_resolver_texture | 15 |
  | register_frame_axes | 15 |
  | domain_lane | 9 |
  | device_schedule_stamps | 6 |
  | device_schedule_plan_tree_texture | 6 |
  | composition_model/device_schedule_solo | 4 |
- **Registered salts, with the prime bases above 739:**
  - The new salts are 743, 751, 757, 761, 769, 773 and 787. None of them is used today.
  - Every salt joins `AXIS_SALTS` in the commit that introduces it. The distinctness test is `axis_draw_test.check_every_axis_salt_is_distinct`.
  - Each stride-expanded window joins the expansion test.
- **Names:** `DPSpan.window` already exists (`span.window[v][seat]`), so the window index is named `chord_window`. Every module name below was checked free under M006 in `src/`, `tools/`, `tests/` and `workflow/`.
- **`plan_read`'s overlay** merges genre-file keys into the brief. A brief may carry every genre-file key (`brief_keys.py`: `GENRE_FILE_KEYS` ⊂ brief keys). So `voice_count`, `texture`, `register_slice`, `consort`, `metre`, `metre_exclude` and `contract` can all ride an overlay.
- **The census's middle geometry (`census_nvoice_seats.py:430-438`):**
  - `home = lower + phi × (upper − lower)`, with (upper, lower) = (runner lane centre, principal ear home) under a top runner and the reverse under a bass runner. phi = (inner − bass)/(top − bass).
  - The draft's single formula was wrong under a bass runner.
- **phi.mid rows** (`register_frame_ranks.yaml`, per-movement `phi.mid`; arithmetic re-run from the rows):

  | Rows | n | Median |
  |---|---|---|
  | Top-runner state | 12 | .4675 |
  | Bass-runner state | 8 | .6935 |
  | Pooled lone-runner | 20 | .5425 (sd .1665) |
- **`attack_given_tie_legality_backed_off`** is staged at `articulation_plan_grain_strict.yaml:1305`, keyed (tie_legality, runner_seat, rank, role). §4.3:919 and §4.6:1242 name it as the hold draw's table.
- **Two roster tests would break** when prelude3 joins, and a third runs over it:
  - `brief_resolver_texture_test.py:177-190`: `assert foreign` over the shipped presets. No 3-voice preset of another contract exists.
  - `tools/research/nvoice_s1_1a_reporter_test.py:216-221`: `(slice_name,) = {…}` over the `prelude` occasion.
  - `tools/research/nvoice_plan_blocks_test.py:184-195` runs over every device_schedule genre.
- **`tools/research/register_frame_ranks_load.py` (`rl`) is imported by:**
  - `census_nvoice_seats.py:103`;
  - `nvoice_finals_census.py:130`;
  - `mine_register_frame_ranks.py:95`;
  - two tool tests.

  `planner.register_frame_load.parse_register_frame(raw, source)` is the production parser they can port to.
- **The census tools read the N=2 clock in several places:**
  - `nvoice_plan_blocks.block_roles` reads `two_voice_clock` at `:110`.
  - `planned_roles` and `plan_census_trade_roles.swap_blocks` read the recipe's `swap_halves_at`.
  - `roll`'s `halving` is a PRESS/none token.
- **`reach_bounds` has callers outside src:** `tools/research/nvoice_s1_3_plan.py:69,257` and `tools/research/nvoice_s1_4_plan.py:80,263`. *(KB3.8b: both re-pointed at `register_rank_bounds.reach_bounds_by_voice`; the ledger module's `reach_bounds` is deleted.)*
- **Existing test fixtures that S2.5 breaks:**
  - `texture_preset_load_test.py:46-47` (`_rows` = 0.0..n with no ratio);
  - `texture_preset_load_test.py:72-80` (every shipped preset is a reference);
  - `brief_resolver_texture_test.py:314` (rows `[2.0, 4.0]` with no ratio).

---

## Commit sequence

**Gate for every commit:**
- its targeted tests and the fixtures that must reject;
- `validate.py`;
- M008 measured directly;
- a log entry;
- **Q1:** one uncommitted before/after compose of P, A, I, X, C, S, T5 and V, diffing `.note`, `.brief` and `.trace`, deleted after reading. **K** (the 33 pedal-seam plans of S1.5b) and the **chromatic probe** join the Q1 of every commit that touches a pedal or render path (S2.9-S2.14).
- **Re-stages:** every commit that edits a staging tool re-stages each census that tool feeds, byte-identical except the diffs it predicts. A tools-only commit replaces the compose with these re-stages.

**Commit authority.** RQ1's standing approval is written for S1.0. The lane record says it was reconfirmed on 2026-09-24 for the lane's S1 work. Commits go ahead only once the orchestrator has confirmed it covers S2. Without that confirmation, S2.0 and S2.1 (tools and data) are built and staged uncommitted, and the session stops before the first `src` commit (S2.2): RQ17 forbids chaining Q1 on an uncommitted stack.

### S2.0: Re-stage the texture and companion artefacts on the live corpus, adding the readings S2 needs (tools and data only)

**Files.**
- **`tools/research/mine_companion_profile.py`:**
  - `candidate_block` records `profile_record(pooled)` for R10's pool (`fig13_plus_trusted4`): per-slot rates, Wilson intervals, jackknife, and per-piece density for class secondary-C;
  - a per-metre `ruled: {pool, unit: movement_bars, ruling: R10 2026-09-17, verdict}` block;
  - the registered verdict is untouched.
- **`tools/research/texture_grammar_roles.py`:** a `plan_vocabulary` reading of `secondary_roles` over {C, H}.
  - R′ and T are EXCLUDED and counted, and the distribution is renormalised over C/H. R′ is not folded into C (§3.5:592, §8 item 4).
  - The backoff is re-run with the same rule through `texture_grammar_stats`.
  - `density.yaml` gets the same `plan_vocabulary` reading (C-only bands), for the attacks-per-bar referent.
- **`tools/research/texture_grammar_artic.py`:**
  - a `plan_options` reading over {attack, tie} at LEGAL tie positions: `tie` = `tie_legal` ∪ `held_into_new_chord_member`; `rest`, `suspension_legal` and `neither` are excluded and counted;
  - the hold exchange is re-staged at legal positions only. Its backoff chain is rooted at the `tie_legal` level of `attack_given_tie_legality`, so the two tables share a root;
  - new: the all-voice downbeat attack share per population, the referent for the density-wall prediction. The existing `downbeat_attack_palette` is per role, not all-voice.
- **Arcs, in the texture miner:** a `plan_vocabulary` shape share over {rise, fall, arch, level}. `trough` and `other` are excluded and counted.
- **`tools/research/texture_grammar_clock.py`:** two readings.
  - `trading_rates`: fig13 less the non-trading class, less pieces with 0 pairs.
  - `trading_rates_outer`: owner changes counted only over adjacent bar pairs whose owners are both a lone TOP or a lone BASS runner. This is the pair definition prelude3 can realise.
  - Both come with quantiles and a stated pair definition. This is §9's owed trading-only re-read, done by the tool.
- **Re-stage** `data/mined/nvoice/{texture_3v, texture_2v, companion_profile}` from the worktree against the main checkout's `corpus\canonical.db`, read-only. The frame is not re-staged here; it moves in S2.2.

**Prediction (registered before the run):**
- every existing staged value is identical, with movements compared by catalogue triple;
- expected diffs: corpus stamps, movement-id lists in provenance (the 2026-09-23 build renumbered them: BWV 861/1 is 1127 there, and the 09-21 profile lists 1128), and the new blocks.

**Stop:** any existing value moves. That is a #0523-class stop: stage nothing, report.

**Tests:** fixtures in `tools/research/texture_grammar_test.py` and `mine_companion_profile_test.py`. Must reject:
- R′ or T inside the plan vocabulary;
- an illegal position inside the legal-only exchange;
- an excluded outcome kept.

**Docs:**
- §3.2 (`:379-382`), §4.2 (`:855`) and §4.6 (`:1242`): hold-exchange numbers from the re-staged legal-only table;
- §4.4 N=3 clock: the pair definition;
- §10 S0: re-stage note;
- `data/mined/_readme.md`.

### S2.1: The N=3 clock, measured before any clock code (tools and data only)

**Files.**
- **Thread one clock through the census tools** (tests H4): `block_roles`, `planned_roles` and `device_blocks` (`nvoice_plan_blocks`), and `swap_blocks` and `roll` (`plan_census_trade_roles`), all take (ratio, coprime, halves_at). The N=2 callers pass `two_voice_clock`'s values and the recipe's `swap_halves_at`, so `plan_census_2v` must re-stage byte-identical.
- **New `tools/research/nvoice_s2_clock.py`** (M008 opt-out, analysis tool). Over prelude seeds 1-24 (S0 (v)'s population, a proxy for prelude3's blocks, stated as such), under the N=3 law (ratio 1.60, key 7, `halves_at` None, the migration run):
  - computes each seed's realised rate for P in 1..8, by whole-piece chain and by trade-only scope;
  - **map (b), realised-rate matching (the default):** the drawn Bach rate r (`inverse_cdf` on `axis_rng(seed, 739).random()` over the rows) maps to the P in 1..8 whose REALISED rate over that seed's own blocks is nearest r, with ties going to the smaller P;
  - **map (a), nominal inversion:** staged beside (b) as the comparator. §4.4:1041 warns that the realised rate is not the nominal one, and S0 (v) measured realised .511/.356/.242… against nominal 1.0/.667/.5….
  - reports realisability and the in-band count against `trading_rates_outer`'s q10-q90, with `trading_rates` beside it.
- **Stage** `data/mined/nvoice/s2_clock/`: `preregistration.yaml` (authored first, sha-pinned), `clock_n3.yaml`, `predictions.yaml`, `provenance.json`.

**Decision rule (registered):**
- (b) stands if at least 13 of the 24 seeds can realise a rate inside Bach's q10-q90 at some P (S0's stop inverted) **and** at least 16/24 of the production draws land in band.
- Otherwise the clock stop fires (risk 11). S2.5's N=3 rows and `runner_companions_3v.yaml` are HELD, so no prelude3 plan exists. The drafted question goes to the operator. Only the inert commits that bind no clock rows continue.

**Prediction:** `plan_census_2v` re-stages byte-identical, provenance aside. No `src` change, so there is no compose.

**Tests:** `tools/research/nvoice_s2_clock_test.py`. Must reject:
- a rate outside (0, 1];
- a P outside 1..8;
- a clock whose `halves_at` disagrees with the recipe's on an N=2 call.

**Docs:** §9 "Still open": the realised-clock and trading-quantile items get their measured answer. §4.4: the rate-to-P map, with its L028 declaration (a rate compared with a rate, no bars-to-rate arithmetic).

### S2.2: S0's tools onto production homes; the frame promoted (tools and data, plus inert `src`)

*(Built as `1e40445de`; its removal was EXECUTED at the parts core's K8, 2026-09-29, `nvoice_parts.md` S10.6 items
77-83: the promoted file's rank fields -- runner-state bars and homes, phi, each row's bar-median home and reach, the
outer gap, the rank floors -- were split mechanically back into the staged
`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, values unchanged, read by a reinstated tools-side
`tools/research/register_frame_ranks_load.py`; `RankFloors` and `FLOOR_BAR_SETS` left production with them; and
`playability_inner_seat.inner_seat_reach` became `playability_body_reach.body_reach(instrument, hand_span)`.)*

**Files.**
- **Port the three tools off `rl`:** `census_nvoice_seats`, `nvoice_finals_census` and `mine_register_frame_ranks` (and their tests) move onto `planner.register_frame_load` (`parse_register_frame`, `RegisterArtefact`, `RankFloors`, `FLOOR_BAR_SETS`) and `register_rank_rows` (`RegisterMovement`, `state_names`, `gap_names`, `rank_list`). The rank-order constants come from their production home. Then retire `tools/research/register_frame_ranks_load.py` and its test.
- **Promote the frame:**
  - `git mv data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml data/mined/preludes_3v/register_frame.yaml` (L017: a move, never a copy);
  - the miner writes the artefact at the promoted path, with its header naming `planner/register_frame_load` and "R7 ruled (b)". The header is generated, never hand-edited;
  - its report, preregistration and provenance stay in the staged folder, and the provenance names the promoted path;
  - re-mined once on the live corpus;
  - re-point `tests/register_frame_test.py:199` and the census tools' path constants;
  - fix `register_frame_load.py:18-19` and `:120-123` (message text only, 0 statements).
- **The R8 span, one home:**
  - `constants_texture.R8_HAND_SPAN = 12`, citing R8;
  - new `src/playability/playability_inner_seat.py` (~10 statements): `inner_seat_reach(instrument) -> InstrumentReach`, the instrument's reach with every hand span set to the R8 span. The plan's A4 reads it now; the close filter and the render read it at S3;
  - the census's `hand_reach` retires into it, and `nvoice_corpus.R8_HAND_SPAN` is deleted.
- **Inert src renames for the reporter:**
  - `figure_register_trajectory`'s `_DEVELOP_HOME_LIFT` and `_REGISTER_LEASH` become public, along with the state predicate and seat set the reporter needs;
  - the census's ±7 leash rule is extracted into one importable helper in `census_nvoice_seats`.
- **Re-stage** `seat_census_3v` and `finals_census`.

**Prediction:**
- every frame value is identical (movements by catalogue triple);
- the census and finals values are identical;
- expected diffs: frame path, frame sha, corpus stamp, the `hand_span_source` text, and the frame header;
- Q1 byte-identical, because the src edits are renames and a constant no N=2 path reads.

**Stop:** a frame value moves (#0523-class).

**Tests:** `register_frame_test` gains the checks of the retired reader against the production loader. Must reject: a hand span other than R8 on an `inner_seat` reach.

**Docs:**
- `prelude_voices.md:103, 274, 329, 988, 993, 1729, 2447` (the retired reader and the staged path);
- `tools/research/nvoice_rank.py:7`, `tools/research/nvoice_settings.py:69`;
- §4.3 RegisterFrame "S0" paragraph;
- §13 "harpsichord.yaml reach header (R8)": the header states that the file's 10 is the general hand span, and that texture presets declaring `inner_seat` plan and render at R8's 12 through `inner_seat_reach`;
- `data/mined/_readme.md`: the `preludes_3v` slice.

### S2.3: Promote the TextureGrammar and the companion rhythm, with their types and loaders (inert)

**Files.**
- **New `tools/promote_nvoice_3v_grammar.py`** (a writer, held under 80 statements rather than using the opt-out) writes `data/mined/preludes_3v/texture_grammar/`:
  - **tables:** `secondary_roles` (plan vocabulary), `attack_given_tie_legality` (backed off), `hold_exchange` (legal-only), `arcs`, `entries`, `co_attack`, `quality_owner`;
  - **format:** a directory under M007. The fig13 population only, every backoff level (the full parent chain), and each conditioning variable's DOMAIN stored.
  - **dropped:** `D.sequence.*` leaves (R15(a)).
  - **stamped:** population 13 with Q4's `floor_exception`, and provenance citing the source sha and S2.0's commit.
- **`data/mined/preludes_3v/companion_rhythm.yaml`:** the R10 pool's secondary-C profile and per-piece densities, per metre (prelude3 reads 4/4). 3315 movement bars clear the 100-bar floor.
- **New `src/common/domain_texture_grammar.py` (~38):**
  - `GrammarLevel(key, n, kept, distribution)`;
  - `BackedOffTable(variables, domains, levels)`. `lookup(parts)` asserts every part is in its variable's domain (L021: an unknown label never backs off silently), walks up to the first kept level, and returns that level with its n;
  - `TextureGrammar`, held to `assert_population_floor`.
- **New `src/planner/texture_grammar_load.py` (~50):** an exact-key loader on `artefact_gates`, cached by slice.
- **New `src/planner/companion_rhythm_load.py` (~30).**
- **RQ9 (`texture_grammar_2v`):** not promoted. prel2fig has 15 members against a floor of 16, and no `floor_exception` is ruled. This is recorded, and it goes on the operator list.

**Q1:** byte-identical. Nothing on any N=2 path reads the new files.

**Tests:** `tests/texture_grammar_load_test.py` and `companion_rhythm_load_test.py`. Must reject:
- a missing or extra key;
- a level with no kept ancestor;
- a distribution not summing to 1;
- under the floor with no exception;
- a sequence leaf;
- a lookup label outside its domain.

**Docs:**
- §4.3 TextureGrammar (the directory, the tables promoted, what stays staged, R′/T excluded);
- §4.3:906 and §12:2445 (RQ9 blocked on a ruling);
- `data/mined/_readme.md`.

### S2.4: Byte-inert splits for M008 room

**Moves:**
- `OwnerTurn`, `OwnerSchedule` and `of_bars` → **new `common/domain_owner_schedule.py`** (`domain_span_texture` 80 → ~44);
- `DPSpan` → **new `planner/register_dp_span.py`**;
- `_episode_span`, `_entry_span` and `_corridor_ceilings` → **new `planner/register_imitative_spans.py`** (`register_script_costs` 80 → ~52; `tacet_nodes` stays);
- `PeriodClock` and `two_voice_clock` → **new `planner/owner_clock.py`** (`device_schedule_owner` 62 → ~54);
- `InnerRank` → **new `common/domain_inner_rank.py`**, which gives `domain_register` (76) room for S2.7.

Every importer found by grep is re-pointed, with no re-export.

**Q1:** byte-identical (pure moves).

**Docs:**
- §4.3 (module homes);
- `src/common/_readme.md:29` (OwnerSchedule's home);
- `src/planner/_readme.md` (the index);
- §12.

### S2.5: The preset schema and the measured clock (inert)

**Files.**
- **`domain_texture_preset` (28 → ~40):**
  - `TextureClock` gains `ratio: float | None` and `halving: float | None`. With rows, both KEYS are required and `halving`'s VALUE may be null. Beside a reference, both keys are refused (RQ2).
  - Rows are per-piece rates in (0, 1].
  - `TexturePreset` gains `grammar`, `rhythm` and `inner_seat`, each '' exactly when `voice_count == 2`. At N ≥ 3, `inner_seat` must be in `INNER_SEATS`.
  - The coprime key stays the law's constant (`CARRIER_SWAP_COPRIME_BARS`). This edits §4.3.
- **`texture_preset_load` (38 → ~52):** the new keys, each required or refused as above.
- **`constants_texture` (~+4):** `INNER_SEAT_KEYBOARD_UNION` and `INNER_SEATS`.
- **`owner_clock.py` (~40):**
  - `PeriodClock` gains `halves_at`;
  - `two_voice_clock` reads the ONE swap recipe's `swap_halves_at`, asserted single;
  - `realised_rate(schedule)`: owner changes per adjacent body-bar pair;
  - `matched_period(rate, build)`: map (b), iterating P in 1..8 over `build(P)`;
  - `owner_clock(texture, devices)`;
  - `drawn_rate(clock, seed)`: the ONE draw on salt 739;
  - `OwnerSchedule` gains `period: int | None`, where None is a law with no period (`even_split`), asserted by law. The N=3 turn line prints it.
- **`device_schedule_owner`:**
  - `plan_owner_schedule(..., clock)`;
  - `_block_owners` calls `press_bar(halves_at=clock.halves_at)`;
  - under measured rows, the P comes from `matched_period`.
- **`device_schedule_model.build_spans`:** the clock goes in as a keyword expression (29 of 30).
- **`brief_resolver_texture` (15 → ~18):** rows are refused only at `voice_count == 2`, with the message kept.
- **The census tools** now take the preset's clock through `owner_clock`. S2.1's tool imports `matched_period`, and `s2_clock` and `plan_census_2v` re-stage byte-identical.
- **New `data/grammars/device_schedule/textures/runner_companions_3v.yaml`**, written by new `tools/promote_nvoice_3v_preset.py`:
  - law `period_pair`;
  - rows = S2.0's `trading_rates_outer`, with a `floor_exception` quoting Q4 plus R2's exclusions;
  - ratio 1.60; halving null;
  - `base_recipes`; `realize_companion_draw`;
  - grammar and rhythm `preludes_3v`; `inner_seat` `keyboard_union`.
  - **Shipped only if S2.1's stop did not fire.**
- **`SOLO_LOWER_VOICE_PIECE_SHARE`:** stays scalar, recorded as a decision taken under delegation (no N=3 piece share exists to key it by).

**Q1:** byte-identical. At N=2, `owner_clock` returns P=2, 2.27, 7 and 0.65 from the only swap recipe, with one `.random()` on 739. `period` is 2 and no N=2 line prints it.

**Tests (the rewrites are listed, per tests H3):**
- `texture_preset_load_test._rows` becomes rates in (0, 1] plus `ratio` and `halving`.
- The shipped-preset check is split by `voice_count`: N=2 must be a reference; N ≥ 3 must carry rows, grammar, rhythm and `inner_seat`.
- `brief_resolver_texture_test:308-315`'s twin gets a VALID rows block on an N=2 genre, so the resolver's rows-at-N=2 message still fires. Its N=3 twin must be admitted.
- Callers of `plan_owner_schedule` pass a clock: `device_schedule_owner_test` (`:236-239` stops monkeypatching), `_contract_test`, `_swap_escalation_test`, `_recipes_test` and `tools/research/nvoice_plan_blocks_test`.
- Must reject:
  - rows without a ratio key;
  - a reference with a ratio;
  - N=3 with no grammar or no `inner_seat`;
  - N=2 with an `inner_seat`;
  - halving outside (0, 1);
  - a rate outside (0, 1];
  - two swap recipes with different halving;
  - a recipe halving that disagrees with the clock's.

**Docs:**
- §4.3 `clock`; §4.4 N=3 (map (b));
- §4.4:1028, §9:1770 and §12:2403: the SOLO scalar decision;
- `grammar.md:344-378`, `definitions.md:786-826`;
- `data/grammars/device_schedule/_readme.md:24, 187-202`;
- `data/genres/_readme.md:111`;
- `vocabulary.md:104`: the Texture preset gains `grammar`, `rhythm` and `inner_seat`.

### S2.6: R14, the union inner seat, brought forward from S3

**Files.**
- **`driver_capability.keyboard_union_seat(instrument)` (38 → ~48):**
  - range = the union of the hands, read from the instrument file;
  - tessitura from the left hand's low and the right hand's high;
  - body = the keyboard; name `harpsichord_kb`; monophonic.
- **New `src/driver_inner_seat.py` (~15):** `inner_seated(scoring, brief)` puts every `layout.inner` voice on the union seat when the brief's preset declares `inner_seat`.
- **`driver_pipeline._resolve_scoring`:** one wrapping expression (76 → 76).

**Q1:** byte-identical. No N=2 preset declares `inner_seat`.

**Tests:**
- The union seat's range equals the min and max of the file's hands, derived, never a literal (L017).
- Must reject a declared inner seat on a non-keyboard or single-hand instrument.

**Docs:**
- §4.10 ("built at S3" → S2, with the frame-home-band reason);
- §9 R14 row;
- §10 S3e drops "the inner seat Instrument";
- §12;
- `vocabulary.md`: "inner seat".

### S2.7: The 3-rank frame draw (inert)

**Files.**
- **`axis_artefact.MovementRow.movement_id`:** typed `int | tuple[str, str, int]`.
- **`register_frame_axes` (15 → ~24):**
  - `movement_key`;
  - `columns(ranks)` goes field-major over the ranks, adding the middle's reach and `gap_q` blend columns at three ranks;
  - the id-only assert is deleted.
- **`register_frame_draw` (65 → ~69):**
  - rank i sits on `layout.present[i]` with salt index i;
  - `_dominant_movement` matches by `movement_key`;
  - the middle gets home, shape, apex, opening and gather (its band is the union seat's, S2.6), then `inner=draw_inner(...)`.
- **New `planner/register_frame_inner.py` (~35):**
  - **phi, per lone-outer-runner state:** drawn by quantile over that state's own non-null `phi.mid` rows, on one stream `SEED_REG_RANK_PHI_SALT + 2 × inner-rank index`, states in (top, bass) order.
  - **No continuous backoff is invented** (open question 11).
  - **No geometric feasibility at frame time.** The DP's inputs (the runner lanes and the principal's ear home) do not exist before the spans. The geometry is checked where they do, at S2.11 (open question 12).
  - reach and `adjacent_gap_q` from the blended hull point (no draw, no salt);
  - `runner_floor` and `principal_floor` per runner state from `floors.all_sounding_bars`.
- **`domain_inner_rank`:** `InnerRank` gains the two floors, asserted in its own `__post_init__`: present per lone-runner state, finite, and non-negative where a clearance is meant.
- **`constants_planner_axes`:** `SEED_REG_RANK_PHI_SALT = 773`, window 773..779, registered in `AXIS_SALTS` and the expansion test. There is no GAP salt.

**Q1:** byte-identical. At two ranks the columns and their order are unchanged, the keys equal the ids, the salts are 0 and 1, and the inner draw is never called.

**Tests:**
- A 3-rank draw on the promoted artefact gives `inner[mid]` with phi per state.
- A **property** test: `columns` is field-major for any rank list (never a pinned tuple, E008).
- Must reject:
  - a 3-rank artefact on a 2-voice scoring;
  - a state with no phi rows;
  - a floor missing for a state.

**Docs:** §4.3 RegisterFrame "As built S2"; §4.3 Salts (no GAP; why); §4.5:1106 (phi per own state, the parenthesis raised).

### S2.8: The secondary types and the role draw, pre-gather (inert)

**Files.**
- **New `common/domain_secondary_texture.py` (~40):**
  - `RoleDraw(voice, role, share, level, n)`;
  - `HoldPattern(voice, tied: frozenset[(bar, w)])`;
  - `SecondaryRhythm(voice, grammar: PeerBarGrammar)`;
  - `EntryOffset(voice, offset)`;
  - `CompanionArc(voice, start_bar, end_bar, shape, goal_seat)`;
  - `QualityOwner(bar, window, carrier)`.
- **`domain_span_texture` (~44 → ~62, spread over S2.8-S2.11):**
  - SpanTexture's fields land WITH their draws. Each is asserted keyed by exactly the sounding secondaries **if and only if** there are any (law 10: never "or empty").
  - S2.8 lands `role_draws` and the `secondaries` property;
  - `with_secondaries(texture, roles)` seats C→`line` and H→`held`; a solo span gets `(T, rest)`.
- **`constants_texture`:** `SECONDARY_ROLES = {C, H}`, `SECONDARY_MATERIAL_BY_ROLE`, `ARC_SHAPES`.
- **New `planner/secondary_role_draw.py` (~30):**
  - key: (runner rank; principal role; the device of the span's block);
  - pedal spans key on the modal `holder_by_bar` class (walk→C, drone→H, a tie going to the first bar's class);
  - ~~one `.random()` per non-solo span start on `SEED_AXIS_TEXTURE_ROLE_SALT = 743` (registered)~~ (superseded at
    KB3.6a, next bullet);
  - **As built at KB3.6a** (lane B, 2026-10-02 night; `output/nvoice_parts/kb3/design_kb36a_kb33.md`):
    `planner/texture_secondary_roles.py` (the fig13 plan-vocabulary table, backed off by the miner's own kept chain)
    and `planner/texture_secondary.py` (the seat; `plan_texture(secondaries=SecondaryDraw(seed, devices))`), on
    `SEED_TEXTURE_SECONDARY_SALT = 787` -- 743 went to the praeludium's bass hull -- one coin per span start, a solo
    span's included (it seats `(T, rest)` and still consumes its coin, so the stream is stable by index); the
    secondary's seat target is its drawn register-frame home (`texture_seat_targets(frame=...)`);
  - no sequence code (R15(a) is the table having no sequence leaves).
- **`texture_plan.plan_texture` (40 → ~42):** a keyword `secondaries: SecondaryInputs | None = None`, carrying NAMES (the preset name, the seed and the blocks), not loaded tables. The grammar is loaded only after the "no inner voice" early return, so P and T5 never load it (inertness L1). The must-reject at `texture_plan_test:286-293` becomes "an N=3 layout with no secondary inputs is refused by name".
- **`device_schedule_stamps.stamp_spans`:** passes `secondaries=SecondaryInputs(...)` as a keyword expression (6 → 6).
- **New `planner/texture_turn_parts.py` (~20):** the N=3 turn-line parts, read by `turn_line` in one call: P, and per secondary the drawn role with its share, level and n, so kept cells with n < 5 are traced (§4.3). The rest are added as their draws land. This is D003's per-turn entry, emitted as the TEXTURE tree node. The `.trace` LEGEND stays S3's, since only a compose emits it.

**Q1:** byte-identical. With no inner voice, no stream is consumed (the salt is fresh: 787 as built, KB3.6a), every field is (), and N=2 turn lines are unchanged.

**Tests:**
- Draws equal the looked-up distributions on a fixture grammar.
- A pedal span keys on its modal holder.
- A solo span seats T with no draw.
- An N=2 plan passes with no grammar file present (must accept).
- Must reject:
  - a secondary role outside {C, H};
  - a field keyed by a non-secondary;
  - a sounding secondary with no role draw;
  - N=3 with no inputs.

**Docs:**
- §4.3 SpanTexture "As built S2";
- §4.4 Companion roles and Trace;
- `vocabulary.md`: runner, principal, secondary and companion.

### S2.9: The post-gather secondary pass: hold patterns, rhythms, entry offsets and quality owners (inert)

**Where.** A new orchestrator, **`planner/texture_secondary_draw.plan_secondaries` (~25)**, is called from `formal_planner._finalize_plan` as a keyword expression wrapped around `stamp_root_pins(...)` (0 statements; grandfathered). It reads the FINAL grid (`spans.harmonic_grid`, after `apply_gather`), the frame, the owner schedule, the scoring and the brief. It returns its input when `layout.inner` is empty, before loading anything.

**Files.**
- **New `planner/hold_pattern.py` (~35):**
  - positions are the metric strong beats plus the chord-window starts;
  - a window start is a legal tie iff consecutive FINAL windows share a pc;
  - an illegal position is an attack with no draw;
  - at a legal position, the draw uses the legal-only `hold_exchange` cell (runner seat, principal state from the strike rule, previous holders reset at owner changes) where that cell is KEPT, and otherwise `attack_given_tie_legality`'s backed-off (runner seat, rank, role) cell. Both chains share the `tie_legal` root;
  - the principal state per strike rule is `constants_texture.PRINCIPAL_STATE_BY_STRIKE`, citing `spun_request`, `spun_peer` and `realize_companion_draw`;
  - salt `SEED_AXIS_ARTICULATION_SALT = 751`.
- **New `planner/companion_rhythm_source.py` (~30):**
  - a per-piece density drawn from the R10 pool's secondary-C densities; tilt = density / median;
  - one coin per weak slot at pooled rate × tilt × (co-attack ratio .814 where the principal's strike rule attacks);
  - one stream per secondary: `SEED_AXIS_COMPANION_RHYTHM_SALT = 769 + 2 × secondary index`. The index is the secondary's rank position among the secondaries, 0..1 at N ≤ 4, so the window is 769..771, clear of 773.
- **New `planner/entry_offset_draw.py` (~15):** the bar-1 offset from `entries` per_rank.mid, on `SEED_AXIS_ENTRY_OFFSET_SALT = 761`.
- **New `planner/quality_owner.py` (~20):**
  - per final-grid window with `quality_tone_pcs`, one owner in {principal, secondary}, drawn from the NON-RUNNER carrier shares stratified by window span (§4.8:1337; the runner's claim is in-window at render, OD-1);
  - salt `SEED_AXIS_QUALITY_OWNER_SALT = 787`.
- **All four salts are registered, and 769's stride goes into the expansion test.**
- **Docstrings:**
  - `_finalize_plan` (`formal_planner.py:255`): the "no RNG here" claim becomes the secondary pass's salted draws, none of which runs at N=2;
  - `device_schedule_gather.py:166`: the "no post-grid pass reads the gather bars' slots" premise is now true only at N=2, and the secondary pass reads the final grid.

**Q1:** byte-identical. The orchestrator returns at N=2 before any load or draw.

**Tests:**
- Fixtures: ties only at legal positions of the FINAL grid; no weak coin on a strong slot; one owner per quality slot.
- Must reject:
  - a tie on a gather bar that is legal only on the pre-gather grid;
  - two owners of one slot;
  - a runner as owner;
  - a rhythm on a secondary index at or beyond the stride window.

**Docs:**
- §4.6 Secondaries (the two tables and their shared root; the option mapping);
- §4.8 (owner draw storage);
- §4.3 Salts (787 added);
- `vocabulary.md`: hold pattern, quality owner.

### S2.10: The shared pedal runner seat and the runner lanes (byte-inert extraction)

**Files.**
- **`register/span_frame.py` (30 → ~38):**
  - `pedal_runner_seat(...)` is the verbatim arithmetic of `realize_span.py:113-123`, placed in `register/` as §12 names it;
  - `_bar_base_positions` becomes the public `bar_base_positions`;
  - `realize_span._realize_bar` calls it (69 → 69).
- **New `planner/runner_lane.py` (~30):** `runner_lanes(spec, roles, scoring, grid, bar_length)` → {(bar, w): (seat, lo, hi)}.
  - Spun bars use `runner_roots` and `fig_seat_window` in the census's lane geometry.
  - Pedal bars use `pedal_runner_seat`.

**Q1:** byte-identical on P, A, I, X, C, S, T5, V, K and the chromatic probe.

**Tests:**
- A property of the arithmetic: the seat is the chord root's pc, and the reserved summit fits inside the compass. This replaces the tautological render-equals-render test.
- Must reject a develop span with no trajectory.

**Docs:** §4.5 Runner lane "As built"; §12.

### S2.11: One phi home, and the companion arcs (inert)

**Files.**
- **New `planner/inner_home.py` (~10):** `phi_home(bass_side, top_side, phi) = bass_side + phi × (top_side − bass_side)`.
  - Under a top runner, (bass_side, top_side) = (the principal's ear home, the runner lane centre).
  - Under a bass runner, (bass_side, top_side) = (the runner lane centre, the principal's ear home).
  - This is the one home read by the arc draw, the DP and the reporter's production side (A007).
  - The census keeps its own copy as the independent S0 record and cross-check (the formula is identical).
- **New `planner/companion_arc.py` (~40)**, one arc per secondary per owner turn, drawn in the post-gather pass:
  - **Start home:** `phi_home` at the turn's first window, from the DP's own inputs.
  - **Start-home feasibility:** the home must lie inside the union seat, and some member within `InnerRank.reach` of it must pass the floors against that window's runner lane and principal home. Otherwise the draw is refused by name, an L030 naming phi, the state and the turn. Phi is not redrawn after the spans exist (§4.5).
  - **Shape:** from the backed-off (turn-length class, secondary) level; a 1-bar turn is `level`.
  - **Displacement:** drawn by quantile from `net_q10_50_90` and signed by the shape. An arch peaks in the middle's apex window if the turn holds it, and otherwise at the turn's middle.
  - **Goal:** a bounded sub-seed redraw (8) keeps it inside reach and the union seat, and otherwise throws naming the field.
  - `arc_home(arc, window, phi_home)`.
  - Salt `SEED_AXIS_ARC_SALT = 757` (registered).
- **`texture_turn_parts`:** the arc shape and goal per turn.

**Q1:** byte-identical. There is no secondary at N=2.

**Tests:**
- `phi_home` is symmetric under a runner-side swap: a bass-runner fixture puts the middle `phi` of the way up from the runner lane centre.
- Must reject:
  - an infeasible start home (named);
  - an infeasible goal fixture.

**Docs:**
- §4.3 CompanionArc; §4.4 Contour;
- §4.5 Homes (one function; the census geometry quoted);
- `vocabulary.md`: companion arc.

### S2.12: The register DP: joint secondary nodes and their rows (inert)

**Node shape** (the reason is corrected):
- One joint DPSpan per (bar, w) of every span with sounding secondaries, spun and pedal alike.
- **w=0:** the principal plus the secondaries, all free (the principal's own node: its apex and A1 hooks joined to the secondary rows).
- **w ≥ 1:** the principal is carried, its seat pinned by an edge hook to w=0's, and `free_voices` = the secondaries.
- The runner is never a node voice.
- `DPSpan` gains `chord_window: int = 0`.

**Files.**
- **New `planner/register_secondary_nodes.py` (~45):**
  - candidate member seats: every union-seat MIDI pitch whose pc is in the window's final `chord_pcs`, less raised pcs;
  - at a strong window start whose quality slot the PRINCIPAL owns, the quality pc is also removed (§4.8 "other companions exclude it"). An owner secondary's own claim stays a ranked want, rendered at S3;
  - the member window is a point (seat, seat);
  - home = `arc_home`.
- **New `planner/register_companion_rows.py` (~45):** named rows, so an L030 lists which ones failed.
  - **`reach`:** within `InnerRank.reach` about `arc_home`, hard as §4.5 states (open question 2).
  - **`companion_runner` (R7(b)):** top runner `lane_lo − m ≥ runner_floor[top]`; bass runner `m − lane_hi ≥ runner_floor[bass]`.
  - **`a2`:** on the principal's side at least `principal_floor`. The principal is its w=0 seat, `register_later_windows.derived_principal_seat` at w ≥ 1 (made public, A007), or `skeleton.pedal_midi` on a pedal bar.
  - **`a3`:** §4.5/§4.8's "distinct, else double the register bass's pc". A secondary pc equal to another companion's is refused unless it is the bass pc AND no distinct-pc member passes the node's other rows at that principal seat (precomputed per principal seat).
  - **`a4`:** `body_can_hold((runner seat, m, principal), inner_seat_reach(instrument))`.
  - **`apex`:** `frame.breaks_apex`.
- **New `planner/register_companion_edges.py` (~35):**
  - the principal pin;
  - tie rows (same seat, pc in both final windows);
  - approach |Δm| ≤ 12;
  - plan-level parallels;
  - each allows a pair that lacks its voices.
- **`register_script_costs.build_dp_spans`:** `expand_secondaries(...)` inside the existing comprehension (0 statements).
- **`register_script_solve.assemble_script` (73 → ~76):** a w ≥ 1 node writes only its free voices to `later`.
- **`register_later_windows` (24 → ~27):** `later = {**script.later, **derived}`; `derived_principal_seat` made public.

**Q1:** byte-identical on the sets plus K. No secondary means no joint node; `chord_window` is 0; `later` is empty before the merge.

**Tests:**
- Must reject (E007):
  - each row on a fixture that violates it;
  - a tie into a pc missing from the final next window;
  - an empty joint node (the L030 names its rows, `reach` included);
  - `assemble_script` writing a carried voice;
  - a non-owner secondary sounding the owned quality pc at a strong start.
- A fixture showing the secondary's cross-bar tie edge exists (w_last of bar b → w0 of bar b+1).
- A fixture showing the principal's continuity survives split bars.

**Docs:**
- §4.5 DP nodes (the joint shape and why; the rows named; A4 at the inner-seat reach);
- `register_authority_specs.md` §13.7/13.8;
- the `DPSpan` and solver docstrings; the `BarWindow.target` comment.

### S2.13: The ledger, the validator, per-rank reach bounds, the lanes and the trace (inert)

**Files.**
- **New `planner/register_rank_bounds.py` (~20):** voice → kind → bound.
  - At three ranks it reads `rank_seam_bounds[rank]` (`RegisterArtefact.row_seam_bounds[row]` since the parts core's K7 keyed the artefact by row name); a `None` p99 falls to continuation, the rule its docstring states.
  - At two ranks it is today's dict for every voice.
  - `register_driver_step:76` builds it, `_reach_rows` reads it, and `reach_bounds`' 2-rank assert moves here. *(As built at KB3.8b: `reach_bounds_by_voice`; the compass/apex checks on the secondaries' w>=1 windows below are deferred with the ladder over joint nodes.)*
  - `tools/research/nvoice_s1_3_plan.py:69,257` and `nvoice_s1_4_plan.py:80,263` are re-pointed. Their tests stay green; those landed reporters are not re-run.
- **`register_ledger_build._pair_rows` (69 → ~71):** skips the bars a textured span covers.
- **New `planner/register_companion_ledger.py` (~35):**
  - `companion_runner` rows per scripted secondary window: runner = the runner voice, anchor = the lane extreme, bound = floor, asserted integral with a message naming S5 or R4(d) for 1.1; *(as built at KB3.8b: the bound is the floor's CEILING -- exact over integer pitches -- since the parts core rules the middle leads, so 1.1 is live: `planner.register_companion_ledger`)*
  - `companion_companion` rows at the A2 floor.
- **`domain_register_ledger` (34 → ~38):** `PAIR_CLASS_COMPANION_*` constants; anchored ⇔ class ∈ {principal_runner, companion_runner}.
- **`plan_invariants_register` (65 → ~72, or split to `plan_invariants_companion.py` if it passes 75):**
  - `_pair_targets` keys on `row.runner`;
  - `_pair_windows` reads the row's window;
  - compass and apex are checked on the secondaries' w ≥ 1 windows only.
- **`domain_lane` (9 → ~13):** `WindowLane` gains `members: frozenset[int]` and `quality_owner: bool`, both REQUIRED (law 10). About 30 fixture sites add the keywords.
- **`register_lanes.plan_lanes` (24 → ~40):**
  - principal lanes carry the final window's `chord_pcs` (§4.3:970) and `quality_owner` = the principal owns that slot;
  - secondary lanes (spun and pedal) carry `derived` False, `tie_from_previous` from the hold pattern, members {seat pc}, and the owner.
- **`register_trace` (49 → ~56):** one `trace_register` line per secondary turn: arc shape, start and goal against the solved first and last seats. D003: the arc outcome is traced where the solve decides it, and the reporter matches exceptions against these lines.

**Q1:** byte-identical on the sets plus K. At N=2 the bounds equal the corpus dict; there are no companion rows; `_pair_rows` emits nothing textured; lanes gain field values no reader reads and no trace prints.

**Tests:**
- Must reject:
  - a companion row with no anchor;
  - a non-integral floor;
  - a ledger from another script;
  - a lane without members.
- The companion row and its hook are one predicate (a property test).

**Docs:**
- §4.5 Ledger and Lane door "As built S2";
- the `domain_register_ledger` and `domain_lane` docstrings;
- `register_wiring_test`'s forbidden-module list gains the new plan modules.

### S2.14: The render guard; the render reads its seats from `SpanTexture`

**Files.**
- **`span_render_loop.render_spans` (30 → ~32):** refuses, by name, a span with sounding secondaries ("planned at S2, rendered from S3a").
- **`span_frame.texture_roles(spec, layout)` (~+8):**
  - builds `SpanRoles` from `texture.runner` and `texture.principal`;
  - read by `realize_span._build_span_ctx`, `spun_gesture.render_spun_span` and `spun_dialogue._walk_lanes`;
  - `companion_state`'s now-tautological assert is deleted;
  - the plan-time readers and the mix keep `span_roles`.

**Q1:** byte-identical on the sets plus K and the chromatic probe (it enters `realize_span` through `realize_authored.py:85`).

**Tests:**
- Must reject a secondaries-bearing span at render.
- A falsifiable fixture: a texture whose runner differs from what `span_roles` would derive renders its figure on the texture's runner.

**Docs:** §10 S2 build item (as built; the mix and the plan-time readers excluded); §4.7.

### S2.15: R, the dark reporter and its preregistration (tools only; written before any prelude3 plan exists)

**Files.**
- **`data/mined/nvoice/plan_census_3v/preregistration.yaml`:** sha-pinned, read first. It holds:
  - the bands, the stop rows, each band's n floor and definition tokens (the table below);
  - the **prelude3 overlay**: every key `prelude3.yaml` will carry that differs from `prelude.yaml` (`voice_count` 3, `texture runner_companions_3v`, `register_slice preludes_3v`, `consort harpsichord3`, `metre [4,4]`, the R10(a) `metre_exclude` and `contract swap_dialogue`).
- **`plan_population.yaml`:** genre `prelude`, seeds 1-24, key null. The overlay is applied by `plan_read(..., overlay=)`, S1.1a's pattern, so the tree stays clean.
- **CLI `tools/nvoice_s2_reporter.py`** (M008 opt-out):
  - draw path clean before and after;
  - one `plan_read` per seed;
  - the Items;
  - `predictions`, `negative_results` and `provenance` written last;
  - `register.dp_seconds` staged in a machine-stamped `diagnostics.yaml`, never in `predictions.yaml` (inertness L3).
- **Item modules `tools/plan_census_3v_{owner,roles,register,leash,alloc,artic,arcs}.py`**, each under 80 with a `*_test.py`. Independence (E007): the expectations are computed by the reporter's own backoff walk over the STAGED `texture_3v` tables. The R7(b), A2 and A4 checks call `census_nvoice_seats`' own row copies (`admissible_middles`) at the solved seats, beside production's validator in `report_only`.
- **The refusal diagnostic, on every refused window:** admissibility with the `reach` row removed, measured about the PHI home and about the ARC home separately (inertness M1). The failing row names come from production's own L030 message.

**Q1:** none (tools only). `plan_census_2v` re-stages byte-identical.

**Tests** (must reject):
- a self-check abort fed a schedule that disagrees with the law;
- a realised-rate recount that disagrees with `realised_rate`;
- a preregistration whose sha does not match;
- an overlay naming a key `OVERLAY_REFUSED` holds;
- a band computed under its n floor, which must report "unmeasured", never pass.

### S2.16: R-data, the reporter run staged

Run the reporter over `prelude` + overlay, seeds 1-24, and stage `data/mined/nvoice/plan_census_3v/`. Hard stop 1 is decided here, on a clean committed tree, with the reach diagnostic staged either way. Log.

### S2.17: `prelude3.yaml`, the roster audit and the planner-level test (only if S2.16 staged zero refusals and no ladder stop)

**Files.**
- **`data/genres/prelude3.yaml`:** `prelude.yaml`'s keys plus exactly the registered overlay. A test asserts the merged genre keys equal the overlay: that is a consistency check against the registration, not a golden output.
- **`tools/nvoice_plan_3v_test.py`** (M010: parameterised over live device_schedule genres whose preset has `voice_count ≥ 3`, never naming prelude3). It plans through `nvoice_plan_read.plan_read`, which holds compose's register call, so there is no third copy (tests L3). Seeds 1-24. It asserts:
  - no refusal;
  - the palette is exactly {(4, 4)} in both modes;
  - one R per body bar;
  - secondaries seated on every non-solo span;
  - presence;
  - every drawn tie proved by the script;
  - one quality owner per quality slot.
- **The roster audit, derived by grep** (`genres_on`, `spun_plans`, `GENRES_DIR.glob` in `tests/` and `tools/*_test.py`), with the changes identified so far:
  - `brief_resolver_texture_test:177-190` writes a synthetic other-contract twin when no shipped one exists for the voice count;
  - `nvoice_s1_1a_reporter_test:216-221` reads the arch genre's OWN `register_slice`;
  - `nvoice_plan_blocks_test:184-195`: `device_blocks` reads the preset clock (S2.5);
  - `solo_tacet_test`, `final_seat_test`, `close_coverage_guarantee_test` (predicted pass: the 3-voice close row already serves sinfonia and the 3v canons, and the union seat only widens the range; red = stop), `register_regime_test`, `brief_round_trip_test`, `reaper_render_test`, `consort_hand_binding_test`, `texture_plan_test`, `pedal_holder_plan_test`, `owner_schedule_same_tree_test`, `texture_trace_test`, `register_frame_in_plan_test`, `brief_keys_test`, `genre_block_keys_test`, `consort_mix_test`, `instrumentation_playability_test`, and the publisher tests.
- **§10 S2 "As built / Measured".**

**Q1:** byte-identical on N=2 (a new genre file only).

---

## Predictions and the reporter columns that test them

All bands are read from staged data by key. Every definition is a preregistration token. Refused seeds are excluded from every band and counted. Each band declares an n floor, and below it the band reports "unmeasured".

| §10 S2 prediction | Artefact.column | Definition (default) |
|---|---|---|
| **Refusals** (registered EXPECTED outcome) | `register.refused_seeds` (stop row: must be 0) | Per window the admissible share is bracketed [.803 at HEAD's principal, .96 unleashed] (census ruled cell) and lowered by the arc displacement. Predicted: at least 12/24 seeds refuse, so hard stop 1 is expected. |
| One R per body bar; roles constant per span; owner changes at span starts | `owner.self_checks` | Instrument abort: `device_blocks` (a)(b)(c) with the preset clock threaded |
| Realised rate equals the rate its P gives | `owner.realised_equals_law` | The reporter's independent recount against `owner_clock.realised_rate` at the matched P |
| At least 16/24 in Bach's q10-q90 | `owner.in_band` | S2.0's `trading_rates_outer` quantiles, whole-piece scope; `trading_rates` and trade-only beside |
| C/H shares within 2 SE | `roles.share_vs_expected` | BAR-weighted plan shares against the reporter's own walk over staged `secondary_roles` (plan vocabulary), weighted by span bars; binomial SE at the pooled n |
| Zero order violations; companion_runner at R7(b), pedal included | `register.violations`, `.rows_by_class_state_kind`, `.margins` | The census's independent `admissible_middles` at the solved seats; production validator beside; pedal reported separately |
| Middle lower under a top runner than under a bass runner | `register.mid_target_by_state` | Mean w=0 target on every seed with BOTH states, spun windows; pedal separate. At risk if phi is backed off (open question 11) |
| Outer seat span matches the census cell | `register.outer_span` | Plan-side: the share of state windows whose solved principal sits 12 from the runner root; the share of outer spans ≥ 24; the median. Each band is the census's [leashed, unleashed] bracket for the ruled cell (k1 [.579, .628]; median [12, 24]), unweighted, SE declared |
| Leash disagreement | `leash.disagree_count` | A measurement; the joint cost is staged beside it |
| Companion pcs distinct ≥ 80% of strong window starts; doublings on the bass pc; one owner per slot | `alloc.*` | Over the companions only (principal and secondary), at window starts on beats 1 and 3. A3 is built (S2.12), so the band has a mechanism |
| Tie shares within 2 SE; all-voice downbeat ≤ Bach + 2 SE | `artic.tie_share`, `artic.downbeat_all` | Referent `attack_given_tie_legality` (the reporter's own walk); the S2.0 all-voice downbeat share |
| Attacks per bar within Bach p10-p90 | `artic.attacks_per_bar` | Secondary: the R10 pool's per-piece secondary-C density. Principal: its strike rule against `density.yaml` plan vocabulary. Lift bars exempt; runner excluded |
| Arc direction honoured, exceptions traced | `arcs.honoured` | The sign of (last − first) solved seat on rise/fall turns of at least 2 bars. Each exception is matched to its S2.13 trace line, with the rows the reporter re-evaluates at the goal seat |
| Ladder ≤ 1/24; top > 60 > bass | `ladder.*`, `register.medians` | Runner median = its root seat |
| DP ≤ 2 s | `diagnostics.dp_seconds` | Machine-stamped, outside `predictions.yaml` |
| (Diagnostics) | `register.refused_windows_reach_off_{phi,arc}`, `register.principal_yield`, `owner.t_to_runner_handoffs`, `close.drawn_final`, `close.holdable_at_r8` | The reach ruling's data; the principal's seat changes against a principal-only solve; T→runner hand-offs (counted); the seeds S3e's filter would redraw |

**Rows that read the close:** `_stamp_close_handover`, the body floor and `refloor_final`, all inside `attach_register_plan`. The DP spans, the ledger and every band above read the body only. The close is drawn unfiltered at S2, and `close.holdable_at_r8` names the seeds whose final S3e will change.

## Hard stops, and what the session does with the operator away

1. **Any plan-time refusal (L030) at S2.16.**
   - Stage every refusal with its stage, where it was raised, the failing rows, and the reach-off diagnostic about the phi home and about the arc home.
   - Relax nothing, and do not land `prelude3.yaml` (S2.17).
   - Hand over the reach question, drafted at S2's start: hard as §4.5 states it, or the reach as the ranked home window that risk 4 describes, with geometry admitting 1.0.
   - S3 does not start.
2. **A ladder firing that HEAD's rungs cannot clear.** Stage and stop. A ladder redesign is its own ruled stage.
3. **Registered stage stops:**
   - S2.0 or S2.2: an existing value moves (#0523-class).
   - S2.1: the clock stop. Hold S2.5's N=3 rows; build only inert commits; raise risk 11.
   - S2.16: a failed band. Record it and hand over. S2.17 lands only on zero refusals, and S3 does not start.
4. **Any N=2 byte moves in a Q1, or any re-stage moves outside its predicted diffs.** Stop, revert, report (risk 10).
5. **No confirmed commit authority for S2.** Stop before S2.2.

## Risks

- **The reach row refuses (expected).** The diagnostic is staged. The question goes to the operator at S2's start, so his ruling may land before S2.12.
- **The clock proxy.** S2.1 measures prelude's blocks; S2.16 re-measures on the overlay's own 4/4 blocks.
- **Phi under the literal §4.5 backoff.** With the bass state at the pooled .5425, the arithmetic (ear home 52/76, runner lane centres about 77/45) puts the middle about 62 under a bass runner against about 64 under a top runner. That reverses a registered prediction. This is why open question 11 defaults to each state's own rows.
- **Co-equal joint nodes let the principal's seat yield to the middle's home.** R9(a) is ruled at render; `principal_yield` measures it.
- **A007 restatements:** `PRINCIPAL_STATE_BY_STRIKE` restates the families at plan grain. The census's geometry and row copy are kept on purpose, as the independent cross-check.
- **Census re-stages are slow** (S2.2: the seat census enumerates about 1.6M windows). They are budgeted, never skipped.
- **The register commits (S2.12, S2.13) are inert** until S2.16. Their must-reject fixtures carry them.

## Open questions and the defaults the session takes

1. **Commit authority:** S2 commits only under an operator-confirmed standing approval. Without one, S2.0 and S2.1 are staged uncommitted and the session stops before S2.2.
2. **Reach:** hard, as §4.5 states. Raised at the START with the census bracket; the reach-off diagnostic is staged.
3. **Rate → P:** (b) realised-rate matching (§4.4:1041's warning, and what the prediction measures). (a) is staged beside it.
4. **Clock population:** Bach's outer-only trading per-piece rates. Q4's exception is read as covering the trading subset of the same 13 pieces. Rows unweighted.
5. **Coprime key:** the law's constant, not a preset field.
6. **Role vocabulary:** R′ and T excluded and counted (§8 item 4); sequence leaves dropped (R15(a)).
7. **Pedal span key:** the modal holder (walk→C, drone→H; a tie goes to the first bar's class). The device table's "C line" is read as the expected outcome.
8. **Hold draw:** `attack_given_tie_legality` at legal positions, refined by the legal-only exchange cell where that cell is kept; an illegal position is an attack. `after_last_live_window_start_state` is not promoted (unruled, no reader).
9. **Arcs:** one per owner turn; `trough` and `other` excluded; a 1-bar turn is `level`; drawn post-gather.
10. **Node shape:** joint per (bar, w), co-equal. No lexicographic R9(a) term.
11. **Phi:** each lone-runner state on its OWN rows. §4.5:1106's "(8 pieces, backed off before use)" has no continuous form in the design, and read literally it contradicts §10 S2's own prediction. Raised with the arithmetic.
12. **Phi feasibility:** checked at the arc draw with the DP's inputs. An infeasible start home is a named L030, with no phi redraw after the spans exist. S0's quantiles predict it never fires, and the reporter counts it.
13. **Member window:** a point (seat, seat).
14. **A3:** built hard, as §4.5 and §4.8 state it (distinct, else the bass pc).
15. **Quality owner:** drawn over the non-runner carriers (§4.8). The non-owner excludes the quality pc at strong starts; the owner's claim stays ranked (S3).
16. **Density population:** the R10 pool's per-piece secondary-C densities.
17. **R14:** built at S2 (S2.6). Ruling (i) stays at S3e.
18. **The R8 span:** `constants_texture.R8_HAND_SPAN`, read through `playability_inner_seat.inner_seat_reach`, keyed by `inner_seat`. The instrument file keeps 10 for every other genre.
19. **`SOLO_LOWER_VOICE_PIECE_SHARE`:** stays scalar, a decision under delegation. The ruled default says "N-keyed at S2", but no N=3 piece share exists. Raised.
20. **"A T seat is never the next runner":** not built. It CAN fire, on a bass-led solo followed by a top-restarting trade block, and the fix is unstated design. Counted as `owner.t_to_runner_handoffs` and raised.
21. **RQ9 `texture_grammar_2v`:** blocked on a `floor_exception` ruling (15 < 16). Raised.
22. **Keeping prelude3 from composing:** the render guard (S2.14), plus `prelude3.yaml` landing last (S2.17). No shelving: a shelved genre is refused by `resolve`, so the reporter could not plan it either.

## Parts of §10 S2 that are stale at HEAD

- **"Starts after S1 merges … rebased":** moot. S1 landed stage by stage, and S1.6 clears S2.
- **"Promotable as they stand":** false for:
  - the companion profile (no ruled-pool record);
  - the clock (rates, not periods; the lone-middle and "none" pairs);
  - the texture tables (R′, T, mixed-legality exchange; `attack_given_tie_legality` unnamed);
  - the frame (reader refuses three ranks and triples; header stale).
  The quoted hold-exchange numbers predate `038f5f0c6`.
- **"Context rows priced at their own nodes":** the principal's chain survives, but the secondary's cross-bar edges do not. So the nodes are built joint, per (bar, w).
- **The build list lacks A4 (and A3's mechanism).**
- **"Zero L030":** the census brackets per-window admissibility at .803-.96.
- **R14 "built at S3":** the frame's home band needs it at S2.
- **The trace LEGEND:** S3's. The N=3 turn-line text is S2's (D003).
- **"The render reads its seats from SpanTexture":** built; the mix and the plan-time readers keep `span_roles`.
- **Salts:** `SEED_REG_RANK_GAP_SALT` has no draw; 787 is new.
- **"Planner-level test":** it must reach the register step (`plan_read`). It lands last, after the overlay measurement.
- **The hold exchange's "other secondary's pattern":** does not exist at N=3.
- **§4.3's single `texture_grammar.yaml`:** a directory.
- **The draws "before the solve":** the grid-reading draws run after the gather.

---

## Critic points folded in

- **Inertness H1 / law 16 (the grid read before the gather):** verified at `device_schedule_model.py:361/:369` and `device_schedule_gather_harmony.py:90-103`. The grid-reading draws move post-gather into `_finalize_plan` (S2.9, S2.11). The role draw stays in the stamp chain. Both docstrings are edited, and a gather-bar must-reject is added.
- **Inertness H2 / tests H1 / law 6 (the commit order cannot absorb the predicted refusal):** verified, and it is worse than stated. `solo_tacet_test.py:72` sweeps `attach_register_plan` over every spun genre at seeds 1-24, and the dirty scan covers `data/`. Fixed with the registered overlay (`plan_read`, S1.1a's precedent): R, then R-data, then the genre file and the test last. The reach question is raised at the start.
- **Inertness M1 / law 5 (the census comparator):** verified (`census.yaml:13419-13423`, `share_admissible_at_head_principal` .803; unleashed .96). The refusal prediction is registered as a bracket lowered by the arc. The diagnostic reports the phi home and the arc home separately.
- **Inertness M2 (the outer-span quantities):** the plan-side definitions and the [leashed, unleashed] brackets are declared.
- **Inertness M3 (the A3 band had no mechanism):** A3 is built as §4.5 and §4.8 state it, and the band is over companions only.
- **Inertness M4 / law 9 (tracing):** the N=3 turn-line parts are built with the draws (level and n for kept cells). The arc outcomes are `trace_register` lines, and the reporter re-evaluates the rows. Only the LEGEND stays at S3.
- **Inertness M5 / tests H2 / tests L2 (re-stages and the retired reader):** the S0 tools are ported onto the production loader in S2.2, and every census they feed is re-staged with its diffs predicted. The S1.3/S1.4 plan tools are re-pointed in S2.13.
- **Inertness M6 / law 14 / tests M3 (the referents and self-reference):** `density.yaml` gets a plan-vocabulary re-read; the R10-pool density is the secondary referent; shares are bar-weighted; expectations come from the reporter's own walk over the staged tables; the rows come from the census's independent copy.
- **Inertness M7 (the clock scope):** the outer-only pair reading and the stated pair definition are added in S2.0.
- **Inertness L1:** names are passed and the grammar is loaded after the early return; an N=2 must-accept is added.
- **Inertness L2:** K and the chromatic probe are added to S2.10, S2.12, S2.13 and S2.14.
- **Inertness L3:** `dp_seconds` goes in `diagnostics.yaml`.
- **Inertness L4:** n floors, the handling of refused seeds, the both-states filter, and pedal reported separately.
- **Inertness L5:** `texture_2v` is re-staged; the frame promotion keeps its staged provenance pointing at the promoted path.
- **Inertness L6 / law 11 (the R8 span):** one production home, `constants_texture` plus `inner_seat_reach`, keyed by `inner_seat`. The census re-points to it.
- **Inertness L7 / law 18 / tests M4 (salts):** every salt is registered in its own commit, the 769 stride is named (secondary index, 769..771) and put in the expansion test, and 787 is added to §4.3.
- **Inertness L9:** the halving key is required and its value nullable.
- **Law 1 (the phi home formula):** one `phi_home(bass_side, top_side, phi)`; the draft's formula was wrong under a bass runner.
- **Law 2 (the hold draw's table):** `attack_given_tie_legality` is promoted and drawn; the exchange is re-staged legal-only and used as a refinement only; tie-share referent fixed.
- **Law 4 (two geometries):** the frame-outer-home feasibility is deleted; feasibility is checked only with the DP's own inputs.
- **Law 7 (R′):** R′ is excluded and counted, not folded into C.
- **Law 8 (the clock gate and the map):** a clock stop holds the rows; map (b) is the default; the L028 declaration is stated.
- **Law 10 (silent empty defaults):** each field is keyed iff there are sounding secondaries and lands with its draw; `members` and `quality_owner` are required; principal lanes carry chord pcs.
- **Law 12 (items the draft overrode silently):** SOLO scalar, RQ9 and the T-seat rule are each recorded in the commit that decides it and raised.
- **Law 13 (half of it):** the non-owner excludes the quality pc at strong starts.
- **Law 15:** the pedal runner seat goes in `register/span_frame.py`.
- **Law 17 / tests M5 (vocabulary):** `vocabulary.md` gains runner, principal, secondary, companion, hold pattern, quality owner, companion arc and inner seat, and the texture preset's fields.
- **Law 19 / tests M1 (the roster audit):** derived by grep; the three known breakages are named with their fixes.
- **Law 21 / tests M8 (M008):** every touched module's count is stated; `InnerRank` is split out to make room for its asserts; the promotion writers are held under 80.
- **Law 22 (silent backoff on an unknown label):** variable domains are stored and asserted.
- **Law 23 (half of it):** the close-dependent rows are listed, with the `close.holdable_at_r8` diagnostic.
- **Tests H3:** the fixture rewrites are listed in S2.5.
- **Tests H4:** the clock is threaded through `block_roles`, `planned_roles`, `swap_blocks`, `roll` and `device_blocks`, with a disagreement must-reject.
- **Tests M2:** S2.0's prediction is stated over catalogue triples, with the id lists as expected diffs.
- **Tests M6 (missing must-rejects):** added for the instrument aborts, the preregistration sha, rhythm and entry, render-vs-`span_roles`, and a non-tautological pedal seat test.
- **Tests M7 (commit authority):** a stated procedure and stop.
- **Tests L1:** the `columns` order is a property test, and the union range is derived from the hands.
- **Tests L3:** the planner test goes through `plan_read`, so there is no third copy.
- **Tests L4:** subsumed by law 8's fold.
- **Law 20 (the stated reason):** the reason is corrected (see "refuted" for the shape).

## Critic points refuted

- **Law 20, "keep the design's node shape":** the principal's chain does survive the design's shape. But the solver prices edges only between ADJACENT spans (`register_script_solve.solve_placements`, `zip(spans, spans[1:])`; `_edge_cost` over shared voices). With a principal-only node between the secondary's (b, w_last) and (b+1, w0), there is no edge for the cross-bar tie row (§4.5:1145), the approach row or the parallels. The joint shape is therefore required, for the secondary's sake.
- **Law 3, "follow §4.5:1106 literally (bass backed off)" as the default:** the parenthesis is ambiguous. §4.3's backoff rule is defined for proportions, and its natural continuous analogue KEEPS the bass state (|Δ| .151 > .118). Backing it off to the pooled .5425 reverses §10 S2's own "middle lower under a top runner" prediction (Risks arithmetic). The default is each state's own rows; the literal reading goes to the operator. The critic's refutation of the draft's invented rule is folded.
- **Law 13, "draw over the full carrier shares, runner included; restrict the owner's members to the quality pc":** §4.8:1336-1338 says the runner owns a quality pc it SOUNDS, read in-window from the frozen runner at render (OD-1), and the plan draws "from S0's non-runner carrier shares". The owner's claim is "a ranked want", so restricting its members would harden a ranked key (risk 4). Only the non-owner exclusion is folded.
- **Law 1 / law 4, "the census tool reads the production phi_home":** the census stays the S0 record and the reporter's independent cross-check, which law 14 and tests M3 themselves ask for. Its formula is already the correct one (`census_nvoice_seats.py:435-436`). A single home for an algorithm must not remove the only independent check. A CONSTANT (the R8 span) is different, and it is re-pointed (L017).
- **Law 16's alternative, "draw arcs in the stamp chain; the frame exists before build_spans":** `formal_planner.plan` passes no frame to `model.build_spans` (`:425-438`; the `CompositionModel.build_spans` signature). The arcs also need the post-gather grid (inertness H1). The docstring edit is folded.
- **Inertness L8, "keep R14 at S3":** its premise is right (the census compass is already the union), but R14 still moves S2's plans. The middle's frame home is band-conditioned on the voice's own `planning_low/high()` (`register_frame_draw.py:119-121`), which is the right-hand tessitura under `keyboard_scoring`. So R14 at S3 would redraw every S2 middle home. The corrected premise is folded.
- **Law 6, "the plan builds 15 commits into a stop it predicts" (as waste):** the machinery is reach-agnostic. Exactly one named row reads the reach, and every other commit is S3's prerequisite whatever the ruling. The reorder and the early raise are folded; pre-deciding the reach as ranked is not, because it would override §4.5's explicit candidate text without the operator.
- **Law 23, "pull the (i) filter forward":** no DP span, ledger row or band reads the drawn final (list above), and (i) is a close-render ruling that S3e carries with the bass-ceiling count. The dependence list and diagnostic are folded instead.
- **Law 12, "N-key `SOLO_LOWER_VOICE_PIECE_SHARE` now":** keying it needs an N=3 piece share, and none is staged. S0's D.solo counts (§3.5:595) are 2-voice bar counts. The key would restate the N=2 value (L017) or be invented. It is recorded as a delegated decision and raised.
- **Tests H2, "keep the miner writing to the staged directory; let the one `git mv` be the promotion":** the promoted artefact's header must name its production reader and the R7 ruling, and generated artefacts are regenerated, never hand-edited. The miner writes the artefact at the promoted path, and its report, preregistration and provenance stay staged.
- **Tests L3, "add a register-stage prefix to `spun_plans`":** that would still be a third copy of compose's register call. The test instead reads through `nvoice_plan_read.plan_read`, which already holds it.
- **The draft's own "A3 cannot bind" (open question 13):** withdrawn. As a PREFERENCE order ("distinct, else double the bass pc", §4.8), A3 binds whenever a distinct member passes the other rows.
- **Inertness, "no way any S2 commit moves an N=2 byte" (as a verdict, not a critique):** accepted. The additions here (the post-gather pass, required lane fields, the R8 constant, the renames) are each predicted inert and carry their own Q1 or re-stage.
