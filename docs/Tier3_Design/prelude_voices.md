# Prelude voices: the keyboard-prelude formation on the parts core (runner and companions, 2, 3 and 4 voices)

## 0. Status

- **Revision 12 (2026-09-28). This document is now the KEYBOARD-PRELUDE FORMATION on the parts core**
  (`nvoice_parts.md`, "the design"; its staged build is `nvoice_parts_build.md`). The design moves this document's
  one formation -- one player, two hands, the parts kept in order -- out of the code and into data
  (`data/formations/keyboard_{2,3,4}.yaml`), and replaces every rank-keyed piece of the N=3 and N=4 design below
  with part-keyed machinery that serves every formation. **What stands:** the S0-S1.6 record (§10 S0-S1.6, as
  built and measured), the corpus facts (§3) as keyboard evidence, the rulings (§9, all sets), the N=2 behaviour
  exactly (every restatement stage of the core is proved note-identical on Q1's sets), and §7's distinction from
  the rejected routes. **What is superseded, section by section, is §0.1 below**; each superseded section carries
  a one-line marker pointing there. Nothing here is deleted: a superseded passage is the record of what was
  designed and why it was replaced. The line of work formerly called S2-S5 continues as the core's stages KB3
  (keyboard N=3) and KB4 (keyboard N=4), after the trio sonata (ruled the first formation). **[2026-10-06: KB3
  and KB4 WONTFIX by his ruling -- the N=3 register hit a structural wall, the runner's compass
  (`nvoice_parts.md` S10.2); the keyboard prelude stays two-voice in practice.]** *(Corrected 2026-12-07: the
prelude is two-voice by declaration, `data/genres/prelude.yaml` `voice_counts: [2]`, on the formation
`data/formations/keyboard_2.yaml`. KB3's dark code and its consort `harpsichord3_free` were deleted on 2026-10-07;
`keyboard_3.yaml` stays on disk, bound by no consort or genre, for the census's ruled hand span. `keyboard_4.yaml`
was never built: the four-part keyboard formations on disk, `keyboard_4_hands`, `keyboard_4_rh` and
`keyboard_4_woven`, serve other genres (the four-voice keyboard fugue and the `harpsichord` consort's four-part
entries). Every N=3 and N=4 passage below is design record. The `praeludium`
named throughout was deleted on 2026-11-25.)*
- **Revision 11 (2026-09-28). S2 is PAUSED and the N-voice core is rebuilt PARTS-BASED** (operator: *"n-voice
  is not just keyboards. in a 4-recorder consort, each recorder gets a crack of the whip as the piece evolves and
  voice-crossing is not only permitted but often desirable"*). A voice is a part bound to an actuator, never its
  register rank; roles rotate over every part; order is kept only within one body. The core is designed in
  `nvoice_parts.md`, and **this document becomes the KEYBOARD-PRELUDE FORMATION on that core** -- its rank-keyed
  pieces (the three-rank frame, phi, the inner seat as a hand, the six binary top/bass spots of §6) are converted
  inside that build, never left for a later S5. The 2026-09-28 rulings are in §9 (*Ruled 2026-09-28*). S0 and S1
  stand as built; S2.0-S2.2b's fates are ruled there.
- **Revision 10 (2026-09-23). S1.0 is BUILDING, one note-identical commit at a time.** P4 is complete: the
  operator approved prelude 15 on re-hear, so every referent seed is approved (§10 P4). The S1.0 build plan (20
  commits, each confirmed by its own Q1(c) read) was taken whole: the operator ruled its 18 questions at the
  recommended defaults, granted a standing commit-and-fast-forward approval conditional per commit, named S1.0's
  type module `common/domain_span_texture.py` (the W6 campaign's parked branch holds `domain_texture.py`), and ruled
  the merge order against the parked W3 branch independent (§9 *Ruled for S1.0*). §10 S1.0 is rewritten as the
  commit sequence, and the design's drift was corrected against master `00dd0d069` (§3.6, §4, §5, §12, §13).
  Landed: C1 `f6f2a4b51` (one span-render loop for both Forms; the stamp chain extracted), C2 `b188de55d` (span_roles keyed on named ranks), C3 `27f122714` (the owner schedule and its laws), each a 114/114 byte-identical Q1 read of P + A; C4 `38d35a199` (texture presets and the `texture:` key; P+A+I+X, only each `.brief`'s texture line); C5 `09403f24c` (SpanTexture and `plan_texture`; only the P/A `.trace` texture lines); C6 `4ae234615` (`holder_by_bar`: the planner draws each pedal bar's holder, the render reads it and asserts the phrase index; `FigurationSpec.companion` and the SpanRecipe's Locus fields retired; the stall detector re-armed on the holder voice, held pedal bars exempt; P + A 114/114 byte-identical, the census re-staged); C6b (the figure-family names stated once, `common.constants.FIGURE_FAMILY_*` / `SPUN_FIGURE_FAMILIES`, replacing string literals in eighteen modules, and the device policies read as `POLICY_*`; P + A + I + X byte-identical); C7 (`dropped_after_render`: the plan marks a D.solo span's non-runner by the render's own rule and the span loop drops what the plan marks; P + prelude 14, 19, 22: notes byte-identical, only the solo turns' trace lines restate their principal, landed `b9687ada9`); C8 (the register frame drawn in `formal_planner.plan` before the spans, carried on `FormalPlan.register_frame`, read by the register plan; P + I + X + the invention 1000-1024 refusal census byte-identical, landed `a87b702fc`); C9 (the rank-row frame: the two 2-rank artefacts re-keyed by hand to `schema: ranks`, one loader at every N, `RegisterFrame.inner`; P + I byte-identical, landed `5cce619fe`); C10 (the shared pair seat: `realizer/spun_seat`'s `_bar_bases` and `_support_octave` moved to `register/support_seat.py` as `pair_seats` (the develop-span assert with it) and `support_octave`, `realizer/realize_window.py` moved to `register/chord_window.py` (RQ11), `register.skeleton.root_degree_in_frame` public; the render, the census tools and the tests read the public names; P + A byte-identical, landed `f884a0383`. The old names stand elsewhere in this document as written before C10); C11 (the DPSpan hooks, inert: `admissible`, `edge_admissible`, `free_voices`, all None, filtered and priced in `register_script_solve`, and the empty-span L030 assert, RQ12; I + prelude 1, 3 byte-identical, landed `f9cb64fa4`); C12 (`RegisterScript.later`: a split spun bar's later principal windows, derived by the render's own seat rule (`register.support_seat.pair_seats_at`) in `planner/register_later_windows.py`, attached by the solve and the ladder, read by nothing yet; `window(w=...)`; P + I byte-identical, R2 identical, landed `c7627db3e`); C13 (the pair rows: one `order` row per (pair, bar, window) both voices are scripted in, class `line_line` at bound 8, S1's unread `clearance` row kind folded into it; the validator reads `row.bound` at w=0; I + P byte-identical, landed `854591961`); C14 (the lane door: `WindowLane` in `common/domain_lane.py`, `GaitVariant.lanes` replacing `walk_targets`/`walk_window`, `planner/register_lanes.py` taking over `_walk_targets`/`_stamp_walk` (register_driver_step 80 -> 62); the seat and the moving peer read the lane of the chord window they render; P + A byte-identical, landed `fc9d69ce0`); C15 (the close line-source rows: `data/cadences/line_sources.yaml` and `cadence/cadence_line_sources.py`, read by the draw, `final_drawable`, `refloor_final` and the finals census; `_appropriate`'s dead N-branch deleted; the full Q1 set byte-identical, landed `dba9963a3`); C16 (`RetrievedFinal.line_source`: each walk stamps its row and the final refuses a row its lines cannot come from; the seat, the floor walk and the render read the final's row; the walks move to `cadence/cadence_line_walks.py`; the full Q1 set byte-identical, landed `23a7dc7f9`); C17 (the close mean over every line and the handover gate over every present voice: `_octave_shift` takes one target per line, the render passes them only where the gather covers every seated voice, and `_stamp_close_handover` hands over only then; P + I + X byte-identical, landed `d61035857`); C18 (the checker's runner seat: `check_piece(runner_by_bar)`, built by the driver from the span textures, so `bar_shape_repeat` reads each bar's planned runner, never across a runner change, and leaves the close unaudited (RQ5); P + A byte-identical, no warning moved, landed `fa0185af1`); C19 (voice names from the layout: `vocab.voice_full(voice, layout)`, the fault detail, console, trace and header gloss naming each voice by its rank at the layout's count, and the whole-texture phrase by the count too; the full Q1 set moves only the 3-voice pieces' fault text, as RQ6 predicted, landed `f3ee4912c`); C20 (planned staff homes: `output/staff_home_planned.py`, threaded `engrave_score` -> `resolve_layout` -> `assign_staves` -> `_grand_staff`; a texture preset's voices take their home staff from the frame's home centre, prelude_arch by rank order (RQ3); predicted from the BEFORE `.note` and confirmed: no staff home moves in P + A, landed `cca3f694d`); the RQ18 Chaz pass over the stack (2026-09-24, three slices), its findings fixed in C21 (the plan's single statements: the solo drop off the owner schedule's `solo` turns, the mix's carrier through `span_roles`, the preset's device table and clock rows against the Form, every seated voice planned, one family per span, one frame predicate `ResolvedBrief.draws_register_frame`; landed `82ebd3bec`); C22 (the close, checker and output findings: the close render reads its row's flags as the draw does, a partial gather refused, the duplicate-key gate on the preset and frame loaders, the header's top rank, the unison wording; landed `d5bddf570`); C23 (A1's home the one home the writers read; the layout's names as constants; landed `8c2498f1c`); C24 (the register findings; R3 per chord window; landed `647f7eede`). The surfaced pre-existing faults, fixed on the way: seven pitch tables re-typed in tools (`897798d3e`), the trace's widened-panel labels (C26, `90e91e599`), LilyPond rests on their tagged staff (C27). C28 (the register's entry at every carrier change between adjacent spans, `1a164c810`); C29 (the figuration walk's apex decided where its seat is chosen: the walk DPSpan's `admissible` hook reads `RegisterFrame.breaks_apex`, the predicate the validator's row reads too, so rung 1 no longer drops every bar's top seat for one bar's breach; §4.5 DPSpan); C30 (the moving peer never rubs a semitone against a figure note sounding while it sounds, where another note will do: `spun_vertical.semitone_rub_pcs` and a `rub` key between the safety keys and `in_window`, `PIECE_RUB_SEMITONE_CLASSES` stated once; Chaz's F, measured on scratch copies before the build). Carried to the operator: the live prelude figure pool has drifted from its re-mined source vocabulary (`prelude_cell_pool_test`), an ear-gated re-promotion. S1.1a (prelude_arch onto the register plan): the dark reporter (`c1a5d51fa`, its measurements `e848e1f83`, `0f921d814` and `295be487d`) and its S1.0 prerequisites C28, C29 and C30 landed; the build, commit S, is §10 S1.1a "As built". S1.1b (companion semantics read no Form flag) landed, measured byte-inert on the arch population (§10 S1.1b). S1.3 (plan-hard seat clearance): the dark reporter (R, R-data), B1 (A1 on the walk, where its seat is chosen), B1b (the principal_runner ledger rows), B2 (the render seats on the lane; the relaxation deleted) and D (census (i) re-staged) landed (§10 S1.3). S1.4 (D.solo non-runners tacet): the dark reporter (R, R-data), B1 (the tacet seat not rendered; `dropped_after_render` retired), B2 (the re-entry event; its next-runner rule withdrawn by ruling), B3 (the tacet seat not scripted; presence asserted) and D (census (i) and (iii) re-staged) landed (§10 S1.4); S1.4 moved no note. S1.5a (the spun CompanionState): R0 (the exact MIDI-to-position inverse), R (the companion thread, inert) and R-data (measured: 13 of 57 plans move, 2-11 notes each; the seat-choice stop stands on the leaping bass) landed; its audible commit B waits on the operator's leaping-bass ruling (§10 S1.5a). S1.5b: R0 (one voice-keyed seam carry, byte-identical), M (the seam reporter) and M-data (2 of 683 seams would act; the veto's ceiling is 10 notes against E011's 330, so neither the veto nor the walker seed is built) landed; S1.5b moved no note. S1.6 read the approved set (0 errors; Bob 2/16; Chaz: no S1-introduced fault class) and delivered it for the operator's whole-set hearing (§10 S1.6). **Next:** S2 (the N=3 plan, dark).
- **Revision 9 (2026-09-23). S0's N=2 CENSUS HALF, (i)-(viii), is BUILT and staged** under
  `data/mined/nvoice/plan_census_2v/` by `tools/research/census_nvoice_plans.py`, over 82 plans (prelude 1-24,
  praeludium 1-8, prelude_arch and invention 1000-1024) on master `aec053330`. Every pre-registered band
  holds and the (v) stop does not fire. The census reads HEAD's own plan functions through a tools-side mirror
  of `driver.compose`'s plan prefix, proved plan-equal to a real compose on one seed of each genre. The build plan
  found ten questions the design left open (R1-R10). They were taken at the plan's recommended defaults
  under the operator's delegation, and the (v) hard stop was given an operational test; both are stated in §10 S0
  and copied into the registration. Two statements here were stale and are corrected: only the figuration
  chain can refuse a register plan (since `59cfc1a03`), and 21 code cites had drifted. Outcome and definitions:
  §10 S0, *S0 N=2 census*. P4 is recorded as heard: the operator approved its baselines on 2026-09-18 for
  prelude 1-5 (§10 P4). **P4 heard 2026-09-23:** seeds 8 and 23 approved; 15 refused, fixed, and approved on
  re-hear (§10 P4). **Next:** S1.0.
- **Revision 8 (2026-09-21). The PREDICTIONS left the code too (finding #0524), byte-neutrally.** The
  2026-09-18 ruling moved which movements a measurement reads; it did not move what the design PREDICTED,
  and the bands below were still python tables whose own comment said *"nothing but the design edits this
  table"* -- which is the defect stated exactly, since editing them was a code change. Each S0 topic now
  carries its own `data/mined/nvoice/<topic>/preregistration.yaml`, read BEFORE the corpus is opened and
  refused if the tool does not implement it, following the pattern `quotes_4v` already set: the §10 S0
  bands and the §3.2/§3.5 design values for `texture_2v` / `texture_3v`, the home / G3 / middle-dock bands
  for `frame_ranks_2v` / `frame_ranks_3v`, R15's E1-E5 for `sequence_trio_3v`, and §3.4's own ten-cell
  PRIOR under its own descriptor, `finals_census/prior_sec_3_4.yaml` (a prior is a previous measurement's
  ANSWER, not a population, so it is not in `data/selection/`). **No measured value moved: every one of the
  56 regenerated artefacts is byte-identical**, proved by deleting them and re-running each tool against a
  baseline taken from the unchanged tools on the same corpus. What stays code is what the tools EXECUTE --
  the band test, the verdict rule, the class tokens the staged tables are keyed by -- for the reason
  `tools/research/nvoice_rank.py` states. Shared vocabulary folded with it: the companion class
  `runner`/`principal`/`secondary` and §4.4's `principal_rank` rule had three homes and now have one
  (`nvoice_rank`), and the p10/p50/p90 quantile had two implementations and now has one
  (`texture_grammar_stats`, which `mine_register_common` delegates to unrounded).
- **Revision 7 (2026-09-18). The SELECTION DATA left the code (operator ruling); P1 and P2 done; S0's corpus half built, its defects fixed and re-verified, uncommitted; all six S0 rulings taken; no src built.**
  - **Operator, 2026-09-18, verbatim:** *"tools
voice_corpus is a huge hard-coded mess, this must be yaml data, not code, the follow-up aim is to make the entire engine n-voice capable for all genres. fix this first."* Done, and §10 S0 records it: **`data/selection/`** holds the pinned populations with the recipe that re-derives each, and the bar-role thresholds, selection families and named selections that judge a movement; `tools/research/nvoice_corpus.py` is a 26-statement FACADE over sixteen siblings, each under M008's cap, and its opt-out marker is gone. **No measured value moved** -- every population reproduces on its design bar count and every population row is field-for-field what it was, and 62 of the 66 staged artefacts are identical bar the corpus stamp, the other four differing only in a cite string, a finding number and the Q4 waiver's single spelling.
  - Consequences for this design: **`LINES4_VOICES = 4` is gone** -- the line census takes the population's own `voices`, where it used to be handed the count and ignore it, so a five-line census is a YAML edit (§3.3, §6); a **twelfth population** (`accepted_2v_preludes`) is declared like the other eleven and so joins the re-derivation and the metre-change census, closing the hole §10 S0's Still-open list reported; and `nvoice_corpus.QUALITY_INTERVALS`, a second copy of `theory.chord_spelling`'s table that omitted `augmented`, is folded into that one home.
- **Revision 6 (2026-09-17). P1 and P2 done; S0's corpus half built, its defects fixed and re-verified, uncommitted; all six S0 rulings taken; no src built.**
  - **P2 landed** on master as `975e5b9e` (close-draw guarantee: `cadence.final_coverage.final_drawable`, surface filter by body currency, `theory.cell_attack`, prelude 2/2 and 9/8 unlocked, compound-metre tempo). **P1:** `s/prelude-voices` rebased onto `7f1345eb`.
  - **Findings since revision 4:** #0480 (degree_in_key lets a raised lower degree win) is FIXED in this worktree, uncommitted and not this design's work. #0484 is filed: the #0461 cello-split rebuild moved every movement id from about 375 upward by +37, so staged slices and the wf1-wf3 probes address other music by id. §3 was measured before the rebuild and stands. S0 selects by (catalog, number, ordinal) against the live DB and never by id.
  - **S0 corpus half** (populations, texture N=2/N=3, rank frame, seat census, Q3 quote test, sequence trio, companion profile, finals census, checker calibration, B3 change beat). It is staged under `data/mined/nvoice/<topic>/` (live DB stamp 2026-09-17T15:23:02) by tools in `tools/`. Every design-critical number was re-derived by an independent verifier. The results and their consequences are marked **S0** in §3, §4, §6 and §9-§10. **Its artefact defects were fixed and re-verified on 2026-09-17**: every re-staged artefact carries a `restaged` note listing what moved, what was added and what was deliberately left, and each fix was checked by an independent verifier. What the fix workflow left open is in §10 S0. **S0's N=2 census half, (i)-(viii), was not built then; it is since revision 9 (§10 S0).**
  - **Hard stops fired, and the rulings they drew:** §9 "Ruled after S0". All six are taken (2026-09-17): **R7(b)** on the all-sounding bar set, **R10(a)** {4/4}, **close playability (i)**, **R15(a)**, **R11(iv) keep the tiers**, **P3** audio-only records with the P4 prelude baseline as the referent.
  - **Next:** S0's N=2 census half, and P4's baseline hearings (the prelude baseline is now S1's referent); commit S0 on approval; then S1.0.
  - **Revisions 1-2** combined four candidate designs. Three adversarial critiques (bolt-on, ear, build) attacked them, and every substantiated break was fixed, ruled on, or rebutted. Revision 2 kept named regime forks so that `prelude.yaml`'s output would stay unchanged.
  - **Revision 3** applied the operator's four rulings of 2026-09-17 (§1): one path now, R9(a), R13(a) with prelude4 in {4/4}, and R16(b).
  - **Revision 4** answers three critiques of revision 3 (forks, regression, build). Each of their 34 breaks was checked in code at HEAD; the changelog records what was done with each. The main changes:
    1. **N=2 data now restates HEAD's rules exactly, family by family.** Revision 3's N=2 rows did not, in four ways (FACT):
       - The held and suspension families strike every strong beat and window start whether or not the runner attacks there (spun_request.py:65-71).
       - Those two families owe the root at every chord window, not only on the downbeat (spun_support.py:190; spun_suspension.py:167).
       - The suspension is decided at render time from the carried pitch (spun_suspension.py:141-158).
       - The peer rhythm is one seeded stream with one coin per 16th slot, a pinned rising shape and a seam lift (peer_rhythm_source.py:118-159).

       S1.0 is predicted note-identical only because its rows are now exact.
    2. **The principal keeps its bar-grain register seat.** The second window of a split bar is derived at plan time by HEAD's own render rule. Revision 3's window-grain DP re-optimised downbeat seats outside its listening list (worked example, `wf3/critic_ear/dp_grain.py`: downbeat seats (58, 56) become (46, 51, 56)), and it dropped the approved B3 refit's rule that the half's seat is taken nearest the bar's own seat. S1.2 is withdrawn.
    3. **One ladder: HEAD's.** HEAD already runs one rung list for both chains (register_ladder.py:59, :74-94). Revision 3's per-chain rung lists and its ladder frame redraw created the invention fork the critique found. The frame's feasibility redraw stays inside the draw (register_frame_draw.py:122-135).
    4. **No new frame type.** `RegisterFrame` is already keyed by voice (domain_register.py:52-58). Only `draw_frame`'s `_VOICES` (register_frame_draw.py:117) and the artefact schema are 2-role. *(Both rank-rowed at S1.0 C9; keyed by row name and drawn by part since the parts core's K7.)*
    5. **Pedal and gather windows are planned for every companion** at N>=3. The pedal holder's per-bar class is lifted into the plan.
    6. **Holds are drawn before the seat solve** and proven by edge rows. The suspension stays a family pitch decision made against the frozen runner.
    7. **Staging.**
       - S0 uses only HEAD production functions. Predictions that need new code come from dark reporters built at the start of the stage they predict.
       - prelude_arch and S1.5 get one mechanism per listen.
       - Code that only 3 voices execute leaves S1.
       - S3 runs dark rendered sub-steps before the operator listens.
       - The runner-code changes 4 voices need are listed (S5).
    8. **Questions.** Revision 3's Q2 (scoped exceptions) and Q3 (N=2 data default) are settled here with evidence (§1, §4.2). Four remain:
       - how the no-change claims are confirmed under E008;
       - preconditions and how finely changes are auditioned;
       - the quote STOP, which ruling 4 already triggers on the evidence in hand;
       - the population floor for the 3-voice frame.
  - **Revision 6** takes the operator's four rulings on the S0 report and the two defaults he did not overturn (§1, third set), and applies the doc drift the S0 fix workflow owed. The main changes:
    1. **R7 is (b), read on ONE stated bar set: `all_sounding_bars`** (§4.5, §9 ruling 1). On that set Bach's top->mid floor is **0.0** — under a top runner the row is an ORDER, not a clearance — where the first staged reading (`each_floor_own_bars`) gave -1.0.
    2. **R10 is (a): prelude3 in {4/4}**, written as `metre_exclude`; the secondary weak-slot profile is fig13 pooled with trusted4, its floor counted in MOVEMENT bars (§4.6, §9 ruling 2).
    3. **The close playability filter is (i)** — a holdability field on the actuator_voices row, read only by presets declaring `inner_seat` (§4.9, §9 ruling 3).
    4. **R15 is (a)** and **R11(iv) keeps the checker tiers** (the two defaults not overturned; §4.4, §4.11).
    5. **P3: the old folders are audio-only records**, and a prelude baseline hearing of master's current set joins P4 and becomes S1's referent (§5.5, §10 P3-P4).
    6. **S0's artefact defects are fixed**, so the measurements they blocked are now stated: the bar-clock/anacrusis check (§3.5), the harmony-anchor negative (§4.3), the two floor readings and the leash sensitivity (§4.5), and the finals census's ruled-metre rows by target source (§3.4). §10 S0 keeps only what the fix workflow left open, and adds an OUTCOMES table.
- **Worktree.** `s/prelude-voices` is at `bc3a4ed3` (fast-forwarded onto master 2026-09-18; the branch carried no commits of its own). This branch's own `#0481` collided with master's and was renumbered **#0484** throughout. Untracked: this design and S0's tools and `data/mined/nvoice/`. Other sessions' uncommitted work in the tree (the #0480 fix in `src/theory/grid_harmony.py`, `src/register/skeleton.py`, `src/realizer/realize_degree.py`, `tests/degree_of_pc_test.py`) is not this design's. The layered prelude3 attempt was reverted on 2026-09-17 and never committed.
- **How it was made.**
  - Revisions 1-3: three ultracode workflows.
  - Revision 4: one reviser checked the three critiques against HEAD, re-ran their worked examples (`wf3/critic_ear/dp_grain.py`, `wf3/build_m008.py`) and computed Fisher exact tests on §3.2's quote counts.
  - Revision 5: a findings and drift triage against master (`wf4`), then S0's corpus half. Each S0 tool was independently verified (`wf5/verify_*`).
  - Revision 6: the S0 defect-fix workflow (`wf6`, four fix agents over the staged topics, each re-verified independently), then this reviser applying the operator's rulings and the drift the fix agents were forbidden to write.
- **Evidence labels.**
  - FACT: read in code at HEAD `7f1345eb` (line numbers are HEAD's; re-anchored in revision 5), or measured read-only from `corpus/canonical.db`. Revision 4's §3 corpus FACTs were measured on the pre-rebuild corpus and stand (#0484).
  - **S0:** measured by the S0 tools on the live DB. Populations are (catalog, number, ordinal) triples, and each result was re-derived by a verifier. S0 artefacts are staged and committed (the corpus half in `759db5fcb` and `89066ef23`, the N=2 census half in revision 9), and not yet read by the engine.
  - INFERENCE: reasoning, marked as such.
  - Session memory and completed-log facts are marked as such.
- **Measurements.**
  - Revision 2's scripts are under scratchpad `wf2/`.
  - Revision 3's are under `wf3/`: `n2lib.py`, `pops.py`, `m1_clock.py`, `m3_artic.py`, `m4_register.py`, `m5_arcs.py`, `m5b_quotes_all.py`, `m6_lane.py` and the probes.
  - All are probe-grade. S0 ported their logic, never their ids, into `tools/`:
    - `nvoice_corpus.py` (populations, geometry, labels);
    - `mine_texture_grammar.py` + `texture_grammar_{stats,clock,roles,artic,line}.py`;
    - `mine_b3_change_beat.py`;
    - `mine_register_frame_ranks.py` + `register_frame_ranks_load.py` (the reader retired into production's `planner/register_frame_load` at S2.2, when the artefact was promoted to `preludes_3v`; reinstated at the parts core's K8 as the tools-side reader of the rank fields split back out of it, `nvoice_parts.md` S10.6 item 78);
    - `census_nvoice_seats.py`;
    - `mine_quote_class.py`;
    - `mine_sequence_trio.py`, `mine_companion_profile.py`;
    - `nvoice_finals_census.py`, `nvoice_checker_calibration.py`.

    Each tool has a `*_test.py`. The repo miners (`mine_register_*`, `extract_peer_rhythm`, `feature_calc_inner`) were read and not reused: they are 2-role readers whose definitions differ from §3's.
- **A shelved route kept out.** `DPSpan.event_target` stays inert at every N. docs/Tier4_Specs/register_authority_specs.md §13.11 shelved the gather pull on 2026-08-28.

### 0.1 Revision 12: what the parts core changes here, section by section

Each change becomes TRUE in the build stage named (`nvoice_parts_build.md`); until that stage lands, the text it
supersedes still describes the code on master (doc drift is a defect, so each stage's commit rewrites the passage
it makes stale). "K", "W", "M", "T", "KB" are the core's stages.

| Here | Becomes | Stage |
|---|---|---|
| Title, §0 | the keyboard-prelude formation on the parts core | now (Revision 12) |
| §2 "the texture is a plan object over SEATS"; principal "the register bass unless it runs, otherwise the top" | over the PARTS of the keyboard body; `principal_of` (design §4.5): the foundation part unless it runs, otherwise the other end of the body's order -- the same parts at N=2 | K3 |
| §4.1 `prelude3` / `prelude4` as genre files and rank slices on `harpsichord3` / `harpsichord4` | no such genre files: the prelude genre declares `voice_counts` (the 2026-09-28 voice-count ruling; N from the chosen consort), and its N=3 / N=4 pieces bind new consorts `harpsichord3_free` / `harpsichord4_free` on the formations `keyboard_3` / `keyboard_4`; `harpsichord3` itself stays the canons' consort, restated as `keyboard_3_rh` | KB3, KB4 |
| §4.2 rank-keyed runner binding; RootPin on "the register bass" | part-keyed; the root pin on `formation.foundation()` | K3, K6 |
| §4.2 `draw_frame` (rank rows) | `draw_part_homes` over the formation's home sources (the keyboard's `artefact_row` = today's `_home_centre`, salted by part index) *(K7 as built: `draw_frame` itself loops the formation's parts, each on the artefact row its `artefact_row` home names, salted by part index; the artefacts are keyed by row name, `schema: rows`, values unchanged; `nvoice_parts.md` S10.6 items 69-72)* | K7 |
| §4.2 "home(rank, runner state)"; "+ inner companion by phi(runner state)" | each part draws its OWN home; **phi retires** (design §3.2) *(K8 as built: phi, the runner-state homes and every other S2.2 rank field left the engine, staged for the kept census tools in `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`; `nvoice_parts.md` S10.6 items 77-78; KB3.8a.1 returned the reach and the ruled floors, item 224 -- phi stays retired)* | K7, K8 |
| §4.2 "inner seat Instrument: keyboard union seat (R14)" | `keyboard_3`'s hand-free middle part (`band: body`, the union of its hands' ranges) and `hand_of` per chord window | KB3 |
| §4.2 admissible rows "companion_runner at R7(b)'s all-sounding floors" | order rows from the body's `order_pairs()`; the floors re-derived per within-body adjacent part pair | K5, KB3 |
| §4.2 staff home "planned rank home" | `BodySpec.staff_of` *(K9a as built: the planned home stays the frame's home centre, a plan fact; its exact-split tie, and a rest-only voice's staff, read the BODY's order -- its first part upper, every other part lower, `output.part_staff` -- while `staff_of` is empty, as every shipped formation has it; a non-empty `staff_of` (R18's {S, A} / {T, B}) is KB4's and refused until then; `nvoice_parts.md` S10.6 item 90)* *(2026-10-07, KB4 WONTFIX: a body that declares `staff_of` homes each part on its declared staff, ahead of the planned centre and the realised median; only `keyboard_4_hands` declares one, `nvoice_parts.md` S10.6 item 90)* | K9a, KB4 |
| §4.3 TexturePreset `inner_seat` | DELETED (the formation carries the hands); the preset gains `formation:`, `seat_targets`, `principal_lift`, the turn and mark policy, the producer table and the owner selectors *(K4 as built: `seat_targets` names a `data/seat_targets/` file holding the targets by owner selector AND the `principal_lift`; no `formation:` key -- §4.3)* *(K8 as built: no preset ever carried `inner_seat` -- S2.5 was never built -- and the "inner seat" framing left with `playability_inner_seat`, its reach now `playability_body_reach.body_reach`; `nvoice_parts.md` S10.6 item 80)* | K2, K4, K8 |
| §4.3 OwnerSchedule "the runner seat rank, spelled soprano/bass until S5" | the owner PART, with `mark`, `co_owner` and `lead_by_bar()` | K2 |
| §4.3 RegisterFrame `inner` / `InnerRank(phi, ...)` | DELETED *(K8 as built: with the outer-pair guard A22, the inner-row fields, the `outer` gap and the rank floors; the per-row seam bounds stay for KB3 -- §4.3 "As built at the parts core's K8"; KB3.8a.1 then returned two, each row's reach as `member_band` and the ruled floors as `companion_floors`, read by part as `RegisterFrame.pair_floors` / `companion_floor` / `member_band`, `nvoice_parts.md` S10.6 item 224)* | K8 |
| §4.3 FigurationSpec `lead_role` (rank-keyed) | `lead_part`, the span's owner part | K3 |
| §4.4 `period_pair` / `even_split` over soprano/bass | the same arithmetic over the preset's rotation list `[upper, lower]` (byte-identical); the N=3 clock is the `rotation` law with turn lengths from Bach's tenure, not a measured `period_pair` | K2, T1 |
| §7 distinction from the rejected routes (its item 3 docks the middle "inside phi") | restated without phi: each part by its own home and the body's order rows (`nvoice_parts.md` §6.4) *(K8 as built: §7 (A) item 3 and (D) restated)* | K8 |
| §4.4 `_migrate` | migration is FORBIDDEN under `fixed_leaping_bass` (ruled 2026-09-28, §9 item 4) *(M2 as built 2026-10-01: `device_schedule_contract.admits_migration`; the break plan keeps the member and drops the run onto `dropped`, traced; the owner schedule refuses a run under the contract; a foundation D.solo is not governed, `nvoice_parts.md` S10.6 items 201-202)* | M2 |
| §4.5 R6's inner-runner homes; R7(b)'s floors; A1 and the `principal_runner` rows | each part's own home; the floors per within-body pair; the rows carry the body test *(K5 as built: the rows and the A1 hook stay on every pair class, oriented by the planned texture's side; the body test is deferred to M4, the distinct-body ruled move, `nvoice_parts.md` S10.6 items 52 and 68)* | K5, K7, M4, KB3 |
| §4.10 `keyboard_scoring` | `scoring_from_formation` plus the keyboard formations (design §6.1); names from `PartSpec.label` *(K9a as built: the compose gate's console and `.trace` faults, the crossing and unison details, the header's smoothness gloss and the D.solo tacet leaf name parts by `Formation.label_of`, and the trace LEGEND is generated from the labels and part count -- the same bytes at every shipped formation; the scoring-free callers keep the rank words through `PAIR_DEFAULT`; `nvoice_parts.md` S10.6 items 85, 87, 94)* | K1, K9a |
| §6 four voices | the `keyboard_4` formation; the six binary top/bass spots are closed by the core: owner schedule (K2), runner binding (K3), figure opening (K5: `runner_is_foundation`, the foundation), the principal's side (K5: `Formation.partner_side`, stamped as `SpanTexture.runner_above`; `free` at T1), `SecondVoiceRequest.fig_is_upper` (K5: kept, set from the stamped side; a side value replaces it with `free`, T1), runner and principal homes (K4, K7) | K2-K7, T1, KB4 |
| §9 R8 | the value moves to `BodySpec.hand_span` of `keyboard_3` / `keyboard_4`, R8 as its provenance *(corrected at K8: this row said K8, against the build plan and the design; until KB3 `R8_HAND_SPAN` stays in `common.constants_texture`, handed by the kept census tools to `playability_body_reach.body_reach` as the caller's span -- `nvoice_parts.md` S10.6 items 80, 82)* | KB3, KB4 |
| §9 R14, R18 | formation data (`band: body`; `staff_of`) *(K9a: `staff_of` stays empty -- a body seats its first part upper and the rest lower -- and is refused if set until KB4, `nvoice_parts.md` S10.6 item 90)* *(2026-10-07: R18 built as data without KB4 -- a declared `staff_of` is each part's home staff; `keyboard_4_hands` declares {S, A} / {T, B}, item 90)* | KB3, KB4 |
| §9 R5 (the middle-voice reach) | answered by the home model: every part draws its own home (ruled item 5) | — |
| §9 "Ruled 2026-09-28" item 8 (the S2 fates) | EXECUTED by the S2 removal commit *(K8 as built, 2026-09-29: §9 item 8 marked EXECUTED; `nvoice_parts.md` S10.6 item 83)* | K8 |
| §10 S2-S5 | superseded by the core's stages; the reusable S2 plan items are harvested there (fates: `nvoice_parts_build.md` §5) | KB3, KB4 |
| §11-§13 | risks, blast radius and drift for N >= 3 live in the design §11 and the build plan; the N=2 record here stands | — |
| Vocabulary | "rank" stays only where it means ORDER INSIDE THE KEYBOARD BODY (L004); "seat" in the sense of a register rank reads "part" | as each stage lands |

## 1. Operator asks and rulings this design answers to

**2026-09-17, verbatim:** "it seems like 2 problems: 1. register planner is not 3 & 4 voice ready 2. bolting on a 3rd voice afterwards is a hack and it'll be worse with 4 voices. you haven't thought through the design first, try again".

**Rulings, first set (2026-09-17):**
- a NEW preset file per voice count (`prelude.yaml` stays the 2-voice preset);
- 3 voices = texture (b): the running figure trades between voices, over slower companion line(s);
- 4 voices are in scope.
- OVERTURNED by the second set: "`prelude.yaml` output must not change".

**Rulings, second set (2026-09-17):**
1. **R17/R3: ONE PATH NOW.** There are no regime forks. The 2-voice genres move onto the one N-voice path now; their output will change, and the operator will re-audition them. N=2 is the degenerate case of the SAME functions, with N=2 DATA wherever the behaviour is data. Genre files stay separate presets.
2. **R9: (a) prioritised joint search.** The runner is frozen. Principal (bass-companion) candidates are tried first and secondaries fit around them. When a secondary cannot complete, the principal is re-requested by conflict class.
3. **R13:** 4 voices are built only after 3 voices pass the operator's ear. prelude4's metres are {4/4} only.
4. **R16: (b).** The middle voice carries per-turn contour arcs, the hold exchange, and quotes of the runner's figure defined from Bach measurement. If S0 cannot define a quote class, STOP and ask before S2.

**Rulings, third set (2026-09-17), answering the S0 report:**
1. **R7: (b).** The middle voice uses Bach's measured floor next to the runner; the 2-voice principal keeps the 8-semitone clearance (#0264), so **nothing changes at N=2**. It is a bet against #0264, so the (a)/(b) A/B stays at S4. The floor is read on ONE bar set, `all_sounding_bars` (§4.5): there the top->mid floor is **0.0** — no clearance under a top runner, an order only — where `each_floor_own_bars` gives -1.0.
2. **R10: (a). prelude3's metres are {4/4} only**, written as `metre_exclude` listing every other pool metre (#0478: a pool genre never reads `metre:`). The secondary weak-slot rhythm comes from fig13 pooled with trusted4, with the 100-bar floor counted in MOVEMENT bars (both units are staged, §4.6).
3. **Close playability: (i).** Keyboard 3- and 4-voice texture presets draw only closes two hands can hold at the R8 12-semitone span; sinfonia and the canons are untouched. prelude3 keeps 9 major and 2 minor 4/4 finals (10 major when ruled; BWV 998 is no longer drawn since the 2026-09-21 re-cut, §3.4); prelude4 major keeps 2 (821, 862), to revisit at S5-0 (§4.9).
4. **P3: the old folders are audio-only records.** A prelude baseline hearing of master's current set is added to P4 and becomes the referent S1 is judged against (§5.5, §10).

**Defaults not overturned, now adopted:**
- **R15: (a).** The principal keeps HEAD's sequence family at every N; the secondary takes the ordinary backed-off C/H draw. No sequence-specific row, and no S1.B row (§4.4).
- **R11(iv): keep the checker tiers.** Revisit only if S3's dark renders show the three cadence-scoped kinds firing in prelude3's own cadence spans (§4.11).

**Defaults adopted** (revision 2's recommendations): R1, R2, R4-R8, R10-R12, R14, R15, R18. §9 states, ruling by ruling, where one path changes a default.

**Settled by standing constraints and evidence, so no operator question:**
1. **N=2 data restates the ear-approved behaviour first.** Two standing constraints decide this, which answers revision 3's Q3:
   - "Additive, never replacing" (way_of_working.md:108-111).
   - The S13.7/S13.8 register contracts change only as a stated, ear-gated consequence of one path.

   Bach's contradicting N=2 values (§5.3) enter only as labelled, ruled A/Bs (S1.B).
2. **Which genres "the 2-voice genres" means.** It means the genres that run the forked machinery:
   - prelude and praeludium;
   - prelude_arch, which runs the forked realizer (FACT): the plan-less seat, spun_seat.py:150-166 (deleted at S1.1a); the per-span reset of the previous companion pitch, spun_gesture.py:123; and companion semantics gated on `elaborate`, spun_gesture.py:126, :139, :185-187 (until S1.1b);
   - invention, which runs the frame draw, the ladder, the seam rows and the gathered close.

   Session memory records the operator's ruling in the same terms.
3. **Branches keyed on something other than N** (Form, material, line provenance, the canon lock, whether the script has a reader) are named in §4.2 with evidence. Each stays only where no in-ruling genre forks through it, and none moves a genre outside the ruling. This answers revision 3's Q2.

**Standing constraints that bind:**
- **Implement the ruling, not its generalisation** (way_of_working.md:112-115).
- **Additive, never replacing:** name what works and keep its musical properties (§5.4).
- **A/B pairs must be judgeable by ear:** one mechanism per audition.
- **S13.7/S13.8 ear-tuned register contracts.**
- **Laws:**
  - E008 (laws.md:56): no comparison with past output; its only named carve-out is the weave guard.
  - D011 (laws.md:31): no soprano/bass branching in generators.
  - D016: few big knobs, no weight knobs.
  - D018 (laws.md:39): no decision taken from a fixed number.
  - L021 (laws.md:81): no fallback. It names the R014 voice-leading relaxation as sanctioned, and the seat relaxation claims that status (spun_seat.py:76-79).
  - L030 (laws.md:89): no degrade-and-continue.
  - A005: RNG in the planner only.
  - A007: DRY.
  - L017: one source of truth.
  - M008: 80 statements per module, 30 per function.
- **Refusals:** planner_authority_rejected.md §3, §4, §8, §9.
- **Rulings and findings:**
  - Q1 (homes and apex are band-conditioned quantile draws);
  - #0264 (8-semitone clearance, the ear's verdict from #0244);
  - #0336 (no fabricated non-root candidate);
  - OD-1 (a frozen voice is legitimate context);
  - canons are closed;
  - `max_leap` is excised;
  - perceptual target §1/§2 (nvoice_perceptual_target.md).

## 2. Verdict, the one idea, and what is still ordered

**Verdict: one code path for N = 2, 3, 4.**
- Every function in §4.2 is called at every N.
- N differs only in data (the texture preset, the texture grammar, the frame's rows) and in how many companions that data seats.
- N=2 is the degenerate call: one runner, one principal, no secondaries.
- Where the ruling's genres differ from each other, the difference is DATA -- the texture preset's tenure law (ruled 2026-09-23: its home is the preset, §9) and a material family's strike rule -- never a regime keyed on voice count.

**What the path plans.** Every non-runner voice's plan is decided before any note exists: role, presence, strike rule or articulation, pitch-class claims, register seat and contour goal.
- The runner's register comes from its trajectory (S13.7).
- The runner's owner schedule is a planner object, built before any device is realised.
- The realizer renders all voices inside one chord-window loop, shared by both models:
  - the runner is the only frozen voice;
  - the principal is rendered by its ear-approved family;
  - at N>=3, secondaries are placed by one prioritised, conflict-directed search (R9(a));
  - all voices are spelled once.

*(Revision 12: over the PARTS of the keyboard body; the principal is `principal_of`, `nvoice_parts.md` §4.5 -- the same parts at N=2; K3, §0.1.)*

**The one idea: the texture is a plan object over seats, at every N.** For each figuration span, every seat is one of:
- R: runner;
- C: companion line;
- H: held;
- T: tacet.

Each non-runner seat is also classed:
- **principal:** the register bass unless it runs, otherwise the top. It keeps the ear-tuned 2-voice material family at every N.
- **secondary:** every other sounding non-runner seat.

A pedal span's principal carries a class per bar (drone H or walk C), because HEAD draws the holder per bar (realize_span.py:151; realize_companion_draw.py:33-43). At N=2 the plan is PRODUCED for `prelude`, `praeludium` and `prelude_arch`, for example:
- D.trade: (R figure, C peer principal);
- D.solo: (R, T).

**Why this is not the rejected layer.**
1. Nothing about a companion comes from rendered notes, with three exceptions, all inside a planned window:
   - same-window hard filters against placed voices;
   - voice-leading from the voice's own previous note;
   - the principal suspension family's lean, decided against the frozen runner (OD-1).
2. At N>=3 the principal's plan depends on the secondaries in four ways:
   - its register seats are solved in the same DP state as theirs;
   - its quality-tone claim can pass to a secondary by the claim order;
   - the secondaries' holds are conditioned on its strike rule;
   - its notes survive only if every secondary can complete against them; otherwise they are re-requested by conflict class (§4.7).
3. The 2-voice genres run the same functions from S1. A third or fourth voice changes data and adds secondaries, not stages. The exception is 4 voices, whose inner runner needs the runner-binding extensions listed in §6.

**What is still ordered (R9(a), ruled).**
- Inside a chord window the search tries the principal's candidates, in its family's rank order, before the secondaries'.
- The principal's strike rule stays its family's at every N. Bach's 3-voice principal attacks less (§3.2), and that difference is an S4 A/B.
- If the ear hears "a middle bolted on", this priority is the first diagnosis.

**Keyed on something other than N** (§4.2 lists each with evidence):
- tenure law (Form);
- DP material (figuration windows vs imitative spans);
- the gate's trace tag (whether a renderer reads the script);
- close line-source rows (data by line count);
- the canon degenerate frame (canon lock);
- imitative voice-count branches, in functions no in-ruling genre calls.

## 3. Corpus facts

Populations are SELECTED as one voice per stream, never split (planner_authority_rejected.md §4).

### 3.1 The runner definition changes the vocabulary (FACT, critic runner_defs.py)

Same 14 figural 3-voice preludes:

| definition | bars with >=2 runners | middle is R |
|---|---|---|
| onset count (corpus3) | 24.8% | 19% |
| 16th time-coverage >= half bar | 7.5% | 10% |
| one continuous run | 6.2% | 8% |

Lone-owner shares hold under all three: top about .63, middle .11-.13, bass .25-.31. R1 (16th coverage) is adopted at every N.

**S0: runner definition and population selection are separate.**
- R1 defines the runner in every table.
- The 14 were SELECTED by revision 2's figural test: a bar runs when onsets fill half its 16th slots and half its gaps are 16ths.
- Selected by R1-figural, only 11 of 14 survive. The three compound-metre pieces drop out: 873 (9/8, R1 runner share .113), 874 (12/8, .321), 901 (12/8, .438).
- The pinned population stays the 14, the members R2 and Q4 name. The R1 selection is staged as a negative result (`populations.yaml` `notes.streams.fig3_under_r1_figural`).
- Consequence: tables conditioned on R1 runner bars see few bars from 873, 874 and 901.

### 3.2 Three voices

**Population (FACT).** The 14 figural 3-voice preludes, by metre:

| metre | bars | pieces |
|---|---|---|
| 4/4 | 132 | 861, 864, 868, 821, 846, 966 |
| 3/4 | 97 | 878 (54), 883 (43) |
| 2/4 | 119 | 881 (71), 936 (48) |
| 6/8 | 29 | 863 |
| 9/8 | 62 | 873 |
| 12/8 | 72 | 874, 901 |

BWV 846 is its own texture: a broken chord over held H/H companions. It is kept out of the texture-(b) grammar and named separately (R2). Without it the figural population is 13 pieces, below the frame loader's population floor of 16 (§3.6; Q4).

**S0 (fig13 = the 13, 476 bars; `texture_3v`, `frame_ranks_3v` -- its artefact promoted at S2.2 to `data/mined/preludes_3v/register_frame.yaml`, every value unchanged, and its rank fields split back into the staged `frame_ranks_3v/register_frame_ranks.yaml` at the parts core's K8, values unchanged; fig3 = all 14 reproduces revision 2 exactly).** Where S0 moved a revision-2 number, the S0 value is given beside it below.
- **Selection:**
  - The live base holds 43 three-stream movements, where revision 2 counted 41. The extras come from the #0461 cello preludes and the newly genre-labelled 897 and 921-923; each is listed with its verdict in `populations.yaml`, and none is accepted.
  - 23 are accepted and 14 are figural.
- **#0405 sensitivity** (fig13 without 873 and 966, 11 pieces, 397 bars): no reported conclusion changes (dock 5 of 6 negative, turn ratio 1.59, secondary P(attack | tie legal) .167 (12/72; .141 before the one-accent re-stage, `038f5f0c6`), 27/36 role cells back off).
- **Non-trading class, decided once:** a one-sided binomial test, p < .05, against the design population's pooled rate. N=3: 846 (0/33), 881 (1/35), 883 (4/35). N=2: §3.5.

**Runner-set shares under coverage** (roles3.py): none .386, top .350, bass .131, mid .057, top+bass .041.

**Non-runner roles**
- Top runs, all 14 (roles_no846.py): C/C .32, H/H .21, C/H .12, H/C .12, T/C .11 (n=179).
- Top runs, without 846: C/C .40, C/H .15, H/C .15, T/C .13 (n=145).
- Middle, given a lone top runner AND a C bass (the engine's D.trade configuration; rest_by_metre.py):

| population | n | C | H | T | R |
|---|---|---|---|---|---|
| all metres | 103 | .56 | .21 | .18 | .04 |
| 4/4 | 14 | .64 | .14 | 0 | .21 |
| 3/4 | 38 | .76 | .21 | 0 | .03 |
| 2/4 | 40 | .40 | .20 | .40 | 0 |
| 12/8 | 9 | .33 | .33 | .33 | 0 |
| palette 4/4 + 3/4 | 52 | .73 | .19 | 0 | .08 |

- Role vectors change per turn: the modal vector changes between adjacent runner turns in 75/105 (roles_persist.py).
- These cells are small. Before any cell conditions a draw, S0 applies the backoff rule of §4.3 (TextureGrammar).
- **S0, palette row reproduced:** middle given a lone top runner and a C bass, 4/4 + 3/4: C .731, H .192, T 0, R' .077 (n=52). Identical for fig3 and fig13; inside the bands.
- **S0, secondary role `P(role | seat, principal role, device)` on fig13:**
  - 28 of 37 cells back off. Pooled root: C .568, H .245, T .108, R' .079. A kept cell: top | principal H, C .815.
  - #0405 run: 27/36 back off. m11 device labels: 21/23.
  - **Device labels do not support a per-device secondary table at this n.** The draw reads the backed-off rows as recorded.
  - **Read over the plan vocabulary** (`secondary_roles.yaml` `fig13.plan_vocabulary`, re-staged 2026-09-25): a plan's role draw gives a secondary C or H, so R' (19 bars) and T (26) are excluded and counted, never folded into C (§8 item 4). The root is C .699 / H .301 (n=196); 30 of 34 cells back off, and 3 cells hold no C or H bar at all. #0405 run: C .701 / H .299 (n=184).

**Presence (middle rests)**
- corpus3 definition: 31/511 bars, in four pieces: 874 (12/8) 4, 881 (2/4) 10, 901 (12/8) 2, 936 (2/4) 15.
- corpus4 definition: 47/511 (rest_defs.py).
- By metre (corpus3 definition): 4/4 0/132, 3/4 0/97, 6/8 0/29, 9/8 0/62, 12/8 6/72, 2/4 25/119.
- **In prelude3's ruled metre the middle does not rest.** R10(a) rules {4/4} — one metre, not a candidate set — and 4/4 is 0/132.
- 0 of the 31 rests fall at an owner change (weak evidence). **S0 confirmed:** 31/511 (2/4 25, 12/8 6, 4/4 and 3/4 0); 0/30 at an adjacent owner change. The negative result "no rest anchor" stands.

**Owner change** (coverage; adjacent lone-runner bars; press_artic.py)
- All 14: .22 (44/200). Before 65% of the piece .20; after .26.
- Palette metres: .22 (19/88) before, .30 (12/40) after.
- Strong per-piece overdispersion: 846 0/33, 881 1/35, 883 4/35, 878 17/31.
- Tenure by turn-start third (wf3, same code): 3.22 / 1.90 / 1.76.
- **Late shortening at N=3 was UNDECIDED when these figures were read (correction).** They had been tested against neither per-piece dispersion nor a long-first-turn effect, and revision 3 recorded "no late halving at N=3" without that test. S0 applied §3.5's N=2 method (late vs early per piece, position quintiles, first-turn exclusion) and **settled it in the next bullet**.
- **S0 SETTLED on fig13:**
  - Lone-owner shares: top .602, mid .120, bass .278 (n=241). fig3: .651 / .105 / .244.
  - Pooled owner change: .263 (44/167). Per piece q .11/.37/.54, X2/df 3.46. fig3: .220 (44/200).
  - **The trading-only clock population** (`clock.yaml` `fig13.trading_rates` / `trading_rates_outer`, re-staged 2026-09-25; the re-read §9 owed): fig13 less the non-trading class (881, 883) and less 873 (no adjacent lone pair) is 10 pieces. Over the whole lone-runner chain their per-piece rates run q .19/.40/.56 (pooled .402, 39/97). Over OUTER pairs only -- both bars a lone top or a lone bass runner, the pair prelude3's owner schedule can realise (§4.4) -- they run q 0/.12/.50 (pooled .197, 13/66), and **5 of the 10 are 0**: every change those pieces make passes through a lone-MIDDLE bar (861, 864, 874, 901, 936), which prelude3 cannot seat. fig3 gives the same rows (846 is non-trading).
  - **Late shortening NOT supported, so N=3 halving is None.** The pre-stated per-piece sign test gives late>early 3, late<early 2, p=.50. Tenure by third: 2.45/1.90/1.76, or 2.56/1.90/1.76 with the first turn excluded. The first turn is longer in 3, shorter in 3, equal in 7. fig3's first-third 3.22 is 846's 34-bar turn.
  - **Turn ratio for b(P): 1.60** (mean top lone tenure / mean bass lone tenure; median ratio 1.5; per piece .83/1.2/2.73). #0405 run 1.59. fig3's 1.94 is inflated by 846.

**Register**
- Per-piece homes: top 72.75, mid 65.75, bass 54.
- Bar-median gaps p10/p50/p90: top-mid 3/8/16; mid-bass 4/10/20; outer 12/19/28.
- The middle docks 4.75 st lower within a piece when the top runs.
- Apex fraction: top .65, mid .54, bass .47. This is the LAST occurrence of the highest pitch. §3.5's apex is the first occurrence, and the frame artefact's `apex_frac` is M1's first attaining body bar.
- **S0 rank frame on fig13** (staged as `frame_ranks_3v/register_frame_ranks.yaml`; since S2.2 the promoted `preludes_3v/register_frame.yaml`, loaded by `planner/register_frame_load`, `floor_exception` Q4 stamped; since the parts core's K8 its rank fields -- runner-state homes, phi, each row's bar-median home and reach, the outer gap, the floors -- are staged again in `frame_ranks_3v/register_frame_ranks.yaml`, read only by the census tools, `nvoice_parts.md` S10.6 item 78; each row's reach and the ruled floors also return to the promoted file at KB3.8a.1, item 224):
  - Homes, rank schema: 73.0 / 66.0 / 54.0. M1 schema: 72.38 / 64.84 / 53.09. #0405 run: 72.5 / 65.5 / 54.
  - Bar-median gaps p10/50/90: top-mid 3/8/16, mid-bass 4/11/21, outer 12/19/28.
  - apex_h p50 10.66 / 11.16 / 12.26; M1 apex_frac p50 .278 / .40 / .444.
  - Gather p50 **-4.254 / -4.016 / -7.493**, the LINEAR-INTERPOLATION quantile (`frame_ranks_report.yaml` `summary.ranks.*.gather_q[1]`). §3.4's close targets quote the same frame's NEAREST-RANK p50 (-4.254 / -4.177 / -7.697), which is the estimator `nvoice_finals_census` reads and the only one that seats a close. The two agree at the top rank (11 movements state a gather, an odd n) and part at mid and bass (12 each).
  - Reach p05/p95: top -5.2/+5.0, mid -6.55/+6.3, bass -9.95/+6.4.
  - **Middle dock:** negative on 6 of 7 pieces with both lone states (0 positive, 1 zero), median -6.5. #0405 run: 5 of 6, -7.25. Inside the band, but **fragile**: it passes only at the 3-bar-per-state floor the wf3 probe used. At floor 1: 8/13, median -2.5. At floor 5: 4/5. Both fail.
  - **phi(mid) by runner state** (per-piece q10/50/90): under a top runner .307/.468/.681 (12 pieces); under a bass runner .532/.693/.745 (8, thin, backoff before use); no runner .526/.651/.727 (11); mid runner .425/.68/.77 (5).
  - **Floors (Bach p10), now keyed by the BAR SET they are read on** (`preludes_3v/register_frame.yaml` `floors.{each_floor_own_bars, all_sounding_bars}`; the reconciliation and the bar counts are in `frame_ranks_report.yaml` `floor_bar_sets`):
    - A2 companion-companion gap **3.0 under either lone outer runner**, identical in both readings (120 bars under a top runner, 60 under a bass runner) — by construction, since A2's own definition already reads all-sounding bars.
    - R7(b), runner bar extreme to adjacent companion bar median, **on `all_sounding_bars` (the ruled reading, §9 ruling 1): top->mid 0.0, mid->top 2.0, mid->bass 1.1, bass->mid 2.0** (120 / 28 / 28 / 60 bars). On `each_floor_own_bars`, which also counts lone-runner bars whose third rank is tacet: top->mid -1.0 and mid->bass 1.4 (126 / 29 bars); the other two are unmoved.
    - **A top runner therefore leaves the middle no clearance at all** — the ruled floor is 0.0, an order and not a gap.
  - **Per-rank seam continuation p50/p95/p99:** top 2.49/7.12/9.88, mid 2.33/8.61/17.64, bass 2.72/8.09/12.49. The middle's p99 is far above the outer ranks', so the seam bound is per rank.

**Clearance by middle role** (runner bar extreme to middle bar extreme; clear_by_role.py)

| runner | middle | metres | p10/p50/p90 | n | share >= 8 |
|---|---|---|---|---|---|
| top | H | palette | 1/5/9 | 50 | .12 |
| top | C, <=4 attacks | palette | -1/2/10 | 19 | .16 |
| top | C, >4 attacks | palette | -1/3/12 | 36 | .25 |
| bass | H | palette | 0/6/14 | 9 | .44 |

Bach's held middles do not keep further from a top runner than moving ones do. **S0 (fig13, top runner over mid):** G1 -4/4/10 (share >= 8 .19); G2 .389; G3 4/10.5/18 (share >= 8 .706); held middles G3 share .484.

**Strong-beat articulation** (palette metres, downbeats of lone-runner bars; press_artic.py)

| runner | voice | role | attack |
|---|---|---|---|
| top | bass | C | 45/52 .87 |
| top | bass | H | 53/56 .95 |
| top | mid | C | 34/55 .62 |
| top | mid | H | 11/50 .22 |
| bass | top | C | 11/20 .55 |
| bass | mid | C | 14/19 .74 |

P(attack | tie legal), wf3 same code: middle under a top runner .114; bass under a top runner .348; top under a bass runner .129; middle under a bass runner .192. S0 reproduces all four exactly.

**S0 HARD STOP (reported, not tuned): the H rows above are BWV 846's texture.**
- The fig3 table reproduces exactly. But on fig13, the design population, a held middle under a top runner attacks its downbeat **11/16 (.688)**, against the band <= .35.
- 846 supplies 34 H/H bars with 0 downbeat attacks. Per piece: 883 5/8, 878 3/3, 868 1/2, 821 1/1, 966 1/1, 864 0/1. Half the cell is 883, itself non-trading.
- The bass-H row is 846-weighted too: fig3 53/56, fig13 19/22. Unchanged: bass C .865 (45/52), top C .550 (11/20).
- **Consequence:** no secondary strike rule reads this table. The secondary articulation is the plan-grain table below.
- **All-voice downbeat share, the density-wall referent** (§11 risk 2; `downbeat_attack_all_voice_strict.yaml`, re-staged 2026-09-25): the same strikes pooled over voices, strictly aligned, on lone-runner body bars whose every live non-runner is C or H (bars with an R' non-runner, and solo bars, excluded and counted). fig13 4/4: every sounding voice .728 (83/114; `all_voices`, the referent §10 S2's "all-voice downbeat attack share" names), the non-runners .776 (59/76), every voice together in .263 of bars (10/38; 12 bars excluded); all metres .701 / .716 / .276. The last two are staged beside the referent, not in its place.

**S0 plan-grain articulation** (strong beats + window starts, fig13, tolerance 1/48; figures as staged since the one-accent re-stage `038f5f0c6`, which took 3/4's beat 3 out of the positions -- the .156 (14/90), .736, .242 / .878 and "2 of 34" quoted here before were that re-stage's predecessors):
- Secondary P(attack | tie legal) .182 (14/77); tie illegal .756 (124/164). #0405 run: legal .167 (12/72).
- Principal .286 (16/56) / .876 (176/201).
- After a legal tie, the next window start attacks .455; after an attack, .722.
- Backoff kept 1 of 34 cells; the pooled legality split carries the rest.
- **Read over the plan options** (`fig13.plan_options.attack_given_tie_legal`, re-staged 2026-09-25): at LEGAL positions only, over {attack, tie} (tie = `tie_legal` or `held_into_new_chord_member`; `rest`, `suspension_legal` and `neither` excluded and counted), and over C and H voices only: a row whose counted voice is R' (16 on fig13) is excluded and counted (`excluded_voice_rows`), never pooled into the root a C or H cell backs off to (§8 item 4), as the density and all-voice downbeat readings exclude it. The root, the tie_legal level, is attack .214 / tie .786 (n=117; .226 / .774 at n=133 with the R' rows in), and it excludes no outcome on fig13: at a position whose carried pitch is legal, a non-attack is that pitch held (prel2fig keeps 49 of 67 rows, excluding 6 rests and 12 R' rows). 11 of the 12 cells back off: 9 to the root, `top|bass|C` and `top|bass|H` to `top|bass` (n=22, attack .455); `mid|top|C` keeps its own cell (n=4, attack .5).

**S0 hold exchange** (fig13, `articulation_plan_grain_tolerance.yaml` `fig13.hold_exchange`, as measured: every position, the secondary's own legality mixed):
- Top runner: the secondary attacks .408 when the principal attacks (n=98) and .833 when the principal holds a legal tie (n=12); the .408 (n=125) / .875 (n=16) quoted here before predate `038f5f0c6`.
- **`given_previous_holders` is re-counted with its state reset at owner changes** (the S0 defect, fixed): 118 rows, 10 cells, 8 of them backed off (the 149 rows / 9 of 10 quoted before predate `038f5f0c6`). `mid|secondary` keeps its own cell (n=6, tie_legal 1.0) and `top|principal` its own (n=5); the bass cells back off to `bass` (n=29), `mid|neither` and `mid|principal` to `mid` (n=17), and the top's other two to the pooled row (n=118).
- Holds are exchanged, and no row now carries a holder state across a runner hand-off.
- **The legal-only exchange** (`fig13.plan_options.hold_exchange`, re-staged 2026-09-25): the measured table mixes positions where the secondary may tie with positions where it must attack, so it is re-read on a C or H secondary's LEGAL rows over the plan options (an R' secondary's rows excluded and counted: 9 and 3 on fig13), its backoff chain ROOTED at the plan-option root above (the tie_legal level, n=117), so the two tables share one root. `given_principal_state` holds 67 rows in 10 cells; 8 back off to the shared root, and `bass|rest` and `top|rest` keep their own (n=1 each). Under a top runner the secondary is OBSERVED to tie .938 when the principal attacks (n=32), but that cell does not differ from the root by the rule, so the draw reads the root there (tie .786); `top|tie_legal` (n=2) backs off too. `given_previous_holders` holds 41 rows, and all 9 cells back off to the root. No outcome is excluded on fig13.

**Hands** (holdable.py): any two-hand assignment, RH [53,89] / LH [29,65], <=3 notes per hand.

| hand span | 3v onsets | 4v onsets | 3v bars | 4v bars |
|---|---|---|---|---|
| 10 st | 95.5% | 83.4% | 81.9% | 44.7% |
| 12 st | 99.3% | 99.3% | 97.4% | 96.2% |

**Rhythm**
- Attacks per 4/4 bar: C 3.6/6/8; R 8/12/16.
- Companion-pair co-attack .438 against a .544 baseline.
- Attacks per whole note (wf3): middle C 4/5.33/8; bass C 4/6.67/8.
- **S0 (fig13):**
  - Co-attack observed .459 vs same-configuration baseline .564: **ratio .814** (the mined re-weight).
  - Attacks per whole note by role: C 3.56/6/8; H .67/2/2.67; R 10.67/14/18; R' 5.33/8/10.67. R is higher than revision 2's because onset-only runners are now R'.
  - **C-only bands over the plan vocabulary** (`density_plan_vocabulary.yaml` `fig13`, a table of its own beside `density.yaml`, re-staged 2026-09-25; in 4/4 an attack per whole note is an attack per bar): principal C 4/6/8 (n=164), secondary C 4/5/8 (n=137). H (98 voice-bars) is in the vocabulary with no band, and R' (46) is excluded, never folded into C. A T voice-bar is silent, outside the population rather than excluded.
  - Secondary-C bars per palette metre: 2/4 31, 3/4 49, 4/4 35, 6/8 10, 9/8 1, 2/2 0, 3/8 0. In movement bars, the unit of R10's evidence: 4/4 97, 3/4 97, 2/4 119, 12/8 72, 9/8 62, 6/8 29.
  - **Pooled, now staged per unit and per candidate population** (`companion_profile.yaml` `verdicts[metre].floor_units.candidates`): in 4/4 fig13 + fig4_solo_clean gives 185 movement bars (52 secondary-C voice-bars, 47 secondary-C bars) and fig13 + trusted4 gives 3315 (1008 / 719); in 3/4, 317 (174 / 132) and 808 (218 / 168). fig13 alone misses the 100-bar floor in 4/4 by 3 movement bars (97). **R10 ruled (a) with fig13 + trusted4 in movement bars** (§9 ruling 2): that pool clears the floor in all three units at 4/4 and disagrees with fig13 on no weak slot, where fig13 + fig4_solo_clean disagrees at slot 12.
  - **The ruled reading is staged** (re-staged 2026-09-25 on the live corpus): the ruled pool's candidate block (`floor_units.candidates.fig13_plus_trusted4`) records, at every metre, what a plan draws from -- its secondary-C `profile` (per-slot rates, Wilson 95%, jackknife) and its `per_piece_density`, the median attacks per bar of each movement's secondary-C voice-bars -- and `verdicts['4/4'].ruled`, staged at R10(a)'s one metre alone, points to that block (pool, unit, ruling, and the verdict read off it). No other metre was ruled, so none stages a `ruled` block. 4/4: 3315 movement bars, 50 movements, per-piece density q 3.0/5.0/6.55, weak attacks per bar 4.0.

**Harmony**
- Downbeats: 3 pitch classes 80.6%.
- Doublings: top=bass 8.6%, mid=bass 8.4%, top=mid 3.4%.
- The bass takes the root 48.3%.
- Half-bar windows: companion pitch classes distinct 87%; a doubled pitch class is the bass's in 22/25.
- **S0, who sounds a labelled 7th** (fig13, stratified by chord-window span per #0404):
  - In windows under half a bar: runner alone .36-.50, principal alone .16-.29, secondary alone .14-.20.
  - Half-bar-to-bar top-runner cell: runner .53, principal .26.
  - **The runner is the main carrier; among non-runners principal and secondary are close, so a planned quality owner has no strong Bach preference.** tHarmony labels sevenths generously; the triad reading is staged beside every table.

**Melody**
- Middle as C: step 58.1%, third 14.2%, fourth/fifth 13.6%, >fifth 2.5%. S0 (fig13, R1 roles): step .569, third .152, fourth-fifth .148, repeat .107, large .024 (n=1150).
- Sinfonia inner holds are entered by <= an octave in 302/302 (#0430).
- **S0 approach, secondaries in lone-runner bars (fig13):** within an octave .992 (7 of 858 beyond, max 24). Re-entry after at least a beat: .909 (4 of 44 beyond, q90 11; listed in `approach.yaml`). Principal .993.

**Contour** (wf3 m5_arcs.py, candidate definition, 85 turns without 846)
- Shapes: fall .412, level .353, arch .071, rise .047. Monotone .459.
- Reversal against the net direction: .20 overall; .625 on turns of >= 5 bars.
- **S0 (fig13), NOT a reversal veto:** 2-median turns 0/32 (reversal impossible); 3-4 medians 3/17 (.176), secondary 1/6; 5+ 10/16 (.625). Bach reverses on 3-4 bar turns.
- **Over the plan vocabulary** (`arcs.yaml` `fig13.plan_vocabulary`, re-staged 2026-09-25): a CompanionArc is rise, fall, arch or level, so trough (4 turns) and other (6) are excluded and counted, leaving 75. Every (length, class) cell backs off to its length: 2 medians level .578 / fall .333 / rise .089 (n=45); 3-4 fall .70 / level .20 / arch .10 (20); 5+ fall .60 / arch .40 (10).

**Quotes of the runner** (wf3 m5b_quotes_all.py, corpus3's Q0 definition: 4-interval sign x size-class + IOI grams, lag 0-2 bars)
- Middle C: near .143 (13/91) vs far window .066 (5/76). Non-generic: 7/91 = .077 vs 2/76 = .026.
- Top C: near .197 (12/61) vs .073 (3/41). Non-generic: 6/61 = .098 vs 1/41 = .024.
- One-sided Fisher exact test, computed in revision 4:
  - middle near vs far p = .087;
  - middle non-generic p = .136;
  - top non-generic p = .147.
- **None clears a conventional test.** Any threshold written now would be written knowing these counts, so a "pre-written" test on this population is no longer possible (Q3).
- **S0 port check:** `tools/research/mine_quote_class.py` reproduces these 12 counts exactly, and the Fisher p values too.
- **S0 3-voice reference** (already-seen data, decides nothing): on the R1 basis the fig3 middle is near 8/88 vs far 4/73, p .288.
  - The far count breaks its registered band [0, 3], a reported hard stop.
  - The cause was measured: R1 makes BWV 966 middle bars 5-6 units, because bar 4's top line is an R1 runner whose onset role is C.
- **Q3 outcome: §3.3.**

**Opening and close**
- Bass attacks at t=0 in 14/14. Middle at 0 in 7, within bar 1 in 5. S0 (fig13, piece-median rank): bass at 0 in 13/13; middle at 0 in 7, inside bar 1 in 5, later 1.
- A third is over the tonic in the final bar in 14/14.

### 3.3 Four voices (FACT, corpus4 unless marked)

**Register and harmony** (robust): 94 trusted 4-line keyboard/organ movements, 2702 bars.
- Bar medians: S 67/73/78.5, A 61/66.5/72, T 53/59/64, B 42.5/49.5/56.
- Adjacent gaps: 3/6/10, 3.5/7/13.5, 4/8.5/17.
- Strong beats: 2/3/4 pitch classes 9/60/31%; complete triad 61%; extra copies root 66%.

**Texture** (thin): FIG_SOLO, 9 movements, contaminated by chorales 606/607 and the 852 double fugue.
- Cleaned: 158 bars; lone-runner owner S .51 / A .17 / T .28 / B .04.
- Free figuration: only 534.1, 899.1 and 910.3 (58 lone-runner bars).
- Given the runner: S runs R-C-C-C 91%; T runs C-C-R-C 57%.
- FIG_DIST (857, 870, 872, 902) is a different texture.

**S0 populations re-derived exactly:**
- trusted4: 94 movements, 2702 census full bars. Re-pinned at 93 / 2679 on the 2026-10-08 rebuild: BWV 812/3's
  preferred file became the DCML staff transcription (2 lines; `dcml_programme.md` S1b), operator 2026-10-10.
- fig4_solo: 9 movements, 243 full bars.
- fig4_solo_clean: 534.1, 571.3, 821.5, 899.1, 910.3, 964.3; 158 census full bars, 308 movement bars.

**S0 Q3 quote test (pre-registered, held out; `quotes_4v/`): INCONCLUSIVE, so NO quote class (Q3(b)).**
- **Registration:** `preregistration.yaml`, sha256 f1805df2..., frozen before the tool existed. Definition: Q0 grams; lag 0-2 bars; far window bars +8..+10, else -10..-8; generic grams separated; one-sided Fisher exact on non-generic grams, near > far; alpha .05; the port check had to reproduce first.
- **Data:** the alto and tenor of fig4_solo_clean, pooled. Near 1/59 non-generic vs far 1/41: p .834. The lowest attainable p at these margins is .346, so the test could not have reached alpha.
- **Coverage:** 821.5 and 964.3 give no units. The only two non-generic hits are both in 571.3.
- **Sensitivities decide nothing, and none shows an excess:**
  - onset-role basis: 3/65 vs 2/60, p .538;
  - all grams: 1/59 vs 2/41;
  - per line: alto 1/28 vs 1/21, tenor 0/31 vs 0/20;
  - free-figuration pieces 534/899/910: 0/41 vs 0/32, no hits of any kind.
- **Placement anchor:** not run; it was registered to run on PASS only.
- **Weak evidence of absence (low power).** #0471: a unison is stored once in the source MIDI, so grams through a unison break.

**S0 checker calibration: §4.11.**

### 3.4 Retrieved finals

**Revision 4's table (major, variants 0..40, pre-P2) is superseded.** The census below is **re-staged 2026-09-23** (schema 3) on master `3d0308d8` and the production walk; the first S0 staging (HEAD `7f1345eb`, 2026-09-17) is superseded by it. **What moved, and why.** The Bach finals were re-cut on the barline on 2026-09-21 (#0425/#0525; vocabulary sha256 `3526ea1b` -> `660abb1e`), which changed pools and draws before any key is read. And since #0481 the draw walks past any final with no whole-octave seat in the piece's key and compasses, so the census could not run until it drew per home key with production's compasses. Rows marked **MOVED** changed a number a ruling or a later stage reads.

**S0 finals census** (`finals_census/`; `nvoice_finals_census.py`):
- **Scope:** voices {2,3,4} x {major, minor} x the prelude palette {2/2, 2/4, 3/4, 3/8, 4/4, 6/8, 9/8} at surface 1/16. Refusal is read from `final_coverage.final_drawable`.
- **Keys (#0481):** every cell is drawn at each of the 12 home keys with PRODUCTION's compasses -- `voice_layout.body_compasses` (since K6 `common.close_order.close_compasses`, the same compasses in close order), the checker's union [29,89] for every voice on the harpsichord, as `FinalCadenceRequest` carries them, never the per-hand seats the seating reads -- and each drawn final is seated only at its own key. **No cell refuses any key.** The only key-dependent draws are 2v major 4/4's BWV 51 and 541 (not at pc 4) and 595 (not at pcs 6-9). Shares below are means over the 12 keys.
- **Exact shares:** every pool start is counted, because the walk reads variant mod pool. Shares are exact against production's `randint(0, 1e6)`.
- **Consistency:** 42/42 cells agree across `final_drawable`, the draw and `metre_palette`.
- **Resolution:** entries are matched to live triples by content, never by the vocabulary's stored `movement_id` (#0484), searching only the movements the miner reads (`extract_bach_finals.FINAL_SOURCES_SQL`). The 93 drawn entries resolve to 93 live movements, 0 unresolved.
- **Naming:** the vocabulary's `bwv: "126"` is BWV Anh. 126.

| cell | 3 voices (draw share where given) | 4 voices |
|---|---|---|
| major 2/2 | {901} | {901} |
| major 2/4 | {1087 .875 over four entries (1087.11, .25, unholdable), 936 .125} | {1087} |
| major 3/4 | **{796 .60, 51 .40}** (MOVED: was the {212} singleton) | **{529} singleton** (bare octaves) |
| major 3/8 | {988} singleton | refused |
| major 4/4 | 13 finals: 821 .46, 1087 .15, 952 .08, 1066 .05, 988 .05, then 1077, 129, 205, 787, 789, 800, 854, 858 at .03 each (998 no longer drawn) | {557 .423, 1087 .308, 821 .154, 988 .077, 862 .038} (576 no longer drawn) |
| major 6/8 | {212} singleton (212.16; was {244}) | refused |
| major 9/8 | refused | refused |
| minor 2/2, 2/4, 6/8, 9/8 | refused | refused |
| minor 3/4 | **{793 .80, 1052 .20}** (MOVED: was the {1052} singleton; 793.1 is unholdable) | refused |
| minor 3/8 | {799 .50, 245 .25, 899 .25} | refused |
| minor 4/4 | {636 .467, 945 .467, 956 .067} | {636 .50, 945 .375, 639 .125} |

- **2 voices** (the shipping prelude):
  - major 2/2 {828}; major 2/4 {936 .625, 1087 .25, Anh.126 .125}; major 3/4 11 BWV in 13 finals (817 out, 51 in); major 3/8 {902, 212, 988, 978}; major 4/4 28 finals (pool 48; 5 are reached only at variants >= 41: 990, 925, 928, 949, 952); major 6/8 {244, 982, 890, 990}; major 9/8 {825};
  - minor 2/2 {831}, 2/4 {826 .71, 844 .14, 844a .14}, 3/4 8 finals (793 new), 3/8 7, 4/4 7 (599 out), 6/8 {997}; minor 9/8 refused.
- **Seed-invariant cells (one final for every seed, at every key): 9** (was 12; 2v minor 2/4, 3v major 3/4 and 3v minor 3/4 now draw more than one).
  - 2v: major 2/2, major 9/8, minor 2/2, minor 6/8.
  - 3v: major 2/2, 3/8, 6/8.
  - 4v: major 2/2, 3/4.
- **Refused cells: 15.**
- **Target sources, named** (`targets.sources`; every row below states which it quotes):
  - `fig13_ranks` — the Q4 rank frame (homes 73.0 / 66.0 / 54.0; per-rank gather p50 -4.254 / -4.177 / -7.697, the NEAREST-RANK quantile `gather_quantiles` takes), **primary at three ranks** (`targets.sources.primary_by_voices`). Its seat targets are `[69, 62, 46]` (`targets.sets.3.fig13_ranks:gather_p50`, round(home + gather)). §3.2 reports the same frame at the INTERPOLATED p50 (-4.254 / -4.016 / -7.493), which would seat `[69, 62, 47]`: the estimators are **not** interchangeable — the bass seat moves a semitone — and only the nearest-rank reading seats a close.
  - `stated_2rank_gather` — §3.2/§3.3's stated homes with the pre-rebuild 2-rank preludes gather (upper p50 -2.46, lower -6.20; that artefact's own corpus stamp is 2026-08-03 against the live 2026-09-17). At FOUR ranks it is the only source, because no 4-rank frame is mined and the upper voice's offset then seats all three non-bass ranks: an INFERENCE, stated in `targets.sources.stated_2rank_gather.gather.inference`.
- **Holdability** at R8 span 12 (RH [53,89] / LH [29,65], <= 3 notes a hand; any two-hand assignment, any seat):
  - 3v finals no two hands can hold: 2/4 major 1087.11 (.25); 4/4 major 1066.1 and 988.31 (.051 each), 1077.1 (.026) and 1087.14 (.154), .282 of the cell's draws; 4/4 minor 636.1 (.467); **3/4 minor 793.1 (.80)**, new.
  - 4v {4/4}: major holdable only .192 (821, 862); minor .50 (945, 639; 636 not).
  - Pooled over every drawable cell (R14 seats, gather_p50): 3v seatings fully holdable **.7538 at fig13_ranks**, .7475 at stated_2rank_gather (range-free .8001 under either); 4v .4239 (stated_2rank_gather).
  - **Over the ruled metres** (`ruled_metre_residuals.rows`): R10(a) {4/4} 3v **.6224** at fig13_ranks, .5803 at stated_2rank_gather; R10(b) {4/4, 3/4} **.5946** / .5568 (MOVED from .8165 / .754: minor 3/4 now draws the unholdable 793); S5 4v {4/4} .3097.
- **Close residuals** under §4.9's gathered shift (seated resolving note minus target; |residual| p90 per rank top/mid/bass, or S/A/T/B; R14 seats at gather_p50):
  - pooled 3v: 8/8/11 at fig13_ranks and 9/8/11 at stated_2rank_gather (the sources no longer agree on the pooled row); 4v: 8/6/9/8;
  - **R10(a): 8/7/11 at fig13_ranks** (9/7/11 at stated_2rank_gather); **R10(b): 8/7/11** (9/8/11); **S5: 8/8/11/10**.
  - S3e reads **R10(a)** — the ruled metre set — at the source the piece's frame draws from, fig13_ranks at three ranks, never the pooled row and never R10(b), which the artefact keeps only as the staged alternative (`ruled_metre_residuals.note`).
- **Close playability, ruling (i) applied** (§9 ruling 3), over the ruled cells: 3v 4/4 keeps **9 of 13 major** finals (1066, 1077, 1087 and 988 drop) and **2 of 3 minor** (945, 956; 636 drops); 4v 4/4 keeps **2 of 5 major** (821, 862; 557, 1087 and 988 drop) and 2 of 3 minor (945, 639). The list is `flags.unholdable_at_span12_any_seat`.
- **Range:**
  - The gathered shift has no bass-ceiling safety. A wide bass line lands above LH 65: 3v bass escapes **.0007 of seatings at fig13_ranks:gather_p50** (BWV 800.1 alone; .0101 at stated_2rank_gather, 800.1, 854.2 and 945.1; .1446 / .1465 at gather_p90). MOVED from .0512: the widest basses (212.4, 998) are no longer drawn.
  - 212.4 is no longer drawn by any 3v cell; the 212 now drawn (212.16, 3v major 6/8) escapes in 0 of 12 keys under either source.
  - With HEAD's `keyboard_scoring` at 4v (inner ranks on the RH), the top rank escapes .2447 at every target set. The 4v close needs R14's union seat.
- **No third** in the resolving sonority: 529.1 (4v 3/4), 639.1 (4v minor 4/4), which also resolves on a unison.
- **Caveats:**
  - at FOUR ranks the gather targets stay an INFERENCE from the 2-rank preludes gather (§3.3 homes, the pre-rebuild artefact);
  - at three ranks the fig13 rank frame is primary; the two sources NO LONGER agree on the POOLED |residual| p90 (8/8/11 against 9/8/11), and the RULED rows move: R10(a) 8/7/11 vs 9/7/11 and R8 .6224 vs .5803; R10(b) 8/7/11 vs 9/8/11 and .5946 vs .5568 (`target_source_agreement`);
  - #0471 can drop a doubled note from a final chord.

### 3.5 Two voices (FACT, wf3; probe-grade)

**Selection.**
- Revision 2's selection, unchanged, run at N=2:
  - live actuator = at least 5% of notes;
  - chord share <= .10;
  - gate overlap <= .05;
  - stray share <= .03;
  - modal rank stability >= .6;
  - adjacent medians >= 3 st apart;
  - crossing <= 10%.
- The solo-string test goes by catalogue, because BWV 847 carries a spurious violin instrument row. It was BWV 1001-1006; S0 widens it to 1001-1012 because #0461 loaded the cello suites as movements. No result changes, since each cello prelude also fails the stream criteria on its own.
- Over the staged preludes slice (its `args.json`/`provenance.json` hold 92 ids; revision 4 wrote "96"). The live `genre=prelude, actuators<=4` slice holds 102: the cello preludes 1007-1012 and 897, 921-923 were added since staging, and none enters a population. S0 re-derived the counts below exactly on the live base (N=2: 42 two-stream movements, 22 accepted, 18 R1-figural).
  - 37 movements have exactly 2 live streams, and 22 of them pass.
  - Most rejects are chordal: 927, 866, 818a, 829, 939, 996, 806, 807, 809, 810, 811. The others are 998 and 886 (stray actuators), 924a (overlap) and 850 (actuator-2 gate overlap .07).
- R1-figural (both streams sound in >= 50% of bars AND >= 50% of bars carry a 16th-coverage runner) keeps 18. It drops the 8th-currency pieces 893, 926, 934 and 942.

**Populations.**
- **prel2fig** (the design population, adopted by extension of R2): the 15 keyboard R1-figural pieces, 716 bars.
  - 4/4: 860, 847, 889, 871, 877, 924, 937
  - 3/4: 875, 882
  - 3/8: 848, 879, 935, 938
  - 12/8: 856
  - 12/16: 858
- Sensitivity sets:
  - **motion2** = prel2fig ∩ motion_preludes: 856, 860, 847, 871, 937 (124 bars);
  - **prel2lute**: 995, 997, 999;
  - **plus850**: 850 loaded at overlap <= .08.
- Comparison sets:
  - **inv2fig**: 13 R1-figural inventions;
  - **fig3**: revision 2's 3-voice population through the same code, which reproduces revision 2 exactly;
  - **engine**: the 5 preludes4 renders (Bb_1 4/4, F_2 3/8, Bb_3 6/8, Bb_4 4/4, Eb_5 3/4) at `output\pruned_worktrees\prelude-b3-refit\refit_confirm` (deleted 2026-10-06). These state the ear-approved values; they are never used to accept a change (E008).

**Clock** (lone-runner bars; a change is an adjacent lone pair; the chain resets on any non-lone bar)

| population | lone top share | owner change pooled | per-piece q10/50/90 | before / after 65% |
|---|---|---|---|---|
| prel2fig | .637 (n=477) | .340 (129/379) | .09/.32/.65 (X2/df 5.38) | .346 / .327 |
| motion2 | .545 | .531 (26/49) | .29/.57/.78 | .625 / .353 |
| inv2fig | .576 | .337 (63/187) | .01/.32/.58 | .324 / .373 |
| lute | .994 | .007 | 0 | — |
| engine | .61-.79 per piece | whole piece .23-.47 | — | .418 / .143 |

- **Engine arithmetic** (device_schedule_device_isa.py:194-212, :288-317; ratio 2.27; coprime seed 7).
  - Periods 1..8 give nominal change rates 1.0/.667/.5/.333/.25/.222/.2/.167.
  - D.trade's P=2 (.667) sits at the 93rd percentile of prel2fig's per-piece rates. The post-press P=1 (1.0) is above every Bach piece. Bach's median .32 maps nominally to P≈4.
  - **The realised rate is not 2/(P+b(P))** (FACT, :202-207, :215-225). Every block restarts on the top voice, the last turn is cut at the block's end, and migration overrides roles. Worked example: P=4 gives b=2, and an 8-bar block runs SSSSBBSS, 2 changes in 7 pairs (.286). A 6-bar block gives .2. This is why the engine's realised whole-piece rates (.23-.47) sit inside Bach's population.
- **Tenure.**
  - prel2fig: top mean 2.34 (median 2, p90 5); bass 1.78 (median 1, p90 4). By turn-start third: 2.53 / 1.93 / 1.85. The first turn is longer than later turns in 9/15.
  - Late halving: none beyond dispersion (late>early 5, late<early 6). Position quintiles .22/.39/.44/.35/.30.
  - In the 5 approved renders the halving changes 0 bars (trace arithmetic). So what C1 would change is a per-seed matter, and S0 (iv) computes it on the S1 seed set.
- **Top share per piece:** q .46-.84 (ratio .85-5.3; pooled 1.75). `TWO_VOICE_UPPER_LOWER_RATIO` 2.27 (constants_two_voice_texture.py:53) measures a different quantity: which voice has more onsets, over 242 two-actuator movements of all genres.
- **Non-trading pieces at N=2:** 924 (0/14), 848 (4/60), 850 (0/29), and the lute set.
  - **S0 decided the class once** (one-sided binomial p < .05 against the design population's pooled rate, the piece's own pairs removed): 848 (4/60), 924 (0/14), 850 (0/29), 995 (1/62), 997 (0/43), 999 (0/41); among inventions 772 (0/8) and 780 (3/21). N=3: §3.2.
  - The test was written knowing the named list, which it reproduces: sound, but not blind.
- **Both voices R1-running in one bar:** prel2fig .229, motion2 .46, inv2fig .254, engine .036.
- **S0 ratified this block exactly** (`texture_2v`):
  - pooled change .340; lone top .637;
  - late halving not supported (5/6, p .73);
  - turn ratio (mean top / mean bass lone tenure) 1.31 (top 2.34, bass 1.78). This is a different quantity from 2.27, and the N=2 value stays E by ruling.

**Companion roles** (lone-runner bars)
- Top runs (n=304): C .829, R' .112, H .033, T .026.
- Bass runs (n=173): C .630, R' .260, H .058, T .052.
- R' = an onset-runner that is not an R1 runner. It is not in the R/C/H/T vocabulary.
- By device:
  - D.trade: top runs C .89 / R' .11; bass runs C .62 / R' .38.
  - D.solo: bass runs T 1.0 (8); top runs T .62 / H .38 (13).
  - D.modulate: 9 bars, all C.
  - H is at most .087 in any metre cell.
- Engine: top runs C .86 / H .09 / R' .05. Its 4/4 top-run cell is H .20 (spun_gesture on D.modulate).
- Pedal holder: not re-derivable at N=2 (only 2 R1 bars). The span-level S9 measurement (walk 93 / drone 7, realize_companion_draw.py:33) stays the N=2 datum.
- **S0 reproduces the device rows exactly:** D.trade top runs C .893 / R' .107 (n=121), bass runs C .617 / R' .383 (60); D.solo bass T 1.0 (8), top T .615 / H .385 (13). Device labels come from the staged runs through their own `args.json` feats (#0484-safe). In every studied piece the last labelled bar = live n_bars - 1, and the live HEAD detector gives the same labels (0 differences).

**Articulation** (positions where the runner attacks; tolerance 1/48 whole note, because BWV 882 enters 1/96 late at 15+ downbeats)
- Bass companion under a top runner: downbeat .929 (210/226); strong beat .850 (17/20; .862 over 203 before the re-stage below); strong beat or window start .859.
- Top companion under a bass runner: downbeat .789 (105/133; .677 strictly aligned); strong beat .333 (3/9; .709 over 117 before the re-stage below); strong beat or window start .88.
- Non-attacks: legal tie 50-75%; rest 23-40% (late entry, typically 2 sixteenths); step-down suspension 0-12%; neither <= 8%.
- P(attack | tie legal): .533 under a top runner, .480 under a bass runner (.644 / .488 before the re-stage below). P(attack | tie illegal): .976 and .918.
- motion2: .87-1.0 at every position. Engine: 1.0 (140/141).
- P(attack | tie legal) is .48-.53 at N=2 against .13-.33 at N=3 (§3.2; .49-.64 against .11-.35 before the re-stage below). A secondary's table is therefore keyed by N. The principal's strike rule stays its family's (§4.6).
- **S0 ratified:** bass runner .488 (20/41; strict .439, triad .467); top runner .644. Tie illegal .918 / .976.
- **Re-staged 2026-09-23 under the one-accent ruling** (`a8ec72c9e`, `038290ad1`, `086ab6a00`: 3/4 and 3/8 accent the downbeat alone; the tables had been staged on 2026-09-18, before it). A simple triple bar's beat 3 is no longer a STRONG position, so the "strong beat" rows lost nearly all their bars (203 -> 20 under a top runner, 117 -> 9 under a bass runner) and the tie-legal rates moved to .533 / .480 (12/25); the `strong+window` rows, every downbeat and every banded verdict are unchanged (the one out-of-band N=3 row, fig13 top|mid|H .688, was out before). The "strong beat" rows are now thin and are read as such.

**Harmony (S0)**
- **Who sounds a labelled 7th, by chord-window span (#0404).** 83.5% of seventh windows are shorter than half a bar. There the runner alone sounds the 7th .59-.67 and the companion alone .26-.30. In windows of a bar or longer: runner .33-.48, runner + companion .36-.44. The runner owns a short 7th; a bar-long 7th is shared.
- **Top companion's member on the downbeat over a bass runner:** fifth .232, silent .232, root .176, third .152, seventh .144, non-chord .064 (n=125); no root preference. The bass under a top runner sounds the root .399 (n=203).
- **B3 change beat (measurement only; S1 does not act on it).**
  - prel2fig 4/4 two-chord bars: n=8, too thin; 100 of 217 bars have an unnamed beat.
  - A widening to prel2fig + lute + 893 gives n=72: root in the change beat 1.0, in the lower voice .556, third .917, fifth .875, both voices exact 0/72, peer tritone into the next downbeat 0/14.
  - The widening was added after the thin result and is dominated by 893 and the lute. It needs a ruling before it informs design.

**Density** (attacks per whole note, p10/p50/p90)
- prel2fig C: 5.33/8/8 under a top runner; 5.33/8/9 under a bass runner.
- R': 8-8.2 / 10.7-12 / 17.6-17.9.
- motion2 C: 6-7 / 8 / 8.8-9.
- Engine C: 4/6/8, which equals Bach's N=3 companion rather than his N=2 companion.

**Register in the rank schema**
- Homes: top 71.0 (q 68.4/71/73.6); bass 54 (51.4/54/55).
- Bar-median gap 9/18/26; downbeat gap 8/17/28. Crossed 0.
- apex_frac: top .46, bass .56.
- Schema check against `data/mined/preludes/register_frame.yaml`: home minus yaml, median 0.00 / +0.05 under the M1 schema (the loader reproduces the artefact). Under the rank schema it is **-0.21 / -0.74**. Revision 4 printed motion2's -0.16 / -0.66 as prel2fig's.
  - **S0:** M1 schema -0.001 / -0.002, so the rows re-key with no value change (C11). Rank schema -0.21 / -0.74; BWV 924 bass 43.0 (rank) vs 52.84 (M1).
  - `register_frame.yaml` rows are matched by `work`, never by id (#0484).
- **S0 ratified:** homes 71.0 / 54.0; G3 >= 8 .939 / .951; docks +1.5 (7/3) and -1.75 (2/9); gaps and apex as below.
- Engine: top 72, bass 46 (q 45.4-52.2); gap 16/24/36. 3 of the 5 renders are in Bb, where the root seat nearest 52 is Bb2 = 46, so key confounds this.

**Dock** (within piece, paired; prel2fig n=12)
- Top as companion under a bass runner vs as runner: +1.5 (7 positive / 3 negative).
- Bass as companion under a top runner: -1.75 (2+/9-).
- The outer span is invariant.
- inv2fig docks the opposite way.
- Engine: upper companion 70 vs upper runner 75.

**Clearance to the runner** (prel2fig, top runner / bass runner)
- G1 (runner bar extreme vs companion bar extreme): p10/50/90 0/8/16 and 0/8.5/15; share >= 8 .517 / .579.
- G2 (share of notes clearing 8): .672 / .743.
- G3 (bar-median target gap >= 8): .939 / .951.
- By role under a top runner: C <= 4 attacks p50 12 (>= 8 in .777); H 12.5 (.70); C > 4 attacks 5 (.27); R' 5.5 (.35).
- motion2 G1 p50: 3.5 / 6.
- Engine: G1 p50 19 / 17; share >= 8 .92 / 1.0; G3 1.0.
- Runner bar ambitus p50 9 (Bach and engine); reach toward the companion 3-5.

**Arcs** (m5_arcs.py; 92 companion turns)
- fall .337, level .196, arch .185, rise .174.
- L=2: level .415.
- L 3-4: fall .529, reversal .31.
- L >= 5: arch .471, reversal .89.
- inv2fig: rise .339.
- Engine (22 turns): fall .318, level .227, rise .182, trough .136, arch .091. These are inside Bach's shares.

**Quotes** (Q0)
- prel2fig: bass C 1/131 (far .024); top C 0/58. **S0 ratified:** bass near 1/131 vs far 3/127, top 0/58 vs 1/55. The N=2 quote share is 0.
- motion2 0; engine 0.
- Size-class x2 augmentation hits (11/122) come almost all from one passage, BWV 875 bars 18-25 (piece-local).
- A 2-voice companion does not quote the runner.

**Caveats.**
- The cells are small: D.modulate 9 bars; D.pedal 2; the dock n=12; motion2 49 change pairs.
- R1's bar grain cannot see sub-bar swaps: 23% of prel2fig bars and 46% of motion2 bars are two-runner bars.
- Tie legality uses tHarmony beat-window labels, which label sevenths generously; a triad variant is reported beside it.
- Device labels use a most-specific precedence: close > solo > pedal > seq.up > seq.down > modulate > imitate > trade.
- The arc and quote definitions were written before their N=2 results were read. S0 ratified them: arcs over 92 turns fall .337, level .196, arch .185, rise .174; L 3-4 reversal 10/32; L 5+ 8/9.
- **Device labels:** the staged preludes run lists 4 detected pieces with no feats identity (ids 1627, 1677, 1678, 1679 of that generation). No population member is among them. The shared reader now records them machine-side (`nvoice_corpus.staged_labels(..., required=)`), instead of asserting feats == provenance movements.
- **Bar numbers: the check is MADE** (`populations.yaml` `bar_clock`). Over every pinned member — 140 movements, 156490 notes — the pipeline's stored `tNote.bar` and this geometry's `floor(Offset / bar_len)` agree note for note: **0 disagreements, 49 of the members carrying an upbeat**. Both clocks anchor on the same `tMovement.origin_tick` (#0225) and a numerator-1 anacrusis marker never enters as a metre, so an upbeat cannot rotate either. The corpus-wide negative beside it: 51 of 1272 metred preferred movements disagree, and **every one of the 51 changes metre mid-movement**; 0 of the **1189 carrying no `tMovementMetre` row** disagree. The converse FAILS: 83 of the 1272 carry such a row (75 of them naming a metre `tMovement` does not), so **32 movements change metre and their bar clocks still agree note for note**. A bar-clock disagreement is therefore a CONSEQUENCE of a metre change, never a detector of one — which is why both selection families refuse a mid-movement metre change outright on the RELATION (`metre_change_reason`) rather than by barring it, and assert the agreement for every movement they assemble. One staged value moved as a result: BWV 1011.1's N=2 summary now reads "metre changes (1)" with no stats, where it carried shares measured at one bar length over a movement 1103 of whose 1414 notes sat in a different bar.

### 3.6 Engine facts that constrain the design (FACT, HEAD unless marked)

*HEAD in this section and in §4 is master `00dd0d069`, the base S1.0 builds on (drift corrected there on 2026-09-23). What each S1.0 commit changes, and where its code now lives, is recorded in §10 S1.0; the cites here are not re-pointed commit by commit.*

**Scoring and range**
- `keyboard_scoring` seats every non-bass voice on the right hand (driver_scoring.py:82-86), range [53,89]. *(K1: `keyboard_scoring` is gone; the keyboard consorts' rows seat the foundation part on `left_hand` and every other part on `right_hand`, scored by `scoring_from_formation`.)*
- harpsichord3 is the consort of canon_engine, canon_fifth_accompanied and canon_third_accompanied.
- `assert_in_range` checks each note against its voice's own Instrument (range_guard.py:20-31), at `render_spun_span`'s exit (spun_gesture.py:157-160).

**Clock**
- D.trade's `swap_period_bars: 2` comes from the inventions census. `swap_halves_at: 0.65` is AUTHORED (base_recipes.yaml:70-88).
- `press_bar` = round(total_bars x 0.65) (device_schedule_device_isa.py:76-86).
- `_swap_roles` alternates soprano/bass and restarts on soprano per block (:194-212). `_migrate` is at :215-225.
- `_bass_led_bars` ranks the coprime role period first, then the 2.27 ratio (:288-317). Its docstring example ("a swap of 4 gives 1 and 5", :300) contradicts its own key, which returns 2 (INFERENCE by arithmetic; wf3 m1_clock.txt confirms a bass turn of 2).
- `swap_period` returns None under `fixed_leaping_bass` (device_schedule_contract.py:49-53).
- `realise_device`'s only caller is device_schedule_model.py:290. Invention does not run the owner schedule.
- prelude_arch has its own carrier-swap arithmetic: max(2, round(spin_total / SPIN_SWAP_BARS)) segments (`SPIN_SWAP_BARS` 3, constants_phase_bank_arch.py:22), an even split whose later segments take the remainder (`_even_split`, prelude_arch.py:128-133), alternating by index (:209-229; operator ear 2026-08-19).

**Roles**
- `span_roles` binds only top/bass, with targets 64/52 (span_frame.py:54-75). *(K4: `SpanRoles` carries no targets; a part's seat target is the Form's data, `data/seat_targets/ear_approved_2v.yaml` by owner selector, read by `register.span_frame.seat_target` and stamped on the planned texture's seats, `nvoice_parts.md` §3.3. K5: `SpanRoles` is retired; a span's runner, principal and the side between them are its planned texture's, `register.span_frame.texture_of`, and before the texture is planned its `lead_part`, `nvoice_parts.md` S10.6 item 57.)*
- The runner trajectory home reads `roles.fig_target` (figure_register_trajectory.py:178, :333). *(K4: it reads the runner's seat target, `seat_target(...)` in `span_seat`, the same 64/52.)*
- The figure's opening offset is binary: the root for a bass figure, or for any figure of a `spun_parallel` span (`opens_on_root`, #0329; spun_parallel.py:217); else the third (`figure_opening_offset`, spun_cell.py:97-111; spun_gesture.py:180). *(K5: "a bass figure" is `runner_is_foundation`, the runner is the formation's foundation part -- a function test, split from the weave envelope's side, `figure_below`; `nvoice_parts.md` S10.6 item 56.)* *(2026-09-29: a texture whose preset says `figure_entry: voice_led` plans each whole bar's opening instead -- the third or the fifth for an upper figure, never the root; `praeludium_figure_entry.md`.)* *(The parts core's M1: the opening is PLANNED, before any note is rendered, by fill 1 of the line plan (`planner.spun_runner_plan`) with this same rule -- `figure_opening_offset` through `realizer.spun_bar.entry_opening`, `opens_on_root` now the span frame's, set for the parallel family -- or the voice-led entry (`planner.spun_runner_entry`), and recorded on the window's `RunnerPlan`; `figure_memory.md` S3.5.)*
- The walk home is `walk_target` + `BASS_LED_SUPPORT_LIFT` 12 (register_script_costs.py:103; constants_figuration.py:259): 52 under a top runner, 76 under a bass runner. *(K4: `walk_home_centre(spec)` is the planned texture's principal seat target, the seat-target file's `principal_lift` 12 folded in above a runner below; the constant is deleted, the values unchanged.)*
- The root obligation is planner data keyed on the register bass (D011, #0381; built): `stamp_root_pins` pins `layout.bass` on every spun span (root_pin.py:77, :81-82; called at formal_planner.py:277), and `window_root_pin` returns a pin only where that voice is the span's walk voice (spun_request.py:100). No family branches on `fig_is_upper` for it (Realizer, root obligation). *(K6: the pinned voice is the formation's FOUNDATION, `Formation.foundation()`, on every spun span and every imitative episode alike (`stamp_root_pins`, `stamp_episode_root_pins`), never `layout.bass`; the loader keeps the foundation the last part, so the voice is the same at every shipped formation; `nvoice_parts.md` S9.1 S38, S10.6 item 62.)*

**Frame**
- `RegisterFrame` is keyed by voice index in every field (domain_register.py:52-58). The canon's degenerate plan already builds it for N voices (register_driver_step.py:236-262).
- `draw_frame` hardwires `_VOICES = ((0, upper), (1, lower))` (register_frame_draw.py:26). *(At HEAD then; since S1.0 C9 it maps the artefact's rank list onto the layout.)*
- Homes are quantile draws per voice. The upper voice's apex_h and opening are quantile draws; the lower voice's come from the hull blend. Gathers come from the hull blend. The apex span uses voice 0's shape.
- The frame's feasibility redraw (rung 0) is a bounded sub-seed loop INSIDE `draw_frame`, which throws naming the infeasible field (register_frame_draw.py:31-44).
- The contracted axes are register-authority's Q1 of 2026-08-27 (register_authority_specs.md:801).
- Salts are `SEED_REG_*_SALT + REG_VOICE_SALT_STRIDE x voice`.
- `run_register_plan` returns None without a `register_slice` (register_driver_step.py:49-51). Only invention, prelude and praeludium declare one (invention.yaml:16; prelude.yaml:24; praeludium.yaml:16). Canon briefs route to `_canon_plan` first (:47-48).
- The loader refuses a population under `HULL_MIN_POPULATION` 16 unless a `floor_exception` ruling is stamped (constants_planner_axes.py:93; register_frame_load.py:129-131). Precedent: invention's 15, operator ruling 2026-08-27 (data/mined/inventions/register_frame.yaml:10).

**Register DP, validator, ladder**
- One DPSpan per BAR for the walk voice only, from the downbeat slot's root (register_script_costs.py:88-112). Candidates are root octave seats inside `fig_seat_window` at reach (2,2), with a ceiling reserve (:59-85).
- The imitative chain builds per-span DPSpans over entries and episodes (:115-180, chained at :212-218).
- `solve_placements` has no empty-state path (register_script_solve.py:72-95). A span with no states (a voice with no candidate) leaves an empty table. If a non-empty span follows it, each of that span's states keeps `best` None and `best[0]` raises a TypeError (:87-93); if none follows, `_backtrack`'s `min` over the empty last table raises a ValueError (:99). Neither is an L030 refusal. Unreachable at HEAD: every span builder asserts a non-empty seat set (`voice_candidates`, register_script_costs.py:69-74; `_entry_span` :170-174; `episode_bands`, episode_band_seats.py:92-94), and the ladder's `_trim` keeps one candidate (register_ladder.py:31-34). A span with NO voices is not empty: `itertools.product()` yields one empty state (register_script_solve.py:68-69), so it solves silently and seats nothing.
- `DPSpan.event_target` is populated by nothing (register_script_costs.py:48).
- `RegisterScript` holds one `BarWindow` per voice per bar (domain_register.py:89-128). `_reach`, `_pairs`, `_apex`, `_compass` and `_reentry` iterate per bar (plan_invariants_register.py:34-102).
- `_pairs` judges a pair only where both voices are scripted, against the constant 8 (:64-77). At HEAD the prelude's runner is unscripted, so no prelude pair is judged.
- **ONE ladder for both chains.** `apply_ladder` rebuilds the chain's DPSpans and runs the same `_RUNGS` for the figuration chain and the imitative chain (register_ladder.py:59, :74-94). Its rungs are blanket transforms (:27-56).
- **Only the figuration chain can refuse (since `59cfc1a03`).** `run_register_plan` climbs the ladder only when the plan is scripted (`scripted = bool(plan.figurations)`, register_driver_step.py:79, :86-97), and only the scripted gate asserts (register-authority's Q1 of 2026-08-27, :104-105). The imitative chain traces its `R4 Ladder entry` violations (:80-85) and is judged report-only, so an unprovable invention register plan never refuses the seed. The ladder's own terminal (`assert not entries`, register_ladder.py:95-97) is unreachable from production, because a scripted chain carries no entries. The trace tag (`script` / `legacy`) follows `bool(plan.figurations)` (register_driver_step.py:106-108). S0 census (ii), re-staged 2026-09-23 (`plan_census_2v/ladder.yaml`), measures it: invention 1000-1024 trace 86 entry violations over 17 of the 21 seeds that plan, with 0 rung firings and 0 register refusals; the other four refuse earlier, in the W1 development draw (§5.5).
- **The imitative script's one note reader is the close.** `attach_register_plan` stamps the close handover from the FRAME's gather target and the SCRIPT's body floor, then returns when a plan has no figurations (register_driver_step.py:135-174). The floor is the lowest bass window low over the body bars (`_body_floor`, :188-200, read at :228; #0417) *(K6: the FOUNDATION's windows, `Formation.foundation()`, S39)*. It floors a retrieved close's seat window (cadence_gesture_render.py:206-209) and can re-walk the draw (`refloor_final`, register_driver_step.py:229-231). Invention's body notes read nothing from the plan; its close reads `frame.gather` and that floor.
- HISTORICAL, not a current fact: the ladder fired 0 times on Bb 1-24 at S13.8 (2026-08-27, before B3, the B3 refit, #0394 and the close-draw work). S0 re-measures it.

**Realizer**
- **Each chord window is seated on its own root.** The span loop calls `_seat` per window (spun_gesture.py:138-150, :176, :212-217). The support's target is the BAR's walk seat, `walk_targets[bar-1]` (spun_seat.py:157-164). Its octave is the nearest seat of that window's root among those clearing the figure root by 8 on its own side (:58-95, :167-180). So the half's seat is taken nearest the bar's seat: the approved B3 refit's "bass stepping into it".
- **At-or-below for a bass-led support.** A bass-led (upper) support takes the clearing seat at or below its target, falling back to the nearest clearing seat (spun_seat.py:85-94).
- **The widest-gap relaxation.** If no seat clears, the widest gap is taken and logged at DEBUG (spun_seat.py:96-103). Its docstring claims L021's sanctioned R014 relaxation.
- **The legacy plan-less target.** An empty `walk_targets` gives `walk_target`, +12 when bass-led (spun_seat.py:165-166). prelude_arch runs it. *(Deleted at S1.1a: prelude_arch reads its lanes, and a lane-less spun span is refused, §4.7.)*
- **Strike sets, by family.**
  - Held support and suspension: every strong beat of the window plus the window's start, whether or not the figure attacks there (spun_request.py:73-79; spun_support.py:188-204; spun_suspension.py:145-180, :185-195).
  - Moving peer: every strong-beat FIGURE onset is mandatory (spun_peer.py:92-93). Drawn slots are added highest-rate first, capped at the figure's onset count (:94-99). A bar with no figure onset returns its downbeat (:86-87). A window starting inside the bar is always attacked (spun_dialogue.py:103-114).
  - Leaping bass: every beat, a short strike (`spun_leapbass._leaping_bass`; since the parts core's M1 the family's per-onset functions, `leap_onsets`, under the line kernel, `figure_memory.md` S6). *(Still so on every praeludium. The parts core's M1w BUILT a drawn Bach-bar bass -- a hull of three Bach keyboard-prelude bass models per piece, `spun_leapbass.drawn_onsets` -- but did NOT enable it: Bob refused both blind reads (a patchwork of models' rhythms; contours re-fitted into see-saws), `figure_memory.md` S4.2 "M1w".)* *(2026-11-25: the
    family `spun_leapbass`, its drawn bass and the praeludium were deleted, d762c8905.)*
  - Parallel shadow: locked to the figure (spun_parallel.py:1-24).
- **Root obligation, by family.** The planner stamps each spun span's window rule (`_FAMILY_WINDOW_RULE`, root_pin.py:60-66); `window_root_pin` resolves it per chord window (spun_request.py:82-108, called at spun_gesture.py:203-205), and each family states the root at its own first onset in a pinned window (`owes_root`, spun_request.py:111-119).
  - Held support and suspension owe the root at the first strike of EVERY chord window (`ROOT_PIN_WINDOW_EVERY`; spun_support.py:199; spun_suspension.py:174).
  - The peer owes it only on a window that starts the bar (`ROOT_PIN_WINDOW_BAR_START`, spun_request.py:106-107; spun_peer.py:346). This is the B3 refit (f).
  - The leaping bass owes it on the first beat of EVERY chord window, not only the bar's (`ROOT_PIN_WINDOW_EVERY`; `spun_leapbass._leaping_bass`'s `owes_root`).
  - The parallel shadow owes none (`ROOT_PIN_WINDOW_NONE`).
- **The suspension is decided at render** *(since the parts core's M1, at PLAN time: fill 2's G runs the suspension's one window step, `spin_bar_suspension`, over the planned runner, and the render emits it; `prev_sup_pos` and the span renderers are deleted, `figure_memory.md` S4.2, S6)*. At each window's first strike with a carried previous pitch, the family leans on that pitch if it clears the figure, is dissonant against the sounding figure note, and resolves down a diatonic step to a chord tone at the beat's midpoint without planing a parallel (spun_suspension.py:70-109, :145-164). A span's first window has no carried pitch: `prev_sup_pos` resets per span (spun_gesture.py:134).
- **The peer rhythm is one seeded stream** (`peer_rhythm_source.stamp_peer_grammar`, :193-217 at 2026-09-23):
  - first, a dialogue span whose figure an operator ruling refuses throws before any draw (`_assert_served`, :189-190; 8ths in 3/8, peer_rhythm_grammar.md §6);
  - a density drawn on `SEED_AXIS_PEER_SALT`, and a tilt (:193-195);
  - a RISING shape pinned by operator ruling 2026-08-15, drawn on its own salt (`PeerRhythmTable.rising_shapes`; :199-200);
  - then one `rng.random()` per 16th slot per bar, in order, strong slots included (:204-210);
  - then the A4 seam lift sets every slot on lift bars (:216-217).
  - *(Since the parts core's M1w the coin stream is unchanged but each dialogue span's thresholds are its figure currency's profile, `PeerRhythmTable.currency_profile`; `peer_rhythm_grammar.md` S6.)*
- **The peer's direction** restarts on purpose at every call, one per chord window (spun_peer.py:327-329): every bar, and again at a split bar's second window. Its comment says "restarted each bar".
- **The peer's scripted window** is read per BAR, for both halves of a split bar (spun_dialogue.py:80).
- **Peer candidates fall back to the seat** when the band is empty (spun_peer.py:127-138).
- **Quality tones.**
  - The peer and the suspension "want" a quality tone the figure did not sound in the bar (spun_peer.py:337; spun_suspension.py:144). The leaping bass wants the slot's whole quality set (spun_leapbass.py:92); the held support wants none (spun_support.py:190-199). *(Since the parts core's M1h (2026-10-01) the held support wants the window's unstated quality tones too, shrinking them as it states them, like the peer and the suspension, all three reading the one home `spun_request.unstated_quality`; the leaping bass keeps the whole set. Inert on Q1, `figure_memory.md` S8.6.)*
  - `quality_tone_pcs` removes root, thirds and the perfect fifth, so a diminished triad keeps its diminished fifth (theory/chord_spelling.py:65-81).
  - prelude_arch's SPIN circle includes degree 7 (constants_phase_bank_arch.py:27), so its vii° bars carry a quality tone.
- **`elaborate` gates companion semantics** (until S1.1b; since then it gates the relief bars, snap and weave only)**:** the seam carry (spun_gesture.py:137, :147-150), the raised-pc exclusion and the quality bias (:196-198), and the relief bars, snap and weave (spun_bar.py:113-139). device_schedule sets it (device_schedule_device_isa.py:342); prelude_arch does not (prelude_arch.py:144-147; docstring :50-56, which says turning the seam veto on "wants the operator's ear").
- **Pedal spans.**
  - The holder is drawn PER BAR by a deterministic `Dist` over `Locus.stream_index`: walk 93 / drone 7 (realize_span.py:151; realize_companion_draw.py:33-43).
  - The raw voices are exactly runner and holder (realize_span.py:202).
  - The walker token is seeded from the planned pedal pitch (:204-207).
  - Seam parallels are only warned (:222-225). The bass-rhythm detector never runs: `emit_span` is passed `drone_holder=True` unconditionally (:220; realize_emit.py:79-81), though 93 in 100 holders walk. RQ16 (ruled 2026-09-23) wires it at S1.0. *(Wired at C6. Its first read flagged five 3-bar "unvaried stretches", one per P + A piece with a walking pedal holder, every one a single held note per bar -- the walk settled on the pedal tone. Bob judged all five FINE, "flagging it penalises a pedal for being a pedal", so a bar that sounds nothing but the pedal pitch is now a pedal bar the detector exempts -- while a holder moving in one rhythmic cell, pitches shuffling, is still a stall, the dead bass he hears -- and the re-armed detector is silent on P + A.)*
- **The spun carry holds two tails** (spun_carry.py:35-37). `_first_parallel_free` asserts on exhaustion. *(Since S1.5b R0 the carry is one voice-keyed `realizer/seam_carry.SeamCarry`, a tail per voice of the piece, and spun_carry.py is deleted; a spun span's chord-window seam still carries the spun pair only, `window_close`. Since the parts core's M1 a spun span reads no carry: each part's seam context is its own previous PLANNED notes, `SpunWindow.prev_runner` / `prev_second`, and `window_close` and `spun_prior` are deleted, `figure_memory.md` S4.2.)*
- **Two model render loops** *(HEAD before S1.0 C1)*. device_schedule_model.py:386-421 rendered each span and then DROPPED non-figure voices in solo bars (:404-412). prelude_arch.py:360-389 had its own loop, with no solo handling. Both threaded TWO carries: `SpanCarry`, which every spun span resets to empty (realize_span.py:197), and `SpunCarry`. The drop keyed on a span's START bar in `solo_bars`, re-tiled without the spine's seams (device_schedule_geometry.py:179-187), and the SpunCarry was taken from the post-drop notes (device_schedule_model.py:413). *(Now: C1 made the loop one, `realizer/span_render_loop.render_spans`; C7 moved the solo mark onto the plan's texture and C21 keyed it on the owner schedule's `solo` turns; since S1.4 B1 nothing is dropped -- a T seat is never rendered, the solo renders its runner alone (`realizer/realize_spun_delegate`), the loop asserts that no note lies in a T voice, and the SpunCarry is taken from the rendered notes. Since S1.5b R0 the two carries are one, `seam_carry.SeamCarry`, which the loop builds from the rendered notes, `span_close`.)*

**Close**
- **Line source by voice count.** `draw_retrieved_final` takes the #0394 landing-voice frame at 2 and actuator voices at >= 3 (cadence_retrieval.py:289-313, the branch :307-313; the >= 3 draw is cadence_retrieval_voices.py:146-219). Since P2 both walks are generators shared by the draw and by `cadence.final_coverage.final_drawable` (final_coverage.py:24-37), which keys the same `voice_count == 2` branch (:32) and is read at resolve by `brief_resolver_metre.metre_palette` (brief_resolver_metre.py:80-89).
- **Line-count rules inside the draw:**
  - the soprano lands on the tonic at 2 (`_appropriate`, cadence_retrieval.py:180-182). `_appropriate` is called only with `voice_count=2` (:358), so its >= 3 branch (:182) is dead: the >= 3 pool is `_n_voice_appropriate` (cadence_retrieval_voices.py:131-143), and `_closes_rooted_triad` requires every voice sounding at the bass's resolution on a tonic-triad pc, the bass on the root (:87-110, applied :212);
  - the unwarranted-chromatic filter runs only on the 2-voice walk (cadence_retrieval.py:229-254, applied :380);
  - pair distinctness runs only on the 2-voice walk (cadence_retrieval.py:134-136, applied :375);
  - the surface filters (`closes_a_matching_body`, `keeps_running`), stampability (`_composable_on_grid`), `_lines_fit` and `_lands` are shared by both walks, not keyed by line count (cadence_retrieval.py:186, :377-382; cadence_retrieval_voices.py:140, :211-215);
  - the >= 3 walk prefers a final that sounds the third, then falls to the full set (cadence_retrieval_voices.py:170-172);
  - both draws keep only a SEATABLE final (#0481): the 2-line frame under one shared whole-octave shift (`seatable_in(shared=True)`, cadence_retrieval.py:338), each >= 3 line in its own compass (`shared=False`, cadence_retrieval_voices.py:167-168).
- **Seating** is keyed on `is_two_voice_frame = len(lines) == 2` (cadence_gesture_render.py:194):
  - a 2-line frame takes the whole-gesture shift and holds its last note to the barline (:137-138, :150-152);
  - >= 3 lines seat each line in its own compass, with Bach's durations (:139-144, :152).
- **The shift** is the gathered 2-line mean when a gather target exists, else the top-floor rule (cadence_gesture_render.py:71-77). Its lowering safety checks only the BASS floor (:82-85). A 2-line frame's shift is then clamped into its shared legal seats (#0481, :86-97) over the checker's compasses floored at the planned body floor (#0417, :206-209). `gather_target` is read only at :177-179.
- **No HEAD genre reaches a gathered >= 3-line close.** Sinfonia declares no `register_slice`, and canons return before the handover (register_driver_step.py:49-51, :154-155).
- prelude_arch takes a template final unless its affect is running (`final_running_subdivision`, base.py:201-220); under a running affect it draws the 2-line row with no gather.
- **Resolve-time refusal at HEAD.** `metre_palette` offers only metres whose final is drawable for the piece's mode, surface and voice count, and asserts when none is (brief_resolver_metre.py:80-89). An unclosable minor key is therefore already refused at resolve. `final_cadence_request` asserts that the scoring seats exactly `voice_count` voices (base.py:234-237).

**Checker**
- `bar_shape_repeat` audits the highest-mean voice (piece_checker_repetition.py:68-71). *(At HEAD then; since S1.0 C18 the planned runner where a span texture states one, `_lead_segments` keeping the old rule.)*
- Names are `{0: soprano, 1: bass}` (annotation/vocab.py:25).
- Interior spacing is defined on adjacent interior pairs only, N>=3 (nvoice_checker_rules.md:109-115).
- R015 skips a pair only below 1/16 (constants_piece.py:83).

**Imitative voice-count branches, in functions no in-ruling genre calls**
- progression_planner.py `plan_episode_progression` withholds diminished degrees, and in a minor key the natural VII (2026-09-28), at 2 voices.
- episode_planner_register.py:64 applies pull_to_middle at 2 voices.
- episode/render_repetition.py:156 takes the certified-arpeggio path at 2 assignments (`carrier_texture`, episode_planner_schedule.py:118-136).

**Other consumers**
- `tools/chromatic/generate.py` -> `chromatic/panel_render.py:139` -> `realize_authored.render_authored_arpeggio_span` -> `realize_span` with an empty carry (realize_authored.py:60).
- The frame's single planning call site is `formal_planner.py:416` (`model.build_spans`).

**P2 at HEAD** (FACT, `975e5b9e`; the wf4 drift probe against `8603c1cb`)
- **Close-draw guarantee landed.** It changed `prelude.yaml` (2/2 and 9/8 unlocked), `prelude_arch.yaml`, `praeludium.yaml`, `data/cadences/bach_finals.json`, the surface filter (`finals_surface`, `common.currency`) and compound-metre tempo (6/8 and 9/8 count per dotted-quarter beat).
- **Every prelude seed 1-24 draws a new metre and close.** preludes4 seeds 1-5 now resolve Bb 3/8, F 3/4, Bb 4/4, Bb 3/8, Eb 2/4; they were approved as 4/4, 3/8, 6/8, 4/4, 3/4. Toccata: 7 of 8 seeds changed metre, including unheard 2/2 and 9/8. prelude_arch keeps its metres, but its 6/8 and 9/8 now play faster, so 1007 and 1021 were approved at the old tempo. P2 also changed the closes of invention, sinfonia, canon_third_accompanied and duetto.
- **One attack rule: `theory.cell_attack`.** A cell must attack every chord window's start. It is read by the head draw (`spun_seat.cell_seats_spans`), the panel transforms (`device_schedule_seat._rederive_cell`) and the relief gate (`relief_schedule._relieved_bar_statable`). `figure_clear_midi` asserts on a window with no figure note (spun_vertical.py:73-77).
- **Re-publishing refuses changed notes.** `tools/publish_folder.py` re-composes a folder from its `.brief` and exits 1 on a `.note` mismatch. So every pre-P2 prelude and toccata folder, preludes4 included, now fails to publish (§10 P3). A `.brief`'s stated metre is not read on a pool genre (#0478).

**M008 at HEAD** (`00dd0d069`; statement counts by `workflow/tools/lawcheck/check_m008._statement_lines`; caps 80 per module, 30 per function)
- At or near the cap, every one added after the cutoff, so M008 binds:
  - register_driver_step 80 (`run_register_plan` 22);
  - cadence_retrieval 80 (cadence_retrieval_voices 69, final_coverage 8);
  - prelude_arch 79 (added 2026-07-12; `_phase_spans` 22);
  - build_running 79;
  - device_schedule_model 78 (`build_spans` 28);
  - cadence_gesture_render 78 (`render_retrieved` 28);
  - spun_peer 75 (`_ranked_peer_positions` 26);
  - staff_assign 72 (`_grand_staff` 27);
  - device_schedule_device_isa 72, register_frame_load 72, domain_brief 72, domain_plan 71.
- Grandfathered, so M008 does not bind: brief_resolver 99 (`resolve` 28), piece_checker 34 (`check_piece` 30), formal_planner 58 (`plan` 25). All three predate the 2026-06-29 cutoff (gitdate.py:48), and `check_m008.check` returns [] for them (:83).
- relief_schedule `_relieved_bar_statable` 27/30.
- Below the cap: realize_span 67, constants_figuration 67, register_script_costs 63, plan_invariants_register 61, spun_suspension 59, domain_register 58, register_script_solve 54, spun_gesture 47, spun_seat 43, domain_plan_figuration 32, span_frame 28.

## 4. Architecture end to end

### 4.1 Pipeline

*(Revision 12: `prelude3` / `prelude4` become consorts on the `keyboard_3` / `keyboard_4` formations, stages KB3 / KB4 -- §0.1.)*

**Presets** (a separate file per voice count and genre)

| preset | form | contract | texture | voice_count | register_slice |
|---|---|---|---|---|---|
| `prelude.yaml` | device_schedule | swap_dialogue | `runner_companions_2v` | 2 | preludes |
| `praeludium.yaml` | device_schedule | fixed_leaping_bass | `leaping_bass_2v` | 2 | preludes |
| `prelude_arch.yaml` | prelude_arch | swap_dialogue (the default at HEAD; stated explicitly at S1.0, RQ8) | `arch_2v` | 2 | preludes (NEW key, S1.1a) |
| NEW `prelude3.yaml` | device_schedule | swap_dialogue | `runner_companions_3v` | 3 | `preludes_3v` (Q4) |
| NEW `prelude4.yaml` | device_schedule | swap_dialogue | `runner_companions_4v` | 4 | `keyboard_4v` |

prelude3 uses the harpsichord3 consort and metres **{4/4}** (R10(a), ruled 2026-09-17). prelude4 uses harpsichord4 and metres {4/4} (second-set ruling 3). *(Superseded at KB3.4, nvoice_parts.md S2.5: no prelude3 file -- the `prelude` genre declares `voice_counts: [2, 3]`, its three-voice pieces bind `harpsichord3_free` (keyboard_3, the hand-free middle), and R10's 4/4 is its `metre_exclude` keyboard_3 row.)* *(KB3 WONTFIX 2026-10-06: `harpsichord3_free` and the prelude's keyboard_3 entries were deleted 2026-10-07; `prelude.yaml` declares `voice_counts: [2]`. `praeludium.yaml` and `leaping_bass_2v` were deleted 2026-11-25.)*

**Stages**

| # | stage (HEAD site) | every N | N-keyed data |
|---|---|---|---|
| 1 | resolve (driver.py:231) | A sibling `brief_resolver_texture.py` parses `texture:` and loads the TexturePreset, asserting its voice_count and contract equal the brief's. A spun-path Form (device_schedule, prelude_arch) without `texture:` is refused at ANY voice count. An unclosable mode x metre x N is already refused by HEAD's `metre_palette` through `final_drawable` (§3.6); no second minor refusal is built. The metre rulings — **R10(a) prelude3 {4/4}** and prelude4 {4/4} — are written as `metre_exclude: [[2,2],[2,4],[3,4],[3,8],[6,8],[9,8]]`, every other metre of the prelude pool, because a pool genre never reads its `metre:` (#0478). `metre_palette` subtracts them from the mined pool before the close filter (brief_resolver_metre.py:65-73) and asserts if an exclusion empties the palette (:74-79). ResolvedBrief gains `texture`. | preset per (N, contract) |
| 2 | scoring (driver.py:241) | `keyboard_scoring` (K1: `scoring_from_formation` over the consort's keyboard formation) for outer seats; inner seats ride the preset's `inner_seat` (R14; built at S3), producing exactly `voice_count` assignments (base.py:234-237 asserts it) | N=2: no inner seat |
| 3 | final draw (#0346) | `draw_retrieved_final` AND `final_coverage.final_drawable` (the resolver's metre palette) read the close line-source row for N (§4.9) | 2: landing_frame; >=3: actuator_voices |
| 4 | frame | `draw_frame` over the artefact's rank rows (by row name since the parts core's K7, each part on the row its home names), with its internal sub-seed feasibility loop; drawn ONCE in `formal_planner` just before `model.build_spans` (formal_planner.py:416) for every brief with a `register_slice` and no canon lock (canons route to `_canon_plan` first, register_driver_step.py:47-48), and stored on `FormalPlan.register_frame`; `run_register_plan` reads it and never redraws | 2-rank rows (existing artefacts re-keyed); `preludes_3v`; `keyboard_4v` |
| 5 | build_spans (device_schedule_model.py:203-382) | tiling, phrases, break plan (:259-262; since #0527 tiling, break plan, then the phrased walk against the fixed tail, all in `device_schedule_sounding_roots.plan_body_roots`) -> **plan_owner_schedule** on plan_break's output blocks -> `realise_device` consumes owners -> grid, auto-texture, `seat_spun_cell` -> extracted stamp chain (HEAD :368-374): `handover_bars` -> `stamp_figure_register` -> `stamp_relief_bars` (content_rng, same order; keeps the `_rederive_cell` -> relief-gate order that `theory.cell_attack` relies on) -> `stamp_peer_grammar` with `handover` and the seam `lift_bars` (unchanged) -> **plan_texture** (roles, holder classes, and at N>=3 secondaries' roles, hold patterns and arcs) -> **stamp_companion_rhythms** (secondaries only) -> `apply_gather` (:378-381). prelude_arch: its phase bank's `even_split` emits the OwnerSchedule; it keeps its OWN two stamps, `stamp_figure_register` then `stamp_peer_grammar` with no handover and no lift (prelude_arch.py:343-353), then `plan_texture`. The two chains are NOT unified: a `handover` stamp would re-rank the arch peer's last onset on the last bar of every SPIN segment that hands to the next (spun_dialogue.py:62-75), a note change on an ear-approved Form; relief draws bars only on `elaborate` spans (relief_schedule.py:143-149), which the arch's are not. | clock, device table, grammar |
| 6 | attach_register_plan (driver.py:322) | figuration chain: DP over class-grain nodes (§4.5) -> ledger rows per (bar, window) -> HEAD ladder -> gate -> lane door -> close handover over every present voice -> trace. Imitative material: its own spans through the same solver, ladder and validator. | rows per (N, pair class) |
| 7 | render | ONE shared span-render loop, called by both models, threads a voice-keyed CompanionState, ONE voice-keyed seam carry (`seam_carry.SeamCarry` since S1.5b R0; HEAD's two, `SpanCarry` and `SpunCarry`, before it) and solo presence (a span whose START bar lies in a `solo` owner turn seats its non-runner T and renders its runner alone, S1.4 B1 -- never render-and-drop; the carry built from the rendered notes). Per chord window: runner -> principal family -> (N>=3) prioritised search over secondaries -> one spell -> range guard. Pedal spans use an N-voice orchestrator. | secondaries exist at N>=3 |
| 8 | close (cadence_gesture_render.py:161-235) | whole-gesture shift whenever the gather covers every present voice; durations and no-gather seating from the line-source row | 2 lines = HEAD formula |
| 9 | gate (driver.py:364) | `check_piece`; rules keyed on pair class and calibration data | interior pairs at N>=3 |
| 10 | outputs (driver.py:372) | planned rank staff homes for texture presets; names from the layout; static mix (R12) | split per N |

### 4.2 One path: the functions and their data by N

*(Revision 12: the N=3 and N=4 columns and every rank-keyed row of this table are superseded by the core's one path over parts, `nvoice_parts.md` §7; the N=2 column is the behaviour the core restates byte-identically -- §0.1.)*

Each row is ONE function. "E" marks an N=2 value that restates HEAD's ear-approved behaviour exactly. "C#" points to the §5.3 contradiction with Bach's N=2 data.

| function | N=2 data | N=3 data | N=4 data (S5) | N=2 consumers |
|---|---|---|---|---|
| `plan_owner_schedule` -> OwnerSchedule | tenure law `period_pair`: one-point clock P=2, ratio 2.27, coprime key 7, halving 0.65 (E; D018 debt; C1); under `fixed_leaping_bass` the same law runs with the contract zeroing the swap (device_schedule_contract.py:49-53). prelude_arch: tenure law `even_split` (`SPIN_SWAP_BARS` 3). The law's home is the TexturePreset: its `clock` names it and, at N=2, references the values' existing homes (base_recipes.yaml:88; constants_two_voice_texture.py:53, :71; constants_phase_bank_arch.py:22) rather than restating them (RQ2) | `period_pair`: per-piece P from fig13's trading pieces' rates (881 and 883 non-trading, §8 item 3; S0 staged q .11/.37/.54 with them in; the trading-only re-read, 2026-09-25: q .19/.40/.56 over the whole chain, q 0/.12/.50 over outer pairs, §3.2); turn ratio 1.60; halving None (S0) | tenure law `drawn_tenure` + owner-transition draw (new law, §6) | prelude, toccata, prelude_arch |
| rank-keyed runner binding; RootPin keyed on "principal is the register bass" (D011) *(since K6 the RootPin is keyed on the formation's foundation, `Formation.foundation()`)* | runner top or bass (= span_frame.py:54-75) | same | + inner runner ranks (S5 code, §6) | all spun-path genres |
| `plan_texture` -> SpanTexture; device table (one principal column) | principal family = the span's final `figure_family`, copied after `spin_family` (device_schedule_contract.py:39-46) and `auto_texture_sequences` (device_schedule_texture.py:40-51), never looked up again (E; C7); pedal holder class per bar = the same `Dist` picks (E); D.solo non-runner T, `(T, rest)`, seated where the span STARTS in a `solo` owner turn (C7, C21; `dropped_after_render` until S1.4 B1; not rendered since B1, not scripted since B3) | + secondary role draw per turn (R5) | + structural rests | prelude, toccata, prelude_arch |
| principal strike rule | per family, = HEAD (E; C2): held and suspension strike strong beats + window start; peer: mandatory strong-beat runner onsets + window start + a silent bar's downbeat, drawn slots added; leap every beat; shadow locked | same (the principal keeps its family) | same | same |
| principal rhythm | `stamp_peer_grammar` unchanged (E; C3) | same | same | same |
| secondary articulation + hold pattern, drawn BEFORE the seat solve | none (no secondaries) | S0 plan-grain table read over the plan options at legal positions, C and H voices only (secondary attack .182, 14/77; root attack .214 / tie .786, n=117, R' rows excluded; an illegal position is an attack, .756 measured); the hold exchange re-read on a C or H secondary's legal rows and rooted at that root (8 of its 10 principal-state cells back off to the root: a top-runner secondary's observed tie .938 when the principal attacks, n=32, is drawn at the root's .786), §3.2 | pooled table | — |
| secondary weak-slot rhythm | none | mined companion profile of **fig13 + trusted4**, floor in movement bars (R10 ruled; the pool's candidate block in `companion_profile.yaml` `floor_units` holds its profile and per-piece densities, and `verdicts['4/4'].ruled` points to it) | pooled 3v+4v | — |
| `draw_frame` (rank rows) | 2-rank rows = the existing `preludes` / `inventions` artefacts re-keyed, values and M1 provenance unchanged (E; C11) *(since K7 keyed by row name, `rows: [upper, lower]`, and drawn by part, each on the row its home names; values unchanged)* | `preludes_3v` | `keyboard_4v` | invention; prelude, toccata; prelude_arch from S1.1a |
| home(rank, runner state) | runner: trajectory (S13.7); principal under an outer runner: `walk_target` + lift (E; C5, C6) *(since K4 the principal's seat target, the Form's data with its `principal_lift`, §4.3)* | + inner companion by phi(runner state) | inner runner: frame home; principal during an inner-runner turn: frame home (R6(a)) | same |
| DP (one solver, co-equal costs) | figuration: principal node per bar (downbeat window); second window of a split bar DERIVED by HEAD's seat rule (E) | + a node per window for every sounding secondary, pedal windows included | same | same + invention (imitative spans) |
| principal candidates | HEAD reach window (register_script_costs.py:59-85) until S1.3; the render's seat set (spun_seat.py:167-169) from S1.3 | same | same | same |
| admissible rows | A1 principal_runner 8 on both windows (E; C4), emitted only from S1.3, where it gates (RQ13); empty admissible set = L030 assert, landing with the S1.0 DPSpan hooks (RQ12) | + companion_runner at **R7(b)'s all-sounding floors** (ruled: top->mid 0.0, mid->top 2.0, mid->bass 1.1, bass->mid 2.0), A2 (p10 3), A3 allocation, tie rows, approach | + A4 holdability, A5 staff side | same |
| ladder | HEAD rungs, one list (register_ladder.py:59) | same | same | + invention |
| lane door `lanes[voice][(bar, w)]` | principal, HEAD values | + every secondary, pedal windows | same | prelude, toccata, prelude_arch |
| companion search (R9(a)) | principal family called once (= HEAD call) | + secondaries, re-requests, `excluded` | same | same |
| quality owner | principal's family want (E) | runner owns in-window 7ths; else one drawn owner, since S0 finds no strong principal/secondary preference | same | same |
| CompanionState | position threaded within a seat class (S1.5a); direction stays family-owned | same | same | same |
| seam carry | voice-keyed, spun and pedal (S1.5b; ONE `seam_carry.SeamCarry` since R0, built from each span's rendered notes: a spun span reads a spun close, a pedal span logs its seam against a pedal close; E) | same | same | same |
| solo presence | non-runner T (S1.4): not rendered since B1; not scripted since B3 | same | same | prelude, toccata |
| close line-source row (read by the draw AND `final_coverage.final_drawable`) | 2 lines: landing_frame (E) | actuator_voices + the R8 holdability field, applied because prelude3 declares `inner_seat` (ruling (i)) | same | prelude, toccata, invention, prelude_arch under a running affect; every genre's metre palette at resolve (duetto, 2-voice canons: same row, unchanged; sinfonia and the 3v canons read the row without `inner_seat`, so the holdability field is inert for them) |
| gathered close shift | mean over 2 lines = cadence_gesture_render.py:74-77, then its three safeties (:78-85) and the #0481 seat clamp (:86-97), all verbatim at S1.0 (§4.9); §4.9's every-line safety, deferred to S3e, equals them only when the top line spans <= 24 st (S0) | mean over N lines | same | prelude, toccata, invention |
| inner seat Instrument | none | keyboard union seat (R14) | same | — |
| staff home | planned rank home (engraving only) | same, <= 2 natives per staff | {S, A} / {T, B} (R18) | texture presets |
| checker keys | `bar_shape_repeat` on the runner seat | + interior pairs, `hand_span` | same | texture presets |

**Keyed on something other than N** (no operator question; each stays because no in-ruling genre forks through it):
1. **Tenure law (the TexturePreset's clock).** device_schedule's `period_pair` and prelude_arch's `even_split` (its declared structural clock, `SPIN_SWAP_BARS`, operator ear 2026-08-19) are two laws of one function. The preset's `clock` names the law (ruled 2026-09-23); at N=2 it references the values where they live today (RQ2), and each model asserts its preset names a law its Form can run. Every consumer reads the OwnerSchedule, never the arithmetic. The N=4 `drawn_tenure` law is added at S5 (§6). *(Superseded 2026-10-02, KB3.2: the parts core's `rotation` law -- the longest-waiting part at the Form's events, the formation's tenure -- serves N=3 and N=4; a Form runs a SET of laws, `nvoice_parts.md` S4.2.)*
2. **DP material.** Figuration material gives class-grain window nodes; imitative material gives entry and episode spans (register_script_costs.py:115-180). The solver, costs, ladder and validator are already one (register_ladder.py:70-81). The imitative script's only note reader is the close's body floor (`_body_floor`, register_driver_step.py:188-200, read at :228; #0417), so invention changes only through the frame and the close. Moving invention onto window nodes would re-solve a plan only that floor reads.
3. **Gate trace tag.** Only the figuration chain refuses an unprovable plan: its gate asserts (register_driver_step.py:104-105), while the imitative chain never climbs the ladder and is report-only (:86, since `59cfc1a03`). The `script` / `legacy` tag follows `scripted = bool(plan.figurations)` (register_driver_step.py:79, :107). It is kept as a trace fact, not a regime.
4. **Close line-source rows** (§4.9). Data by line count inside one draw, one drawability predicate (`final_coverage.final_drawable`) and one renderer. Duetto, the 2-voice canons, sinfonia and the 3-voice canons read the same rows and are unchanged by construction; so are the metre palettes `metre_palette` offers.
5. **Canon degenerate frame** (register_driver_step.py:236-262). Keyed on the brief's canon lock. It already builds the same `RegisterFrame` type for N voices, and canons are closed; untouched.
6. **Imitative voice-count branches** (§3.6). In planner and episode functions the prelude path never calls; untouched.
7. **Inner seat for non-texture consorts.** Keyboard consorts without a texture preset (the harpsichord3 canons) keep `keyboard_scoring` (driver_scoring.py:82-86), because they declare no `inner_seat`. *(K1: they keep its seats as data -- the `keyboard_3_rh` formation, every upper part on the right hand -- scored by `scoring_from_formation`.)*

### 4.3 Plan objects

All objects are frozen plain data (A009), drawn in the planner (A005), and live in `common/domain_span_texture.py` unless marked. The name is not `domain_texture.py`: that name was the W6 fingerprints campaign's (its parked branch deleted 2026-09-28), and M006 requires unique filenames (ruled 2026-09-23).

**TexturePreset** (`data/grammars/device_schedule/textures/{runner_companions_2v, leaping_bass_2v, arch_2v, runner_companions_3v, runner_companions_4v}.yaml`; exact-key loader with reject fixtures at S1.0) *(2026-12-07: the presets on disk are `runner_companions_2v` and `arch_2v`; `leaping_bass_2v` went with the praeludium on 2026-11-25, and the 3v and 4v presets went with KB3 and KB4.)*
- **As built at S1.0 (C4):** the type is `common/domain_texture_preset.TexturePreset` / `TextureClock` (split from `domain_span_texture`, M008), the loader `planner/texture_preset_load.py` (on the shared `common/artefact_gates` exact-key and floor gates, promoted from `register_frame_load`), the resolver `brief/brief_resolver_texture.py`. Every N=2 field is a REFERENCE token (`common/constants_texture.py`): `clock.population` `{reference: device_vocabulary}` (period_pair) or `{reference: phase_bank}` (even_split), `devices` `base_recipes` / `phase_bank`, `holders` `realize_companion_draw`; the loader also accepts `{rows: [...], floor_exception?}` for S2's measured populations, held to `HULL_MIN_POPULATION`. The ratio, coprime key and halving stay in the homes the `device_vocabulary` reference names (RQ2), so the N=2 files restate no measured value.
- **As built at S1.0 (C21), the preset/Form contract:** the Form states its device table beside its tenure law (`CompositionModel.device_table`), and `brief_resolver_texture` refuses a preset naming another; it refuses measured clock `rows` too -- no owner schedule reads them before S2's N=3 clock, and a preset carrying them would compose on the N=2 clock unannounced.
- **As built at the parts core's K4, the seat targets:** the preset names its Form's root-anchor seat-target file, `seat_targets:` (`ear_approved_2v` in all three N=2 presets: `first_in_order` 64, `foundation` 52, `principal_lift` 12, `data/seat_targets/`; `nvoice_parts.md` §3.3). `register.span_frame.seat_target` reads it by part, for the figure register trajectory (the runner's target, its home) and for `planner.texture_plan`, which stamps each seat's target (`SeatRole.target`) that the register DP's walk home (the principal's) and the pedal render (both) read. The constants `FIGURATION_UPPER_TARGET_MIDI`, `FIGURATION_RANK_TARGET_MIDI` and `BASS_LED_SUPPORT_LIFT` are deleted; every value is unchanged.
- `voice_count` and `contract`. The resolver asserts both against the brief. `contract:` stays a genre key (ruled a preset 2026-09-15).
- `inner_seat` (R14): `keyboard_union` at N>=3, absent at N=2.
- `clock`:
  - the tenure law. `period_pair`'s law includes its coprime key: `_bass_led_bars` ranks the bass turn b by (gcd(P + b, key) != 1, |b - P/ratio|, b), the key FIRST, then the ratio, then b (device_schedule_device_isa.py:313-317). The key (7) is part of the law, not a tie-break of the ratio;
  - the owner-change population reference and its source;
  - the turn ratio and the coprime key;
  - `halving` (a fraction or None).
  - **At N=2 the clock names the law and REFERENCES its values' existing homes, never restates them (RQ2, ruled 2026-09-23; L017):** P from `base_recipes.yaml:88` `swap_period_bars`, which is also the swap-device predicate at seven `src` sites (device_schedule_break.py:43, device_schedule_model.py:288, device_schedule_seat.py:199, device_schedule_plan_tree_break.py:58, device_schedule_plan_tree_op.py:19, device_schedule_device_isa.py:134,171) and two tools (nvoice_plan_blocks.py:85,179, plan_census_trade_roles.py:62; the census tools thread one clock since S2.1, `nvoice_plan_blocks.head_clock` reading these homes); halving from the same row's `swap_halves_at`; the ratio (2.27) and the coprime key (7) from `constants_two_voice_texture.py:53,71`. The numbers move into presets only when S2 adds the N=3 rows.
- The device table: ONE principal family per device, plus the secondary role-draw inputs.
  - N=2 principal rows reference their existing homes the same way (RQ2), never restate them: the recipe's `figure_family` (`base_recipes.yaml`), the contract's `spin_family` (device_schedule_contract.py:39-46) and the V/V upgrade (`auto_texture_sequences`, device_schedule_texture.py:51). `plan_texture` copies the span's final `figure_family`; it never looks a family up in the preset.
  - Sequence rows follow **R15(a), ruled 2026-09-17**: the principal's row is HEAD's own family (`spun_parallel` / `spun_suspension`) at every N, and there is no sequence-specific secondary row.
- Per-row source and provenance. N=2 rows name their ear ruling. A Bach-grammar source replaces a row only by an S1.B ruling.
- Grammar and artefact references.

**TextureGrammar** (`data/mined/preludes/texture_grammar_2v.yaml` from prel2fig; `data/mined/preludes_3v/texture_grammar.yaml`; `data/mined/keyboard_4v/texture_grammar.yaml`; exact-key, throws on missing keys)
- **Staging (S0).** S0's tables are staged under `data/mined/nvoice/texture_{2v,3v}/` and are not yet these files: `clock.yaml`, `roles.yaml`, `secondary_roles.yaml` (3v), the four `articulation_*.yaml`, `presence.yaml` (3v), `arcs.yaml`, `quotes_q0.yaml`, `density.yaml`, `density_plan_vocabulary.yaml`, `attack_totals.yaml`, `entries.yaml`, `melodic_profile.yaml` and `approach.yaml` (3v), `quality_tones.yaml`, `strong_beat_members.yaml`, `co_attack.yaml` (3v), `downbeat_attack_all_voice_strict.yaml` (3v, the density-wall referent), `non_trading.yaml`, **`harmony_anchor.yaml`** and **`negative_results.yaml`**, with `predictions.yaml` and `provenance.json` beside them. **Re-staged 2026-09-25 with the readings S2 draws from** (§10 S0): beside each table a plan draws from, the same table over the PLAN VOCABULARY -- `secondary_roles` over {C, H}, the C-only density bands (`density_plan_vocabulary.yaml`), `arcs` over {rise, fall, arch, level}, and each articulation table's `plan_options` over {attack, tie} at legal positions, C and H voices only, with the legal-only hold exchange rooted at its tie_legal level -- every excluded outcome and every R' voice's row counted and none folded into a kept one; and the clock's trading-only population, `trading_rates` and `trading_rates_outer`. They are promoted into the engine-read paths at S2, now that S0's artefact defects are fixed (§10 S0). The TextureGrammar loader and the `texture_grammar_2v` promotion are S2 work too (RQ9, ruled 2026-09-23): no N=2 reader exists, and prel2fig's 15 members sit under the floor of 16 (`HULL_MIN_POPULATION`, constants_planner_axes.py:93) with no `floor_exception` ruled. They are never written over the pre-rebuild `data/mined/preludes` artefacts (#0484).
- **Backoff rule.** A conditioning variable is kept only where the child cell's proportion differs from its parent's by more than 2 binomial SE. Otherwise the parent is used. Each table records the cell n, the parent chain and the backoff applied. This is not a musical decision from a fixed number (D018); it decides which measured distribution is supported.
  - **S0's reading (recorded before results were read):** the SE is the PARENT share's SE at the CHILD's n.
  - The rule has no minimum n, so a 1-3 bar child can be kept where its category is rare in the parent (for example bass | H | none, n=1).
  - No minimum is added after the data. S2's draw reads the cells as recorded and traces kept cells with n < 5.
- Runner definition id (R1); population and its named exclusions:
  - 846 at N=3;
  - the non-trading class, decided once for all N. S0's class is the one-sided binomial test against the DESIGN population's pooled rate (`non_trading.yaml` `class`, with `by_population` rows and the reference pooled count; §3.2, §3.5). The second, within-population test that `clock.yaml` used to carry is **deleted**: the clock table now holds only a `non_trading_class` pointer to that artefact, so one test states the class (L017);
  - lute at N=2.
- Lone-owner shares; two-runner-bar share (recorded, not planned).
- Per-piece owner-change rates; tenure by position; first-turn length; the late-shortening test result.
- `P(secondary role | runner seat, principal role, device label)`.
- Bar-1 entry offsets per rank.
- Secondary articulation: `P(attack | runner seat, rank, role, tie legal)` on strong beats and window starts, keyed by N.
- Hold exchange; co-attack ratio; per-rank melodic profile; approach bound.
- Per-turn contour keyed by turn length.
- Quote class: **recorded absence** (Q3 INCONCLUSIVE, S0). The N=2 share is 0.
- Per-configuration attack totals.
- Negative results, each written as an explicit record in `negative_results.yaml` (claim, method, evidence, verdict), except the three the tables themselves carry (the backoff chain in `secondary_roles`, the arcs table's reversal counts, the clock's quintiles):
  - no rest anchor at 3 voices (S0: 0/30);
  - **runner changes not anchored to harmony: MEASURED** (`harmony_anchor.yaml`; the port of wf2's `anchor.py`). Per adjacent bar pair with no tacet voice, P(runner-set change | anchor at the second bar's downbeat) against P(change | no anchor), one-sided Fisher.
    - **It HOLDS at N=3** (fig13: pooled .448, 180/402; no harmonic anchor fires — keyarea_start p .236, local key change p .360, dominant-to-tonic arrival p .394 — and neither metrical anchor fires either). Same verdict on fig13_no_0405, fig3, bwv846 and m11.
    - **It is REFUTED at N=2 on prel2fig** by ONE harmonic anchor, the dominant-to-tonic arrival: .633 (31/49) against .435 (273/628), **p .0057**. It is confounded with a BAR PERIOD — both metrical anchors fire on the same population (odd bar number .497 vs .403, p .0086; four-bar group start .534 vs .422, p .0082) — and the five anchors are neither independent nor multiplicity-corrected. The record states the confound and resolves it no further; nothing in the design draws on it.
    - The three key anchors read a bar NUMBER, so they ride the bar clock §3.5 now checks: prel2fig has no anacrusis member, fig13 has one (881.1).
  - no late halving at N=2 (S0: 5/6, p .73);
  - no late shortening at N=3 (S0: 3/2, p .50);
  - no quoting at N=2 (S0), and no quote class from the held-out 4-voice test (Q3);
  - no reversal veto (S0: 3/17 reversals on 3-4 bar turns);
  - no per-device secondary role table at this n (S0: 28/37 cells back off);
  - no Bach 3-voice sequence idiom distinguishable from ordinary texture at this n (R15, S0; the Agresti-Coull 2 SE is .108 at n=44, `sequence_trio.yaml` `verdict_rule`). **R15 ruled (a)** on it, so the grammar carries the negative and no sequence row.

**OwnerSchedule** (the type in `common/domain_span_texture.py`; `plan_owner_schedule` and `even_split` in `planner/device_schedule_owner.py`; RQ4, ruled 2026-09-23)
- *(Revision 12: the owner becomes a PART index, with `mark`, `co_owner` and `lead_by_bar()`, at K2 -- §0.1.)*
- Per body bar: the runner seat rank, spelled `soprano`/`bass` until S5 adds inner ranks.
- Per turn `(start, bars, owner, cause)`: its cause, from the closed set AS BUILT (C3, `common/constants_texture.py`): swap_turn, migration, solo, develop, spin, pedal, phase. `spin` names a plain spin's turn and a trade whose swap the contract zeroes (praeludium, §4.4). The first list's `gather` and `opening` have no producer at any N planned so far -- prelude_arch's GATHER and its opening `HEAD` are phases, cause `phase` (ruled 2026-09-23) -- so they are not in the set; a planner that needs one adds it with its producer.
- Built before the device loop at every N.
- Carried `PlanSpans.owner_schedule` -> `FormalPlan.owner_schedule` (composition_model/base.py:75, domain_form.py:22); None for a Form without one.

**SeatRole**
- `role` in {R, C, H, T}.
- `klass` in {runner, principal, secondary}.
- `material` in the closed set {figure, peer, held, suspension, shadow, leap, pedal_holder, line, rest} (`quote` removed: Q3). A seat is T iff its material is `rest`. `dropped_after_render` existed from S1.0 (C7) to S1.4 B1, which retired it.
- `cause`.

**SpanTexture** (`FigurationSpec.texture`; every reader on a spun-path Form asserts it is set, L021)
- **As built at S1.0 (C5):** `common/domain_span_texture.SpanTexture(seats, principal_family, strike_rule)` and `SeatRole(voice, role, klass, material, cause)`, stamped by `planner/texture_plan.plan_texture` at the tail of the device_schedule stamps (before the gather) and after the arch's peer stamp. At N=2 a span seats one runner (R, `figure`) and one principal whose role, material and strike-rule id are `constants_texture.PRINCIPAL_BY_FAMILY`'s row for the span's FINAL family (peer C, held H, suspension H, shadow C, leap C, pedal_holder H); the cause is the owner turn the span starts in. `principal` / `runner` are read off the seats; the S2+ fields (`rhythms`, `hold_patterns`, `entry_offsets`, `arcs`) are not built.
- **As built at S1.0 (C7):** a D.solo span's non-runner is seated role T, material `dropped_after_render` (`SEAT_MATERIAL_DROPPED`), its family's strike rule kept; `SpanTexture.dropped_voices` names it. `plan_texture` marks it iff the span's START bar lies in a `solo` turn of the owner schedule -- the one statement of which bars are solo (C21; from C7 until then a second statement, the D.solo blocks of the tiling re-walked without the spine's seams, named them, and the two agreed because the mark is keyed on a span's START bar and a D.solo's start never moves: a D.solo is never a widening donor, though a D.solo climax panel can widen forward). A solo keeps its runner alone: the type refuses a texture that drops some non-runners but not all. The span loop reads the mark (`render_spans` keeps every voice not in `dropped_voices`) and no longer takes `solo_bars`; `solo_figure_voice` retired with it. The re-walk left `src` at C21 for the census (`tools/research/plan_census_solo.named_solo_bars`, its independent cross-check); `dropped_after_render_test` holds the marked spans' bars equal to the solo turns' bars over seeds 1-24 on every spun-path Form. The two widening exclusions that protected the re-walk (`climax_placement._UNABSORBABLE`, `device_schedule_gather._GATHER_UNDONATABLE`) are kept as the approved behaviour: lifting them moves notes. A turn line states a marked span's principal as `dropped_after_render`. *(Retired at S1.4 B1, below: the seat is `(T, rest)`, not rendered since B1 and not scripted since B3.)*
- **As built at S1.4 (B1):** `SEAT_MATERIAL_DROPPED` is deleted and `SEAT_MATERIAL_REST` (`rest`) is a T seat's one material: `SeatRole` refuses T without `rest` and `rest` without T. `SpanTexture` states the S4.4 hard rule at every N in place of the drop check: a T principal is a D.solo's (cause `solo`), never a pedal span's (a pedal's principal holds the pedal bar by bar, so the plan refuses it where the render would have rendered the pedal and then refused its note), and every other non-runner seat beside it is T -- one assert, whose message names the half that failed. `dropped_voices` became `tacet_voices` (the seats with role T), and `runner_alone` (the principal T) is the one test of a solo span, read by the render, the solo trace line and the census tools; a T secondary beside a sounding principal (a structural rest) is admitted by the type and is no solo and `seated_texture(principal_dropped=)` became `principal_tacet`, seating `(T, rest)`; the principal's family and strike rule are kept, recorded and not run. The render no longer renders a T seat at all: `realize_spun_delegate` renders a span whose principal is T through `render_spun_span(second_voice=None)`, before the family table -- the runner seated by `figure_seat` (no lane read) and spun alone -- and refuses a T `spun_parallel` span, whose figure opens on the root for its shadow's sake; `render_spans` asserts that no rendered note lies in a T voice, where it had dropped them. `dropped_after_render_test` is `solo_tacet_test`. A turn line states a T principal as `rest`.
- **As built at S1.0 (C6):** a pedal span's texture carries `holder_by_bar` (its holder class per bar) and the Locus it was drawn at, `phrase_index` and `drawn_at_bar`; every other span carries `()` / `None`, and the type refuses any part alone. `plan_texture` draws them with the render's own pick (`realize_companion_draw.planned_holders`, i.e. `draw_companion`) at the render's own Locus (`realize_plan.span_locus`: segment 0, the span's start bar, the phrase index counted over ALL the plan's figurations by `phrase_indices`, the one rule `build_resolved_plan` also reads). `realize_span` reads the holder per bar and asserts the texture was drawn at its SpanRecipe's phrase index and its own start bar (the two coordinates the pick's stream index reads), so a span list that drifted between plan and render -- re-indexed or moved -- is a refusal, never a silent re-pick. `domain_span_texture.seated_texture` is the one construction, shared by the planner and the chromatic probe's one-span plan (`realize_authored.authored_plan`, at the index its own plan gives, 0: each region renders alone). Retired with it: `FigurationSpec.companion` (no producer, RQ7) and the SpanRecipe's `segment` / `span_start_bar` (always 0 and the start bar; `span_locus` states them once).
- Its fields and `SeatRole`'s are tuples and frozensets, never `Mapping`: the precedent is `FigurationSpec.peer_grammar` (domain_plan_figuration.py:73), a frozen `PeerBarGrammar` of tuples and a frozenset (peer_grammar.py:20-31).
- `seats`, `principal`, `secondaries` (rank order; empty at N=2).
- `holder_by_bar`: pedal spans only, the principal holder's class per bar. It is computed by the same `Dist` pick HEAD's render uses (realize_companion_draw.py:36-43), with a test that the planner's picks equal the render's per ordinal.
- `rhythms`: weak-slot grammar per secondary.
- `hold_patterns`: per secondary, which articulation positions tie (N>=3).
- `entry_offsets`.
- `arcs`: CompanionArc for secondaries only.
- Roles are constant per span, except the pedal holder's per-bar class.

**CompanionArc**
- `voice`, `start_bar`, `end_bar`, `shape` in {rise, fall, arch, level}, `goal_seat`.
- Drawn with a bounded sub-seed feasibility loop inside the draw (goal inside the rank's reach and seat Instrument), throwing with the infeasible field named, as `draw_frame` does.
- Secondary material only. The principal's contour comes from its ear-tuned home and DP continuity.

**WindowLane** (the lane door's element; RQ15, ruled 2026-09-23: S1.0 builds `target`, `lo`, `hi`, `tie_from_previous` and `derived`; `members` and `quality_owner` join at S2, with their first reader)
- `target`, `lo`, `hi`.
- `members`: the allocated pitch-class set at the window start. At N=2 it is the chord's members.
- `tie_from_previous: bool` (secondaries).
- `quality_owner: bool`.
- `derived: bool`: the principal's second window of a split bar.

**GaitVariant** (domain_plan.py:218-260)
- `walk_targets` and `walk_window` are replaced by ONE voice-keyed door: `lanes: Mapping[int, Mapping[tuple[int, int], WindowLane]]`, keyed (bar, window index).
- The runner keeps `register_targets`.
- The only readers are spun_seat.py:157 and spun_dialogue.py:138.

**FigurationSpec**
- Removes `pedal_walk_bars` and `pedal_scale_bars`: nothing reads or writes them (domain_plan_figuration.py:78, :85).
- Adds `texture: SpanTexture | None = None`. The None default serves non-spun constructors; spun-path readers assert.
- `lead_role` is rank-keyed. Soprano and bass keep their spelling; inner ranks are added at S5.
- `elaborate` keeps ONLY runner elaboration (relief bars, snap, weave) from S1.1b.

**RegisterFrame** (common/domain_register.py; the EXISTING type)
- *(Revision 12: `inner` / `InnerRank` and phi are deleted at K8 -- §0.1; done, "As built at the parts core's K8" below.)*
- It gains `inner: Mapping[int, InnerRank]`, empty by default. `InnerRank` holds phi per runner state, reach and adjacent gap quantiles.
- **S0:** the 3-rank artefact was staged (`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, `schema`-checked by its S0 reader `tools/research/register_frame_ranks_load.py`, `floor_exception` Q4 stamped, population as triples, **floors keyed by bar set**). Its loader defects were fixed, so it was promoted to `preludes_3v` at S2.2 as it stood (below).
- The canon's degenerate constructor call is unchanged (default empty).
- `draw_frame` reads rank rows from a `schema: ranks` artefact.
- The `preludes` and `inventions` artefacts are re-keyed to rank rows with their values and M1 provenance unchanged. The loader keeps HULL_MIN_POPULATION, the work-share and `floor_exception` gates.
- `FormalPlan` gains `register_frame: RegisterFrame | None`.
- **As built at S1.0 (C9):** `InnerRank(phi, reach, adjacent_gap_q)` and `RegisterFrame.inner` (empty default; refuses an inner key that is not framed or is an outer voice). The two 2-rank artefacts are re-keyed by hand to `schema: ranks`, `ranks: [top, bass]` (every value, row order, work string, `floor_exception`, seam bound and stamp proved equal to the 2026-08-03 mine; ids kept, RQ14), and ONE loader (`planner/register_frame_load` + `register_rank_rows`) reads the rank schema at every N: the inner-rank fields (row metre, runner-state bars and homes, phi; rank `bar_median_home`, `reach`; per-rank seam bounds; `floors`) are required iff three ranks and refused below, and the staged 3-rank artefact loads through it, agreeing with its S0 reader (`tools/research/register_frame_ranks_load.py`, which retired into it at S2.2). A row names its movement by `id` (RQ14 provenance) or a catalogue triple. `draw_frame` maps rank i to the layout's i-th voice and salts by rank index (identical at N=2), refuses a rank count that is not the scoring's voice count, and draws two ranks until S2; the axes are named by rank (`home_top` ...), their order unchanged. The typed-value gates joined `common.artefact_gates`.
- **As built at S2.2:** the 3-rank artefact is PROMOTED: moved (L017, a move, never a copy) to `data/mined/preludes_3v/register_frame.yaml`, where `load_register_frame(slice_name="preludes_3v")` reads it, and written there by `tools/research/mine_register_frame_ranks.py --voices 3`, its generated header naming `planner/register_frame_load` and "R7 ruled (b)"; its report, preregistration and provenance stay in `data/mined/nvoice/frame_ranks_3v/`, the provenance naming the promoted path (`artefact`). Re-mined on the live corpus: every value identical by catalogue triple, the header and the corpus stamp the only lines that moved. The S0 reader `tools/research/register_frame_ranks_load.py` is retired: the seat census, the finals census and the miner read the rank schema through this one loader, its rank-order names from `common.constants_rank`. Its checks are held against the production loader (`tests/register_frame_test.py`; its `slice` check, which the production parser lacked, now refuses an unnamed slice there too), and what only it kept -- a null `opening`/`gather` as None, which the finals census reads a rank's gather targets without -- is kept by the production row: `VoiceParams.imputed` names the fields the loader imputed to 0.0. The finals census reads it on the fig13 source only, where a null is an unmeasured Bach gather; its `stated_2rank_gather` source keeps the imputed 0.0, because that source reproduces the first run and is the gather-at-home value production's draw reads. **Measured:** Q1 byte-identical (268 of 268 files on P, A, I, X, C, S, T5 and V); the frame, seat-census and finals re-stages moved text, paths, shas, stamps and ids only, and no value.
- **As built at the parts core's K7:** all three artefacts are keyed by ROW name (`schema: rows`, `rows: [upper, lower]`, the 3-row `[upper, middle, lower]`; every table keyed top -> upper, mid -> middle, bass -> lower, values unchanged; a leftover `ranks:` is refused), the FIRST row carrying the apex span and the quantile-drawn fields. `draw_frame` draws by PART, each part on the artefact row its formation home names (`artefact_row`), salted by part index. The inner-row fields moved to `planner/register_rows_inner`. The engine no longer reads `common.constants_rank`; the kept S0/S2 tools do, and their miners write each rank under its row (`ROW_OF_RANK`). `nvoice_parts.md` S10.6 items 69-76.
- **As built at the parts core's K8 (2026-09-29; the S2 removal commit, §9 "Ruled 2026-09-28" item 8 EXECUTED):** the S2.2 rank machinery left the engine: `RegisterFrame.inner`, `InnerRank` and the outer-pair guard (A22); `planner/register_rows_inner` and every field it parsed (each movement's metre, runner-state bars and homes, phi; each row's bar-median home and reach); the `outer` gap, the reserved state names and the rank floors (`RankFloors`, `FLOOR_BAR_SETS`). The per-row seam bounds stay (KB3 reads them), and the draw still refuses a 3-row artefact (KB3's guard). The 3-row artefact was SPLIT mechanically, every value unchanged: `data/mined/preludes_3v/register_frame.yaml` keeps the row schema, and the removed fields are staged in `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml` (`schema: frame_ranks`), which production never reads. `tools/research/mine_register_frame_ranks.py --voices 3` writes both; the kept census tools read the rank fields through the tools-side `tools/research/register_frame_ranks_load.py`, and the rows, gather, imputed flag and corpus through production. Nothing moved. `nvoice_parts.md` S10.6 items 77-83.
- **As built at KB3.8a.1 (2026-10-02; `nvoice_parts.md` S10.6 item 224):** two of the K8 rank fields RETURN to the promoted artefact because the N>=3 register DP's secondary rows (S2.12, harvested at KB3) read them, renamed for what they now are: each row's `member_band` (the bar-median p05/p95, re-expressed about the row's M1 `home`) and `companion_floors` (the RULED `all_sounding_bars` reading only: R7(b) runner row -> adjacent companion row, A2 per lone outer runner row). The staged file keeps everything; the frame carries them by part (`planner.register_companion_floors`). The re-mine of the same corpus build reproduced every existing value.

**RegisterScript** (domain_register.py)
- Keyed (voice, bar, window). A bar with one window has w=0 only.
- `window()` gains the window index.
- The validators iterate windows. A split bar's w=1 entries appear from S1.0 (the derived principal seat) and are judged from S1.3. The realized trace reads them per window since C24 (`R3 Realized bar B wW`, each window's median against its own planned target; a pooled median against w=0's target reported the second chord's seat as drift).
- **As built at S1.0 (C12):** `bars` stays each bar's FIRST window (w=0) per voice, and `RegisterScript.later` maps (voice, bar, w>=1) to a split bar's later windows; the script refuses a later window on a TACET first window, a w=0 or skipped window, and an unscripted voice or bar. `window(..., w=0)` reads either, refusing a window the bar does not have, and keeps its event guard at every w. `planner/register_later_windows.with_later_windows` derives the principal's (the walk voice's) later windows of every split spun bar: the target is the support root `register.support_seat.pair_seats_at` seats for that chord window aimed at the bar's first-window target -- `pair_seats` is `pair_seats_at` aimed at `support_target`, the stamped walk seat -- so it is the render's own pick; the bounds are the first window's. `solve_register_script` and `apply_ladder` (each rung, from its own first windows) attach it; every validator, the ledger, `_body_floor`, `_walk_targets` and the R2 trace read w=0 only. The split was the half-bar clock's until now (prelude_break_plan.md S5.3 B3), decided at render alone. **The two kinds of target differ until S1.3, and S1.3 must read them so:** a w=0 target is the DP's AIM (the render's `support_octave` may re-octave it to clear the figure -- census (i)'s `reoctave` class), while a w>=1 target is the render's SEAT, after that filter, and may lie outside the first window's copied bounds. S1.3 makes w=0 the lane's own clearing seat, which is when the two mean the same thing; its validators will also need to enumerate a bar's windows, since `window(w>=1)` refuses an unscripted one rather than returning None.

**DPSpan**
- Gains `admissible`, `edge_admissible` (None = full product) and `free_voices`, the voices whose node cost counts at this node.
- **As built at S1.0 (C11):** the three fields on `planner.register_script_costs.DPSpan`, all None, each hook seeing read-only seats: `admissible(seats)` returns the names of the rows one node FAILS (`()` = admissible; a bool is refused), `edge_admissible(prev, cur)` judges one transition from the previous span's seats -- every consecutive pair, a tacet gap included, so a hook must allow a pair lacking the voices it reads -- and `free_voices` (distinct voices of the span, asserted) restricts the node cost -- home, event target and ceiling -- while the seat-sum and index-sum tie-breaks read every seat. `register_script_solve` filters at `_states` and `_best_entry`; a span left with no node is an L030 assert naming its bars, voices, candidates and failing rows, and one with no transition in names both spans (RQ12). A ladder rung that trims a hooked span keeps its hooks, so from S1.3 a trim that empties it refuses at that rung rather than trying the next -- S1.3 decides whether that is the ladder's refusal.
- **C29 (2026-09-24), the first live hook:** the figuration walk's per-bar span carries `admissible` = the frame's apex rule (`RegisterFrame.breaks_apex`, one predicate with the validator's `apex_supremacy` row), so a walk seat that passes the summit is refused where it is chosen instead of reaching the ladder, whose rung 1 dropped EVERY bar's top seat for one bar's breach (Chaz, S1.1a's audition of prelude_arch 1007 and 1021). The script regime gated the row already, so the rule is unchanged; only the bars it moves are. The admissible set is downward-closed (a lower seat's window never sounds higher): rung 1 cannot empty it, and rung 4, which drops the lowest seat too, would refuse at that rung -- S1.3's question above. *(True of the apex row alone. From S1.3's B1 a spun walk also carries A1, which under a bass-led figure admits only the high seats: the set is then a band, which a trim may empty, §10 S1.3 B1.)*
- `event_target` stays inert (§13.11).
- **As built at S1.4 (B3): the tacet node.** A bar whose walk the planned texture seats T (a D.solo's principal) is one VOICELESS DPSpan, `register_script_costs_spans.tacet_nodes`: `voices=()`, no candidate, no hook, one empty state at cost 0. It shares no voice with either neighbour, so no seam edge crosses it wherever it sits in the chain (the solver's tacet promise), and `assemble_script` leaves its bars None. `figuration_bars` reads the walk as the span's texture PRINCIPAL, asserted equal to the rank roles' walk voice (L021: no texture, or a principal that is not the walk, is refused by name), and where the texture's one test of a solo span holds (`SpanTexture.runner_alone`: the principal is T) returns the tacet nodes before `runner_roots`, so a T bar carries no apex hook and no A1 hook. The one reader of `voices[0]`, the ladder's rung 2, skips a voiceless node (it has no seat to breathe at).

**Exclusion** (built at S3)
- (onset, kind, value), with kind in {pitch_class, at_or_below, at_or_above, interval_class_with_voice}.
- Principal family entry points gain `excluded: tuple[Exclusion, ...] = ()`, including through the second-voice callbacks at spun_dialogue.py:31-92 (a closure), spun_gesture.py:220-228 and spun_suspension.py:185-195, all fed by the one `SecondVoiceRequest` built at spun_gesture.py:191-208.
- An exclusion is applied AFTER every family fallback (spun_peer.py:118-138 falls back to the seat, at :138). An excluded fallback asserts.

**Salts** (new primes, registered in `AXIS_SALTS` (constants_planner_axes.py:70-77) outside every existing window: 617-653; the register-frame windows base..base+6 on the bases 659/673/683/691/701/709 (:59-66, highest 709-715); and 719 break, 727 half-bar clock and 733 W3 seam grade (:42-50), all three on master)
- At N=2: `SEED_AXIS_OWNER_PERIOD_SALT = 739` (prime, S1.0), drawn through `axis_rng` and consumed by a one-point population, which returns the same value for any draw.
- At N>=3 only: `SEED_AXIS_TEXTURE_ROLE_SALT`, `SEED_AXIS_COMPANION_RHYTHM_SALT` + stride x slot, `SEED_AXIS_ENTRY_OFFSET_SALT`, `SEED_AXIS_ARTICULATION_SALT`, `SEED_AXIS_ARC_SALT`, `SEED_REG_RANK_{PHI,GAP}_SALT`.
- At N=4: `SEED_AXIS_TEXTURE_OWNER_SALT`.
- None touches `content_rng`, `SEED_AXIS_PEER_SALT` or `SEED_AXIS_PEER_SHAPE_SALT`. The frame draw keeps today's `SEED_REG_*` + stride x rank.

### 4.4 Owner schedule and texture state

*(Revision 12: the N=3 clock below -- a measured `period_pair` through map (b) -- is superseded by the `rotation` law over parts, `nvoice_parts.md` §4.2; the N=2 laws are restated over the preset's rotation list at K2, byte-identical -- §0.1.)*

**WHO runs: `plan_owner_schedule`**, called in `device_schedule_model.build_spans` between `plan_break` (device_schedule_model.py:259-262; since #0527 inside `plan_body_roots`, before the body walk) and the device loop (:263-303), on plan_break's OUTPUT blocks (it returns them re-tiled, `widen_climax_panel`, device_schedule_climax.py:139-140), at every N.
1. Read the preset's `clock.law`: the tenure law's home is the preset (ruled 2026-09-23), and the model asserts it is a law its Form runs.
2. `period_pair`:
   - draw one per-piece P by `inverse_cdf` (close/close_length.py:37-47) from the preset's clock population, on `axis_rng(seed, SEED_AXIS_OWNER_PERIOD_SALT)`, a fresh stream that never touches `content_rng`;
   - take b(P) from `_bass_led_bars`' ranked key (device_schedule_device_isa.py:288-317) with the clock's turn ratio and coprime key, the key first (§4.3 `clock`);
   - read `halving`: `press_bar` places it at `max(1, round(total_bars * halving))` of the whole piece (device_schedule_device_isa.py:76-86);
   - build per post-`plan_break` block with today's functions, moved with `press_bar` and `_bass_led_bars` into `planner/device_schedule_owner.py` as their one home: `_swap_roles` (device_schedule_device_isa.py:194-212; restarts on the top per block, so two abutting D.trade sub-blocks of one ground each restart), `_migrate` (:215-225; swap blocks only, clipped at the block edge; applied under `fixed_leaping_bass` until M2, which refuses it there: the contract admits no migration, `admits_migration`), the D.solo role, soprano-led develop rosalias, and top-run pedal and gather.
   - The D.solo role is drawn once per piece by `device_schedule_solo.solo_lead_role` (device_schedule_solo.py:35-40) and passed in. Its scalar `SOLO_LOWER_VOICE_PIECE_SHARE` (constants_two_voice_texture.py:98) stays read there; keying it by N is S2.
3. `even_split`: prelude_arch's phase bank (`_phase_spans`, prelude_arch.py:172-241; the swap arithmetic :209-229 over `_even_split`, :128-133) emits the same object, and every turn, the opening `HEAD` phase included, has cause `phase`. It draws nothing; `_phase_spans` reads each span's `lead_role` off it.
4. `drawn_tenure` (S5): §6.

**Data by N**
- **N=2 (E; C1):**
  - The population is one point, P=2, with ratio 2.27, coprime key 7 and halving 0.65, each referenced from its existing home (§4.3 `clock`, RQ2), so the schedule is today's arithmetic for any draw.
  - This keeps a D018 debt (an axis identical at every seed) and the authored halving, both stated in the preset's provenance.
  - Toccata's no-trade is `period_pair` with the contract zeroing the swap (ruled 2026-09-23): under `fixed_leaping_bass`, `swap_period` returns None (device_schedule_contract.py:49-53, its single home), so the schedule is all top -- apart from migration until M2 forbade it there (ruled 2026-09-28), and apart from a D.solo drawn onto the foundation (praeludium seeds 75 and 86 of 1-90; `nvoice_parts.md` S10.6 item 201). There is no separate no-trade law, and the preset restates no zero.
- **N=3 (R4(b)):**
  - The population is fig13's per-piece rates less the non-trading class S0 decided (846 is its own texture; 881 and 883 are non-trading, §3.2). S0 staged the rates with 881 and 883 included (q .11/.37/.54, X2/df 3.46); the trading-only re-read is staged (2026-09-25, `clock.yaml` `fig13.trading_rates` and `trading_rates_outer`, each with its pair definition), less 873 too, which has no adjacent lone pair:
    - **whole lone-runner chain** (§3.5's pair: adjacent lone-runner bars, the chain reset by any non-lone bar): 10 pieces, q .19/.40/.56;
    - **outer pairs** -- an adjacent bar pair counts only when both bars are a lone TOP or a lone BASS runner, the pair prelude3 can realise, since its owner schedule seats the runner top or bass and never the middle: 10 pieces, q 0/.12/.50, five of them at rate 0 (each trades only through a lone-middle bar). Which of the two the clock draws from was S2's to measure (the realised-rate map), not assumed: S2.1 (below) decides on the outer pairs and stages the whole chain beside them.
  - **Turn ratio 1.60** (S0; top:bass mean lone tenure), not 2.27.
  - **Halving None** (S0: late shortening not supported, §3.2).
  - **The realised rate is not the nominal rate** (§3.5 worked example). S0 (v) computes, per seed, the realised per-piece rate each P gives over that seed's actual trade blocks and migration run. If Bach's per-piece rates cannot be realised over the engine's block lengths, that is a clock-design question for the operator before S2, never a band tweak.
  - **The rate-to-P map (S2.1, measured before any clock code; `data/mined/nvoice/s2_clock/`, `tools/research/nvoice_s2_clock.py`, its decision registered first).** The clock draws ONE per-piece Bach rate -- `inverse_cdf` over the preset's rows, one row per piece and unweighted, on `SEED_AXIS_OWNER_PERIOD_SALT` -- and **map (b)** takes it to the P in 1..8 whose REALISED owner-change rate over the piece's own blocks and migration run lies nearest it, the smaller P on a tie -- a tie taken on the drawn rate's exact decimal (the staged three-place rate the preset rows hold), never on its binary float. **Map (a)**, the nominal inversion (the P whose 2/(P+b(P)) lies nearest), is staged beside it as the comparator only.
    - **The realised rate** is the registered R6 scope `whole_piece_chain` (`plan_census_trade_roles`): owner changes over adjacent pairs of SPUN bars, the chain reset at every bar that is not spun (a pedal, a cadence, a bar outside the body). It is NOT the Bach rate's definition: `trading_rates_outer` counts adjacent pairs whose two bars are each a lone TOP or a lone BASS runner (`clock.yaml`, `pair_definition`). Both count owner changes per adjacent pair of figure-carrying bars, each off its own side's evidence. **S2.5 is bound by it:** production's `realised_rate` must count this chain -- not every adjacent body-bar pair, as the S2 build plan words S2.5 -- or `s2_clock` cannot re-stage byte-identical once the tool imports production's `matched_period`.
    - **L028 declaration (map (b)):** the map compares a COUNTED rate (changing pairs over pairs) with the drawn per-piece rate (a changes-over-pairs of its own), so no bar count is turned into a rate to invert, and no rate is ever divided. Map (a)'s nominal rate IS bar arithmetic -- two changes over a role cycle's P + b(P) bar pairs, one unit over the same unit, so legal -- and that is why it is only the comparator.
    - **Zero rates** (a session decision under delegation, 2026-09-25): `trading_rates_outer` holds five real 0.0 rates, so a rate is admitted on **[0, 1], not (0, 1]** -- a zero is a faithful Bach measurement, never refused or excluded. Drawn, it is the named case `no_outer_owner_change`, and the map takes it by the same nearest rule, never by a division and never as a sentinel P. The P nearest 0 is the one that realises the FEWEST changes, which need not be none: the case names the drawn Bach rate, not the realised schedule, and the staged summary counts the zero draws that realise none.
    - **A seed whose contract never trades is refused** (census (v)'s `sweep`): its realised rate does not move with P, so it would "match" every draw and count as realisable.
  - **Measured** over S0 (v)'s 24 prelude seeds -- a PROXY for prelude3's blocks, which S2.16 re-measures on the overlay's own 4/4 blocks -- under the N=3 law (ratio 1.60, key 7, halving None, each seed's own migration run), on the whole-piece chain: **map (b) stands.** Every seed can realise a rate inside `trading_rates_outer`'s q10-q90 [0, .50] at some P (24/24 against the registered 13), and every seed's drawn rate maps to a P that realises a rate in that band (24/24 against 16). 15 of the 24 draws are the zero case, and only 3 of those 15 land on a P that realises no owner change; the other 12 realise .059-.143, the fewest their seed's blocks allow. **The decision had no power to fire on this reading:** the outer band's lower edge is 0, so "realisable" and "in band" both reduce to "realises at or under .50", which every seed does at P=6..8 (medians .091/.087/.085). The discriminating reading is the one beside it, `trading_rates` [.19, .56]: 24/24 realisable, 16/24 matched in band -- exactly its registered in-band threshold. Map (a) lands 24/24 in the outer band but 10/24 in the whole-chain band, because the realised rate runs well under the nominal: the medians by P are .511/.348/.191/.174/.161/.091/.087/.085 against the nominal 1.0/.667/.4/.333/.25/.2/.182/.154 at ratio 1.60. That is why the map matches the realised rate.

**`realise_device(owners=slice)`** replaces `_spin`'s inline roles (device_schedule_device_isa.py:171-189) for every device (A005: it still draws nothing). The owners carry the D.solo role, so the `lead_role` and `migration` arguments retire with their supply (device_schedule_model.py:301 and :297): `lead_role` (device_schedule_device_isa.py:92, asserted :129-143), `migration` (:94, read only by `_migrate` at :184). `total_bars` (:91) retires with them: `press_bar` (:181) is its only consumer, `:125` only asserts on it, and `_pedal` takes it unread (:355-356). A plain spin (D.solo included) asserts a constant slice; develop and pedal assert soprano. `_trade_specs` (:228-285) cuts a span per (owner, develop) run, as today, so an owner CHANGE starts only at a span start; a CAUSE change under one owner (a bass swap turn running into the migration) may fall inside a span, whose texture takes the cause of the turn it starts in (C5; `texture_plan_test` pins it). The texture's turn grain is therefore the SPAN, not the owner turn (ruled in the S1.0 Chaz pass, 2026-09-24, over cutting spans at (owner, cause, develop) runs, which would move notes): S2's role draw is per span start.

**Principal and secondaries.** The principal is the register bass unless it runs, otherwise the top. At N=4 an inner runner leaves the bass as principal. Secondaries are the rest, in rank order; there are none at N=2.

**Companion roles (R5(b))**
- N>=3: one draw per SPAN start (the texture's turn grain, above) of the secondaries' role vector, from the backed-off grammar, on `SEED_AXIS_TEXTURE_ROLE_SALT`. It is conditioned on the principal role the device table fixes, and on a pedal span on the modal holder class (walk, 93%).
- N=2: nothing is drawn. The principal role is the span's final `figure_family`, copied after `spin_family` and `auto_texture_sequences` (device_schedule_texture.py:51), never looked up in the preset (E; C7).

**Device table** (one principal column at every N; N=2 rows are today's recipes)

| device | principal (every N) | secondary (N>=3) |
|---|---|---|
| D.trade / D.imitate | `spun_dialogue` peer (C) | C line or H held (turn draw given principal C; no quote, Q3 S0) |
| D.sequence.up/down | `spun_parallel` shadow (C); `spun_suspension` on V/V (auto-texture). **R15(a), ruled 2026-09-17:** the principal keeps HEAD's family at every N, so no N=2 row moves and there is no S1.B row | the ordinary backed-off C/H turn draw; **no sequence-specific row** (R15(a)) |
| D.modulate | `spun_gesture` held (H) | C or H |
| D.pedal / gather | holder, per bar walk 93 / drone 7 | C line |
| D.solo | T (S1.4: not rendered since B1; not scripted since B3) | T |
| migration | the top becomes principal | redrawn given the bass runner |
| `fixed_leaping_bass` (any spin device) | `spun_leapbass` (C) | — |
| prelude_arch HEAD/SPIN | `spun_dialogue` peer (C) | — |

**Presence**
- N=2: T only in D.solo.
- N=3: no T outside solo (0/229 bars in 4/4 and 3/4).
- N=4: T only with a structural cause (opening stagger, solo) until S5-0 re-derives rests.
- **Hard (L021 throw):**
  - exactly one R per sounding body bar;
  - the principal is never T outside solo;
  - at N=4, at most one T outside the opening;
  - a T seat is never the next runner. *(WITHDRAWN from S1.4 by the operator (2026-09-24): B2 stated it in `planner.texture_plan.plan_texture` and it refused a plan the owner schedule produces -- prelude 1000 in C on the `preludes` grammar (reachable only from a hand-built brief: no shipped genre walks that table) hands the figure at bar 37 to the voice its solo rested. A refusal of the schedule's own output is not the fix; the rule is OWED to the owner schedule (`planner.device_schedule_owner`) when it goes N-voice (S2), with that plan as its known case.)*
- **As built at S1.4 (B2), then withdrawn:** B2 stated the last rule once, in `planner.texture_plan.plan_texture` (a span whose runner the span before seats T refused by its bars). WITHDRAWN from S1.4 by the operator (2026-09-24): B2 stated it in `planner.texture_plan.plan_texture` and it refused a plan the owner schedule produces -- prelude 1000 in C on the `preludes` grammar (reachable only from a hand-built brief: no shipped genre walks that table) hands the figure at bar 37 to the voice its solo rested. A refusal of the schedule's own output is not the fix; the rule is OWED to the owner schedule (`planner.device_schedule_owner`) when it goes N-voice (S2), with that plan as its known case. So a voice resting through a solo may come back as the runner; the register events' re-entry (§4.5 Events) therefore excludes the runner itself -- its entry is the carrier change's.

**Contour (perceptual target §2; R16(b)).**
- Each SECONDARY gets one CompanionArc per turn.
- The shape class is drawn from the grammar's shares keyed by turn length (§3.2, §3.5). The goal is the turn-start home plus a signed displacement drawn by quantile, and an arch peaks in the rank's apex window.
- The arc sets the per-window HOME the DP's co-equal node cost measures against. This is the encoding §13.11 found co-equal; there is no new cost term.
- **No reversal veto** (S0 did not confirm one: Bach reverses on 3/17 turns of 3-4 medians, and on .89 at N=2 and .625 at N=3 of turns >= 5 bars).

**Conversation (R16(b)).**
- Runner hand-offs.
- The hold exchange, drawn before the solve (§4.6).
- **No quotes** (Q3 INCONCLUSIVE, pre-chosen branch (b), S0). They return only as an S4 A/B. At N=2 the share is 0.

**Break events.** The seam lift touches the principal's peer slots only (`stamp_peer_grammar`'s lift). The swell places its panel and never diminishes the runner (prelude_break_plan.md A3 REVISED, 2026-09-25); its density event, a second voice running a figure of its own, is not built. At the handover (#0333 Part 2), the seat that runs next gets the approach key.

**Pre-close.** The gather D.pedal block has the top running, the bass holding the dominant pedal per bar class, and secondaries as C lines on planned pedal-window lanes (§4.5). The appended retrieved final supplies the last bar. Nothing pulls toward the gather.

**Trace (D003)**, one entry per turn at every N. On device_schedule it is a tree node: the tree replaces the flat lines at serialise time (device_schedule_tree.py:66; tracer_pipeline.py:83-88,146-152), so a `trace_decision` line there never reaches the `.trace`. On prelude_arch it is a flat `trace_decision` line.
- `Texture turn b9-10: runner v2 (swap_turn, P=4) | v0 C line arc fall 67->62 | v1 peer principal | drew C w=.73`.
- At N=2, as built (S1.0 C5, `planner/texture_plan.turn_line`): `turn b1-2  runner v0 (swap_turn) | v1 peer principal`; a turn crossing families states the principal span by span, `turn b20-27  runner v0 (develop) | v1 held b20-23, shadow b24, suspension b25-27 principal` (prelude seed 1): adjacent spans of one material are one part, and a one-bar part prints as `b24`. The device walk states its turns as the children of one `TEXTURE` tree node (tree mode drops flat lines); prelude_arch prefixes each `L2p Texture `. P is not stated at N=2, where it is the same for every seed. prelude_arch's turns, the opening `HEAD` phase included, carry cause `phase`.
- Pedal spans add `holder b17 walk, b18 drone`.

### 4.5 Register authority

**Frame.** `draw_frame` (§4.1 row 4) is pure and salted, so moving its call to `formal_planner` changes no value.
- As built (C8): `formal_planner.plan` draws it before `model.build_spans`, under `brief.register_slice and brief.canon is None` -- since C21 the one predicate `ResolvedBrief.draws_register_frame`, which the register step and the engraver's planned homes read too -- and it rides `FormalPlan.register_frame`; `run_register_plan` reads it (refusing a slice plan without one, L030) and `RegisterPlanResult` carries the script alone; `_stamp_close_handover` reads the plan's frame. A frame-infeasibility refusal is now raised in the census's `plan` stage (`nvoice_plan_read.STAGES`).
- At N=2 the rank rows are the existing artefacts re-keyed, so it draws the frames it draws today for prelude, toccata and invention (construction; confirmed per Q1). *(Since the parts core's K7 the rows are keyed by row name and the draw loops the formation's parts, each on the row its home names; values and draws unchanged, `nvoice_parts.md` S10.6 items 69-73.)*
- The feasibility redraw stays inside the draw. No ladder rung redraws the frame, phi or arcs, and no rung touches owners, presence, articulation or the runner.

**Homes: one function home(rank, runner state).**
- **Runner, outer rank:** the trajectory mechanism, untouched (S13.7), homed on the runner's seat target (since K4, the Form's data, §4.3). **Inner rank** (N=4): the frame's rank home in seat space (R6(a); S5).
- **Principal under an outer runner:** its seat target, the Form's target plus the `principal_lift` when it sits above the runner (`register_script_costs.walk_home_centre`, reading the planned texture's `principal_target`; `register.span_frame.seat_target`, K4 -- `walk_target` + lift before), 52 under a top runner and 76 under a bass runner (S13.8 decision 2; C5, C6).
- **Principal during an inner-runner turn** (N=4): the frame's rank home (R6(a)).
- **Inner companion:** lower active outer home + phi(rank, runner state) x (upper active outer home - lower active outer home). phi is drawn per piece by quantile, with a bounded feasibility redraw inside its draw. S0 phi(mid): under a top runner .307/.468/.681, under a bass runner .532/.693/.745 (8 pieces, backed off before use). *(Revision 12: phi retired, leaving the engine at the parts core's K8; a keyboard middle part draws its own home, `nvoice_parts.md` §3.2 -- §0.1. The S0 phi stays staged, read only by the census tools.)*
- **Arcs** move secondaries' homes within a turn.

**Runner lane (plan data).**
- Spun bars: `register_targets` + cell reach through `fig_seat_window` (seat_window.py:75-79).
- Pedal bars: the shared pedal runner seat function, the exact computation of realize_span.py:113-122.

**DP nodes (one solver, co-equal costs, class-keyed grain).**
- **Principal, figuration material:** one node per bar, its downbeat window. This is HEAD's grain (register_script_costs.py:105-111).
  - Its second window in a split bar is DERIVED at plan time by HEAD's render rule: the second chord's root seat nearest the bar seat among those clearing the planned figure root by 8 on its own side, at or below for a bass-led (upper) principal, widest gap if none clears (spun_seat.py:58-103, :157-180) *(until S1.3; since B2 a window with no clearing seat is refused, and the A1 row refuses it at the solve first)*.
  - That rule moves into one shared seat function in `register/`, read by the planner and the render (A007); `bar_windows` (realizer/realize_window.py:39) moves there with it (ruled 2026-09-23). The derived seat is no DP node at all -- `with_later_windows` derives it after the solve (C12) -- so the downbeat optimum is HEAD's by construction, and S1.3's check of the w=1 seat is an `admissible` closure over the node's w=0 seat. (Revision 7 named `free_voices` as the exclusion here; the build derived the seat outside the DP instead, and `free_voices`' reader is S2's secondary window nodes, below -- S1.0 Chaz pass, 2026-09-24.)
- **Secondaries (N>=3):** a node per chord window, pedal windows included. The runner's and the principal's planned seats are context rows at each node.
- **Imitative material:** entry and episode spans, as HEAD (register_script_costs.py:115-180, built at :217-218).
- **Edges.** Continuity edges join nodes sharing a voice. At a carrier swap the principal's edge drops because it changes voice index (S13.8 decision 2). A secondary keeps its edge across an outer swap.

**Candidates**
- **Principal:** chord-root octave seats (#0336).
  - Until S1.3: HEAD's reach-window set (register_script_costs.py:59-85).
  - From S1.3: the render's own seat set, `octave_seats(root, key, 0, sounding_low, sounding_high)` (spun_seat.py:167-169). Plan and render then seat from one set, and a window's clearance is infeasible in the plan exactly when the render would relax. *(MEASURED AND REJECTED, 2026-09-24, §10 S1.3 "Measured": it moves 103 lanes on 11 approved plans with no clearance reason, against §5 (C); the parity it buys is moot on the population. The principal keeps HEAD's reach-window set; S1.3 adds A1 to it.)*
- **Secondaries:** member seats, meaning every MIDI pitch whose pc is in the window's `chord_pcs` (raised pcs excluded), within the rank's mined reach and inside its seat Instrument.

**Costs.** `_span_value` / `_edge_cost` are unchanged and co-equal. `event_target` stays inert (§13.11).

**`admissible(seats)`, all hard:**
- **A1 seat clearance and side.** The render's own geometry (spun_seat.py:80-83).
  - `principal_runner` = 8 on BOTH windows of every spun bar (#0264; E; C4), hard from S1.3. **R7(b) leaves this row alone**: the principal keeps 8 at every N, so nothing changes at N=2.
  - At N>=3 runner-adjacent secondaries use `companion_runner` bounds at **R7(b)'s mined floors, read on `all_sounding_bars`** (ruled 2026-09-17; §3.2, §9 ruling 1): **top->mid 0.0**, mid->top 2.0, mid->bass 1.1, bass->mid 2.0. Under a top runner the row is an ORDER — the middle sits at or below the runner's bar extreme — and not a clearance at all. The lane-geometry reach is reported beside it, never as a second rule.
  - **Why that bar set.** The row is evaluated where the runner, the middle and the principal all sound, so its floor belongs on the bars where all three sound. `each_floor_own_bars` also counts lone-runner bars whose third rank is tacet, which is two-voice texture and not this row's geometry (`frame_ranks_report.yaml` `floor_bar_sets.which_bar_set_each_design_row_should_use`). That reading gives top->mid -1.0 and mid->bass 1.4; the census stages both and the design reads one.
- **A2** (N>=3): companion-companion target gap >= mined p10 (S0: 3.0 under either lone outer runner). A2's own definition already reads all-sounding bars, so its floor is the same number in both readings and the two rows now share one bar set.
- **A3 allocation** (§4.8):
  - companion pcs distinct unless doubling the register bass's pc;
  - exactly one quality owner;
  - no raised pc;
  - at N=4, the triad completed first, then the root doubled.
- **A4 holdability** at the R8 span (N>=3).
- **A5** (N=4): the rank-keyed staff side (R18).
- **An empty admissible set is an explicit L030 assert** in the solver, naming the window, voices and failing rows, with a reject fixture; it lands with the DPSpan hooks at S1.0 (ruled 2026-09-23). Today a span left with no candidate raises a TypeError where another span follows it (register_script_solve.py:93: `best` is None) or a ValueError where it is the last (:99: `min` over an empty table), never an L030 refusal. *(Built at C11: the `admissible` hook returns the rows a node fails, so the assert names them with the span's bars, voices and candidates.)*

**`edge_admissible(prev, cur)`:**
- **Tie rows** (N>=3): a secondary whose hold pattern ties into this window keeps the same seat, and that seat's pc lies in both windows' `chord_pcs`.
- **Plan-level parallels:** no two companions move between consecutive nodes by the same perfect interval class. Note-level D013 stays at render.
- **Approach:** for SECONDARIES, approach <= an octave. S0: Bach holds this on .992 of sounding secondary notes, but only on .909 of re-entries after at least a beat (4 of 44 exceed it, q90 11). The row is kept as written, stricter than Bach on re-entries, and recorded as a goal gap (§8), not loosened after the data.
- **Arc reversal:** none (S0 did not support it).

**Script and presence.**
- The runner is never in `script.bars`. SpanTexture seats are the authority for R/C/H/T.
- A companion's None in the script = T, asserted against the texture plan from S1.4.
- D.solo non-runners are None from S1.4. Re-entry emits a per-voice entry event, as `_reentry` requires (plan_invariants_register.py:118-126).
- **As built at S1.4 (B2):** the re-entry event is built (§4.5 Events, `planner.register_events` row A7) ahead of the None it answers (B3). `_reentry` stays keyed by BAR, not by voice: a window after a tacet passes if ANY entry event falls in its bar, so the per-voice carriage is the record, not what the validator matches.
- **As built at S1.4 (B3):** a T walk is a voiceless tacet node (§4.3 DPSpan), so the script leaves it None, and `register_driver_step.run_register_plan` asserts presence (`planner.register_presence.assert_presence`, landed inert at R) IMMEDIATELY after `solve_register_script`, before the ledger and the first validate: a presence defect is named by its own rule, never first as a `reentry` row that enters the ladder, whose terminal rung could refuse before a later assert ran. The ladder builds its spans once through the same span builder and its rungs only trim candidates or edit events, never a voice, so its script keeps presence by construction. The assert is vacuous on the imitative chain (no figuration span) and never reached on the canon path. The lane door then stamps no lane on a T bar (`register_lanes`: a TACET bar gets none), which B1's runner-alone render never reads.

**Ledger**
- `_pair_rows` emits rows per (bar, window) with class in {principal_runner, companion_runner, companion_companion, line_line} and a bound. `_pairs` reads `row.bound`.
  - HEAD: one `order` and one `clearance` row per same-body pair, bound 0 and unread (register_ledger_build.py:80-92); `_pairs` judges each order-row pair on the bars where both voices are scripted, against the constant 8 (plan_invariants_register.py:64-77).
  - S1.0 emits `line_line` rows at bound 8 (`FIGURATION_SUPPORT_CLEARANCE`), judged at w=0 only.
- Figuration chain: `principal_runner` rows are not emitted until S1.3, where they gate (RQ13, ruled 2026-09-23).
- **As built at S1.3 (B1b):** `build_seam_ledger` takes the plan's `figurations` and `grid` and emits, per spun span, one principal_runner `order` row per (bar, window) the walk is scripted in, at bound `FIGURATION_SUPPORT_CLEARANCE`, whatever the two hands' bodies. The runner is not scripted, so the row carries it: `SeamRow.runner` (which voice of the `(upper, lower)` pair) and `SeamRow.anchor` (its planned root, `register_principal_clearance.runner_roots`), required on this class and refused on every other. `_pairs` judges a principal_runner row at its own window, w>=1 included, the walk's seat against the anchor, named `principal_runner v{upper}/{lower} bar {b} w{w}`; line_line rows keep w=0 only. It restates the A1 hook the solve already enforced, so the scripted regime's gate finds nothing on the population: P, A, I, X, C and the reporter's plans byte-identical to B1.
- Invention: line_line rows with bound 8 evaluate the inequality `_pairs` evaluates today (plan_invariants_register.py:72-76), so its validator output is identical (construction).
- **As built at S1.0 (C13):** `SeamRow` gains `pair_class` (`PAIR_CLASSES`; `PAIR_CLASS_LINE_LINE` the one emitted), `bar` and `window`, and refuses a pair row with no class, an unknown class or no bar, and a voice row carrying any of them. `_pair_rows` emits, per shared-body pair, one `order` row per (bar, window) both voices are scripted in -- the first window, then the later ones both hold -- at bound `FIGURATION_SUPPORT_CLEARANCE`, anchored at the bar's start. HEAD's second row kind, `clearance` (bound 0, never read), folds into it and leaves `SEAM_ROW_KINDS`: the one pair row carries its bound, 0 being a pure order (S1.3's companion_runner under a top runner) and 8 the ruled clearance. `_pairs` walks the rows in ledger order (pair, then bar) and judges line_line at w=0 only: a crossing, else a gap under `row.bound`, with HEAD's message strings; a row naming a window the script does not seat refuses (the ledger proves another script). The pair order is now the sorted one: HEAD iterated a SET of pairs, which equals it up to three voices and not at four -- no N=4 genre has a register artefact yet, so nothing moved. (The `:72-76` above are HEAD's lines before C13.)
- **As built at KB3.8b** (deleted 2026-10-07 with KB3's dark code, KB3 WONTFIX 2026-10-06)**:** the companion rows are emitted per scripted secondary window by `planner.register_companion_ledger` from the SAME pairs the joint node judges (`planner.register_companion_pairs`): `companion_runner` anchored at the runner's planned lane extreme on the secondary's side, `companion_companion` at A2, each bound the floor's ceiling (exact over integer pitches); a pair holding a bar's secondary gets no line_line row there; the validator reads every pair at its own chord window (`later` for w>=1) and anchored rows by `row.runner`; reach bounds are by voice (`planner.register_rank_bounds`). Compass and apex on a secondary's w>=1 windows are NOT yet validated (the DP's apex row judges them; owed with the ladder over joint nodes, which refuses by name today).
- The max-gap row at mined p90 only reports (R11).

**Gate.** A figuration plan that cannot be proven after the ladder refuses (register-authority's Q1 ruling 2026-08-27; register_driver_step.py:86-105). The imitative chain is report-only: it never climbs the ladder and never refuses (:86, :104-105; since `59cfc1a03`), and the ladder's terminal (register_ladder.py:95-97) is unreachable from production.

**Ladder.** HEAD's `_RUNGS`, one list, for every chain at every N; unchanged (rung 2 skips a voiceless tacet node since S1.4 B3, S4.3).
- S2 predicts its firing rate at N=3.
- If blanket rungs cannot clear N=3 plans, that is a hard stop. A ladder redesign would then be its own ruled stage, applied to every chain.

**Events.**
- Turn-boundary entry for the incoming runner.
- Role change.
- Per-voice entry at every T->sounding. *(As built at S1.4 (B2): `register_events.tacet_reentries` reads the planned textures of each pair of ADJACENT spans and emits, per voice the span before seats T and this span sounds, an `entry` at the boundary carrying that seat's material (register_authority_specs.md §4.3 row A7); both spans must carry a texture (L021). A voice seated T again (a solo turn tiled by two spans) rests on and does not re-enter. Never the runner: a runner is never scripted, and a voice back from a tacet that takes the figure is a carrier change, whose entry `_carrier_changes` emits (the S4.4 rule that made this vacuous was withdrawn, §4.4 Presence). Across a gap there is no boundary and no event. The S1.4 dark reporter's tacet-to-sounding boundaries read it (`tools/research/nvoice_s1_4_plan.tacet_to_sounding`, A007). No shipped plan has a T->sounding boundary, so no event is emitted today.)*
- Continuation for companions across swaps (same voice index).
- Per-rank seam bound (S0: continuation p99 top 9.9, mid 17.6, bass 12.5).
- The gather event stays a ledger and trace marker with no pull, at every N.

**Lane door** (`planner/register_lanes.py`)
- Writes `lanes[voice][(bar, w)]` for every companion of every spun and (N>=3) pedal window.
- `spun_seat._bar_bases` and the peer read the lane of the window they render.
- The principal's w=1 lane carries the derived seat. Its `lo`/`hi` are the bar window, as the peer reads today (spun_dialogue.py:80).
- The plan-less branch (spun_seat.py:165-166) and the peer's window-None path are deleted at S1.1a, when prelude_arch reads a planned lane.
- **As built at S1.0 (C14):** `common/domain_lane.py` holds `WindowLane(target, lo, hi, derived, tie_from_previous=False)` (RQ15; lo <= hi asserted) and the `LaneDoor` type (voice -> (bar, window index) -> lane) -- its own module, the design's `domain_texture` being `domain_span_texture` and at the M008 cap. `GaitVariant.lanes` replaced `walk_targets`/`walk_window`. `planner/register_lanes.py` (`plan_lanes`, `stamp_lanes`) took over `register_driver_step._walk_targets`/`_stamp_walk` (80 -> 62 statements): every spun bar's walk voice gets a w=0 lane from the script's first window and, at a split bar, a derived lane per `RegisterScript.later` entry; a TACET or non-spun bar gets none. `register.support_seat.support_target(spec, roles, bar, w)` reads `lanes[walk_voice][(bar, w)]` and refuses a scripted window without one (never seats at 0); `pair_seats` and the render's `_seat` take the window index, and `SecondVoiceRequest.window_index` carries it to the moving peer, which prefers its lane's (lo, hi) -- at a later window the bar's bounds, as before *(since the parts core's M1w only the peer's SKELETON notes -- pinned, change and strong onsets -- are laned, the solve's `lane` tier; its fill notes may leave the lane, `figure_memory.md` S4.2 "M1w")*. Note-identical because the w=0 lane is exactly the old walk seat and window, and `support_octave` is idempotent on its own pick in all three branches (nearest clearing, at-or-below, widest gap), so a later window aimed at its derived seat seats it. With no lanes (prelude_arch) the legacy branch runs unchanged *(until S1.1a, below)*. The census tools read lanes; `plan_census_seats` keeps its S0 comparator, classing every window against the bar's FIRST-window aim.
- **As built at S1.1a (commit S):** prelude_arch reads a planned lane (`register_slice: preludes`, §10 S1.1a), so both lane-less paths are deleted. The plan-less branch -- `support_target`'s since C10, spun_seat.py:165-166 before -- is gone: `support_target` asserts the spec's gait variant and its lane door, naming the fix (the genre's `register_slice:`, the lane stamp), and then the window's lane as before; `BASS_LED_SUPPORT_LIFT` leaves support_seat and is read by the DP home alone. `spun_dialogue._NO_LANES` is gone: `_make_moving_peer` takes `lanes` as a required argument, `_walk_lanes` refuses a span whose door is None or holds no lane for its walk voice, and the peer refuses a chord window with no lane. `spun_peer`'s `window` is required (`tuple[int, int]`) in `spin_bar_peer` and `_ranked_peer_positions`, and the in-window rank reads it unconditionally (the window-None path deleted; spun_peer stays at 75). A lane door stays `GaitVariant.lanes: LaneDoor | None`: None until `attach_register_plan` stamps it, and on the periodic Form's variants, which no spun render reads.

**Close handover.** `_stamp_close_handover` over every present voice. HEAD already stamps the whole gather target (register_driver_step.py:229) but gates on top and bass only (:224-227); the gate becomes every `layout.present` voice. The body floor stays the bass's (:228) *(since the parts core's K6 the FOUNDATION's, `Formation.foundation()`, S39)*.

**S0 feasibility census** (N>=3; decides R7 and predicts S2). Recorded per device x runner seat x cell down-reach class x (R7 option, R6 option), including pedal windows:
- the share of windows with an admissible assignment;
- the share with a feasible hold pattern;
- the resulting outer seat span;
- the lane-geometry note reach.

INFERENCE (revision 2 arithmetic, in seat geometry): at N=3, with runner seat S, register-bass root seat S-12k, and a runner-adjacent middle >= 8 below S and >= 3 above the bass, k=1 admits only members 8-9 below S. The census decides whether k=2 (outer span 24; Bach outer p50 19, p90 28) is forced.

**S0 census result (`seat_census_3v/census.yaml`; HARD STOP, the prediction failed, nothing tuned).**
- **What was enumerated:** windows, not plans. 24 keys x the 7 natural triads, the minor dominant triad and V7 x the 35 cells of the motion_preludes pool (20 reach pairs) x develop state x leashed runner seats, crossed with fig13's per-piece phi and reach.
- **R7(a) + R6(a), top runner, spun root seat, develop `state`:**
  - admissible .880;
  - **median outer seat span 12**; admissible with a k=1 principal .750; share of admissible windows with span >= 24 .357;
  - by quality, k=1: major .736, minor .843, dim .843, dom7 .430.
  - **k=2 is NOT forced.** The chord third at S-8 or S-9 clears S by 8, and the principal at S-12 by A2's floor of 3. The revision-2 inference named exactly these members and misjudged A2's room.
  - The prediction failed in its own stated seat geometry. Revision 2's R7 evidence had measured the 8 from the runner's LANE (the 2-step cushion). Read that way (the `a_lane` diagnostic, not a ruled option), k=1 share is 0 and the span 24, but only .358 of windows admit a middle at all.
- **Bass runner:**
  - R7(a): k=1 share 0 in every R6 option, because above a bass root S+8 and S+9 are never chord members. **k=2 is forced**, median span 24, admissible .989 / .978 / .964 (R6 a/b/c).
  - R7(b): admissible .996, k=1 .118 — the same under both floor readings, since bass->mid is 2.0 in each.
- **Other rows, top runner:**
  - R7(b) on `each_floor_own_bars` + R6(a): admissible .966, k=1 .737, median span 12.
  - **R7(b) on `all_sounding_bars` — the RULED row — + R6(a): admissible .944, k=1 .628, median outer span 12, share with span >= 24 .412.** By quality, k=1: major .623, minor .655, dim .654, dom7 .538 (`by_quality_top_runner_state_R6a_R7b_all_sounding_floor`).
  - R6(c): R7(a) .881 (median span 24); R7(b) .956 on `each_floor_own_bars` and .934 (k=1 .563) on the ruled `all_sounding_bars`.
  - `descend` + R7(a) + R6(a): admissible .950 (the pooled `down=all` row), median span 24.
- **Pedal windows** (D.pedal gather, drone degree 5, top runner, drone holder only), the tight cell:
  - R7(a): admissible .349 (R6a) / .373 (R6c), k=1 .093;
  - R7(b): **.709 (R6a) / .628 (R6c), k=1 .241 / .169** — identical under both floor readings, so the ruled reading costs the pedal class nothing.
- **Not censused, with reasons in the artefact:** hold-pattern feasibility; the pedal walk holder (93%); quality ownership; D.sequence (R15 was unruled at census time); D.solo (vacuous). The principal's DP continuity is not modelled (HEAD's `_support_octave` pick at the home stands in). **R15 ruled (a)** puts a sequence span on the ordinary principal family and the ordinary secondary draw, so its windows are the `spun_root_seat` cells already censused; S2 confirms that on plans rather than by a second census.
- **Two deviations, both now measured, not argued:**
  - **The +-7 state leash CAN flip the result** (`census.yaml` `leash_sensitivity`). The census leashes `state` windows +-7 where HEAD's state bar minimises the joint cost |m - home| + |m - prev| with no hard leash and no previous bar in an enumeration (figure_register_trajectory.py:230-247). Re-running every state cell with the leash removed (1066884 -> 1590720 windows) moves at least one measure in all 192 cells, and moves the prediction's own statistic: **median outer seat span 12 leashed, 24 unleashed**, so the k=2 verdict under R7(a) + R6(a) is LEASH-DEPENDENT. Revision 5's "the span quantiles show this cannot flip the result" is **REFUTED**. Nothing was tuned: the censused rows keep the leash as registered, and which geometry is right needs a previous bar, so it is S2's dark reporter's measurement (§10 S2).
  - **The A2 and R7(b) bar sets are reconciled.** Both floors are now read on each set and staged side by side (`floors.{each_floor_own_bars, all_sounding_bars}`), and the design reads `all_sounding_bars` for both (A1, A2 above).
- **Consequence, and the ruling taken:** by R7's own pre-stated rule ("(a) only if it seats every device x runner-seat class inside Bach's p90 28; otherwise (b)"), (a) does not seat the pedal class (.349) or 12% of top-runner trade windows. **R7 ruled (b)** (§9 ruling 1), on `all_sounding_bars`: admissible .944 in the top-runner trade cell and .709 / .628 in the pedal cell, against #0264's 8 for the principal, which is unchanged. The (a)/(b) A/B stays at S4.

### 4.6 Rhythm and articulation

**Principal (every N): its family's strike rule, restated exactly (E; C2).**
- Held support and suspension strike every strong beat of the window and the window's start, whether or not the runner attacks there (spun_request.py:73-79).
- The peer attacks every strong-beat runner onset, then its drawn slots highest-rate first up to the runner's onset count. It always attacks a window that starts inside the bar, and a bar with no runner onset gets its downbeat (spun_peer.py:84-105; spun_dialogue.py:103-114).
- The leaping bass strikes every beat. The shadow is locked. *(Since the parts core's M1w, over a phrase breath's approach the peer strikes nothing finer than the approach rhythm. The leaping bass still strikes every beat on every praeludium: M1w's drawn Bach-bar bass is built but not enabled, Bob having refused it. `figure_memory.md` S4.1, S4.2 "M1w".)* *(2026-11-25: the leaping bass and the praeludium were deleted, d762c8905.)*
- The principal's rhythm is `stamp_peer_grammar`, unchanged: the density and tilt, the pinned rising shape, the per-bar coin per 16th slot in order with strong slots included, and the A4 seam lift (peer_rhythm_source.py:193-217, after the `_assert_served` refusal at :189-190). *(Since M1w the slot thresholds are the span's figure currency's; the coins are unchanged.)*
- At N=2 the families keep computing these rules at render against the frozen runner; the plan records the family and its rule id.
- Bach's 3-voice principal attacks less (bass C .87, top C .55; §3.2; S0 plan grain: principal P(attack | tie legal) .286, .242 before `038f5f0c6`). That difference is an S4 A/B, not N=3 data.

**Suspension (every N): a family pitch decision, not an articulation option.**
- The suspension family decides its lean at each window's first strike with a carried pitch, against the frozen runner (OD-1), by HEAD's rule (spun_suspension.py:70-109, :145-164).
- The lean is exempt from member allocation: its resolution is the allocated member.
- Secondaries are placed after the principal (R9(a)), so they see the lean.

**Secondaries (N>=3).**
- **Articulation grain:** every metric strong beat and every chord-window start, the same positions for every secondary. These are plan data, independent of the runner. **S0 measured it (fig13):** P(attack | tie legal) .182 (14/77), tie illegal .756; next window start after a legal tie .455, after an attack .722 (the .156 (14/90) and .736 quoted before predate the one-accent re-stage, `038f5f0c6`). Keyed by N; most cells back off to the legality split.
- **Options:** attack, or tie. A tie is legal iff the pc lies in both windows' `chord_pcs`, and the DP enforces the same seat.
- **Hold pattern:** drawn BEFORE the seat solve, on `SEED_AXIS_ARTICULATION_SALT`, from `P(attack | runner seat, rank, role, tie legal)`. Tie legality is read from the grid's common tones between consecutive windows. The draw is conditioned on the principal's strike rule and, for the hold exchange, on the other secondary's pattern and on who held last. **The tables it reads are the plan-option readings** (re-staged 2026-09-25, §3.2): at LEGAL positions only, over {attack, tie} -- tie is `tie_legal` or `held_into_new_chord_member`; `rest`, `suspension_legal` and `neither` are no option, excluded and counted, never folded into tie -- and over C and H voices alone (an R' voice's rows are excluded and counted, §8 item 4), with root attack .214 / tie .786 (n=117, fig13). The measured exchange mixes legal and illegal positions (a top-runner secondary attacks .408 when the principal attacks, n=98, and .833 when it holds a legal tie, n=12), so it is re-read on a C or H secondary's legal rows over the same options and its backoff chain is ROOTED at that root, the tie_legal level: the two tables share one root. There a top-runner secondary is observed to tie .938 when the principal attacks (n=32), but the cell does not differ from the root by the §4.3 rule, so the draw reads the root; 8 of the 10 `given_principal_state` cells back off to the root (`bass|rest` and `top|rest` keep theirs, n=1 each) and all 9 `given_previous_holders` cells do. The exchange keeps the principal's MEASURED state as its condition, so a plan principal's hold is looked up as `tie_legal`. The exchange state resets at owner changes, so no cell carries a holder state across a runner hand-off.
- **Proof:** the DP proves each tie by edge rows (§4.5). An infeasible tie is removed only by the ladder or refused, never silently.
- **Weak onsets:** per-slot coins on the secondary's slot salt, at a per-piece density keyed by (N, class), from a mined companion profile. A metre is admitted at 100 bars (`analysis.device.peer_currency_profile.MIN_PROFILE_BARS`, which admits AT the floor; it moved there from `extract_peer_rhythm` on 2026-09-23).
  - **S0: the comparison test as written is dropped.** Revision 4 used the 3-voice profile only if it lay inside the 2-voice profile's sampling interval. That test fails for Bach's own N=2 prelude companion in every metre (4/4: 14/14 weak slots outside, because `peer_rhythm.yaml` pools about 3000 all-genre bars, giving an interval of about +-.02), so it measures a definition difference, not N.
  - **Population and unit, RULED with R10 (2026-09-17): the profile is fig13 pooled with trusted4, and the 100-bar floor is counted in MOVEMENT bars**, the unit R10's own evidence counted. In prelude3's ruled metre that pool holds 3315 movement bars (1008 secondary-C voice-bars, 719 secondary-C bars) against fig13's 97, and it disagrees with fig13 on no weak slot. All three units and all three candidate pools stay staged beside the ruled one, each with the verdict it gives, in `companion_profile.yaml` `verdicts[metre].floor_units` — S0's tool chose neither. The ruled pool's candidate block also records what a plan draws from (2026-09-25), at every metre: the pool's secondary-C profile and its per-piece densities, the median attacks per bar of each movement (4/4: 50 movements, q 3.0/5.0/6.55). `verdicts['4/4'].ruled` points to it, at R10(a)'s one metre; no other metre stages a `ruled` block.
- **Co-attack:** a secondary's weak slots are re-weighted against the principal's expected onsets by the mined co-attack ratio (S0 fig13: .814).

**Totals (N>=3 only).**
- Planned per-voice attacks per bar are compared with Bach's per-configuration totals (keyed by N). The principal counts at its expected rate: slot rates x tilt x shape. Lift bars are exempt.
- A plan sum above Bach's is a planning defect, never a density knob.
- Nothing is checked at N=2: the ear-approved rising peer and the seam lift are not judged against Bach's totals except by an S1.B ruling (C3).

### 4.7 Realizer

*(The parts core's M1, 2026-10-01 (`figure_memory.md` S3.5, S6): on SPUN spans the per-window render below is
replaced by PLANNING. Fill 1 plans the runner's every chord window and fill 2 the principal's, into the line plan
(`GaitVariant.line_plan`), and `render_spun_span` only emits it: nothing in the spun render reads a realised note.
The families became per-onset functions under the line kernel (G restates today's ranker line; L departed from it
only to cure a metric-parallel member -- L was deleted 2026-10-07, one departure in the whole Q1). The CompanionState (S1.5a) is DELETED: each part's seam context is its own
previous PLANNED notes, keyed by part, and every family's D013 veto is seeded with them at every spun seam. The
seam carry keeps only its pedal LOG half (S1.5b R0). The pedal spans, the pedal walk's within-span `low_seat` and
the solo's T seat are unchanged. The secondaries (N >= 3, KB3) become a third fill under the layering contract.)*

**Orchestration.**
- One shared span-render loop (`realizer/span_render_loop.py`), called by `device_schedule_model.render_model_body` and `prelude_arch.render_model_body`, replacing today's two copies (device_schedule_model.py:386-421; prelude_arch.py:360-389).
- At S1.0 it threads HEAD's state unchanged:
  - **Two carries, not one.** The role-keyed VM `SpanCarry` (realize_seam.py:24-39): `realize_span` returns `empty_carry()` after a spun span (realize_span.py:193-197) and `next_carry` after a pedal span (:231-233). The voice-keyed `SpunCarry` (`next_spun_carry`, spun_carry.py:84-93), computed on the span's notes AFTER the solo drop (device_schedule_model.py:411-413). *(Since S1.4 B1 there is no drop: it is computed on the notes the span renders, a solo's runner alone -- the same notes. Since S1.5b R0 the two are ONE carry, below, built from the rendered notes at span_render_loop.py:112; realize_seam.py and spun_carry.py are deleted.)*
  - **No loop-scope `prev`.** The principal's `prev_sup_pos` resets per span inside the family (spun_gesture.py:134).
  - **The solo drop is keyed on the span's START bar.** A span whose `start_bar` is in `solo_bars` keeps only `solo_figure_voice` (device_schedule_model.py:390, :404-412); a span that only overlaps a solo bar is kept whole. `solo_bars` re-derives the D.solo bars from `tiled_blocks`, not from the blocks `plan_break` returns (device_schedule_geometry.py:179-187; device_schedule_model.py:259-262). prelude_arch drops nothing. *(Since S1.0 C7 the texture planner marks those spans' non-runners `dropped_after_render` and the loop drops what the plan marks; `solo_figure_voice` is retired. From C7 to C21 the mark used this same re-walk; since C21 it reads the owner schedule's `solo` turns, and the re-walk is the census's cross-check. Since S1.4 B1 nothing is dropped: the non-runner is seated `(T, rest)`, `realize_spun_delegate` renders the span's runner alone, and `render_spans` asserts that no note lies in a T voice.)*
- Solo presence (S1.4), a voice-keyed CompanionState (S1.5a) and one voice-keyed seam carry (S1.5b) replace that state, below.
- prelude_arch's phase bank supplies only its OwnerSchedule (M008: prelude_arch is at 79).
- No RNG, and no invented roles, rests or octaves (A005, L025).

**Per chord window:**
1. **Runner:** seat and notes unchanged (`_bar_bases` figure seat, `_bar_fig_notes`, weave, refit).
2. **Principal:** its family's entry point, called once, as HEAD calls it, with:
   - the planned lane;
   - `quality_pcs` narrowed by the claim order;
   - `prev` from CompanionState.
   Its ranked keys stay ranked at every N: `rub` (no semitone against a figure note sounding under the note, S1.0 C30) and `in_window` under the safety keys (S13.8 2b), `clears_the_figure` (spun_vertical.py:90-111), RootPin (§4.8).
3. **Secondaries** (N>=3; `companion_search.py`, `companion_line.py`, `companion_held.py`; no `companion_quote.py`, Q3), most constrained first.
   - Onsets: the hold pattern plus weak slots. Candidates: positions inside the planned window, with the allocated member hard at the window start.
   - **Hard filters mirror the checker's authorities (L017):**
     - L004 order against each placed neighbour over the sustain;
     - D013 `find_pair_parallels` against every placed voice, seeded from the carry;
     - R015 through `_check_pair_dissonance` semantics (piece_checker_dissonance.py:73-124);
     - #0325 no strong-beat unison/octave collapse;
     - `body_can_hold` at the R8 span;
     - approach <= an octave.
   - **Ranked keys:** arc direction, distance to the planned seat, step tier, persist, contrary. No ranking key reads another companion's rendered pcs.
   - **Conflict-directed re-request.** (SUPERSEDED for a PLANNED principal by `figure_memory.md` S4.5, M1's layering contract, 2026-10-01: once the principal is planned at plan time no layer re-plans an earlier one; a secondary with no admissible line refuses (L030), and what a secondary needs of the principal is stated as a constraint before the principal is planned, at KB3's design stop. The text below is the unbuilt design it replaces.) Secondaries backtrack among themselves first. When a secondary exhausts at onset o, the failed filters name a conflict class against the principal's note at o (pitch class, register side, interval class), and the principal family is re-called with that Exclusion.
     - Exclusions apply after every family fallback, and an excluded fallback asserts.
     - They grow monotonically over a finite candidate set, so the search terminates.
     - Exhaustion asserts (L030, #0278). Every re-request is traced.
4. **One `spell_and_emit`** over all raw voices (emit.py:29-56), then `assert_in_range` per voice Instrument.

**Seat and clearance at render.**
- Until S1.3: HEAD.
- From S1.3, `_support_octave` (`register.support_seat.support_octave` since S1.0 C10) returns the lane's own seat and asserts it clears; the widest-gap relaxation (its no-clearing-seat branch; spun_seat.py:96-103 before C10) is deleted. The change is gated by:
  - a property test that the plan's figure root per window equals `_bar_bases`' `fig_base` (`pair_seats`' figure seat since C10; spun_seat.py:144-149 before it) and that `_support_octave` returns the lane seat;
  - the S0 census (i), which counts the windows where HEAD relaxes today.
- **As built at S1.3 (B2):** `support_octave` asserts where no seat clears (the widest-gap branch and its DEBUG log deleted); `pair_seats`, the render's seat, seats on the lane and asserts the pick equals it -- a lane that is no root seat, or does not clear the figure, is a plan the walk DP did not prove, refused by name, never re-seated. The pick rule stays for the plan's derivation of a split bar's later window (`pair_seats_at`). The A1 hook no longer derives per node: that pick is taken among the clearing seats and refuses where there are none, so a later window's row fails exactly where its `support_seats` hold no clearing seat. Justified by plan-hard clearance and census (i) (0 relaxations on the population), not by L021. Q1: byte-identical to B1b. The census tools keep their classes: `plan_census_seats.classify` still names `reoctave`/`relaxed` for an aim (its sentinel pick never refuses), and `census_nvoice_seats` records a window with no A1-clearing seat as relaxed without asking the pick.

**Companion semantics no longer read `elaborate`** (S1.1b).
- The seam carry seeding (spun_gesture.py:137, :147-150; spun_carry.py:90-91 -- `seam_carry.span_close` and `spun_prior` since S1.5b R0), the raised-pc exclusion and the quality bias (spun_gesture.py:196-198) apply on every spun-path Form.
- `elaborate` keeps runner elaboration only (spun_bar.py:113-139).

**CompanionState** (S1.5a). *(DELETED at the parts core's M1, never wired: replaced by the line plan's seeds,
each part's own previous planned notes, `figure_memory.md` S4.2; §10 S1.5a.)*
- Per voice: the last diatonic position, threaded across span starts while the voice's seat class is unchanged.
- Direction is NOT threaded: the peer's direction restart at every call, one per chord window (spun_peer.py:327-329), stays family data.
- A voice whose class changes starts unseeded: at a carrier swap (R<->C), which keeps S13.8's swap register event, and at T->sounding.
- `prev` only ranks voice-leading inside the planned window; it never chooses a seat (planner_authority_rejected.md §8).

**One seam carry** (S1.5b).
- Voice-keyed, serving spun and pedal spans, and replacing the two carries before it: the role-keyed VM `SpanCarry` (realize_seam.py), which a spun span reset (`realize_span` returned `empty_carry()` after it) and which at a pedal span only logged a seam parallel, and `SpunCarry`'s two tails (spun_carry.py, `_SPUN_VOICES`). Both modules are deleted at R0.
- **As built (R0, byte-identical).** `realizer/seam_carry.py`'s `SeamCarry`: one onset-ordered tail per voice index and a `spun` flag, true where the closing span carries a spun cell -- which `span_close` asserts equals its family being a spun one, the two predicates the old carries read apart. The shared loop builds every span's close from the notes it RENDERED (`span_close`) and hands it to the next span. A spun span reads it through `spun_prior` -- a pedal close, or the piece's start, reads as EMPTY (S1.1b's rule, stated once) -- and threads its chord windows with `window_close` (natural MIDI, the #0008 convention, the spun pair only). A pedal span only LOGS `seam_faults` (realize_span.py:236-239), and only against a pedal close; the checker's `parallel_perfect` warning is the backstop. `realize_span` returns `(notes, CompanionState)`, and every span renderer takes the carry REQUIRED (L031). R0 builds neither the veto nor the walker seed below.
- The pedal holder's candidates are vetoed against it through `_first_parallel_free`. A drone has one candidate, so a parallel against the carry asserts (L030); S1.5b's dark reporter counts these first. *(NOT BUILT at S1.5b -- measured, §10 S1.5b: 2 seams would act, no drone would refuse, a 10-note ceiling against E011's 330; the ruling on what gives way at a pedal entry is the operator's.)*
- The pedal walker is seeded from its own voice's carried last note where that voice was sounding *(NOT BUILT at S1.5b: a played note choosing an unlaned seat, planner_authority_rejected.md §8; the operator's ruling, with S1.5a's leaping bass)* (realize_span.py:215-218 otherwise: the planned pedal pitch).

**Pedal spans (N-voice orchestrator).**
- The runner seats through the shared pedal seat function.
- The principal holder's class per bar comes from `holder_by_bar` (S1.0), not from the render's draw `spec.companion or draw_companion(...)` (realize_span.py:151 before C6; the plan is read at :150 since); `FigurationSpec.companion`, which nothing produces, retires (ruled 2026-09-23). Its seat hint is the planned pedal pitch (realize_span.py:174).
- `emit_span`'s `drone_holder` is read off `holder_by_bar` (true iff every bar's holder is a drone), not the constant at realize_span.py:220 (gone since C6: `emit_span` takes the plan's `walk_bars`, realize_span.py:232), so the bass-rhythm stall detector, silent on the VM path since 398af4af6 (realize_emit.py:79-81), runs on a non-drone holder and reads `holder_voice` instead of re-deriving it (bass_rhythm.py:41-42). Its faults stay log-only warnings (ruled 2026-09-23). As built (C6), the exemption is PER BAR, finer than the span-wide flag ruled: the detector judges only the bars whose planned holder walks (a drone bar in a mixed span is exempt too), and a bar sounding nothing but the pedal pitch is a pedal bar, judged by neither rule (Bob, 2026-09-23).
- Secondaries (N>=3) join the search with pedal-window lanes.

**Sequence spans:** per R15(a) — the principal's own family (`spun_parallel` shadow, `spun_suspension` lean) and secondaries through the ordinary search. No sequence-specific producer exists.

**Solo** (S1.4): runner only. Non-runners are T: not rendered, no longer rendered-then-dropped (the shared loop's filter, `span_render_loop.render_spans`, until B1; the model loop at device_schedule_model.py:404-412 before S1.0 C1). The T spans are exactly HEAD's dropped ones, those whose START bar lies in a `solo` owner turn, seated T from S1.0 (C7, C21; `dropped_after_render` until B1, `(T, rest)` since). The solo figure's raw pitches do not read the support: its seat is `register/support_seat.figure_seat` (:114-132, the figure half of `pair_seats`), reached from `spun_gesture._spin_window` through `_seat` (since the parts core's M1, from fill 1 of the line plan, `planner.spun_runner_geometry`, at plan time), and nothing the second voice returns feeds the figure. **Its SPELLING does read the support:** `spell_and_emit` (emit.py:29-56) spells the figure together with the support that was then dropped, and `spell_lines` suppresses a figure's raise wherever another voice sounds that pitch class natural in the same slot (grid_harmony_spelling.py:316-344), so a raise a phantom support suppressed would now stand -- correct (a silent voice makes no false relation), but a note change. On the four measured solo blocks (major keys, V/V -> V) the argument is that no raise was suppressed there: the dialogue's peer, the drone and the leaping bass never sound the natural of a pitch class their slot raises (`spun_peer`, `spun_support._ranked_support_positions`), so no second voice of those families can suppress the figure's raise -- pinned on a V/V -> V fixture by `spun_runner_alone_test` (the runner's F# stands alone and paired; the pair sounds no F natural). A suspension's re-struck carried pitch is not so excluded, so a D.solo drawing that family would keep a raise its pair suppressed -- the correct spelling. B1's confirming compose decides the shipped blocks (a hard stop on any `.note` byte). *As built (B1):* `realize_spun_delegate` renders a T span through `render_spun_span(second_voice=None)` before the family table, so no second voice is built and the dialogue's eager lane read (`spun_dialogue._walk_lanes`) is never reached; `_seat` takes `figure_seat` without a lane and `_spin_window` returns the figure alone; a T `spun_parallel` span is refused, its figure opening on the root for its shadow's sake (the runner-alone render opens it ordinarily).

**Not reused:** the flattening companion consumers (realize_companion_ctx.py:62-71) and `episode.solve_voice`.

### 4.8 Harmony allocation

**Harmonic plan** unchanged: one downbeat root per bar, the half-bar clock, drawn qualities, and the V/V bloom. The V/V skip on `spun_dialogue` and pedal spans (harmonic_planner_dominant.py:25-33) holds.

**Claim order, per window, at every N:**
1. **The runner states the chord.** Its elaboration weaves owed quality tones (spun_bar.py:127-139).
2. **The root obligation is per family**, keyed on "principal is the register bass" (D011; equivalent at N=2) -- since the parts core's K6 keyed on the formation's FOUNDATION (`nvoice_parts.md` S38), never a register rank. Built: `RootPinRule.voice` is `Formation.foundation()` (`layout.bass` until K6, root_pin.py:77-82; the loader keeps the foundation the last part, so the voice is unchanged at every shipped formation), `window_root_pin` pins only where that is the principal's voice, `roles.walk_voice` (spun_request.py:100; spun_gesture.py:203-205; the planned texture's `principal` since the parts core's K5), and the four families read `owes_root` where they read `fig_is_upper` (spun_peer.py:346, spun_support.py:199, spun_suspension.py:174, spun_leapbass.py:96). The pinned windows, per family (root_pin.py:60-66):
   - peer: on the downbeat window only (the B3 refit (f));
   - held support and suspension: at the first strike of every window;
   - leaping bass: on the first beat of every window, not of the bar (spun_leapbass.py:79, :96). praeludium's bar clock (praeludium.yaml:51) makes each window a bar.

   The obligation is carried by a planned `RootPin` per window, with the family's onset rule stamped as a `RootPinRule` on the span (#0381, built on master 2026-09-21; `realizer.spun_request.window_root_pin` resolves it, `owes_root` names the onset). The rule is already keyed on D011, so S1.0 builds nothing here but one N=3 fixture: a dense 3-voice layout pins voice 2 (§5.2; since K6 because voice 2 is the formation's foundation). It stays a RANKED key (its strength in the families' candidate sort, not a voice rank): S13.8 2b showed that hardening a ranked key empties the parallel veto. A bass runner states the root by its seat. Secondaries carry no root obligation.
3. **Quality ownership.**
   - The runner owns a quality pc its window notes sound (read in-window from the frozen runner, OD-1).
   - Otherwise ONE owner takes it as a ranked want: the principal's family want at N=2 (E). At N>=3 the owner is drawn per quality slot from S0's non-runner carrier shares, stratified by chord-window span (#0404). S0 finds principal and secondary close (under half a bar: principal .16-.29, secondary .14-.20), so neither is a fixed owner.
   - Other companions exclude it at strong window starts. The principal's `quality_pcs` is emptied where a secondary owns the slot.
4. **Secondaries' members (N>=3):**
   - N=3: distinct, else double the bass pc (22/25 in Bach).
   - N=4: complete the triad, then double the root (66%), then the 5th or 3rd; the 7th only where the slot's quality has one.
   - The principal suspension's lean is exempt (§4.6).

**Allocation feasibility** is measured at N>=3 only: the S2 plan rows (A3 with the plan-level parallel edge row) and the S3 dark harness (note-level). Where it falls short, the plan allocates a larger member set; there is never a render fallback.

**Raised pcs** are excluded for every companion (for prelude_arch from S1.1b; inert there, since it passes no applied dominants).

**Root in bass** stays stricter than Bach (48%): a goal gap. **Quality at N=2 (S0, #0404):** a sub-half-bar 7th is the runner's (.59-.67); a bar-long 7th is shared runner + companion (.36-.44), which bears on #0404's grain fix, not on this design.

### 4.9 Close and opening

**Close line-source rows** (cadence vocabulary data, `data/cadences/line_sources.yaml`, keyed by line count: {2: landing_frame, 3: actuator_voices, 4: actuator_voices}; read by every genre, replacing the code branches)
- **Amended 2026-10-07 (toccata.md S6g): a third row, `keyboard_voices`.** It is the actuator voices' own walk, but `seat: shared` and `floor_walk: true`. A 3-4-line close takes it where ONE player's hands carry every close part (`close_order.close_one_body`, `FinalCadenceRequest.one_body`, the file's `one_body_by_line_count`), because per-line seats on one keyboard re-spaced Bach's voices onto one key or across each other. `final_drawable` reads the line count's row (the same walk). Only the toccata ships on such a body, and every other genre is unchanged.
- **A row carries only the flags a consumer reads (S1.0):** the seat convention (`shared` or `per_line`) and the body-floor walk (landing_frame only). The holdability field joins at S3e. `cadence/cadence_line_walks.py` binds each row id to its walk (`draw_outer_frame`/`outer_frame_finals`, `draw_voices`/`voice_finals`; `cadence_line_sources.py` until C16); every other field in the table is what that walk and the renderer do, not row data.
- **The HEAD branches it replaces:** the draw's dispatch (cadence_retrieval.py:307-313); `final_drawable`'s (final_coverage.py:32-37); `refloor_final`'s frame test (cadence_final_draw.py:162); the render's `is_two_voice_frame` (cadence_gesture_render.py:194), re-keyed on the final's `RetrievedFinal.line_source` provenance; the `shared=` of every `seatable_in` (cadence_retrieval.py:338, cadence_retrieval_voices.py:168, cadence_final_draw.py:167,177-178) and of the coverage sweep (tests/close_coverage_guarantee_test.py:119).
- **As built at S1.0 (C15):** `data/cadences/line_sources.yaml` holds the two rows and the count map (the count map is data and each row's possible yields -- the frame two lines, the actuator voices three or more -- are code, `row_yields`, since a walk's shape is code; the gate reconciles the two, so the file's free choice is which row serves each count within its yield, kept as data for S3e's holdability row); `cadence/cadence_line_sources.py` gates it (exact keys, counts a run from 2, `seat` in {shared, per_line}, `floor_walk` a bool, and no duplicate key -- `common.artefact_gates.unique_yaml`, since PyYAML keeps the last of a repeated key silently), binds each row id to its walk in a registry the file must match both ways, and serves `line_source(voice_count)` (a count with no row refused by name), `draw_row_final` and `walk_finals`. `draw_retrieved_final` is one return through the row (the function-level import breaks the cycle); `final_drawable` walks the row's finals (its lru_cache key unchanged); `refloor_final` floors only a row with `floor_walk`, re-walks the row's finals and seats by the row's convention. `_draw_outer_frame` is public as `draw_outer_frame` (the registry binds it). `_appropriate` lost its voice-count parameter and dead N-branch (its one caller is the landing frame's walk). The `seatable_in(shared=...)` inside the two walks and the render's `is_two_voice_frame` are C16's, re-keyed on `RetrievedFinal.line_source`.
- **As built at S1.0 (C16):** `RetrievedFinal.line_source` is required (no default): `outer_frame_finals` stamps `landing_frame`, `voice_finals` `actuator_voices`, and the final refuses an unknown row and a row its line count cannot come from (`common.domain_cadence.row_yields`: the frame two lines, the actuator voices three or more). The row ids and seat conventions moved to `common.constants` (`CLOSE_ROWS`, `CLOSE_SEAT_*`) so the domain can check itself. `seatable_in` lost its `shared` argument and seats every final by its own row's convention (`cadence_line_sources.row_source`); `refloor_final` reads the drawn final's row; the render's `is_two_voice_frame` was `line_source == landing_frame`, one-for-one -- and since C22 the render reads the row's FLAGS as the draw does: its seat convention picks the one shared shift or a per-line seat, a per-line seat sits in the row's floored window where the row walks the floor, and only the barline hold stays keyed on the landing-frame WALK (its one-pitch-per-attack legato shape), so a gate-legal row edit moves the draw and the render together. So the walks moved out of `cadence_line_sources` into `cadence/cadence_line_walks.py` -- the rows module imports no walk, and `cadence_retrieval` reads it at module level with no cycle. The finals census lost its `seat_is_shared` restatement; `close_coverage_guarantee_test`, `final_seat_test`, `final_floor_walk_test` and a probe drop their `shared=`.
- **M008:** cadence_retrieval is 80/80 and not grandfathered, so the rows live in `cadence_line_sources.py` and the change nets <= 0 in cadence_retrieval (the one-return dispatch saves 2, the dead N-branch 1). *(Built: 80 -> 77.)* cadence_gesture_render is 78 (`render_retrieved` 28/30), cadence_retrieval_voices 69, final_coverage 8.

| field | landing_frame (= HEAD at 2 lines) | actuator_voices (= HEAD at >= 3 lines) |
|---|---|---|
| **seat convention** (row data) | `shared`: one whole-octave shift for the gesture; drawn with `seatable_in(shared=True)` (cadence_retrieval.py:335-338), clamped into `shared_seat_shifts` (cadence_gesture_render.py:86-97, :208, :219) | `per_line`: each line in its own compass; drawn with `seatable_in(shared=False)` (cadence_retrieval_voices.py:167-172), each line clamped into its `line_seat_shifts` (cadence_gesture_render.py:119-125, :141-144) |
| **body-floor walk** (row data) | yes: seated in the floored window (:206-219), re-walked by `refloor_final` when the floor rules the draw out (cadence_final_draw.py:145-187) | no: `refloor_final` returns the draw (cadence_final_draw.py:162), and each line seats in the unfloored body compass (cadence_gesture_render.py:144, :233) |
| walk | `_draw_outer_frame` over `outer_frame_finals` (cadence_retrieval.py:328-384) | `draw_voices` over `voice_finals` (cadence_retrieval_voices.py:146-219) |
| lines | the landing voices of any appropriate final (#0394; cadence_retrieval.py:125-131, walked at :362-384; a final with no pair is passed over, :374-376) | the strictly monophonic per-actuator voices of a final with at least N of them (cadence_retrieval_voices.py:57-61, pool :186-195), reduced to N by register (`_reduce_to_n_voices`, :64-84) |
| appropriateness | `_appropriate` at `voice_count=2` (cadence_retrieval.py:164-191; its one production call, :358) | `_n_voice_appropriate` (cadence_retrieval_voices.py:131-143): mode, metre, surface, stored distinctness and soprano ambit; no stored landing |
| landing | bass and soprano on the tonic, from the stored frame (:187-188, :180-182) | a full rooted triad on the drawn voices: every line sounding at the bass's last onset, the lowest on the tonic, each on a tonic-triad pc, so the soprano may take any (`_closes_rooted_triad`, cadence_retrieval_voices.py:87-110) |
| chromatic filter | figural-only (:229-254, applied :380) | warranted (none) |
| pair distinctness | stored (:189) and on the drawn pair (`_pair_is_distinct`, :134-136, applied :375) | stored only (cadence_retrieval_voices.py:141) |
| line fit | `_lines_fit` (:205-226, applied :379) | the same `_lines_fit` (cadence_retrieval_voices.py:213) |
| third | none: the close is the bare octave | two tiers: a final that sounds the third (`_sounds_a_third`, :113-128) before the full set, each tier seat-filtered (:170-172); `final_drawable` reads the full set (final_coverage.py:35-37) |
| last note | held to the barline (cadence_gesture_render.py:150-152) | Bach's durations and rests, clamped to the bar (:152) |
| seating without a gather | whole shift by the top-floor rule (:71-72), then the three safeties (:78-85) and the clamp | per line in its own compass (:100-125); HEAD reads no gather on this row, and the whole shift computed at :216-219 is not read (:137-144) |
| **holdability** (row data, S3e) | none (a 2-line close needs no hand test) | **R8 span 12, applied only where the preset declares `inner_seat`** (ruling (i), 2026-09-17) |

- **`_appropriate`'s N-branch is dead** (`hi_rel in _triad_pcs(mode)` when `voice_count != 2`, cadence_retrieval.py:181-182): its one production call passes 2 (:358), the actuator walk reads `_n_voice_appropriate` instead, and only `tests/cadence_retrieval_test.py:189-193` reaches it. S1.0 deletes both.

**Seat authority at HEAD (#0481, #0417).** Both rows keep it; S1.0 re-keys it on the row and moves nothing.
- **Drawn only where seatable (#0481; 082c2f60e, f2709b917).** `FinalCadenceRequest.compasses` carries the checker's body compass top to bottom (`voice_layout.body_compasses`, base.py:245-248; cadence_final_draw.py:64-70) *(since the parts core's K6 in the CLOSE ORDER, `common.close_order.close_compasses`: each body's order, the bodies by their first part, the foundation last -- the one order the render maps the lines onto; `body_compasses` is deleted; `nvoice_parts.md` S10.6 item 61)*. The draw walks past a final with no whole-octave seat in it at the piece's tonic, under the row's seat convention. That filter runs in the draw, outside the shared generators, so `final_drawable` and `metre_palette` are compass- and key-blind; `close_coverage_guarantee_test.py:117-119` sweeps seatability over every tonic.
- **Clamped at the render (#0481).** A musically chosen shift is pulled to the nearest legal seat, an already-legal one unchanged and a tie to the lower (`nearest_seat`, final_seat.py:131-146), so a close that seats cleanly does not move.
- **Floored at the body (#0417; aa27fa513).** The handover stamps `body_floor`, the lowest per-bar window low the solved script gives the bass over the body bars (`_body_floor`, register_driver_step.py:188-200, stamped :228-229), beside `gather_target` *(since K6 the FOUNDATION's windows, `Formation.foundation()`, S39)*. `floored_compasses` raises the bottom line's compass low *(the last compass: in close order the foundation's, K6)* to `body_floor - 7`, Bach's deepest under-floor close (final_seat.py:43-76, n=82). The floor is a window, never a target: the gather still chooses the seat inside it.
- **Re-walked at plan time (#0417; 81823f5bf).** The final is drawn before the register plan exists (#0346), so the draw cannot see the floor. Where the floor leaves the drawn frame no seat, `refloor_final` (cadence_final_draw.py:145-187), called from the handover with the model's `final_cadence_request` (register_driver_step.py:229-231; driver.py:322-324), walks the same seeded `outer_frame_finals` to the first final of the same span seated in both the compass and the floored window, traces `L2 Close`, and otherwise refuses naming the floor. The render's assert (cadence_gesture_render.py:208-215) is the guard for a plan never handed over.
- **Frame only.** No N >= 3 close is floored or re-walked at HEAD (the body-floor walk row above).

- **Gathered seating:** the shift aims the resolving sonority at the CadenceSpec's gather target, which the handover stamps only when it covers every `layout.present` voice; with no target the row's no-gather seating runs, and a PARTIAL target is refused by the render as a planner fault (C22), never a quiet fallback.
  - `ideal = sum(gather_target[v] - (line[-1][2] + delta_pc) for line, v in zip(lines, layout.present)) / len(lines)`, in line order and by true division; `shift = round(ideal / 12) * 12`, a `.5` tie to even. At two lines this is HEAD's `((top_target - hi_end) + (bass_target - lo_end)) / 2` (cadence_gesture_render.py:74-77) term for term.
  - **S1.0 generalises the ideal and nothing else.** The three safeties (the bass-floor raise :78-79, the #0316 top-floor raise :80-81, the ceiling lower gated on the bass floor alone :82-85), the #0481 clamp (:86-97) and the #0417 floored window (:206-215) stay verbatim. The handover gate (register_driver_step.py:226, top and bass in the target) becomes every `layout.present` voice in the target, one for one; `body_floor` stays the bass's (:228).
  - **As built at S1.0 (C17):** `_octave_shift(..., targets)` takes one gather target per line, top to bottom (`top_target`/`bass_target` retired), and computes the mean above verbatim (an assert refuses a count that is not the line count); `render_retrieved` passes `tuple(gather[v] for v in layout.present)` only where the gather covers every present voice, None otherwise (`render_retrieved` 29 -> 28; since C22 a partial gather is refused there, not dropped to None); `_stamp_close_handover` hands over only then (`if not all(v in target for v in layout.present)`), the body floor still the bass's. No genre reaches a partial gather today (sinfonia draws no frame), so nothing moves at N=2 or N=3.
  - **As built at the parts core's K6:** `render_retrieved` pairs line k with the k-th part of the CLOSE ORDER (`common.close_order.close_parts`: each body's order, the bodies by their first part, the foundation last) in place of `layout.present`, the targets in that order, its bass floor the foundation's and its top floor and ceiling the first part's; the handover still gates on every present voice and takes `body_floor` from the FOUNDATION (S39). At every shipped formation the close order is `layout.present` (the loader keeps the foundation last), so nothing moves (`nvoice_parts.md` S10.6 items 61-62).
  - **The every-line safety is not ported at S1.0:** raise while any line's lowest note is below its Instrument floor; lower while the top line's peak exceeds its ceiling and no line falls under its floor. At two lines it equals HEAD only when the top line spans <= 24 st, because HEAD's lowering safety checks the bass floor alone (cadence_gesture_render.py:82-85; S0 port test). It waits for the gathered actuator_voices close it serves (S3e).
  - **No bass-ceiling safety (S0).** A wide bass line lands above its seat's ceiling: 3v bass escapes **.0007 of seatings at fig13_ranks:gather_p50** (.0101 at stated_2rank_gather; re-staged 2026-09-23, was .0512), and 212.4 is no longer drawn (§3.4). S3e designs the safety with a dark count on the ruled metre; it must be a no-op on every 2-line close.
  - For actuator_voices this is new behaviour: at HEAD no actuator close reads the shift (`_render_voice_line` seats each line by `_seat_to_compass` and ignores `whole_transpose`, cadence_gesture_render.py:137-144), and no HEAD genre reaches a gathered actuator-voices close (§3.6). Only prelude3/4 consume it.
  - **As written it conflicts with f2709b917 (owed at S3e).** A whole-gesture shift of an actuator_voices close needs one shift legal for every line at once. f2709b917 made that shared clamp the frame's alone (cadence_gesture_render.py:195-199, :208, :219), because the actuator draw guarantees only a seat per line (`seatable_in(shared=False)`, cadence_retrieval_voices.py:167-168): on the sinfonia's consort (60,91)/(53,76)/(34,69) 18 (key, final) pairs have no shared seat, and sinfonia C/1003 and C/1008 aborted on the clamp's refusal of a final the draw had approved. On the `per_line` row a gathered whole shift is therefore either unclamped (the single-ended safeties can leave a line out of compass, #0481's range faults) or clamped over a set the draw never made non-empty. Nor can the actuator_voices row's seat simply turn `shared`: sinfonia and the 3v canons read that row, and their draws and seats would move. The gathered close's shared seat and its body-floor walk (frame only at HEAD) must be keyed on the consumer, as holdability is on `inner_seat`, with a dark count first. It does not bite prelude3's unfloored keyboard compass: on the hands' [29,89] union no 3-voice final lacks a shared seat (f2709b917). The floored window at N >= 3 is unmeasured.
- **Close playability filter (ruling (i), 2026-09-17; built at S3e).** The actuator_voices row carries a holdability field, and a preset that declares `inner_seat` — the keyboard 3- and 4-voice texture presets, and only those — draws only finals two hands can hold at R8's 12-semitone span (RH [53,89] / LH [29,65], <= 3 notes a hand, any two-hand assignment, any seat). What it keeps (§3.4): **prelude3 4/4 9 of 13 major finals and 2 of 3 minor (945, 956); prelude4 4/4 2 of 5 major (821, 862) and 2 of 3 minor (945, 639)** (re-staged 2026-09-23), the prelude4 pool to revisit at S5-0.
  - **Sinfonia and the canons are untouched**, because they declare no `inner_seat` and so never read the field; the filter is a preset-keyed row of the same draw, not a second walk.
  - The alternatives were (ii) exempting the appended close from `hand_span` and (iii) letting those seeds fail E010; both are refused by this ruling.
  - **`final_coverage.final_drawable` reads the same filtered row** (since P2 it and the draw are one generator, §3.6), so the resolver's metre palette is computed on what the genre can actually draw and no seed resolves a metre whose finals the filter emptied. The #0481 seat filter is the only draw-time filter outside the generators (cadence_retrieval.py:335-338, cadence_retrieval_voices.py:167-172), which leaves the palette compass- and key-blind and the seat to `close_coverage_guarantee_test`; holdability tests any seat, so it can sit inside the shared walk.
  - The filter must not empty a cell: an empty holdable set is an L030 refusal naming the cell, with a reject fixture, never a silent fall back to the unfiltered pool. On the ruled cells none empties (9 / 2 at three voices, 2 / 2 at four; re-staged 2026-09-23).
- **Out-of-ruling genres are unchanged by construction:** duetto and the 2-voice canons read landing_frame without a gather; sinfonia and the 3-voice canons read actuator_voices without a gather, and neither declares `inner_seat`.
- **The seam into the final** is a pure function of plan data (the shift). The last body window's reach row is proven at plan time.
- **prelude_arch's template close** (`final_running_subdivision`, base.py:201-220) is unchanged; it never reads `gather_target`.

**Opening**
- The first turn has the top running (device_schedule_device_isa.py:202).
- The register bass attacks beat 1 by its family's rule (Bach 14/14 at N=3).
- N=3 secondaries enter within bar 1 at the drawn offset. N=4 inner seats may be T for the opening turn.

### 4.10 Keyboard scoring, outputs, trace

*(Revision 12: `scoring_from_formation` and the keyboard formations replaced `keyboard_scoring` at K1 (built); names come from `PartSpec.label` since K9a (built: the part names, the generated trace LEGEND and the staff tie by the body's order, `output.part_staff`) -- §0.1, `nvoice_parts.md` §6.1, S10.6 items 87, 90, 94.)*

**Inner seat Instrument (R14; built at S3).**
- `driver_capability.keyboard_union_seat(instrument)` builds from the UNCHANGED instrument file:
  - range = the union of the hands [29,89];
  - tessitura from the left hand (41) and the right (84);
  - body = the keyboard; union planning band;
  - name `harpsichord_kb`; monophonic.
- `_resolve_scoring` uses it for inner seats when the preset declares `inner_seat: keyboard_union`.
- The range guard, the `sounding_low/high` readers, the DP and the checker all read that one Instrument.

**Hands:** derived feasibility, not a planned partition (A4 at plan, `body_can_hold` at source).

**Engraving.**
- Texture presets take their staff home from the voice's planned rank home against middle C, with each staff holding <= 2 natives (`_numbering`, staff_assign.py:49-60). HEAD takes every home from the realised median (staff_assign.py:105-108), and no plan reaches `resolve_layout` (staff_layout.py:117-134). The planned home is the frame's `home[voice].centre`, not the script target; a centre of exactly 60 goes to the scoring preference, as `home_staff` breaks its tie (staff_excursion.py:46-55) (since the parts core's K9a the staff the part's body seats it on, `output.part_staff`; `Scoring.preferences` was deleted at K12). prelude_arch has no frame before S1.1a and takes layout rank order, top -> staff 1 and bass -> staff 2 (RQ3, ruled 2026-09-23). The reader is a sibling module threaded as one argument through `engrave_score` -> `resolve_layout` -> `assign_staves` -> `_grand_staff`, so staff_assign (72) is touched. Excursion handling is unchanged.
  - N=2: engraving only. The S1.0 prediction counts voices whose realised median sits across middle C from their rank home.
  - **As built at S1.0 (C20):** `output/staff_home_planned.planned_homes(plan, brief, scoring, config)` returns None for a genre with no texture preset, or a layout with no grand staff (realised medians, as before); for a texture preset, each seated voice's home from its frame home centre against the layout's split point (`MIDDLE_C`; a centre exactly on it to the scoring preference -- since the parts core's K9a, value-identically, to the staff the part's body seats it on, `output.part_staff`), through the one divide both homes read (`staff_excursion.staff_of_centre`), or, where the genre draws no frame because it declares no register slice (prelude_arch before S1.1a), the layout's rank order (top -> staff 1, the rest -> staff 2, RQ3) -- until S1.1a, which deleted that branch with its only reader: a texture preset whose plan carries no frame is now refused, with or without a slice, never read off rank order or the median. It refuses a texture preset engraved with no plan, one that declares a slice yet reaches the engraver frameless (no median fallback), a frame that homes other voices than the scoring seats, and more than `NOTATION_MAX_NATIVES` (2, the one bound `_numbering` reads too) voices planned native to one staff (R18). `engrave_score` passes it through `resolve_layout` and `assign_staves` to `_grand_staff` (28 of 30; 29 since C23) as a REQUIRED argument (None asks for the median; a caller cannot fall to it by omission), which refuses a sounding voice with no planned home and otherwise judges excursions exactly as before. Keyed on the brief's declared slice, never on a genre name (M010). The planned home is the one planned exception to voice_layout's "the output decides by pitch" (its docstring and voice_layout_unify.md say so -- the module was deleted at the parts core's K12, and `staff_home_planned`'s docstring now states the rule; the rank read was part of it until S1.1a). N=4's {S, A} / {T, B} allocation stays S5's. **C23:** A1's home is the ONE home -- `_grand_staff` homes every voice of the stream (a rest-only voice on its planned home where the plan states one, its preference staff otherwise), `resolve_layout` returns them beside the tags (`ResolvedLayout`), and the LilyPond writer's Voice host staff, the annotation's staff (both backends) and the writers' coverage asserts read them (the majority-staff and first-note derivations and the annotation's `.get(voice, 1)` are deleted). A staff the tags use but no voice is homed on -- a voice's excursions onto a staff with no native, which a planned home allows -- is emitted spacer-filled in its clef, where the majority rule had hidden the case. The layout's policy names live once in `constants_notation`, and the grand staff's two staff numbers are read from there where a home is decided (the rest-only home, `staff_of_centre`, `staff_home_planned`, `staff_clef`) and by the annotation's staves; the per-note staff arithmetic elsewhere keeps its 1/2.
  - N=4: {S, A} / {T, B} (R18).
- Other genres keep realised-median homes.

**Names:** from the layout (soprano/bass; soprano/alto/bass; S/A/T/B), through `vocab.voice_full(voice, layout)` (since the parts core's K12: `voice_full(voice, present)`, the present parts' ascending tuple; nvoice_parts.md S10.6 item 155); HEAD's is a fixed `{0: soprano, 1: bass}` table with a `voice N` fallback (vocab.py:25, :116-118). Its readers: the header's smoothness gloss (build_header.py:61), the crossing and unison fault detail (piece_checker_crossing.py:28, :215, :234), the console fault voices (piece_checker_render.py:86-88). The trace LEGEND reads none of them: it is fixed 2-voice text at HEAD (tracer_tree.py:34-43). Identical at N=2. At N=3 the text changes (RQ6, ruled 2026-09-23): voice 1 reads alto where HEAD prints bass, and voice 2 bass where HEAD prints `voice 2` (sinfonia and the four 3-voice canons). build_running (79) names no voices and is not touched.
- **As built at S1.0 (C19):** `annotation.vocab.voice_full(voice, layout)` names a voice by its rank among the layout's seated voices at their count (`_VOICE_NAMES`: soprano; soprano/bass; soprano/alto/bass; soprano/alto/tenor/bass) and refuses a voice the layout does not seat (HEAD printed `voice N`). The checker names by the layout of the voices it is given (`from_present`, in the crossing and unison details); the console (`report_faults` -> `render.line` -> `render.voices`) and the trace (`driver_reprise._faults_to_trace`) take the scoring's layout from the driver; the header gloss the layout of the sounding voices. The whole-texture phrase of a fault naming no voice (the harmony rules' `voices=()`) follows the count too -- "the voice", "both voices", "every voice" -- declared with RQ6's deltas before the Q1 (canon_third_accompanied printed "both voices" of three). Past four voices a voice reads `voice N` (no part names; the corpus checker hands the checker Bach movements of five to seventeen actuators). The header's smoothness gloss names the k-th SEATED voice (`smoothness_v{k}` is numbered by rank). The trace LEGEND is untouched at S1.0: it is emitted only by the device-schedule tree trace, whose genres are all two-voice here, and its `v0 / v1 = upper / lower voice` line is right for them -- changing it would move every prelude trace; it generalises with S2's first three-voice device-schedule genre (S2's build list). *(Since the parts core's K9a the compose gate names parts by the formation's labels -- the console, the `.trace` faults, the crossing and unison details, the header gloss -- and the LEGEND is generated from the labels and part count, the same bytes at every shipped formation; the rank naming above stays only for the scoring-free callers' `PAIR_DEFAULT`; `nvoice_parts.md` S10.6 items 85, 87, 94. Since K12 the rank naming takes no layout: `voice_full(voice, present)`, the present parts' ascending tuple, item 155.)*

**Mix and humanisation** (R12): static at every N (voice 0 lead, others -5 dB, LH seat -3 dB; humanisation melody voice 0).

**Trace**
- per-turn texture lines and holder classes, as tree nodes in device_schedule's trace (its tree mode drops flat lines at serialise, tracer_pipeline.py:83-88, :146-151) and as flat lines in prelude_arch's;
- per-window lanes per voice, with members, ties and arcs;
- DP vetoes that bit;
- ladder firings;
- search re-requests with exclusions;
- close: BWV, source row, shift, targets, residuals;
- a legend from the layout.

### 4.11 Checker

- `bar_shape_repeat` audits the planned runner seat wherever a SpanTexture exists (S1.0), where HEAD audits the highest-mean voice (piece_checker_repetition.py:68-71 before C18, `_lead_segments` since). `check_piece` takes a `runner_by_bar` map built from SpanTexture seats, never from "has figurations": canon Forms carry figurations (canon_model.py:156, canon_engine_model.py:150). Semantics (RQ5, ruled 2026-09-23): a run never crosses a runner change and reports its runner voice; bars outside every SpanTexture (the close) are not audited. At N=2 a warning is added or removed only in a bar whose runner is not HEAD's highest-mean voice, or in a run touching a runner change. This is a D012 warning, not audible.
  - **As built at S1.0 (C18):** `check_piece(..., runner_by_bar=None)` passes the map to `_check_repetition_invariant`; `driver_pipeline._runner_by_bar(plan)` builds it from every figuration span whose `texture` is set (each span's bars -> `texture.runner`), and is None where no span carries one (the imitative chain, the canons, which carry figurations but no texture). With a map the lead of a bar is its runner, one segment per maximal run of consecutive planned bars with one runner (a runner change or an unplanned bar breaks the run), and the map is refused where its runner sounds nothing in the bar or the bar lies outside the piece. The warning's text is HEAD's, so an unchanged run reads byte-identically. Without a map the highest-mean lead runs as before.
- `interior_spacing` (decision #6; S3): adjacent INTERIOR pairs only (nvoice_checker_rules.md:109-115). A bar-median gap above the preset's mined p90 is a WARNING. There is no interior pair at N=2.
- `hand_span` (S3): wraps `vertical_veto`, error tier where the preset carries calibration, with reject fixtures (E007). Vacuous at N=2. *(K1: `vertical_veto` was deleted, no production caller; `body_can_hold` remains, and since K8 `body_reach(instrument=..., hand_span=...)` sits beside it in `playability_body_reach`, read by the kept census tools until KB3 -- `nvoice_parts.md` S10.6 item 80.)*
- Max-coincident-attacks (voice_instrument_model.md:56): retired for keyboard textures (R11).
- Tier calibration at S0: `check_piece` over Bach's figural-13 and cleaned FIG_SOLO. Any error kind firing on Bach beyond its 2-part calibration (constants_piece.py:135-169) goes to the operator before S3.
- **S0 calibration** (`checker_calibration/`; called as the 2026-08-28 calibration calls it: spans, grid, ranges and bodies None; two length readings, ioi primary and gate):
  - **Bars checked:** fig13 476; fig4_solo_clean 308 movement bars (158 census full bars); prel2fig 686 (858.1 refused: 12/16 is outside `check_piece`'s denominators); inv2fig 437; the 2026-08-28 inventions re-run, 14 movements and 474 bars (779.1 refused by the simultaneity rule).
  - **The re-run reproduces its record** (parallel_perfect 15 vs 16, crossing 10, unison 5), and the new reader agrees 18/18 with the old one where both run.
  - **Unconditional ERROR kinds on Bach at N>=3: none beyond the 2-part rate.** range: 0 at N=3/4. literal_repeat: fig13 0.420 per 100 bars (878 bass), fig4 0.649 (534 pedal), below prel2fig 2.624 and the inventions 1.477.
  - **Five kinds could not run and are UNMEASURED, not zero** (`calibration.yaml` `kinds_that_cannot_run`): span_boundary and unwarranted_chromatic (production tier error) and cross_relation, chord_not_stated and unrooted_arrival (warning). The call passes no spans and no harmonic grid, so the checks never execute; their zero counts are not evidence, and S3's dark renders are where they first fire.
  - **range on the prel2fig reference:** 4 faults, all BWV 847.1 bar 30 top voice (G6, G#6; source max 92). This is a probable source-MIDI octave displacement, for triage.
  - **Cadence-scoped kinds (errors inside authentic-cadence spans, E010) listed for the operator (R11(iv); RULED 2026-09-17: KEEP THE TIERS).** Each is beyond BOTH 2-part references (prel2fig / inventions), per 100 bars, ioi reading:
    - unprepared_dissonance: fig13 47.1, fig4 48.7 (refs 12.7 / 10.3). In both readings: fig13 41.0, fig4 34.4 (prel2fig 6.6). Per pair it stays above both references at N=3 only.
    - masked_resolution: fig13 33.2, fig4 46.1 (refs 15.0 / 5.9). At N=4, 3 of 142 survive both readings, so it is a length-reading artefact.
    - exposed_second_over_sustain: fig13 4.2, fig4 4.2 (refs 2.3 / 1.1). Per pair at N=4 it is below both references.
  - Much of the raw excess is pair count, and neither reading is notation. Faults concentrate by piece (874 and 873 carry 93 of fig13's 224 unprepared_dissonance).
  - **The ruling:** the tiers stand as they are. They are revisited only if S3's dark renders show these three kinds firing inside **prelude3's own cadence spans** — where they gate — not on whole Bach movements, which is where S0 measured them.
  - **Warnings for context:** voice_unison runs above the 2-part rate even per pair, as a lower bound (#0471).
- The render filters (§4.7) call these same authorities; a stricter render test is forbidden (L017).

## 5. What changes at N=2, per genre, and how each change is heard

### 5.1 Scope

**Inside the ruling:** the 2-voice genres that run the forked machinery.

| genre | runs (FACT) | audible stages |
|---|---|---|
| `prelude` | owner schedule, stamps, register SCRIPT regime, spun realizer, pedal path, gathered 2-line close | S1.3, S1.4, S1.5a, S1.5b |
| `praeludium` | same Form; leap family on every spin device; no swap; bar clock; register driver and gathered close | S1.3, S1.5a, S1.5b |
| `prelude_arch` | spun realizer (plan-less seat until S1.1a, per-span reset, non-elaborate companion semantics until S1.1b); pedal path; own phase clock and render loop; template close | S1.1a, S1.1b, S1.3, S1.5a, S1.5b |
| `invention` | frame draw, imitative DP, ladder terminal, close handover, gathered 2-line close; no owner schedule, no spun realizer | none: S1.0 re-keys its frame and rows with identical values |

**Outside the ruling, unchanged by construction:**
- sinfonia, every canon and the canon degenerate plan;
- duetto;
- the dances, which share only the GaitVariant type and never read its walk fields. They are shelved (operator, 2026-09-21; constants_taxonomy.py:110-115) and `tools/compose.py:223` refuses them (`vector_resolver.assert_not_shelved`, :73-95), so no dance is in any confirming compose;
- the chromatic probe tool, which passes an empty carry and its own SpanTexture;
- cello_prelude, which builds `FigurationSpec` only for its harmonic grid and renders through `draw_weave` (§12).

Each reads only rows or branches whose values for it are HEAD's (§4.2 list, §4.9). Their notes stay HEAD's; the 3-voice ones' fault text, trace fault lines and header gloss take the layout names (§4.10, RQ6).

### 5.2 Mechanisms, stage by stage

Every stage's window list comes from a dark reporter (Q1). The reporter solves the stage's old and new plan side by side in one run and lists every window whose seat, strike or presence differs, downbeats included.

| stage | mechanism | prelude | praeludium | prelude_arch | invention | how it is heard |
|---|---|---|---|---|---|---|
| S1.0 | restatement: OwnerSchedule; rank roles; D011 root key (on master: root_pin.py:77-83, stamped at formal_planner.py:277; owed an N=3 fixture); SpanTexture with HEAD rows (families, strike rules, holder classes, `dropped_after_render`); stamp-chain extract; RegisterFrame rank rows (identical values) drawn in formal_planner; RegisterScript (bar, w) with the derived w=1 seat; lane door with HEAD values; line-source rows; close mean formula; shared span-render loop; checker runner seat; planned staff homes | predicted note-identical | predicted note-identical | predicted note-identical | predicted note-identical | not heard. `.brief` gains `texture` in every genre (`brief_mapping` writes every field, brief_dump.py:47-71), so every `brief_hash` and the engraved header's `brief` line change (provenance.py:27-32, build_header.py:104); texture lines are tree nodes in device_schedule's trace (tree mode drops flat lines, tracer_pipeline.py:146-151) and flat lines in prelude_arch's; `bar_shape_repeat` warnings change only by RQ5's predicate (§4.11); staff homes move only for a voice whose realised median sits across middle C from its planned home; at N=3 fault text, trace fault lines and the header gloss take the layout names (RQ6, §4.10) |
| S1.1a | prelude_arch onto the register plan: `register_slice: preludes`, DP, gate, lanes; plan-less seat branch deleted | none | none | bass-led SPIN walks move from the legacy at-or-below-76 seat to the DP seat nearest 76 on 15 of 25 seeds; since S1.0 C29 no seed fires the ladder (23 of 25 take the octave-up, 1007 and 1020 continuity only); the peer gains the scripted-window rank; no refusal (measured, §10 S1.1a) | none | the new prelude_arch pieces alone (no A/B, ruled 2026-09-19): "the figure is identical; listen to the other hand" |
| S1.1b | companion semantics split from `elaborate` | none (already elaborate, device_schedule_device_isa.py:342) | none | the span-seam parallel veto; the quality want on vii° SPIN bars (S0 (vi) count); raised exclusion inert | none | prelude_arch A/B if its list is non-empty |
| S1.2 | WITHDRAWN (revision 4): the principal keeps bar-grain seats and the derived half; no change | — | — | — | — | — |
| S1.3 | plan-hard seat clearance: principal candidates = HEAD's reach set (the render seat set measured and rejected, §10 S1.3); A1 on both windows; relaxation deleted; the empty-admissible L030 assert, landed at S1.0 (RQ12), now judges the render seat set | windows where HEAD re-octaved or relaxed (census (i)) and their continuity neighbours; refusals exactly where the compass has no clearing seat | the leap floor seat in listed bars | listed bars | none (imitative rows unchanged) | A/B per genre with a non-empty list |
| S1.4 | D.solo non-runners T | the walk run before each solo block (the solo is the chain's tail under `motion_preludes`; measured: none moves, §10 S1.4); re-entry via an entry event (fixtures only: no plan re-enters). The solo figure is note-identical | same (sampled: no toccata draws a D.solo) | none (no D.solo) | none | moved prelude pieces delivered alone (none predicted) |
| S1.5a | spun CompanionState: position threaded within a seat class across span starts *(R built inert, B never built; DELETED at the parts core's M1, whose line plan carries each part's own planned notes across span starts, §10 S1.5a)* | first principal notes at spun span starts inside a tenure (develop and key-seam cuts); a V/V suspension-span start inside a tenure may now LEAN (a new downbeat dissonance; listed) | each span's first strike inside a tenure leaps from the previous strike | same-class SPIN span seams | none | prelude A/B (+ toccata and prelude_arch lists) |
| S1.5b | one voice-keyed seam carry across spun and pedal spans (veto); walker seeded from the carried note *(built: the carry, byte-identical; the veto and the seed measured and NOT built, §10 S1.5b)* | first pedal bars after a spun span; refusals where a drone's single candidate parallels the carry (reporter count) | same | GATHER entry bar | none | prelude A/B (+ prelude_arch list) |

**Not stages:**
- **F11 gather pull:** removed at every N (§13.11).
- **F19 close line source:** data rows, identical at N=2.
- **F26 imitative branches:** untouched.

### 5.3 Where Bach's 2-voice data contradicts an ear-approved behaviour (S1.B)

**Every row reverses or changes a recorded ear verdict; none is corrective.** Each is decided by the ear on a labelled A/B, one row per audition -- Bob's blind read, which the operator's 2026-09-21 delegation made the gate (*"for everything that needs my ear, i delegate to bob"*), the operator vetoing asynchronously. The 2026-09-16 rule (no blind A/B for corrective, corpus-grounded changes) does not apply to these rows, nor to any S1 mechanism stage.

| # | ear-approved behaviour (E, kept as N=2 data) | Bach N=2 (§3.5) | the change, if ruled | how it would be heard |
|---|---|---|---|---|
| C1 | D.trade clock P=2 (change .667; 1.0 after the press); ratio 2.27; halving 0.65 | per-piece median .32 (P≈4), q .09-.65, X2/df 5.38; no late halving; top share per piece .46-.84 | per-piece P from prel2fig; halving None; top-share draw | runner turns lengthen differently per seed; halving-affected bars per seed from S0 (iv): 6 bars on 5 of 24 preludes (6, 9, 12, 17, 20), 1 on the S1 seed set (seed 9, bar 15) and 0 on the P4-approved seeds 1-5, 8, 15, 23 (`plan_census_2v/halving.yaml`). This re-tiles the runner, so it is a whole-set change, and it reopens the coprime-lock argument (device_schedule_device_isa.py:293-312) |
| C2 | principal strike rules (held strikes regardless of the runner; peer mandatory strong-beat attacks) | bass under a top runner .93; top under a bass runner .79 (strict .68), P(attack \| tie legal) .49; motion2 .87-1.0 | the N=2 conditional table for the principal | holds on common tones in about 10-20% of strong beats in bass-led bars |
| C3 | peer rhythm grammar (density p50 6 per whole note, rising shape, seam lift) | C p50 8 (motion2 8) | the N=2 companion density population | a busier other hand, about a third more attacks |
| C4 | 8-semitone clearance (#0264; engine G1 p50 17-19) | G1 p50 8-8.5; C > 4 attacks p50 5; G3 >= 8 in .94-.95 | a relaxed note-level clearance | a moving companion within the figure's octave. #0244's A/B rejected 1, 2 and 5 st. **R7(b) does not touch this row:** it bounds runner-adjacent SECONDARIES at N>=3 only, and the principal keeps 8 at every N |
| C5 | bass/walk home 46-52, outer gap p50 24 | homes 71/54, gap p50 18 | rank-frame homes | a higher bass. 3 of the 5 measured renders are in Bb (§3.5), as are 5 of the 8 P4-approved seeds (1, 3, 4, 8, 15): measure more keys first |
| C6 | upper companion about 5 st below the upper runner (walk_target + lift) | +1.5 above (7+/3-) | a docked frame home | the bass-led upper voice sits higher |
| C7 | D.modulate held support (H) | principal C in every device; H <= .087 | device table drawn at N=2 | the held support becomes a moving line |
| C8 | two-runner bars .036 | .229 (motion2 .46) | none: no plan state (goal gap §8) | — |
| C9 | companion C | R' .26 under a bass runner | vocabulary change (goal gap §8) | — |
| C10 | every trade piece trades | non-trading 924, 848, 850 (S0 class: + 995, 997, 999) | decided once for all N at S0 (§3.5); a goal gap (§8), not a row | — |
| C11 | 2-rank frame rows keep the M1 role-schema values | rank-schema homes -0.21 / -0.74 (S0; revision 4 printed motion2's -0.16 / -0.66) | re-mine the rows in the rank schema | only through gather targets (close register) and plan rows; predicted from the plan |

Arcs and quotes do not contradict: the engine's arcs are inside Bach's shares, and neither quotes.

### 5.4 What is kept (additive)

- **The runner voice:** S13.7 trajectory, develop lift, marching, the #0333 swap handover, cell tiling, relief bars, weave, B3 refit statement tails. S1-S4 touch no runner code or salts (S5's additions: §6).
- **The harmonic grid:** the half-bar clock, the B3 refit second chords, the V/V bloom.
- **Blocks and the break plan:** migration, swell, seam; A1b figure shape; B2 verb.
- **The owner clock** (E): P=2, 2.27, the coprime key 7, 0.65, restart on soprano, migration.
- **Principal strike rules** (E): per family, exactly as §4.6.
- **The peer rhythm grammar** (E), exactly: density and tilt, the pinned RISING shape (operator 2026-08-15), the per-slot coin stream in order, the A4 seam lift, and the cap at the figure's onset count.
- **Root obligations** (E), per family, including the B3 refit (f) for the peer and the per-window root for the held and suspension families.
- **The suspension decision** (E): the render-time lean on the carried pitch.
- **Walk register:**
  - the walk home `walk_target` + lift (S13.8 decision 2; since K4 the principal's seat target, the same values as Form data, §4.3);
  - bar-grain principal seats, with the half-bar seat nearest the bar's seat (the B3 refit's "bass stepping into it");
  - the swap register event;
  - the peer `in_window` as a ranked key over the bar window (S13.8 2b);
  - `clears_the_figure` ranked at note level.
- **Clearance** 8 (#0264): kept, and hardened at seat level at S1.3.
- **The close:** the gathered 2-line frame shift, the last note held (#0394), the close handover.
- **Pedal and solo:** the pedal holder's per-bar walk 93 / drone 7; the solo figure note-identical.
- **praeludium:** BWV 850 leap order; attack every beat; seat as floor; root on beat 1 (ranked); no hand-over. *(Kept on every praeludium. The parts core's M1w built a replacement -- a hull draw of three Bach keyboard-prelude bass models, each bar one model bar, its contour priced -- and did NOT enable it: Bob refused both blind reads (a patchwork of models' rhythms; contours re-fitted into see-saws); it awaits its own redesign. `figure_memory.md` S4.2 "M1w".)* *(Its redesign, design C, went live 2026-10-02; the praeludium and every leaping bass were deleted on 2026-11-25, d762c8905.)*
- **prelude_arch:** phases and 3-bar swaps (`SPIN_SWAP_BARS`); the moving `spun_dialogue` follow; the richened pedal arpeggio; template close; relief bars off.
  - **NOT kept, and stated:** its legacy at-or-below-76 bass-led walk seat (S1.1a) and its seam-veto-off state (S1.1b). prelude (S13.8, preludes4 approval 2026-09-16) and prelude_arch (2026-08-19) currently disagree here, and one path keeps one rule: prelude's, the more recent approval of the rule. P4 (2026-09-18) re-approved both sets, each on its own rule. prelude_arch's change is heard.
- **invention:** frame draws on the same salts and values; rows at bound 8; imitative rungs and terminal; #0357 handover; the #0394 frame.

### 5.5 Approved states and re-audition gates

**prelude**
- **Approved state** (operator; session memory and completed log):
  - "preludes4 approved" (2026-09-16), merged at `66184a06`: Bb_1 4/4, F_2 3/8, Bb_3 6/8, Bb_4 4/4, Eb_5 3/4;
  - the S13.8 walk pass on Bb 1/8/15/23.
- **Changed since approval:**
  - #0394 changed Bb_1 bars 28-29;
  - the render stack changed (VCSL, balance, LH seat, temperament, reverb IR);
  - **P2 landed (`975e5b9e`): every prelude seed 1-24 now draws a new metre and close.** preludes4 seeds 1-5 resolve Bb 3/8, F 3/4, Bb 4/4, Bb 3/8, Eb 2/4, and seeds 8/15/23 resolve 4/4, 3/8, 3/4 at their default keys (wf4 drift probe). The approved pieces are no longer what those seeds compose, so the approved-seed referents in census (i), (iv) and the S1.3 stop are void.
  - **P3 RULED (2026-09-17): the old folders are audio-only records**, kept as they are and never re-published. **The referent is master's current set, heard first as a prelude baseline hearing (P4), and that hearing is what S1 is judged against** — census (i), census (iv), the S1.3 refusal stop and the S1.6 whole-set gate all read it.
  - **P4 heard and approved:** seeds 1-5 on 2026-09-18; 8 and 23 on 2026-09-23; 15 on re-hear the same day, after the operator's 3/8 refusal (`8de88d0c6`) re-made it with a 16th figure (§10 P4). Seed 4's approval predates that refusal, which moved its bars 17-19. This approved set is S1's referent.
- **Known faults in the approved state:** B3 follow-ons, #0404, #0407, #0399, #0415. All four findings are closed: #0399 implemented (2026-09-21); #0407 superseded by #0417 (2026-09-21), whose close-bass drop is repaired on master (#0417 superseded 2026-09-22); #0404 superseded (2026-09-22); #0415 wontfix (2026-09-23), its premise standing on master. #0407 stays named in every S1 close brief. **#0425 is FIXED (2026-09-21)** -- all 405 stored endings are re-cut on the barline, so a close brief no longer needs to name a window phase; any close heard before that date was heard on the old cut.
- **Gate per mechanism stage (S1.3, S1.4, S1.5a, S1.5b):** the moved pieces delivered ALONE *(was a labelled A/B; the operator ruled 2026-09-19 that he judges B alone, never an A/B)*.
  - The pieces are this stage's commit, composed fresh on the current stack.
  - WIP condition: unhumanised .mid, forced to harpsichord.
  - Before delivery: E010 zero errors, then Bob -> Chaz, Bob reading each moved piece blind beside its previous-stage piece as a same-prompt control.
  - A stage whose list is empty on every seed has no listen.
- **Seed set** (S0 census (viii), `data/mined/nvoice/plan_census_2v/s1_seed_set.yaml`): prelude 1-5, 8, 9, 15 and 23, chosen from plan properties on master: >= 2 duple half-bar seeds (3, 5, 8), >= 1 triple (1, 2, 4, 9, 15, 23), 1 drawing D.solo (9, the one seed added), >= 1 with migration (1, 2, 3, 5, 15, 23), on the base seeds 1-5 and 8/15/23 as they compose on master.
- **Whole-set gate (S1.6):** the one-path prelude set against master's current set — the P4 baseline, by P3's ruling — on the same seeds and stack, judged as a set ("approved" or named faults), never note for note.
- **Decided by ear only.** Every S1 mechanism stage and every S1.B row is decided by the ear -- Bob's blind read under the operator's 2026-09-21 delegation (BOB IS THE GATE: his pass releases, his refusal ends), the operator vetoing asynchronously. No stage here is "decided on principle".

**praeludium**
- **Approved state:** P4, 2026-09-18 (the operator: *"all approved"*): seeds 2-5 as master composed them on 2026-09-17; seed 1 was left out for its close's range errors (§10 P4). Before P4 there was none: B1a (2026-09-16) was judged NOT FIT by blind Bob on 3 seeds and never auditioned. #0407 (superseded by #0417, 2026-09-21), #0404 (superseded, 2026-09-22) and #0415 (wontfix, 2026-09-23; Bob heard verbatim bars on seeds 1-3; the toccata runs a bar clock) are closed, and #0415 goes into its S1 Bob briefs. P2 gave 7 of 8 seeds a new metre; at HEAD none draws 2/2 or 9/8 (seeds 1-8: 4/4, 3/4, 6/8, 4/4, 2/4, 2/4, 3/4, 6/8; S0 census, `plan_census_2v/ladder.yaml`).
- **Gate:** per Q2 item 4, ruled (4a) (§9): checker + Bob per stage, and one whole-set listen after S1.5b.

**prelude_arch**
- **Approved state:** 2026-08-19 (C_1004 3/8, C_1007 6/8, D_1000 2/2; richened pedal C_1007 and C_1021 9/8).
- **Re-approved at P4** (2026-09-18, the operator: *"all approved"*): 1004, 1007, 1000 and 1021 as master composed them on 2026-09-17 (§10 P4). That hearing came after the 35 -> 38-bar re-plan (2026-09-02) and after P2, which left its metres unchanged but made 6/8 and 9/8 play faster (1007, 1021). Before it, the ninth-prelude gate was open and #0361's close A/B was "impossible to tell".
- **Gate:** per Q2 item 4, ruled (4a) (§9): a labelled A/B per mechanism stage (S1.1a, S1.1b, S1.3, S1.5a, S1.5b) on 1004/1007/1000/1021 against the P4 baseline. Close-only A/Bs are useless here: its close does not change.

**invention**
- **Approved state:** "two_voice_close approved" (2026-09-15, C/1000); the gesture-floor set "all very pleasant" (2026-09-16). Five commits since are unheard.
- **Gate:** no ear stage.
  - S1.0 confirming compose on C/1000, one minor seed and Eb/1084, against a written prediction: zero note change, identical R1/R2 frame lines and identical ladder lines, confirmed per Q1.
  - **The minor seed is Am/1003**, #0406's repro. **#0406 (minor close leading tone) is CLOSED (2026-09-21)**, by #0425's re-cut: both its Am/1003 and Em/1105 repros now compose error-clean. Its HEAD E010 count and any render-time refusal go into the BEFORE record verbatim. #0472 (episode crossing refusal) no longer selects the seed: it is implemented and archived (2026-09-21), and both its live repros (Am/1001, E/1126) compose.
  - Plus a plan-time refusal census over seeds 1000-1024, counting plan-time and render-time refusals separately. At HEAD four seeds refuse at plan time, 1017, 1018, 1023 and 1024, all in the W1 development draw (`development_draw.py:111-113`), not in the register plan (S0 census (ii), seed-drawn keys). The BEFORE record states them verbatim.
  - **#0466 is closed** (superseded by #0521, 2026-09-21), and #0521's direction, the plan-governed entry seat, is abandoned (wontfix, operator 2026-09-21), so no fix of it is pending. Giving the imitative chain a body-note reader would still falsify §4.2 item 2.
  - Any difference is a hard stop, not an audition.

## 6. Four voices

*(Revision 12: SUPERSEDED as design by the `keyboard_4` formation, stage KB4 (§0.1). The Bach evidence below -- the tenor 53/59/64, the 4-line finals and their holdability, the arioso hazard, R18 -- stands as keyboard evidence.)*

**Built only after the 3-voice set passes the operator's ear (ruling 3); prelude4 metres {4/4} only.**

**What they are.** The same functions on 4-voice data:
- one runner per body bar among S/A/T (B only by migration);
- the bass principal (the frame home during an inner-runner turn, R6(a));
- two secondaries;
- inner seats on the keyboard-union Instrument (Bach's tenor, 53/59/64, sits below the right-hand floor of 53).

**What N=4 adds in CODE (revision 3's claim that the one path already carries everything N=4 needs was wrong; FACT):**
1. **Owner schedule:** the `drawn_tenure` law, i.e. tenure draws plus an owner-transition draw over S/A/T. It is a new law of `plan_owner_schedule` that N=2 and N=3 never exercise, with its own tests and reject fixtures. `_swap_roles` alternates only soprano and bass (device_schedule_device_isa.py:194-212).
2. **Runner binding:** `span_roles` binds a runner only to top or bass (span_frame.py:54-75). S5 adds rank-keyed binding for inner ranks. Outer-rank values stay unchanged (additive). *(K5: `span_roles` is retired; the runner is the span's owner part, `lead_part`, seated on the planned texture by part -- an inner runner is refused at its seat target until its drawn home derives one, T1.)*
3. **Runner home:** the trajectory reads `roles.fig_target` 64/52 (figure_register_trajectory.py:178, :333). An inner runner reads the frame's rank home. *(K4: the trajectory reads the runner's seat target by part, `register.span_frame.seat_target` over the Form's `data/seat_targets/` file; an inner part is refused there until its drawn home derives one, T1.)*
4. **Figure opening:** `figure_opening_offset` is binary: the root for a bass figure or any `spun_parallel` figure (`opens_on_root`, #0329; spun_parallel.py:217), else the third (spun_cell.py:97-111, the key at :111; spun_gesture.py:180-181; §3.6). An inner runner's opening degree is measured at S5-0, then keyed by rank. *(K5: the key is `runner_is_foundation`, the runner is the formation's foundation part, split from the weave's side, `figure_below`.)* *(2026-09-29: a texture whose preset says `figure_entry: voice_led` plans each whole bar's opening instead -- the third or the fifth for an upper figure, never the root; `praeludium_figure_entry.md`.)* *(The parts core's M1: the opening is PLANNED, before any note is rendered, by fill 1 of the line plan (`planner.spun_runner_plan`) with this same rule -- `figure_opening_offset` through `realizer.spun_bar.entry_opening`, `opens_on_root` now the span frame's, set for the parallel family -- or the voice-led entry (`planner.spun_runner_entry`), and recorded on the window's `RunnerPlan`; `figure_memory.md` S3.5.)*
5. **Principal home in inner-runner turns:** from the frame (R6(a)).
6. **SecondVoiceRequest side:** `fig_is_upper` is binary (spun_request.py). At N=4 the principal's side is read from rank order. *(K5: the side is `Formation.partner_side`, stamped on the planned texture as `SpanTexture.runner_above`; `fig_is_upper` stays the families' one bool, set from it, until `free` lands at T1.)*

**Clock.** Cleaned tenure; owners drawn at boundaries from cleaned FIG_SOLO transitions (self excluded). INFERENCE: role flicker is the main §1.2 risk.

**Grounds, by strength**
- STRONG: frame and harmony from the pooled 94.
- STRONG: companion rhythm and melody pooled 3v+4v (C density is voice-count invariant: 4.2 vs 4.9). **R10 ruled the pool: fig13 + trusted4**, which clears the floor in 4/4 (fig13 + trusted4: 3315 movement bars, 1008 voice-bars) and 3/4 (808 / 218) and agrees with fig13 on every weak slot; cleaned FIG_SOLO clears 3/4 in every unit but 4/4 only in movement bars (185), and disagrees with fig13 at slot 12 in 4/4 and at slots 9 and 11 in 3/4.
- WEAK: owner, hand-off and rest weights. 158 cleaned bars; free figuration is 58 lone-runner bars. An authored transfer, recorded as D018 debt (R13(a)).

**4-line finals (S0 census, §3.4).**
- Revision 4's "only 4/4" is false at HEAD: major 2/2 {901}, 2/4 {1087} and 3/4 {529, bare octaves} are drawable too.
- In {4/4} (re-staged 2026-09-23): major {557 .423, 1087 .308, 821 .154, 988 .077, 862 .038}; minor {636 .50, 945 .375, 639 .125}.
- **Holdable at span 12: major .192 (only 821, 862), minor .50 (945, 639; 636 not).**
- The close needs R14's union inner seat: under `keyboard_scoring` the top rank escapes its range in .2447 of seatings.
- S5-0's 4-line holdability item is answered (poor), and **prelude4's close is ruled: the (i) filter applies** (§9 ruling 3), so prelude4 draws 821 and 862 in major and 945 and 639 in minor. Whether two major finals are enough for a set is revisited at S5-0, before the build.

**Hazard.** The arioso forced parallels with 4 voices on triads (186a082e). Mitigations: A3, the plan-level parallel edge row, the 7th as a fourth pc, structural rests, principal re-request. Any exhaustion assert over the 5-seed set is a hard stop.

**Engraving (R18).** {S, A} / {T, B}, because realised-median homes put three natives on one staff whenever A and T fall on the same side of middle C (homes at staff_assign.py:105-108; `_numbering` refuses a third native at :55-59).

**Not modelled:** FIG_DIST, the 38% no-runner bars, two-runner bars.

## 7. Distinction from rejected routes

**(A) TV-2 / T1b** (planner_authority_rejected.md §4; c45aacb3 three_voice_texture.md). That middle:
- attacked on the union of both outer grids;
- always sounded;
- was solved against a frozen outer pair planned as a duet;
- priced strong-beat dissonance instead of vetoing it.

This design turns measured properties into plan data:
1. **Onsets.** Independent weak slots at companion density, re-weighted against the principal's expected onsets; strong positions come from a hold pattern drawn before the seat solve.
2. **Strong-beat articulation.** Holds only on common tones, proven by DP tie rows, from Bach's N-keyed table.
3. **Register.** Each part by its own home and, inside the keyboard body, the body's order rows (`nvoice_parts.md` §3.2, §6.4), solved in the same DP state as the principal, pedal windows included. *(Restated at the parts core's K8, where phi left the engine; until then this item read "docked by runner state inside phi".)*
4. **Harmony.** Distinct members, doubling the bass pc; allocated at plan, hard at render.
5. **Line.** Step profile, approach <= an octave, a per-turn arc.
6. **Role.** Turn-held C/H from Bach's backed-off conditional mix; the principal keeps its ear-approved family.
7. **Presence.** Bach's middle does not rest in 4/4 or 3/4 (0/229).

Whether (1)-(7) are AUDIBLY different is the operator's ear (target §5).

**(B) The 2026-09-17 prelude3 attempt** rendered 2 voices, then layered a middle. Here:
- there is no 2-voice render: the 2-voice genres and prelude3 run the same functions;
- owners, roles, hold patterns, rhythms, allocation, arcs and every lane, pedal windows included, exist before any note;
- the principal's seats are solved with the secondaries and its notes are re-requested when a secondary cannot complete.

**(C) One path is not "replace the ear-tuned prelude with Bach's statistics".**
- N=2 rows restate HEAD exactly, family by family (§4.6, §5.4).
- Each Bach contradiction (§5.3) is a separately ruled, labelled A/B.
- The migration changes mechanism only: seat clearance, solo presence, threading and the seam carry for all three prelude genres, plus the register plan and companion semantics for prelude_arch. One mechanism is heard per audition.

**(D) Other refused mechanisms, avoided:**
- **No bar-index modulus** (L028).
- **No "which bars get an event" draw.** The per-piece period is a per-piece clock; role vectors are drawn only at existing turn starts; ties only where the grid's common tones make them legal; no rest draw at N=3.
- **No whole parameter vector from one movement.** Each part's home, arcs and density are quantile draws per axis (phi, drawn so until the parts core's K8, retired there).
- **No tuned DP weights.** Co-equal costs, hard rows, arcs as retargeted homes. `event_target` stays inert.
- **No lead-in gather walk** (§13.10-§13.11).
- **No realized-feedback seating.** Seats, windows and members come from the plan; threaded `prev` only ranks voice-leading.
- **No repair layer; no whole-surface solve.** The search is per window, before commit.
- **No voice separation.** Selection only.
- **No density thinning as a differentiator** (#0107).
- **No function-role labels** (#0113). Each role selects a different material producer.
- **No voice-count gate on the final cadence menu** (§3). The line-source rows select which material states N lines; they delete no shape.

**Honest limit (R9(a)):** inside a window the search prefers the principal's family order, and the principal's strike rule is its 2-voice family's. If the ear hears "a middle bolted on", these are the diagnoses.

## 8. What the goal requires that this design does not address

1. Bach's no-runner bars (38.6% of 3v figural bars; 38% of 4v FIG_SOLO) and two-runner bars (7.5% at N=3, 22.9% at N=2, 46% in motion2, where the engine has 3.6%).
2. The middle as runner at N=3 (8-13% of lone-runner bars), until R4(d).
3. Non-trading figural pieces at every N (846, 881, 883; 924, 848, 850).
4. The R' dense-companion class (26% of 2-voice companions under a bass runner).
5. The 8th-currency 2-voice preludes R1 drops (893, 926, 934, 942).
6. Call-and-response between companions beyond runner hand-offs and the hold exchange (no quote class, Q3 S0).
7. Bass-function inversions (Bach bass root 48%).
8. The 3-voice sequence trio: measured (S0: no idiom distinguishable from ordinary texture at n=44) and **ruled (a)** — the sequence span gets no idiom of its own at any N, so whatever Bach does there that ordinary texture does not remains unaddressed.
9. Half-bar clock follow-on faults (strand collision, within-bar repeats, downbeat tritones), multiplied across voices.
10. The motion_preludes device and break grammars, mined with outer-pair detectors and reused unchanged.
11. Minor keys; the six metres R10(a) excludes; 2/4 presence planning. The close ruling (i) removes the unholdable draws but not the thin pool it leaves: prelude3 4/4 draws 9 major and 2 minor finals, prelude4 2 and 2. 3/4 no longer closes on a single final per mode (re-staged 2026-09-23: major {796, 51}; minor {793, 1052}, and (i) drops 793), see §9 R10.
12. Sinfonia and 3v canon close crossings; sinfonia naming (separate findings).
13. Prominence beyond the static mix; companion-specific humanisation.
14. The N=2 D018 debts kept as E data: the one-point clock and the authored halving (C1), and the E rows C2-C7 and C11, pending S1.B rulings.
15. The pre-cadence register "flow" (§13.11: owned by figure, solo and gesture, not the walk).
16. Hand biomechanics beyond instant holdability.
17. The principal's 3-voice strike behaviour (Bach attacks less than the 2-voice families; S4).
18. Secondary re-entries wider than an octave (Bach 4 of 44; the approach row stays stricter); a secondary strike rule for H middles (revision 2's band was 846's texture, §3.2).
19. The ear verdict: nothing here proves directed conversation rather than noodling.
20. **"The entire engine n-voice capable for ALL genres"** (the operator's follow-up aim, 2026-09-18) — this design makes ONE path N-voice for the device_schedule Form's genres, and the ruling that moved the selection data to `data/selection/` makes the MEASUREMENT side N-general. What it does not reach, measured in `src/` at `bc3a4ed3` and recorded here so the next session does not re-survey it:
    - **The engine is N-voice at its normative and seat layers and 2-voice at every PRODUCER layer.** `voice_count` is already data (every `data/genres/*.yaml` declares it; 13 at 2, 5 at 3, none at 4, and `brief_resolver_genre.py:157` validates against the literal set {2, 3, 4}), and `common/voice_layout.py` is a real N-voice register abstraction (`top`/`inner`/`bass`/`other_outer`) (deleted at the parts core's K12). Below the brief there is no "set of lines": the block realizer's per-bar contract is the figure and ONE second voice (`SecondVoiceRequest`, with a BOOLEAN `fig_is_upper` rather than a rank — the shape D011 forbids at N voices, and `fig_is_upper` appears about 62 times across 13 spun modules), and every span orchestrator emits a two-key `RawVoices`.
    - **The drawn register frame is 2-voice IN THE MINED DATA, not only in its reader.** `data/mined/preludes/register_frame.yaml` and `data/mined/inventions/register_frame.yaml` key every row `upper:`/`lower:`, and `register_frame_draw._VOICES` is `((0, "upper"), (1, "lower"))` *(at the time of writing; S1.0 C9 re-keyed both by rank, `ranks: [top, bass]`, and the parts core's K7 by row name again, `rows: [upper, lower]`, the draw reading each part's declared row -- the MINING gap for a third voice stands)*. A third or fourth voice has no home band, shape class, apex, opening or gather to draw — a MINING gap, not a refactor, which is why §4.5's rank-keyed frame and the S0 3-rank artefact are the load-bearing part of this design.
    - **The one shipped 3-voice genre opts OUT rather than extending.** `sinfonia.yaml` declares no `register_slice` and says why in its own prose; the counterpoint solver is pairwise by construction (`SolvedPair`, `enumerate_pairs`) and hard-capped at 3, with the third voice ADDITIVE on a frozen pair at a literal index (`VOICE_CS2 = 2`). A fourth voice needs a new pair set, a new frozen-voice law application and a new library index.
    - Already N-voice and NOT obstacles: the checker (all-pairs), the retrieved close (it reduces a Bach final to N lines; the `>= 3` arm exists and works), scoring and consorts, and `keyboard_scoring(voice_count=...)`, whose default of 2 is a tell rather than a wall.

## 9. Rulings: settled, taken on the S0 report, and what is still open

*(Revision 12: every ruling below stands. R5 is answered by the home model; R8's value moves to `BodySpec.hand_span` at KB3; R14 and R18 become formation data; the S2 fates of "Ruled 2026-09-28" item 8 were executed at K8 (2026-09-29) -- §0.1.)*

| # | question | disposition | what one path changes |
|---|---|---|---|
| R1 | runner definition | (a) 16th coverage, adopted | used at N=2 too (§3.5). S0: population SELECTION stays revision 2's figural test (R1-figural keeps 11 of 14, §3.1) |
| R2 | mining populations | (a)/(a) adopted | extended to N=2 with the same selection code: prel2fig; motion2, inv2fig and lute are sensitivity only. The non-trading class is decided once for all N at S0. **S0 settled it:** N=3 846, 881, 883; N=2 848, 924, 850, 995, 997, 999 (§3.2, §3.5) |
| R3 | N=2 confirmation; `.brief` key | superseded by ruling 1. `.brief` `texture` key accepted for texture presets | how the no-change claims and window lists are confirmed under E008: **Q1** |
| R4 | clock | (b) adopted at N=3 | the same function at N=2 with E one-point data (C1 by ruling). N=3 halving is decided by S0's test, not assumed None: **S0 settled it, None**; turn ratio 1.60. Realised rates are checked over real blocks (§4.4): census (v) at N=2 (the stop holds), and S2.1 at N=3, where the realised-rate map (b) stands |
| R5 | roles and presence | (b) adopted | no secondaries at N=2; the device table stays authored there (C7) |
| R6 | outer homes | (a) adopted | the walk home is already a runner-state dock. The inner-runner clause (frame homes for the inner runner and for the principal during its turn) is kept and built at S5. C5/C6 by ruling |
| R7 | runner-adjacent clearance | **(b) RULED 2026-09-17**, on the `all_sounding_bars` floors (below) | one seat geometry at every N; the N=2 principal bound stays 8 (E), hard from S1.3, and R7(b) binds secondaries only |
| R8 | hand span | (b) 12 st adopted | vacuous at N=2. One home since S2.2: `common.constants_texture.R8_HAND_SPAN`, read through `playability.playability_inner_seat.inner_seat_reach` until the parts core's K8, and since then handed as the caller's span to `playability.playability_body_reach.body_reach(instrument=..., hand_span=...)`, which refuses anything but a keyboard (two or more `span` hands). Its only readers are both S0 censuses (the plan's A4 row, the close filter and the render were never built); KB3 moves the value into `keyboard_3.yaml`'s `hand_span`, R8 as its provenance (`nvoice_parts.md` S9.1 S46-S47, S10.6 item 80). An instrument file's own span stays the general one. *(Done at KB3.0: `data/formations/keyboard_3.yaml` holds `hand_span: 12`, which the census tools read, `census_nvoice_seats.ruled_hand_span`; `constants_texture.R8_HAND_SPAN` is gone.)* |
| R9 | window realisation | **(a) RULED 2026-09-17** (second set) | the principal family is called once at N=2 (the HEAD call) |
| R10 | metres | **(a) RULED 2026-09-17: prelude3 in {4/4}**, with the weak-slot profile from fig13 + trusted4 and the floor in movement bars (below) | metre rulings are written as `metre_exclude` (#0478) |
| R11 | checker | (i)-(v) adopted; **(iv) RULED 2026-09-17: keep the tiers**, revisited only on S3's dark renders (below) | interior pairs only (none at N=2) |
| R12 | mix | (a) static, adopted | same at every N |
| R13 | four voices | **(a) RULED 2026-09-17** (second set), after the 3v ear pass; prelude4 {4/4} | S5's code additions are listed (§6) |
| R14 | inner seat | (b) adopted | built at S3; non-texture consorts keep `keyboard_scoring` (K1: its seats, as the `keyboard_3_rh` / `keyboard_4_rh` formations) |
| R15 | sequence trio | (d) measured first; S0 found no option supported, and **(a) RULED 2026-09-17** (below) | **the one-path constraint resolves to "no change":** the principal keeps HEAD's family (`spun_parallel` / `spun_suspension`) at every N, so there is no S1.B row, and the secondary takes the ordinary backed-off C/H draw with no sequence-specific row |
| R16 | direction/conversation | **(b) RULED 2026-09-17** (second set), stop if no quote class | **Q3 resolved by its pre-chosen branch: the held-out test was INCONCLUSIVE (S0), so no quote class**; arcs and the hold exchange only; quotes only as an S4 A/B. The N=2 quote share is 0 |
| R17 | regime forks | **(c) RULED 2026-09-17: one path now** (second set) | branches keyed on something other than N are named with evidence (§4.2); none needs an operator exception |
| R18 | engraving | (b) adopted | planned rank staff homes for texture presets |
| close | N-line close playability | **(i) RULED 2026-09-17** (below) | the actuator_voices row gains a holdability field, read only by presets declaring `inner_seat`; no 2-line close is touched |

**Ruled on revision 4** (operator, 2026-09-17):
- **Q1: (c).** A one-time uncommitted before/after compose read for the no-change and listed-window claims, deleted after reading. Never committed, never a test or guard.
- **Q2 item 1: (1a).** `s/close-draw-guarantee` is merged or dropped by the operator BEFORE S0; then P1 rebase, then S0. **Done:** merged as `975e5b9e`, rebased onto `7f1345eb`.
- **Q2 items 3-4: (3a) + (4a).** Baseline hearings first: praeludium 1-3 and prelude_arch 1004/1007/1000/1021 on master's stack after P2. Then a labelled A/B per mechanism stage for prelude and prelude_arch. praeludium gets checker + Bob per stage and one whole-set listen after S1.5b.
- **Q2 item 2:** publishing approved folders is asked before the first one-path merge.
- **Q3: (a), with (b) pre-chosen.** Pre-register the quote definition, test and placement anchor on the cleaned 4-voice FIG_SOLO inner voices. If the held-out test fails or is inconclusive, the first 3-voice audition carries arcs and the hold exchange without quotes; quotes return only as an S4 A/B.
- **Q4: (a) by default** (no objection raised). A floor_exception for the 13 figural 3-voice preludes (846 kept out), stamped in the artefact as invention's 15 were. **S0: stamped** in `frame_ranks_3v/register_frame_ranks.yaml`, and carried by the promoted `preludes_3v/register_frame.yaml` (S2.2).

**Ruled after S0** (operator, 2026-09-17, answering the S0 report). All six are taken; none blocks S2 any longer.
1. **R7, companion clearance at N>=3: (b) RULED.** Census (§4.5):
   - R7(a), 8 seat-to-seat: admits .880 of top-runner trade windows, with k=1 in .750; forces k=2 under every bass runner; admits only .349 of pedal windows.
   - R7(b), the mined floor: .934-.966 of spun windows (the floor is R6(c) read on the ruled `all_sounding_bars`, quoted below), .63-.71 of pedal windows.
   - By R7's pre-stated rule (a) does not seat every class, so **runner-adjacent secondaries take the mined floor**; the principal keeps 8 (E), so **nothing changes at N=2**. It is a bet against #0264, and the (a)/(b) A/B stays at S4.
   - **The floor is read on ONE bar set: `all_sounding_bars`** (§4.5 states why; the frame's own reader recommends it). On that set **top->mid is 0.0** — under a top runner the row is an order and no clearance at all — where `each_floor_own_bars` gives -1.0. mid->bass is 1.1 against 1.4; mid->top 2.0 and bass->mid 2.0 are the same in both, and A2's 3.0 is the same number in both by construction.
   - Censused under the ruled reading: top runner + R6(a) admissible .944, k=1 .628, median outer span 12; R6(c) .934 / .563; bass runner .996 / .118; pedal .709 (R6a) / .628 (R6c).
2. **R10, prelude3 metres: (a) RULED, {4/4}.** 3/4 is a single, seed-invariant close in BOTH modes (BWV 212 major, whose bass leaves its range in 5 of 12 keys at the fig13 rank targets and 7 of 12 at the stated ones; BWV 1052 minor), and closing every piece on one BWV per mode is what (a) avoids. Written as `metre_exclude` over the other six pool metres (#0478; §4.1). **Premise re-measured 2026-09-23** (§3.4 re-stage): 3/4 is no longer a single, seed-invariant close in either mode. Major draws {796 .60, 51 .40}, both holdable and neither escaping its seat; minor draws {793 .80, 1052 .20}, and ruling (i) drops the unholdable 793, leaving 1052 alone. **Re-ruled 2026-09-23 (operator): (a) STANDS, {4/4} only**, on the updated reason: minor 3/4 still closes on one usable final (1052, once ruling (i) drops 793), and admitting 3/4 lowers the share of closes two hands can play (.6224 -> .5946 at fig13_ranks).
   - **The weak-slot profile is fig13 + trusted4, and the floor is counted in MOVEMENT bars**, the unit R10's evidence counted. In 4/4 that pool holds 3315 movement bars (1008 voice-bars, 719 secondary-C bars) against fig13's 97 / 35 / 35, and agrees with fig13 on every weak slot; fig13 + cleaned FIG_SOLO clears 4/4 in movement bars alone (185) and disagrees at slot 12. Both units and all three candidate pools stay staged (`companion_profile.yaml` `verdicts[metre].floor_units`).
3. **N-line close playability: (i) RULED.** No two hands can hold .289 of major and .444 of minor {4/4} prelude3 draws at R8, nor .923 of major prelude4 draws (re-staged 2026-09-23: .282, .467 and .808). The ruling puts a holdability field on the actuator_voices row, read only by presets declaring `inner_seat`, so **sinfonia and the canons are untouched**: prelude3 4/4 keeps 10 major and 2 minor finals (945, 956; 9 major since the 2026-09-21 re-cut, BWV 998 no longer being drawn), prelude4 major keeps 2 (821, 862) and minor 2 (945, 639), the prelude4 pool to revisit at S5-0. (ii) exempting the close from `hand_span` and (iii) letting those seeds fail E010 are refused.
4. **R15, sequence trio: (a) RULED.** No option's signature beats its baseline (a 6/44 vs 17/164, Agresti-Coull 2 SE .108; b 0/44 vs 5/164; c 2/44 vs 6/164). The result is the same without #0405's two pieces (6/43 vs 17/153) and at N=2 (18/94 vs 48/352), and the strict readings of (b) and (c) are thinner still (0/44 vs 1/164 each). The principal keeps HEAD's family, so there is no S1.B row, and the secondary takes the ordinary backed-off C/H draw, with no sequence-specific row.
5. **R11(iv), checker tiers at N>=3: KEEP THE TIERS, RULED.** No unconditional error kind fires on Bach beyond the 2-part rate; five kinds could not run at all and are unmeasured, not zero; three cadence-scoped kinds fire above both references (§4.11). Counts come back only if S3's dark renders show those three firing in **prelude3's own cadence spans**. In production they are errors only inside authentic-cadence spans, and inside a retrieved Bach gesture unprepared_dissonance and masked_resolution are scoped out except at its seam (piece_checker.py:126-131). S0 measured them over whole movements, which is not where they gate.
6. **P3, pre-P2 approvals: RULED audio-only.** Every pre-P2 prelude and toccata folder re-composes differently and cannot be re-published, so those folders are **audio-only records**. A **prelude baseline hearing of master's current set joins P4 and becomes the referent S1 is judged against** (§5.5, §10 P4).

**Ruled for S1.0** (operator, 2026-09-23, one question; every answer at the build plan's recommendation):
- **The M006 clash.** S1.0's texture types live in `common/domain_span_texture.py`. The W6 fingerprints campaign's
  parked branch (deleted 2026-09-28) held `common/domain_texture.py` for its episode texture. The two campaigns name
  one idea twice, W6's `carrier` and S1.0's `owner` (which voice carries in a bar); the term is settled when S1.0
  writes `vocabulary.md` (§13).
- **RQ1, commit approval: a STANDING approval for the S1.0 stack, fast-forwarded to master per commit**,
  conditional on a zero-note Q1 read, the commit's stated deltas only, its targeted tests and `validate.py`
  green, and M008 measured. Any surprise stops the stack and goes back to the operator.
- **RQ2-RQ18 at the plan's defaults:** RQ2 the N=2 clock values are REFERENCED from their existing homes
  (`base_recipes.yaml` `swap_period_bars` / `swap_halves_at`, `constants_two_voice_texture`) and move into presets
  only when S2 adds N=3 rows, the coprime key (7) being part of the law; RQ3 prelude_arch's planned staff homes by
  layout rank (top -> staff 1, bass -> staff 2), a centre == 60 tie to the scoring preference; RQ4 the owner schedule
  rides `PlanSpans` -> `FormalPlan.owner_schedule`, spelled soprano/bass until S5; RQ5 a `bar_shape_repeat` run never
  crosses a runner change and reports its runner voice, and bars outside every SpanTexture (the close) are not
  audited; RQ6 layout names are built now, correcting "voice 1 is the bass" at N=3; RQ7 `FigurationSpec.companion`
  retires in C6; RQ8 `prelude_arch.yaml` states `contract: swap_dialogue`; RQ9 the TextureGrammar loader and its
  promotion move to S2; RQ10 named ranks (`top`/`bass`) through the VoiceLayout, `walk_voice` kept, no `fig_rank`
  field; RQ11 `bar_windows` moves to `register/`; RQ12 the empty-admissible assert lands with the hooks (C11); RQ13
  no `principal_runner` rows until S1.3; RQ14 the 2-rank artefacts keep their pre-rebuild ids as provenance and are
  re-keyed by hand, one `schema: ranks` loader with N>=3 fields required iff `len(ranks) >= 3`; RQ15 WindowLane
  carries only target, lo, hi, tie_from_previous and derived at S1.0; RQ16 the silenced bass-rhythm detector is
  wired in C6 (log-only warnings); RQ17 Q1 chaining only when the composed tree equals the committed tree; RQ18 no
  Bob on a byte-identical `.note`, one Chaz pass over the stack at C20.
- **Also taken at the defaults:** HEAD's phase cause is `phase`; the tenure law's home is the preset; the toccata's
  no-trade is `period_pair` with the contract zeroing the swap (one home, `device_schedule_contract`); the
  `SOLO_LOWER_VOICE_PIECE_SHARE` scalar stays in `device_schedule_solo`, N-keyed at S2.
- **Merge order against the parked `s/w3-seams`: independent.** Whichever is ready lands first and the other
  rebases; the overlaps are one-line (a `brief_keys` allowlist line, the salt tuple, one `ResolvedBrief` field each,
  adjacent doc additions). W3's seam grades already hold salt 733 on master; S1.0 takes 739.
- **Taken in the build, recorded here (C3):** the closed owner-cause set as built is {swap_turn, migration, solo,
  develop, spin, pedal, phase}. A plain state spin (and a trade whose contract zeroes the swap) needed its own cause,
  `spin`; `gather` and `opening`, in §4.3's first list, have no producer at any N planned so far (the arch's GATHER
  and HEAD are phases), so they are not in the set.

**Ruled 2026-09-28** (operator: the owed-questions sweep, then the parts ruling and the answers to its Phase A
report):
1. **May a played note choose a seat (S1.5a/S1.5b)? NO** -- the plan decides; nothing is built.
2. **At a planned pedal's parallels, NOTHING gives way** (two seams, no listener named one).
3. **S1.6's first-ranked root is FIGURE MEMORY** (the figure tiled bar by bar with no carry, `spun_cell.spin_bar_figure`),
   cured with span-level planning of the second voice, which is also the metric-parallels cure
   (`metric_parallels.md`, "C2 status"). **It is built INSIDE the parts core**, as its own note-moving stage after
   the note-identical N=2 restatement (it moves approved notes in about 15 of 16 pieces; Bob gates it, the operator
   re-auditions; E011 does not bind, a listener named it). *(2026-10-01: Bob refused the carried statement, and his
   answer "Land without the carry" split it: the span-level planning of the second voice landed as the parts core's
   M1-S, and the carry is stage M1c, after M1w; `nvoice_parts.md` S10.6 item 197, `figure_memory.md` S0.)*
4. **Toccata migration against the toccata's contract: THE CONTRACT WINS** -- migration is forbidden in toccatas.
   The pieces it moves are measured and Bob gates them (a stage of the parts build).
   **It STANDS by his answer of 2026-10-01 ("Forbid (09-28 stands)"; `nvoice_parts.md` S10.6):** the
   "Keep migration" answer given at the leaping-bass session's start (2026-09-29) is superseded, scoped to that
   session; the ban is the parts core's stage M2 (`nvoice_parts.md` S10.2).
   **EXECUTED by M2 (built 2026-10-01; `output/nvoice_parts/m2/design.md`):** `admits_migration` is False under
   `fixed_leaping_bass`; the break plan's draw keeps the member and drops the migration, keeping it on the plan's
   `dropped` with its reason, which the trace prints; the owner schedule refuses a run under that contract. The
   one place the praeludium's bass still takes the figure is a D.solo drawn onto the foundation (seeds 75 and 86 of
   1-90), not a migration and not extended (`nvoice_parts.md` S10.6 item 201).
5. **The S2 middle-voice reach question (hard vs ranked)** was left "discuss first", then **reframed** by the
   operator (*"adding voice 3 as filler between soprano and bass feels wrong -- what will happen when we try
   4-voice?"*) and **overtaken by the parts ruling**: a part's home comes from its instrument and formation, not
   from filling a rank between outers. It is re-asked only if the new home model still needs it.
6. **THE PARTS RULING** (above, Revision 11), with the perceptual target §1.1 amended to match.
7. **On the Phase A report:** A3b (the swell's second running voice) stays paused until the core exists; other
   composers' ensemble data is evidence only, never pooled; an organ's manuals are separate players; the first
   formation built on the core is the TRIO SONATA; the recorder soprano ban is lifted permanently; R1.4's entry
   texture is superseded; figure memory is built inside the core (item 3).
8. **The S2 fates (agreed):** S2.0 and S2.1 keep their tools, and their rank-keyed data stays staged as
   keyboard-formation evidence (nothing reads it); S2.1b stays; S2.2's three-rank frame data (phi, the rank floors)
   and the "inner seat" framing of `playability_inner_seat` are REMOVED in a commit of the parts build, keeping the
   tool ports, the renames, the slice check, the imputed flag and `R8_HAND_SPAN` as the keyboard formation's hand
   span; S2.2b stays as keyboard evidence; the uncommitted S2.3 is NOT committed -- its generic backed-off table
   type is harvested into the core, re-keyed by part and role, and its rank-keyed tables are dropped.
   **EXECUTED at the parts core's K8 (2026-09-29; `nvoice_parts.md` S10.6 items 77-83):** the S2.2 rank machinery
   left the engine -- the 3-row inner fields and phi, the `outer` gap, the rank floors, `RegisterFrame.inner` /
   `InnerRank` and its outer-pair guard (A22), `planner/register_rows_inner`; the 3-row artefact was split
   mechanically, values unchanged, its rank fields staged in `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`
   for the kept census tools (`tools/research/register_frame_ranks_load.py`); `playability_inner_seat` became
   `playability_body_reach.body_reach(instrument, hand_span)`, the "inner seat" framing gone. The tool ports, the
   renames, the slice check and the imputed flag are kept, and `R8_HAND_SPAN` stays in `common.constants_texture`
   until KB3 moves it into `keyboard_3.yaml`'s `hand_span`. Nothing moved (§4.3 "As built at the parts core's K8").

**Still open after these rulings** (none blocks S1.0; each is named where it bites):
- **The RESET question on the `after_last_live_window_start_state` carry** in the staged articulation tables (§10 S0). The rename has LANDED (the field was staged as `window_start_persistence`, a name that claimed a previous window START it never read); what is left is the reset alone. The carry is one state per VOICE and survives an owner change, so its `after_<state>` condition is that voice's state at the last chord-WINDOW-START position at which it was live (a non-runner that is not tacet, so a held voice counts), many bars back on a return to an earlier owner. Resetting it at owner changes — as the hold exchange's `last_holders` does, that one naming a CLASS — would drop 335 of 1715 rows at N=2 (34 cells) and 412 of 3218 at N=3 (148 cells), summed over the four staged articulation runs per topic. A ruling before S2 reads the grammar; no plan object reads the field.
- **The B3 change-beat widening** (§3.5): both readings are staged and labelled; the ruling on whether the widened population may inform design is still owed. S1 acts on none of it.
- **The census geometry question** the leash sensitivity opened (§4.5): HEAD's state bar minimises a joint cost that needs a previous bar, so only S2's dark reporter can read it.
- **The realised-clock question** if census (v) shows Bach's per-piece rates cannot be realised over the engine's blocks (§4.4): a clock-design question to the operator before S2. **Answered, no question arises** (measured 2026-09-25): census (v)'s stop holds at N=2, and at N=3 S2.1 (`data/mined/nvoice/s2_clock/`, §4.4) measured, over S0 (v)'s 24 prelude seeds as a proxy for prelude3's blocks, that every seed can realise a rate inside `trading_rates_outer`'s q10-q90 at some P and every seed's drawn rate maps (b) into it (24/24 and 24/24 against the registered 13 and 16), so map (b) stands and S2.5's N=3 rows are not held. On that outer reading the decision could not fail -- its q10 is 0, so both counts reduce to "realises at or under .50" (§4.4) -- and the whole chain staged beside it passes at exactly its in-band threshold (16/24). S2.16 re-measures on prelude3's own blocks.
- **The trading-only clock quantiles at N=3** (§4.4): S0 staged fig13's per-piece rates with 881 and 883 included (q .11/.37/.54), and the population the clock draws from excludes the non-trading class. **Re-read 2026-09-25** (`clock.yaml` `fig13.trading_rates` / `trading_rates_outer`): q .19/.40/.56 over the whole lone-runner chain, q 0/.12/.50 over outer pairs (5 of 10 pieces at 0). **Measured against the engine's blocks by S2.1** (above): the decision reads the outer pairs, the pair prelude3 can realise, with its five 0.0 rates admitted (rates on [0, 1], a session decision under delegation); the whole chain, staged beside it, is realisable on 24/24 seeds and matched in band on 16/24.

## 10. Staged build plan

Each stage ends in ONE confirming action with its prediction written first. A failed prediction, a surprise, a follow-on fault or a second recompose on one change is a hard stop (way_of_working.md).

### Preconditions

- **P1. DONE:** rebased onto `7f1345eb`.
- **P2. DONE:** merged as `975e5b9e` (Q2). It changed metres, finals, the surface filter, tempo and the three genre files S1 edits.
- **P3. RULED 2026-09-17 (§9 ruling 6): the pre-P2 folders are audio-only records.** Every pre-P2 prelude and toccata folder, preludes4 included, re-composes in a different metre and close, so `tools/publish_folder.py` refuses it; none is re-published, and no S1 claim rests on one. P3 no longer blocks the first one-path merge.
- **P4.** Baseline hearings per Q2 before the praeludium and prelude_arch gates, **plus the prelude baseline hearing of master's current set** (seeds 1-5 and 8/15/23 as they compose now). By P3's ruling that hearing **is the referent**: census (i), census (iv), S1.3's refusal stop and the S1.6 whole-set gate are judged against it (§5.5). Every P4 and S1 Bob brief names the known faults: #0415 (prelude AND toccata), #0404, #0407 (closes), #0399. #0425 was on that list and is FIXED (2026-09-21). **Heard and approved on 2026-09-18** (the operator: *"all approved"*): prelude 1-5, praeludium 2-5 and prelude_arch 1004/1007/1000/1021, composed on master on 2026-09-17. Toccata 1 was left out for its close's 12 range errors (#0522, since superseded: seed 1 now composes error-clean). The delivery folder, `d:\downloads\serenda\baseline_2026-09-17`, has since been cleared, and this line is the record. **Heard 2026-09-23** (renders `d:\downloads\serenda\p4_prelude_8_15_23`): **seeds 8 and 23 APPROVED** (*"nice enough"*); **seed 15 REFUSED** (*"weird, lots of parallel rhythm"*) -- its moving peer struck its running-8th figure's onsets in 15 of 29 bars. Fixed by the operator's 3/8 refusal (peer_rhythm_grammar.md §6, master `8de88d0c6`): a dialogue piece never runs its figure in 8ths in 3/8, so 15 now draws a 16th figure (lockstep bars 0/29) and is a different piece; delivered alone for his re-hear (`d:\downloads\serenda\p4_prelude_15_peerfix`). Blind Bob refuses it on the prelude engine's standing faults, not its rhythm. **Re-heard and APPROVED** by the operator the same day. Seed 4's approval (2026-09-18) predates the refusal, which moved its bars 17-19 (the augmented close now plays the 16th head).
- **P5.** Q1-Q4 RULED 2026-09-17, and the six S0 rulings taken the same day (§9). What is still open there ("Still open after these rulings") blocks nothing before S2.

### S0: measurement and census (tools/ and data/mined only; no src edits; calls HEAD production functions)

**Status (revision 9): the N=2 census half is BUILT** (`data/mined/nvoice/plan_census_2v/`,
`.venv\Scripts\python.exe tools\research\census_nvoice_plans.py`). It is a measurement, never a gate: it exits 0 and
states its verdicts in `predictions.yaml`.

*How it reads HEAD.* There is no plan-only entry point in `src/`, and "no new code" forbids adding one, so
`tools/research/nvoice_plan_read.py` mirrors `driver.compose`'s plan prefix step for step (resolve, tension curve,
scoring, pair, `formal_planner.plan`, `attach_register_plan`) and stops before the render. The mirror was
**proved plan-equal** to `compose(...).plan` on prelude 3, praeludium 1, prelude_arch 1004 and invention
1000 (whole `FormalPlan` equal, gait variants included). Re-run that proof whenever compose's plan prefix
changes. `FormalPlan` does not carry the device blocks, the break plan or the press bar, so
`tools/research/nvoice_plan_blocks.py` re-derives them with HEAD's functions and the same seeds `build_spans` uses. It
then ASSERTS the result against the plan: the block bars equal the figuration body bars, each span lies inside
one block, and -- since S1.0 C3 -- the owner schedule re-derived by production's `plan_owner_schedule` equals
the plan's own (`FormalPlan.owner_schedule`) turn for turn, owner and cause, with every body bar's `lead_role`
its owner. That covers 760 bars over 32 device plans (develop 182, migration 80, pedal 29, solo 8, spin 167,
swap_turn 294; re-staged at `27f122714`, every other artefact unchanged); before C3 the check read the
swap-block bars only, 482 of them. The registration is read before any plan is built and is pinned by sha256 in `provenance.json`,
with HEAD and an empty dirty draw path.

*The definitions the design did not state* (build plan R1-R10). Each was taken at the plan's recommended default
under the operator's delegation, 2026-09-23, and each is a `definitions` token in the registration:
- **R1, the plan path:** a tools-side mirror (above), not a `plan_piece()` extracted from `src/`.
- **R2, (i)'s band population** (`dp_seated_pooled`): the pooled DP-seated windows of prelude and praeludium.
  prelude_arch is a reference row, because its seat is the legacy target that S1.1a replaces. D.solo windows are
  flagged and counted. *(Since S1.1a every spun window is DP-seated, prelude_arch's included, and the reference row
  is empty on HEAD; `plan_census_seats` keeps its shape, so a re-staged census diffs against this one.)*
  *(2026-09-24, S1.4 B3, a design edit made with the tool change: D.solo windows were flagged and counted until
  S1.4; from S1.4 a D.solo's walk is tacet (no window to seat, flag or count) and the solo blocks are counted in
  (iii). The token `dp_seated_pooled` is unchanged; the registration's sha256 is re-stamped at S1.4 D.)*
- **R3, (i) on a later window** (`unfiltered_rule`): HEAD's derived half seat already includes the clearance filter,
  so re-octave would be 0 by definition. The census also stages HEAD's own pick rule with clearance switched off.
  A sentinel figure root that every seat clears reduces `_support_octave` exactly to that rule.
- **R4, (iii)'s re-entry reach** (`walk_seat_leap`): the gap between the dropped walk voice's seat in the spun bars
  before and after the solo block, where both are spun bars with the same walk voice; otherwise null, with a reason.
- **R5, (iv)'s roles** (`pre_migrate`, `post_migrate`): both are staged. The post-migrate count is the one C1 reads.
- **R6, (v)'s rate scope** (`whole_piece_chain`, `trade_only`): both are staged. The whole-piece chain counts
  owner changes over adjacent spun bars and resets at any non-spun bar (§3.5's clock on plan owners); the
  trade-only scope counts pairs inside the trade sub-blocks.
- **The (v) hard stop, made operational** (`median_outside_range_on_majority`): over the device_schedule prelude
  plans that trade, a plan's realisable range is the min and max of its whole-piece-chain rate over P in 1..8,
  with and without the press. The stop FIRES when Bach's per-piece median .32 lies outside that range on more than
  half of those plans. Coverage of q10 .09 and q90 .65 is reported beside it.
- **R7, (v)'s N=3 ratio:** HEAD's `TWO_VOICE_UPPER_LOWER_RATIO` 2.27 only. A 1.60 variant needs new code, and that is
  S2's work: built tools-side by S2.1 (`tools/research/nvoice_s2_clock.py`, the census tools threading one clock), and in
  production at S2.5.
- **R8, (vi)'s seat set** (`dp_candidates`, `render_set`): both columns are staged. The move flag reads the DP
  candidate set that S1.1a's DP chooses among.
- **R9, (viii)'s tie-break:** keep the base set, and add the lowest seed carrying each missing property.
- **R10, (i)'s referent:** the build plan found no record of the P4 hearing and proposed `p4_approved: null`
  (*pending P4*). The hearing had been made. The operator approved the baseline on 2026-09-18 for seeds 1-5 (§10
  P4), so the registration carried `p4_approved: [1, 2, 3, 4, 5]`. On 2026-09-23 the operator approved 8 and 23
  and refused 15 (§10 P4): the registration carries `[1, 2, 3, 4, 5, 8, 23]`, and after 15's approval on re-hear
  `[1, 2, 3, 4, 5, 8, 15, 23]` -- every referent seed is now approved.
- **Census re-staged 2026-09-23** on that registration, at master `6edbe5ae7` (the census had been staged at
  `af5507a30`). Every band and the S1 seed set `[1, 2, 3, 4, 5, 8, 9, 15, 23]` are unchanged. What moved, and why,
  each attributed by re-running the census at the pre-change master `cff1e8a3d`: the invention ladder rows
  (entry violations; entry plans 15 -> 17) are master's own commits since `af5507a30` (W7's frame re-sweep, the
  pedal-tail cure); the 3/8 refusal moves only the seat-clearance rows of prelude 15 and prelude_arch 1014/1015
  (their redrawn 16th cells) and one S1.5 candidate row of prelude 4 (its liquidation no longer augments, so
  `cell` leaves its causes).
- **Census re-staged 2026-09-24** after S1.0 C29 (`2d07bc979`: the figuration walk's apex refused where its seat is
  chosen, so the ladder's rung 1 no longer drops every bar's top seat). Every band, verdict and the S1 seed set are
  unchanged, and every moved row is one of C29's eight predicted plans (prelude 1, 7, 10, 13, 14, 17, 24; toccata 8):
  the ladder fires on no prelude or toccata plan (all eight firings were `apex_supremacy` on the walk); their
  seat-clearance rows re-seat, re-octave rising 4 -> 10 of 909 (prelude 10: 1, prelude 24: 3 -> 4, toccata 8: 4), in
  band at .011; prelude 14's solo block seats inside at 55/48 (was 43/48). prelude_arch, invention and every other
  row are byte-identical.
- **Census re-staged 2026-09-24** after S1.1a (`7f37fe468`: prelude_arch on the register plan). Only prelude_arch
  rows move: all 25 plans now run the scripted regime and pass the gate (were regime none, gate null), none climbs
  the ladder, and their spun windows join the DP-seated pool of item (i) -- 1,656 windows over prelude, prelude_arch
  and praeludium, re-octave 10 (none on the arch), .006, in band. (C30 moved no census row: the peer's rank is
  render-side.) Every other row, band verdict and the S1 seed set are unchanged.

**S0 N=2 census, outcome** (82 plans, 78 planned, 4 refused; every number from the staged artefacts):
- **(i) seat clearance, IN BAND.** Re-octave is .004 of the DP-seated spun windows: 4 of 909 over prelude and
  praeludium: 3 on prelude 24 (bars 10-12, each the second window of a split bar) and 1 on praeludium 7
  (bar 10, its first window). Relaxations are 0 on seeds 1-5 and 8/15/23, and 0 anywhere. None of the 3,861
  self-check applications failed. The P4 half of the relaxation stop is clear: 0 relaxations on the approved
  seeds 1-5. Three of the four
  re-octaves exist only under R3's comparator, HEAD's at-or-below rule for a bass-led support: at each, the seat
  nearest the target already clears and HEAD takes it. A nearest-only comparator gives 1 of 909. The verdict holds
  either way. (Since C29's re-stage: 10 of 909, .011, still in band; the self-checks 3,855 applications, none
  failed.)
- **(ii) ladder.** It fires on 7 of 24 preludes and 1 of 8 toccatas, and every firing clears at rung 1. (Since
  S1.0 C29 it fires on none: every firing was the walk passing the frame's apex, which the DP now refuses where
  the seat is chosen.) Invention
  traces 76 entry violations over 15 of its 21 planned seeds but never climbs the ladder (see §3.6). **Four
  invention seeds refuse at plan time: 1017, 1018, 1023 and 1024.** They refuse in the W1 development draw
  (`development_draw.py:111`), not in the register plan. That is a HEAD fact of the fingerprints campaign's W1,
  which owns the cure (charter §4 W1 LS10).
- **(iii) D.solo:** it is drawn on 4 of 24 preludes (9, 14, 19 and 22), each as one 2-bar block, and on no
  toccata. None of the base seeds 1-5 and 8/15/23 draws one. Every re-entry reach is null, because each block is
  followed by a cadence, so on this population (iii)'s re-entry reach has no number.
- **(iv) halving:** 5 of 24 preludes have bars the press affects, 6 bars in all, pre- and post-migrate alike.
  Every toccata contract is fixed, so it has none.
- **(v) trade clock, the stop HOLDS.** All 24 preludes trade, and Bach's median .32 lies inside the realisable
  range on all 24. q10 .09 is reachable on 15 and q90 .65 on 5, so a Bach-high per-piece rate is the scarce end.
  The P=2/press re-roll equals the plan's roles on all 24. Migration is drawn on 17 preludes (51 flipped bars)
  and 3 toccatas (12). **Against the design values it quotes** (reported, never a verdict; `predictions.yaml`
  `design_values`):
  - The realised whole-piece rates run .266/.356/.55 (q10/50/90). 7 of the 24 lie outside the engine range
    .23-.47 that §3.5 cites: seed 2 below (.200), and seeds 6, 10, 12, 16, 17 and 20 above, up to .714. That range
    was measured on pre-P2 renders.
  - The press re-roll's median whole-piece rate for P = 1..8 is .511/.356/.242/.174/.161/.128/.089/.085, well
    under the nominal 1.0/.667/.5/.333/.25/.222/.2/.167. The whole-piece chain also counts the spun bars outside
    the trade blocks, and resets at every non-spun bar.
- **(vi) prelude_arch, IN BAND.** All 25 seeds have a bass-led SPIN segment, and every seed has at least 4
  octave moves (136 in all). There are 132 vii° SPIN bars, all on degree 7.
- **(vii) candidates:** S1.5a has 238 tenure-internal starts (prelude 134, toccata 79, prelude_arch 25). By cause
  they are develop 159, key seam 79, cell 73, family 45 and block seam 31 (a start can carry several causes).
  14 of them are suspension spans. S1.5b has 35 first pedal bars after a spun span; their holders are walk 34 and
  drone 1, and none is pinned.
- **(viii) the S1 seed set is 1-5, 8, 9, 15 and 23.** Seed 9 is added for D.solo. The base set already carries
  the duple half-bar (3, 5, 8), triple (1, 2, 4, 15, 23) and migration properties.

**Status (revision 7):**
- **The selection data is DATA** (operator ruling 2026-09-18). `data/selection/populations.yaml` pins the twelve populations with the recipe that re-derives each -- a base or a parent, a named selection, number-set and movement-set narrowings -- and `data/selection/families.yaml` holds the bar-role thresholds, the two selection families with their gates, and the named selections. Both have exact-key loaders that ship the fixtures they refuse (19 reject fixtures, E007). `tools/research/nvoice_corpus.py` is a facade over sixteen siblings, each under M008's 80-statement cap, so the opt-out marker that was an open review gate is gone. What stays code, and why, is stated in `data/selection/_readme.md`.
- **Nothing measured moved.** Every population reproduces on its design bar count; every population row -- members, bars, cite, each reject with its reasons and shares -- is field-for-field identical to the run before the move; 62 of the 66 staged artefacts are identical bar the corpus stamp, and the other four differ only in prose. The artefact's `criteria` block is now the two data files echoed rather than a code-side transcription under python names, its `notes` are derived per base and per voice count, and the family `lines4` is `lines`.

**Status (revision 6):**
- The corpus half is BUILT and verified, staged uncommitted under `data/mined/nvoice/`, and **its defects are fixed and re-verified** (2026-09-17). Outcome, outcomes table and what is still open are below.
- The N=2 census half, (i)-(viii), was NOT built then. It is since revision 9 (above).
- #0484: every tool selects by (catalog, number, ordinal) and maps device labels through each staged run's own `args.json` feats. Stored `movement_id`s are never joined.

**N=2** (prel2fig; sensitivity motion2, inv2fig, lute, plus850). Ratify wf3 into:
- `tools/research/mine_texture_grammar.py --voices 2`:
  - clock, tenure by position, first-turn length, top share per piece;
  - runner-set shares including two-runner bars; roles including R' by device;
  - articulation by legal option at both alignments; density;
  - arcs by turn length; quotes; attack totals;
  - who carries the quality tone (7th);
  - the upper voice's strong-beat member distribution over a bass runner.
- `tools/research/mine_register_frame_ranks.py --voices 2`: the rank schema vs `register_frame.yaml`, gaps, dock, clearance G1-G3 in seat geometry. Reported only; the rows stay re-keyed M1 values (C11).
- The owed B3 change-beat joint measurement (`continue_prelude_b3_beat.md`). It is measurement only; S1 does not act on the change beat.

**N=2 census** (HEAD production functions over plan data; no render, no new code). After P2, over prelude seeds 1-24 (seeds 1-5 and 8/15/23 as they compose on master, §5.5), toccata 1-8, prelude_arch 1000-1024 and invention 1000-1024:
- (i) Per spun window (both windows of split bars): whether the DP walk seat, or the derived half seat, clears the planned figure root by 8 on its own side; whether ANY compass seat does. The counts are HEAD's re-octave incidence and relaxation incidence. Computed with `octave_seats`, `voice_base_pos`, `fig_seat_window` and the stamped `register_targets`.
- (ii) Ladder firings and plan-time refusals at HEAD (re-measured; the S13.8 count is historical).
- (iii) D.solo incidence, block bars, re-entry reach.
- (iv) Halving-affected bars per seed: `_swap_roles` with the press bar vs with None, on the seed's blocks.
- (v) Trade block lengths and migration runs per seed, and the realised per-piece owner-change rate each P in 1..8 gives over them.
- (vi) prelude_arch: per bass-led SPIN bar, the legacy seat (at or below 76) vs the root seat nearest 76 (the S1.1a list); the count of vii° SPIN bars (the S1.1b quality list).
- (vii) Candidate lists for S1.5a (suspension-span and develop-cut starts inside a tenure) and S1.5b (first pedal bars after a spun span, with their holder class).
- (viii) The S1 seed set, by plan property.

**N=3** (revision 2's list, kept, with these changes):
- `mine_texture_grammar.py --voices 3` on figural-13 (846 separate):
  - lone-owner shares; per-piece rates; tenure by position;
  - the late-shortening test (§3.5's method);
  - the turn ratio for b(P);
  - role mix by device label (m11: pre-rebuild ids 1091/1097/1115/1436/1634, which are 861.1, 863.1, 868.1, 821.1, 901.1 through motion_preludes' own feats); entry offsets;
  - articulation on the plan grain (strong beats + window starts) with legality and the hold exchange; co-attack;
  - per-rank melodic profile; approach bound; contour by turn length;
  - who carries the 7th; attack totals;
  - the backoff rule applied and recorded per table.
- **Quote class per Q3** (S0: INCONCLUSIVE, so no class).
- `mine_register_frame_ranks.py --voices 3`: phi by runner state; per-rank apex windows; gather; gaps. The population is per Q4.
- **The feasibility census (§4.5)** for R6 x R7 in seat geometry: pedal windows, hold feasibility and the lane-reach column included.
- **Sequence trio (R15).**
- Weak-slot profile comparison (2v peer vs 3v companion); per-metre bar counts in all three units (secondary-C voice-bars, secondary-C bars, movement bars) for each candidate pooled population against the 100-bar floor, with the verdict each gives.
- Holdability of every candidate 3-line final at span 12; close residual distribution, per target source and with a row per ruled metre set. Re-run §3.4.
- Checker calibration on Bach.

**N=4:** deferred to S5-0 (ruling 3).

**Predictions.** Every band below is PRE-REGISTERED DATA, not code (revision 8, #0524): it lives in the
staged topic's own `preregistration.yaml`, and changing what this section predicts is an edit to that file.
A number outside its band is a HARD STOP for interpretation, reported in `predictions.yaml` /
`frame_ranks_report.yaml`; a band is never moved to admit a number.

- N=2 ratification reproduces §3.5 within probe noise:
  - prel2fig pooled change .30-.38; lone top .60-.67;
  - P(attack | tie legal, bass runner) .40-.58;
  - C density p50 7.5-8.5;
  - homes top 70-72, bass 53-55;
  - G3 >= 8 share >= .90;
  - quote near <= far window.
- N=2 census (INFERENCE):
  - (i) re-octave incidence <= 5% of spun windows; relaxation incidence 0 on seeds 1-5 and 8/15/23. A relaxation on a seed the P4 prelude baseline approved is a hard stop, and it goes to the operator, because the approved state relied on it.
  - (ii), (iii), (v), (vii): measurements with no prior; a count is not a stop.
  - (iv) no prior: §3.5's 0 affected bars were counted on pre-P2 pieces those seeds no longer compose.
  - (vi) at least one octave move per prelude_arch seed with a bass-led SPIN segment. INFERENCE: whether a move occurs depends on the key's roots around 76.
- N=3: revision 2's bands:
  - coverage lone-owner top .58-.68, bass .22-.32, middle .09-.14;
  - pooled owner change .18-.30;
  - palette middle given a top runner + C bass: C .65-.80, H .12-.26, T <= .02;
  - downbeat attack: bass C under a top runner .80-.93; middle H <= .35; top C under a bass runner .40-.70;
  - middle dock sign negative on >= 5 of 6 pieces;
  - co-attack/chance <= 0.9;
  - census: R7(a) with R6(a) needs k=2 in top-runner D.trade windows.
- Every loader throws on its malformed fixtures. No negative result is dropped.

**Hard stops:**
- A number outside its band: re-measure or re-read, never tune.
- (v) shows Bach's per-piece rates cannot be realised over the engine's blocks: a clock-design question to the operator before S2.

**S0 outcome (corpus half; live DB stamp 2026-09-17T15:23:02; every number re-derived by an independent verifier)**
- **N=2, all in band:** pooled change .340; lone top .637; P(attack | tie legal, bass runner) .488 (.480, 12/25, on the 2026-09-23 re-stage, still in .40-.58); C density p50 8.0 / 8.0; homes 71.0 / 54.0; G3 .939 / .951; quote near <= far (bass 1/131 vs 3/127; top 0/58 vs 1/55).
- **N=3 on fig13, in band:**
  - lone owner .602 / .278 / .120;
  - pooled change .263;
  - palette middle C .731 / H .192 / T 0;
  - downbeat bass C .865, top C .550;
  - dock negative 6 of 7 (the band read as its 5/6 share; fragile to the bar floor, §3.2);
  - co-attack ratio .814.
- **HARD STOP 1, middle H downbeat.** .688 (11/16) against <= .35. The band is BWV 846's texture (fig3 .220; 846 0/34). Re-read, not tuned; no rule consumes it (§3.2).
- **HARD STOP 2, census.** The median outer seat span is 12, so k=2 is not forced under a top runner (k=1 admissible .750). It is forced under a bass runner. Pedal windows admit .349 under R7(a) (§4.5). **R7 ruled (b)** on it.
  - The re-stage added one measurement to this stop: the +-7 state leash the census used is not neutral — with it removed the same median span is 24, so the k=2 verdict under R7(a) + R6(a) is leash-dependent (§4.5). The ruled option is unaffected, since (b) is ruled on the admissible shares, not on the span.
- **Stops reported with no design band:**
  - the Q3 3-voice reference far count, 4 against [0, 3] (cause measured, §3.2);
  - the companion-profile expectation: the pooled floor cleared 3/4, not 4/4, in the tool's voice-bar unit (**R10 ruled (a)**, with the floor in movement bars, where fig13 + trusted4 clears 4/4 at 3315);
  - checker `range` on the prel2fig reference (847.1 bar 30);
  - R15 undecidable (**ruled (a)** on the undecidability);
  - the §4.6 profile test fails its own N=2 control;
  - risk 17 is present in the finals census (**close playability ruled (i)**, which removes the unholdable draws but not the thin pool).
- **Q3:** INCONCLUSIVE, so no quote class (§3.3).
- **Settled for the design:**
  - N=3 halving None; turn ratio 1.60;
  - the non-trading class;
  - no reversal veto;
  - device-backed-off secondary roles;
  - plan-grain secondary articulation and the hold exchange;
  - phi by runner state;
  - A2 floor 3; per-rank seam reach;
  - the finals census replaces §3.4;
  - the checker list (§4.11).
- **Every loader throws on its malformed fixtures** (targeted tests pass; lawcheck clean).
- **Both missing measurements are now made:** the harmony-anchor negative (§4.3) and the bar-clock/anacrusis check (§3.5).

**S0 OUTCOMES: what S0 settled, refuted, and could not decide.** One row per result; each names where it is stated and what now depends on it.

| result | what S0 found | where | consequence |
|---|---|---|---|
| **SETTLED** | | | |
| N=3 clock | halving None (late shortening 3/2, p .50); turn ratio 1.60 | §3.2, §4.4 | the N=3 `period_pair` data |
| non-trading class | N=3 846, 881, 883; N=2 848, 924, 850, 995, 997, 999 | §3.2, §3.5, §4.3 | one class for all N; the clock population excludes it |
| secondary roles | 28 of 37 device cells back off; pooled C .568 / H .245 / T .108 / R' .079 | §3.2 | no per-device secondary table; the draw reads the backed-off rows |
| secondary articulation | plan grain P(attack \| tie legal) .182, illegal .756 (.156 / .736 before `038f5f0c6`); read over the plan options at legal positions, C and H voices only, root attack .214 / tie .786 (n=117), and the legal-only exchange rooted there (2026-09-25) | §3.2, §4.6 | the hold-pattern draw, with the exchange state reset at owner changes |
| register | phi by runner state; A2 floor 3.0; per-rank seam p99 9.9 / 17.6 / 12.5 | §3.2, §4.5 | `RegisterFrame.inner`, A2, the seam bound per rank *(since the parts core's K8: `RegisterFrame.inner` deleted and phi and the floors staged for the census tools only; the per-row seam bounds kept)* |
| R7 floors | reconciled per bar set; on `all_sounding_bars` top->mid 0.0, mid->bass 1.1 | §3.2, §4.5 | **R7(b) ruled**, read on that set |
| finals | the census replaces §3.4; ruled-metre residual and holdability rows per target source | §3.4 | **R10(a)** and the **(i)** close filter |
| checker | no unconditional error kind beyond the 2-part rate; three cadence-scoped kinds above both references | §4.11 | **R11(iv): keep the tiers** |
| bar clock | 140 members, 156490 notes, 0 disagreements, 49 with an upbeat; every corpus disagreement is a mid-movement metre change | §3.5 | both selection families refuse a metre change and assert the clock |
| negatives that held | no rest anchor at N=3 (0/30); no late halving at N=2 (5/6, p .73); no late shortening at N=3 (3/2, p .50); no reversal veto (3/17 on 3-4 bar turns); no quoting at N=2; no harmony anchor at N=3 | §3.2, §3.5, §4.3 | each is recorded as a negative result, and no mechanism is built for it |
| **REFUTED** | | | |
| the R7 seat-geometry inference | k=2 is NOT forced under a top runner: median outer span 12, k=1 admissible .750 | §4.5 | revision 2's inference misjudged A2's room; the lane reading is a diagnostic only |
| "the +-7 leash cannot flip the result" | leash off, the same median span is 24; all 192 state cells move a measure | §4.5 | the geometry question goes to S2's dark reporter |
| the middle-H downbeat band (<= .35) | .688 on fig13; the band was BWV 846's texture | §3.2 | no secondary strike rule reads that table |
| "runner changes are not anchored to harmony", at N=2 | refuted on prel2fig by the dominant-to-tonic arrival, p .0057, confounded with a bar period | §4.3 | recorded; nothing in the design draws on it. It HOLDS at N=3 |
| the §4.6 3v-inside-2v profile test | fails its own N=2 control in every metre | §4.6 | the test is dropped; R10 rules the population instead |
| the finals table of revision 4 | false at HEAD after P2: the drawable cells, their shares and their holdability all moved | §3.4 | the census replaces the table; no row survives from revision 4 |
| **COULD NOT DECIDE** | | | |
| Q3 quote class | INCONCLUSIVE: near 1/59 vs far 1/41, p .834, and the lowest attainable p at those margins is .346 | §3.3 | branch (b) pre-chosen: **no quote class**; weak evidence of absence, low power |
| R15 sequence idiom | no option beats its baseline at n=44 (2 SE .108); the test cannot separate a real idiom from none at this n | §4.3, §9 | **ruled (a)**: low power, so no idiom is built |
| the Q3 3-voice reference | far count 4 against a registered [0, 3]; the cause is R1's reading of BWV 966 | §3.2 | reference only; decides nothing |
| the middle dock band | negative on 6 of 7 pieces at the 3-bar floor, 8/13 at floor 1, 4/5 at floor 5 | §3.2 | kept with its fragility recorded beside it |

**Re-staged 2026-09-25 for S2, tools and data only** (`texture_3v/`, `texture_2v/` and `companion_profile/`, from the `nvoice-s1` worktree against the main checkout's live corpus, read-only). S2 draws from these tables, and a draw can produce only its options' outcomes, so each table a plan reads is staged a second time beside itself, read over the plan vocabulary (`texture_grammar_stats`): `secondary_roles` over {C, H} (R' and T excluded, §8 item 4), the C-only density bands (`density_plan_vocabulary.yaml`, new), `arcs` over {rise, fall, arch, level}, and every articulation table's `plan_options` over {attack, tie} at legal positions and over C and H voices (an R' voice's rows excluded and counted), with the legal-only hold exchange rooted at its tie_legal level; plus the clock's trading-only population (`trading_rates`, `trading_rates_outer`, each with its pair definition), the all-voice downbeat share (`downbeat_attack_all_voice_strict.yaml`, new), and the companion profile's ruled reading (the ruled pool's profile and per-piece densities in its candidate block, and `verdicts['4/4'].ruled` pointing to it). **Prediction, registered before the run: every staged value identical, movements compared by catalogue triple; diffs only in the corpus stamps, the provenance id lists and the new blocks. Outcome: exactly that.** Every committed value of all 47 artefacts survives unchanged (30 files byte-identical; the other 17 differ only by added keys and in provenance), and three tables are new. The staging tools' change to `texture_grammar_stats` is inert for its other readers (`mine_register_common`, `mine_sequence_trio`, `mine_b3_change_beat`, `plan_census_trade`): a chain with no shared root ends at the table's own `(all)` level exactly as before, and none of them calls a plan-vocabulary function. The texture topics were already on the live corpus (stamp 2026-09-23T20:46:15), so their stamps and ids did not move; the companion profile moved from the 2026-09-21 stamp and its provenance ids renumbered as the Stage-0 map predicts (BWV 861.1: 1128 -> 1127), its triples unchanged. The quotations in §3.2, §4.2 and §4.6 of the plan-grain and hold-exchange numbers are corrected from the staged tables in the same change: they predated the one-accent re-stage (`038f5f0c6`).

**S0 defects: fixed, and what is left.** Revision 5's defect list (shared module, texture, frame and census, quotes, sequence and profile, finals, calibration, docs) is **closed and struck**: the fix workflow of 2026-09-17 **fixed or reported** every entry — what it reported rather than decided is the Still-open list below — each fix was re-verified independently, and each re-staged artefact carries a `restaged` note. What the fixes moved: `clock.yaml` lost its duplicate non-trading verdicts; the N=3 `hold_exchange.given_previous_holders` rows were re-counted (164 -> 149, 12 cells -> 10); BWV 1011.1's N=2 shares were withdrawn as wrong; `harmony_anchor.yaml` and `negative_results.yaml` are new; the frame's floors are keyed by bar set; the census gained 150 `R7=b_all_sounding` cells and the `leash_sensitivity` block; the finals census gained `ruled_metre_residuals`, both target sources and its own schema bump; the sequence trio's interval class was made directed where the definition is directional (one beat moved: fig13 dissonant_vs_bass 2nd 17 -> 16, 7th 26 -> 27). **No other measured value moved, and no registered verdict changed.** **Since then (2026-09-18):** the one real duplicated constant is folded — the ruled R8 hand span 12 was written twice, as `census_nvoice_seats.R8_HAND_SPAN` and `nvoice_finals_census.R8_SPAN`, and then lived once as `nvoice_corpus.R8_HAND_SPAN`, which both read (since S2.2 its one home is production's `common.constants_texture.R8_HAND_SPAN`, read through `playability.playability_inner_seat.inner_seat_reach` by both censuses and the plan's A4 row). Revision 6's duplicate-constants list was otherwise FALSE and is struck (it named `census_nvoice_seats.py:98`, `nvoice_finals_census.py:96-97`, `texture_grammar_line.py:52-54`, `texture_grammar_artic.py:51` and `mine_b3_change_beat.py:53-54`): those files already read `nc.OCTAVE` / `nc.PITCH_CLASSES`, and `STEP_MAX`/`THIRD_MAX`/`FIFTH_MAX`, `ATTACK_TOLERANCE`, `CHORD_BEFORE`, `PITCH_BEFORE`, `SUSPENSION_STEPS`, `SIXTEENTHS_PER_WHOLE`, `TRITONE` and `GRID` are each defined exactly once, at their own module's minimal scope.

**Still open (the fix workflow reported each rather than deciding it):**
- **`after_last_live_window_start_state`** — RENAMED from `window_start_persistence` in every staged articulation artefact at both N, and no number moved with the name. Its reading, exactly: it is counted at WINDOW-START positions only, over every non-runner voice that is not tacet — held voices included, since a companion is read whether or not it attacked — and the `after_<state>` condition is that voice's state at the last chord-WINDOW-START position at which it was live (a non-runner that is not tacet, so a held voice counts), which on a return to an earlier owner is many bars before the window the row names, because the carry is one state per voice and survives an owner change. **What is still owed, before S2, is the RESET ruling**: should the carry reset at an owner change too, as `last_holders` does? Measured, not assumed: resetting drops 335 of 1715 rows at N=2 (34 cells) and 412 of 3218 at N=3 (148 cells), summed over the four staged articulation runs per topic. It is a reference field no plan object reads (§4.3 lists the tables that are read).
- **The B3 widening** (`mine_b3_change_beat.py`): both the thin prel2fig reading (n=8) and the widened one (n=72, dominated by 893 and the lute) are staged and labelled; the ruling on whether the widened population may inform design is owed. S1 acts on neither.
- **The `mine_half_bar_clock` helpers are COPIED, not promoted**, and pinned to the original by a test that fails if either side changes. The committed tool is outside this work's file scope; promoting the four helpers and deleting the copy needs a ruling.
- **Owed `src/` and committed-tool promotions (S1 work, no `src/` edits at S0):** `composition_model/device_schedule_cells.py::_load_vocab`; `planner/figure_register_trajectory.py::_REGISTER_LEASH` and `::_DEVELOP_HOME_LIFT` *(promoted at S2.2: `REGISTER_LEASH`, `DEVELOP_HOME_LIFT`, with `seated_root`, `span_seat` and the entry classification `bar_marches` the S2 reporter reads; the census's +-7 rule is one helper, `census_nvoice_seats.leashed_seats`)*; `realizer/spun_seat.py::_support_octave` and `register/skeleton.py::_root_degree_in_frame` *(both promoted at S1.0 C10: `register.support_seat.support_octave`, `register.skeleton.root_degree_in_frame`)*; `analysis/proof/corpus_check::_GENERATOR_CALIBRATED`; and in committed tools `mine_register_frame.py::_dispersion, ::_ols, ::_seam_bound_rows`, `mine_register_m1.py::_voice`, `mine_register_m5.py::_voice`, `mine_register_m4.py::_bar_notes, ::_sequence_step, ::_exchanged`. Each is one rename plus its callers. Until then the S0 tools read a private name across a module boundary, exactly and knowingly.
- **The selection data is in `data/selection/`** (revision 7), so this list's "which movements" and "by what criteria" questions are now asked of two YAML files with their own loaders and reject fixtures. `data/selection/_readme.md` states the schema, the recipe verbs and the data/code line.
- **The metre-change hole: audited, closed, and one finding filed.** `select_streams` accepted a mid-movement metre change until the S0 fix, which is how BWV 1011.1's shares were staged wrong. Every S0 tool's bar arithmetic was then audited: all bar through `nvoice_corpus.NVoicePiece`, whose two selection families refuse a metre change on the `tMovementMetre` RELATION and then assert the bar clock note by note, except `nvoice_finals_census`, which bars through `extract_bach_finals.final_gesture` at one bar length. No member of any pinned population changes metre, so nothing staged here is affected. **The twelfth population is no longer outside the census** (revision 7): `accepted_2v_preludes` lived as a python literal in `mine_b3_change_beat` and escaped both the re-derivation and the metre-change census; it is declared in `data/selection/populations.yaml` like the other eleven, reproduces (19 members, 981 bars) and changes no metre -- the conclusion that stood unmeasured is measured. The six COMMITTED `bach_finals.json` entries that did (BWV 212.4, 212.6, 212.20, 245.24, 599.1, 649.1) are **FIXED** (#0525 with #0425, 2026-09-21): the miner takes its bar clock from the metre RELATION through `analysis.io.canonical_grid`, cuts the window on the BARLINE, stores the WINDOW's metre and refuses by name a window no single bar length governs. Measured on the rebuilt corpus, two of the six were wrong -- BWV 212.4 and 212.6 close in 4/4 under a 3/4 head signature, and both are among the seven movements now refused -- and the other four were cut at the right bar length after all. 212.4 was the sole 3-voice major 3/4 candidate, and losing it was the ruling's accepted cost.
- **Verifier notes, every cite re-checked against the code 2026-09-18; none of them moves a number.** RESOLVED since revision 6: `census_nvoice_seats.py`'s empty-compass assert (`Rows.__post_init__`, `:357-359`) now ships the reject fixture it lacked, `census_nvoice_seats_test.py::check_an_empty_compass_is_refused`; and `_spun_runner_seats`' docstring (`:275-282`) no longer calls the leash-off pass "HEAD's geometry" — it says outright that neither reading is HEAD's own pick and that the two BRACKET the state bar. STILL STANDING: the A2-floor agreement between the two bar-set readings is now stated as prose (`companion_companion_has_one_reading`, pinned by a test) rather than as a boolean that could not be false -- A2 is computed once and handed to both readings, so the number is right and nothing is being checked; `nvoice_finals_census.py:829`'s `import_closure_scan_roots` names the roots the dirty scan is bounded to, not a bound on the import closure it is keyed beside; the port-boundary claim (ambit <= 24) is one semitone conservative, the first divergence being at 26; and at N=3 the strict and tolerance articulation artefacts are byte-identical, so they are one reading staged twice, not two confirmations.

### S1: the one path at N=2

#### S1.0 Restatement (predicted note-identical for every consumer)

**Status (revision 10): BUILDING, one note-identical commit at a time**, in `serenda-wt\nvoice-s1`, under the
operator's standing approval (§9 *Ruled for S1.0*). Each commit lands on master only on a zero-note Q1 read.
Landed so far: C1 `f6f2a4b51` (one span-render loop for both Forms; the stamp chain extracted), C2 `b188de55d` (span_roles keyed on named ranks), C3 `27f122714` (the owner schedule and its laws), each a 114/114 byte-identical Q1 read of P + A; C4 `38d35a199` (texture presets and the `texture:` key; P+A+I+X, only each `.brief`'s texture line); C5 `09403f24c` (SpanTexture and `plan_texture`; only the P/A `.trace` texture lines); C6 `4ae234615` (`holder_by_bar`: the planner draws each pedal bar's holder, the render reads it and asserts the phrase index; `FigurationSpec.companion` and the SpanRecipe's Locus fields retired; the stall detector re-armed on the holder voice, held pedal bars exempt; P + A 114/114 byte-identical, the census re-staged); C6b (the figure-family names stated once, `common.constants.FIGURE_FAMILY_*` / `SPUN_FIGURE_FAMILIES`, replacing string literals in eighteen modules, and the device policies read as `POLICY_*`; P + A + I + X byte-identical); C7 (`dropped_after_render`: the plan marks a D.solo span's non-runner by the render's own rule and the span loop drops what the plan marks; P + prelude 14, 19, 22: notes byte-identical, only the solo turns' trace lines restate their principal, landed `b9687ada9`); C8 (the register frame drawn in `formal_planner.plan` before the spans, carried on `FormalPlan.register_frame`, read by the register plan; P + I + X + the invention 1000-1024 refusal census byte-identical, landed `a87b702fc`); C9 (the rank-row frame: the two 2-rank artefacts re-keyed by hand to `schema: ranks`, one loader at every N, `RegisterFrame.inner`; P + I byte-identical, landed `5cce619fe`); C10 (the shared pair seat: `realizer/spun_seat`'s `_bar_bases` and `_support_octave` moved to `register/support_seat.py` as `pair_seats` (the develop-span assert with it) and `support_octave`, `realizer/realize_window.py` moved to `register/chord_window.py` (RQ11), `register.skeleton.root_degree_in_frame` public; the render, the census tools and the tests read the public names; P + A byte-identical, landed `f884a0383`. The old names stand elsewhere in this document as written before C10); C11 (the DPSpan hooks, inert: `admissible`, `edge_admissible`, `free_voices`, all None, filtered and priced in `register_script_solve`, and the empty-span L030 assert, RQ12; I + prelude 1, 3 byte-identical, landed `f9cb64fa4`); C12 (`RegisterScript.later`: a split spun bar's later principal windows, derived by the render's own seat rule (`register.support_seat.pair_seats_at`) in `planner/register_later_windows.py`, attached by the solve and the ladder, read by nothing yet; `window(w=...)`; P + I byte-identical, R2 identical, landed `c7627db3e`); C13 (the pair rows: one `order` row per (pair, bar, window) both voices are scripted in, class `line_line` at bound 8, S1's unread `clearance` row kind folded into it; the validator reads `row.bound` at w=0; I + P byte-identical, landed `854591961`); C14 (the lane door: `WindowLane` in `common/domain_lane.py`, `GaitVariant.lanes` replacing `walk_targets`/`walk_window`, `planner/register_lanes.py` taking over `_walk_targets`/`_stamp_walk` (register_driver_step 80 -> 62); the seat and the moving peer read the lane of the chord window they render; P + A byte-identical, landed `fc9d69ce0`); C15 (the close line-source rows: `data/cadences/line_sources.yaml` and `cadence/cadence_line_sources.py`, read by the draw, `final_drawable`, `refloor_final` and the finals census; `_appropriate`'s dead N-branch deleted; the full Q1 set byte-identical, landed `dba9963a3`); C16 (`RetrievedFinal.line_source`: each walk stamps its row and the final refuses a row its lines cannot come from; the seat, the floor walk and the render read the final's row; the walks move to `cadence/cadence_line_walks.py`; the full Q1 set byte-identical, landed `23a7dc7f9`); C17 (the close mean over every line and the handover gate over every present voice: `_octave_shift` takes one target per line, the render passes them only where the gather covers every seated voice, and `_stamp_close_handover` hands over only then; P + I + X byte-identical, landed `d61035857`); C18 (the checker's runner seat: `check_piece(runner_by_bar)`, built by the driver from the span textures, so `bar_shape_repeat` reads each bar's planned runner, never across a runner change, and leaves the close unaudited (RQ5); P + A byte-identical, no warning moved, landed `fa0185af1`); C19 (voice names from the layout: `vocab.voice_full(voice, layout)`, the fault detail, console, trace and header gloss naming each voice by its rank at the layout's count, and the whole-texture phrase by the count too; the full Q1 set moves only the 3-voice pieces' fault text, as RQ6 predicted, landed `f3ee4912c`); C20 (planned staff homes: `output/staff_home_planned.py`, threaded `engrave_score` -> `resolve_layout` -> `assign_staves` -> `_grand_staff`; a texture preset's voices take their home staff from the frame's home centre, prelude_arch by rank order (RQ3); predicted from the BEFORE `.note` and confirmed: no staff home moves in P + A, landed `cca3f694d`); the RQ18 Chaz pass and C21 (its plan-authority findings, landed `82ebd3bec`); C22 (its close, checker and output findings, landed `d5bddf570`); C23 (A1's home the writers' one home, landed `8c2498f1c`); C24 (its register findings, `647f7eede`); C26-C27 (pre-existing trace and engraving faults surfaced on the way); C28 (the register's entry at every carrier change between adjacent spans, `1a164c810`); C29 (the figuration walk's apex decided where its seat is chosen: the walk DPSpan's `admissible` hook reads `RegisterFrame.breaks_apex`, the predicate the validator's row reads too, so rung 1 no longer drops every bar's top seat for one bar's breach; §4.5 DPSpan); C30 (the moving peer never rubs a semitone against a figure note sounding while it sounds, where another note will do: `spun_vertical.semitone_rub_pcs` and a `rub` key between the safety keys and `in_window`, `PIECE_RUB_SEMITONE_CLASSES` stated once; Chaz's F, measured on scratch copies before the build).

**Already on master, inherited (struck from the build list):**
- #0381 RootPin, wired as a planner pin with HEAD's per-family onset rule (`planner/root_pin.py`, stamped in
  `formal_planner._finalize_plan`; master 2026-09-21, under the operator's own ruling). The families read the pin
  (`owes_root`).
- D011's root key: `RootPinRule.voice = layout.bass`, compared with `roles.walk_voice`. *(Since the parts core's
  K6: `Formation.foundation()`, S38.)*
- `plan_root_pins` AS BUILT stays unwired (test callers only). Wiring it would pin every slot onset, undo the B3
  refit (f) and trip the note-identity stop. Keeping or deleting it is the operator's call, not S1.0 work.
  *(DELETED at the parts core's K6 under the operator's "address or delete" ruling of 2026-09-28; the `RootPin`
  type stays; `nvoice_parts.md` S10.6 item 65.)*
- No second minor refusal: `metre_palette` already refuses.

**The commit sequence** (each note-identical by construction, each confirmed by its own Q1 read; the build plan
`serenda-wt\nvoice-s1\output\s1_0_build_plan.md` holds each commit's scope, identity argument and tests):

| C | what | Q1 set | predicted non-note deltas |
|---|---|---|---|
| C1 | one span-render loop for both spun-path Forms (`realizer/span_render_loop.py`); the device_schedule stamp chain extracted (`device_schedule_stamps.py`); prelude_arch keeps its own two stamps | P + A | none |
| C2 | `span_roles` keyed on named ranks (`FIGURATION_LEAD_RANK`, RQ10) | P + A | none |
| C3 | the OwnerSchedule (`common/domain_span_texture.py`) and its laws (`planner/device_schedule_owner.py`: `period_pair`, `even_split`); P drawn on `SEED_AXIS_OWNER_PERIOD_SALT` = 739 from a one-point population; `realise_device(owners)`; `FormalPlan.owner_schedule` | P + A | none |
| C4 | TexturePresets `runner_companions_2v`, `leaping_bass_2v`, `arch_2v`; the `texture:` genre key; `brief_resolver_texture.py`; `ResolvedBrief.texture` | P + A + I + X | every genre's `.brief` gains a `texture:` line (`''`, or the preset for the three). Nothing else in a Q1 compose: the header's `brief` stamp (`brief_hash` hashes the whole brief, so it changes in every genre) is written only into a PDF compose's annotation, which Q1 (`--no-pdf`) does not produce |
| C5 | SpanTexture and the FigurationSpec field changes; `plan_texture` (no reader) | P + A (+C) | P's `.trace` gains one TEXTURE tree node holding one line per owner turn (tree mode drops `trace_decision` lines); A's flat trace one `L2p Texture` line per turn; C unchanged |
| C6 | `holder_by_bar` (the planner computes, the render reads and asserts `phrase_index`); `FigurationSpec.companion` retired (RQ7); the silenced bass-rhythm detector wired (RQ16) | P + A | log-only "realizer span stall" warnings on non-drone pedal spans, if any |
| C7 | `dropped_after_render` | P + prelude 14, 19, 22 | none *(missed: the four solo plans' `.trace` each restate one turn line's principal, `peer` -> `dropped_after_render`; notes byte-identical)* |
| C8 | the frame drawn in `formal_planner`, `FormalPlan.register_frame` | P + I + canon_third_accompanied 1 + the invention 1000-1024 refusal census | none; the same four refusals with identical messages |
| C9 | the rank-row frame; the two artefacts re-keyed by hand (RQ14) | P + I | none |
| C10 | the shared seat function (`register/support_seat.py`); `bar_windows` to `register/` (RQ11) | P + A | none |
| C11 | DPSpan hooks (inert) and the empty-span L030 assert (RQ12) | I + prelude 1, 3 | none |
| C12 | RegisterScript (bar, w) | P + I | none; R2 identical |
| C13 | per-(pair, bar, w) `line_line` rows at bound 8; no `principal_runner` rows (RQ13) | I + P | none; ladder lines identical |
| C14 | the lane door (`planner/register_lanes.py`, `WindowLane`, RQ15) | P + A | none |
| C15 | line-source rows (`cadence/cadence_line_sources.py`, `data/cadences/line_sources.yaml`) | full | none |
| C16 | `RetrievedFinal.line_source` | full | none |
| C17 | the close mean formula and the handover gate over every layout voice | P + I + X | none |
| C18 | the checker's runner seat (RQ5) | P + A | only `bar_shape_repeat` warnings, each in a bar whose runner differs from HEAD's highest-mean lead or in a run touching a runner change |
| C19 | voice names from the layout (RQ6) | full | sinfonia and canon_third_accompanied: voice 1 'bass' -> 'alto' and voice 2 'voice 2' -> 'bass' in fault detail, console, `.trace` fault lines and the header gloss. Nothing at N=2 |
| C20 | planned staff homes (`output/staff_home_planned.py`, RQ3) | P (+A) | `.ly`/`.mxl` staff home and `\voiceOne/Two` only for voices whose realised median crosses middle C against the planned home, counted from the BEFORE `.note` first |

**Moved to S2 (RQ9):** the TextureGrammar loader and the `texture_grammar_2v` promotion. No N=2 reader exists,
prel2fig holds 15 members against a floor of 16, and no `floor_exception` has been ruled.

**M008 sequencing** (measured at `00dd0d069`): C1 lands before C3 and C5 (prelude_arch was 79, device_schedule_model
78); `register_driver_step` (80/80): C8 nets 0, C14 frees about 17, C17 nets 0; `cadence_retrieval` (80/80): C15
nets at most 0. `brief_resolver` (99), `piece_checker` and `formal_planner` predate the 2026-06-29 cutoff and are
grandfathered, so the keyword-only wiring proposed for them is a style choice, not a law.

**The instrument (Q1(c), per commit):** on the commit's base in `serenda-wt\nvoice-s1`, compose the commit's
confirming set (BEFORE); apply the change; compose again (AFTER). Both sides: one base, one subject library,
`--no-pdf --mechanical`. Every file is compared: each `.note` must be byte-identical, and `.brief`, `.trace`, `.ly`,
`.mxl` (member by member), `.mid`, `.artefacts` and the per-seed error/warning summary must match the commit's stated
deltas and nothing else. Calibrated 2026-09-23: two BEFORE runs at `00dd0d069` agree on all 114 files of P + A. The
outputs are deleted after reading; nothing is committed and nothing becomes a test. Chaining (RQ17): commit k's AFTER
serves as commit k+1's BEFORE only when the composed tree equals the committed tree.

**Confirming sets.** P = prelude 1-5, 8, 9, 15, 23 (the S1 seed set; 9 is the D.solo seed) + praeludium 1, 2.
A = prelude_arch 1004, 1007, 1000, 1021. I = invention C/1000, Eb/1084, Am/1003 (the #0406 repro, recorded in §5.5 as
error-clean; #0472 and #0406 are closed; Eb/1084 carries 1 error at the base, the record). X = sinfonia C/1000,
canon_third_accompanied 1, duetto G/1000; canon_third_accompanied 1 REFUSES at engraving at the base (three natives on
staff 1, the designed rung-4 refusal of notation_output.md, §5 R18), so its `.note`, `.brief` and `.trace` are compared
and the refusal must recur verbatim. "Full" is P
+ A + I + X. Optional control C = cello_prelude 1, a FigurationSpec type consumer (C5 only). bourree is SHELVED
(`constants_taxonomy`, `vector_resolver.assert_not_shelved`) and is not composed.

**Gates per commit (RQ1, RQ18):** a zero-note Q1 read, the stated deltas only, the commit's targeted tests,
`validate.py`, and M008 measured directly on every touched module. No Bob on a byte-identical `.note`: there is
nothing new to hear. One Chaz pass over the whole stack at C20.

**Tests** (targeted, at each commit's gate; each commit's own list is in the build plan):
- The one-point clock population returns P=2 for any draw; the owner maps are hand-worked (the `period_pair` law
  reproduces HEAD's `_swap_roles` + `_migrate`, and prelude_arch's phases come from `even_split`); census check (c)
  covers every bar and every cause.
- The planner's `holder_by_bar` equals the render's per-ordinal picks.
- The derived w=1 seat equals `_support_octave`'s choice for that window.
- The 2-rank frame draw consumes `SEED_REG_*` + stride x rank and the Q1 contracted-axis sources.
- line_line rows at bound 8 report exactly the bars where the target gap < 8.
- Brute-force DP property test with hooks None, and with hooks (tacet gaps, a tie row, an exchange).
- Structural call-order tests of the moved chains (C1: both Forms reach the shared loop; the stamp order and the
  `content_rng` consumers).
- Reject fixtures: the TexturePreset loader on a missing key, an extra key, and a population under the floor without
  `floor_exception`; a spun-path brief without `texture:`; a preset contract mismatch.
- `tests/close_coverage_guarantee_test.py` (every genre x affect x mode) at the gates of C15-C17.

**Not in S1.0** (N=2 never executes them): Exclusion and re-request, the secondaries' producers, claim allocation
among companions, the inner-seat Instrument, interior checker keys, `hand_span`, and #0466.

**Prediction (the stack):** E010 counts as before; no note differs anywhere; `metre_palette` returns identical
palettes for every genre x affect x mode x voice count; the non-note deltas are exactly the per-commit column above.

**Hard stops:** any `.note` byte difference; any E010 change; a seed that refused before and composes now, or the
reverse, or a re-worded refusal; any delta not in the commit's column; M008 over the cap on a non-grandfathered
module; a Q1 read across two bases or two subject libraries.

**P4 does not gate S1.0.** S1.0 moves no note, so the P4 referent binds from S1.3 on (§5.5).

#### S1.1a prelude_arch onto the register plan

- **Build.** First, the dark reporter: prelude_arch's legacy seats and its DP seats for the same plan, listed per bar. Then `register_slice: preludes`; DP, gate and lanes for its spans; delete spun_seat.py:165-166 and the peer's window-None branch.
- **Prediction.** prelude, toccata and invention unchanged. prelude_arch changes exactly at the reporter's bars: the census (vi) octave moves, DP continuity around 52 and 76, the peer's scripted-window rank. Refusals as the reporter counts.
- **Measured (the dark reporter, 2026-09-24; `tools/research/nvoice_s1_1a_reporter.py`, staged `data/mined/nvoice/s1_1a_arch/` at `1a164c810`), and the prediction it replaces.** Over the census population (prelude_arch seeds 1000-1024): no seed refuses; the figure, the pedal spans, the close and E010 are unchanged on every seed; only the walk voice moves, 5-32% of a piece's notes (the peer's lane rank acts on every HEAD/SPIN bar, and a changed note carries into the next bar). The first run falsified the prediction on 15 of 25 seeds -- the ladder fired and its rung 1 (every bar's top candidate dropped, kept in the returned script) moved the walks DOWN -- for two causes: (1) a bookkeeping re-entry at the GATHER (a bass-led last SPIN turn into the soprano-led pedal: the script seats only the walk voice, so the runner read as tacet, and the entry events came only from the spun->spun seam gesture) -- fixed at its root in S1.0 C28 (`1a164c810`: an entry at every carrier change between adjacent spans; inert on every shipped genre and on the census); (2) `apex_supremacy` on the walk (in a bass-led turn voice 0 is the walk near 76, and its lane's top can pass the frame's summit for voice 0) -- PRELUDE'S OWN RULE, which fires rung 1 on 7 of 24 census prelude plans, seed 1 among them (approved at P4), and which the one path keeps (§5 "one path keeps one rule: prelude's"). **After C28:** 15 seeds take the designed octave-up (`octave_to_home`, 3-10 bars each); 10 seeds (1003, 1007, 1012, 1013, 1014, 1017, 1019, 1020, 1021, 1022) clear the apex at rung 1 and their walks drop instead (14-19 bars). The audition seeds: 1000 and 1004 take the octave-up; 1007 and 1021 take rung 1. Bob (blind) passed 1000 and 1004 and refused 1007 and 1021 -- exactly the rung-1 seeds -- and Chaz traced it to rung 1's global trim (M1: every bar's top seat dropped for one bar's apex breach) and the peer's lane rank (M2). **After S1.0 C29** (`2d07bc979`: the walk's apex refused where its seat is chosen; re-staged at `f60695cfc`), the prediction this stage is built against: no seed fires the ladder; 23 of 25 take the designed octave-up (`octave_to_home`, 2-10 bars each), 1007 and 1020 move by continuity alone; the walk changes 4.9-31.4% of a piece's notes (1007: 59 notes, 11%; 1021: 146, 16%); figure, pedal, close and E010 unchanged on every seed; no refusal. M2 is untouched by C29 and is what the audition now reads. **Bob's second read (blind, commit S on C29, with a control of the legacy pieces under the same prompt):** all eight refused, and S made the struck-semitone class WORSE on two seeds -- 1000 20 -> 26 rubs, 1021 29 -> 42 -- even on 1007, better on 1004. Chaz attributed every added rub to the lane (0 to the seat move): `in_window` now ranks on prelude_arch, over `persist`, `step` and (on a weak onset) consonance, and the lane is 7 semitones wide, so the walk churns against the figure's stepping inner strand; and no key read a figure note struck UNDER a held walk note. The pre-registered (c1) cures neither and breaks prelude 15's approved in-lane walk (bars 12-15). The fix is S1.0 C30 (the rub key), built first as its own commit with its own gate; commit S lands on top of it. **After C30** (`1c2e06b34`; the reporter re-staged on it): the seat outcome is C29's unchanged -- no ladder, 23 of 25 octave-up, 1007 and 1020 continuity only, no refusal, figure/pedal/close/E010 unchanged -- and the walk changes 4.6-31.2% of a piece's notes (audition: 1000 61 notes, 10.5%; 1004 14, 6.2%; 1007 60, 11.3%; 1021 153, 16.4%). **Bob's third read (blind, S on C30, the legacy pieces on C30 as the same-prompt control):** all eight refused on both sides for the baseline's faults (one cell looped, no modulation, the swap-bar joins); S no longer adds rubs (struck/held 0/9 -> 0/8 mechanically; Bob 1000 0 -> 0, 1004 4 -> 4, 1007 2 -> 2, 1021 3 -> 2, and 1021's 64 struck harsh verticals gone), parallels about even (1004 fewer; 1021 counted 7 -> 12 on the pulse by a different reader's method). Released under delegation: S is neutral to slightly better, and its purpose -- one register path, the legacy seat deleted -- is structural.
- **As built (commit S).** `data/genres/prelude_arch.yaml` declares `register_slice: preludes` -- prelude's slice, so the one path keeps prelude's register rule. Nothing else in the plan changes: its spans already carry every stamp the register step reads, so the frame is drawn in `formal_planner.plan`, the DP seats the walk voice, the gate and the ladder are prelude's, and `register_lanes` stamps the lanes. Deleted, each with a must-reject for what it used to accept: the plan-less seat branch (`register.support_seat.support_target` asserts the gait variant and its lane door, naming the fix), `spun_dialogue._NO_LANES` (the lanes required; `_walk_lanes` and the moving peer assert them per span and per chord window), `spun_peer`'s window-None rank (`window` required at both sites), and `output.staff_home_planned`'s frameless rank-order branch (RQ3; a texture preset whose plan carries no frame is refused) -- §4.7 and the C20 note carry the detail. A data test (`brief_resolver_texture_test`) holds every genre on a spun-path Form to a declared `register_slice:`, with a must-reject genre copy. M008: support_seat 30 -> 29, spun_dialogue 31, spun_peer 76 (75 before C30), staff_home_planned 17 -> 14. The census tools: (vi) is unchanged by construction (its legacy column aimed explicitly since commit R); (i)'s legacy reference row is empty on HEAD -- a lane-less spun span is refused by the seat before a row is written -- its shape kept so a re-staged census diffs against the staged one; the dark reporter (`tools/nvoice_s1_1a_*`) refuses at its own preconditions ("S1.1a has landed"), a pre-S1.1a instrument reproduced at its provenance commit.
- **Gate.** E010 zero, Bob -> Chaz, then the new prelude_arch pieces delivered ALONE -- the operator ruled on 2026-09-19, after Q2's 2026-09-17 (4a), that he never wants an A/B: he judges the new piece on its own merits. Bob is the gate (CLAUDE.md); the operator vetoes asynchronously.

#### S1.1b Companion semantics split from `elaborate`

- **Build.** The seam carry, raised-pc exclusion and quality bias read no Form flag; `elaborate` keeps runner elaboration only.
- **Prediction.** prelude and toccata unchanged (already elaborate). prelude_arch: span-seam veto changes and the quality want on the census's vii° bars; the list comes from the Q1(c) read.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude_arch A/B if the list is non-empty.
- **As built and measured (2026-09-24).** `spun_gesture` threads the seam carry and passes the raised pcs and the quality tones on every spun span; `spun_carry.next_spun_carry` carries every spun span's close (a span with no spun cell still carries nothing); `elaborate` gates the relief bars, the snap and the weave only. Must-reject: `tests/spun_carry_companion_test.py`. *(Since S1.5b R0 the rule is `seam_carry.span_close` read through `spun_prior`, and both must-rejects live in `tests/seam_carry_test.py`.)* **The prediction was wrong, and the change is byte-INERT:** Q1 (P + A + I + X + C) 180 of 180 files identical, and all 25 census prelude_arch seeds composed both sides byte-identical. Two measured reasons. (1) The arch's second voice is the dialogue's MOVING PEER, and `spun_dialogue` reads no seam carry (`prev_fig` unread: every live finding-0177 parallel sat in a held-support span), so the carry reaches no arch note -- the design assumed the peer read it. (2) The quality want is empty on 129 of the census's 132 vii° SPIN bars, because the figure sounds the diminished fifth itself; on the other three (1019 bars 16, 21, 26, where the unsnapped figure plays C D E G A over the planned E G B♭ and the checker already warns `chord_not_stated` on both sides) the wanted B♭ loses to the higher keys -- it would rub the figure's A. So S1.1b unifies the rule with nothing to hear; no audition. The unsnapped arch figure on a vii° bar (`chord_not_stated`) is the arch's own baseline, the snap being runner elaboration. *(Since the parts core's M1h (2026-10-01) the held support takes the quality want too -- the one held voice this unification had not reached (its want had stayed empty, `figure_memory.md` S9 item 7) -- and it is inert on Q1 for S1.1b's reason (2): no Q1 held-support window wants a tone its figure does not already sound (`figure_memory.md` S8.6).)*

#### S1.2 WITHDRAWN (revision 4)

The principal keeps bar-grain seats with the derived half (§4.5). No N=2 change.

#### S1.3 Plan-hard seat clearance

- **Build.**
  - First, the dark reporter: the old and new principal solve per plan; every window whose seat differs; every window with an empty admissible set.
  - Then: principal candidates = the render seat set *(rejected on measurement, below: HEAD's set + A1)*; A1 rows on w=0 and w=1; `_support_octave` returns and asserts the lane seat; the relaxation is deleted after its parity test; the empty-admissible L030 assert, landed with the S1.0 hooks (RQ12), now judges the render seat set.
- **Prediction.** The reporter's window list and refusal list, equal to census (i) on HEAD-reachable windows. invention unchanged.
- **Measured (the dark reporter, 2026-09-24; `tools/research/nvoice_s1_3_reporter.py`, staged `data/mined/nvoice/s1_3_seat/` at `0b3bb9343`), and the decision it forced.** Over the census population (82 plans, 1,656 spun windows) four solves per plan: HEAD; S13 = HEAD's own walk candidates + C29's apex hook + A1; and, as diagnostics, the render's compass set with the apex hook (SET) and with apex + A1 (SET13). **The render seat set is REJECTED as the principal's candidates** (decision under delegation, /goal 2026-09-23): SET moves 103 lanes and 98 sounding seats on 26 plans, 11 of them P4-approved (prelude 2, 3, 4, 5, 8, 15, 23; toccata 2, 3, 5; prelude_arch 1007), with no clearance reason -- HEAD's reach set often holds one seat, onto which the home is clamped at zero cost; widened, continuity lifts the soprano-led walk an octave to new edge seats (58-60) -- which breaks S5 (C), "the migration changes mechanism only". Its one purpose, that "a window's clearance is infeasible in the plan exactly when the render would relax", is measured moot: `head_set_a1_empty` = 0 (HEAD's set never lacks an A1-clearing seat where the render set has one). **S13, the build's prediction:** 14 lanes move -- 8 `a1_source` (exactly census (i)'s w=0 re-octaves: prelude 10 b2; prelude 24 b16, b22; praeludium 7 b10; praeludium 8 b2, b4, b31, b33; the S13 seat 45 = its `head_seat`, the sounding seat unchanged, `lane_only`), 4 `continuity`, 2 `derived` -- and 6 sounding seats (prelude 24 b16 w1, b17 w0/w1; praeludium 8 b1, b32, b34, each an octave down to follow the new seat); on 4 plans (prelude 10, 24; praeludium 7, 8), none approved; 0 refusals; 0 ladder entries; the body floor lower on 3 (prelude 10 45 -> 42, prelude 24 42 -> 40, praeludium 8 42 -> 39), so their closes may re-walk (`refloor_final`); invention untouched (no spun window). The parity tests the relaxation's deletion waits on hold at every window, w>=1 included: `fig_parity` 0 failures, the render's pick = the lane 0 failures.
- **Physical support at a narrow compass edge (Composer matrix).** The nominal excursion's root seats still
  rank first across the complete run of spun support opening windows. The planner considers the physical
  support roots admitted by the same root-seat rule it already uses for later windows. Both tiers preserve the
  runner clearance, apex and physical window. Co-runs keep their complete excursion reservation.
- **B1 as built (2026-09-24): the plan.** `figuration_bars` composes `planner.register_principal_clearance`'s A1 hook after C29's apex hook on every bar of a spun span; a pedal span keeps the apex row alone, and the candidates stay HEAD's. The reporter's landed check is now structural (the span builder binds the hook), so it refuses at HEAD and is reproduced at `0b3bb9343`. Q1: P, A, I, X and C byte-identical; notes move on exactly the reporter's plans -- prelude 10 (bar 2's peer, and its close, bars 21-22, re-walked on the lowered body floor: two new contrary `beat_octaves` warnings, 0 errors), prelude 24 (bars 16-17, and bar 18 as the next bar) and praeludium 8 (bars 1-2 and 32-35); praeludium 7 moves its trace only. Under a BASS-led figure A1 admits the high seats and the apex the low ones, so a walk bar's admissible set is a band, not downward-closed: the C29 note in §4.5 no longer holds there, and a ladder rung that trims a hooked span may empty it -- the refusal is then that rung's (the C11 note's question, answered by the plan's default; the reporter measured 0 ladder entries).
- **Gate.** E010 zero, Bob -> Chaz, then an A/B per genre with a non-empty list (seeds 8/15/23 as they compose on master included for prelude).
- **B1b as built (2026-09-24): the ledger rows**, predicted inert and measured byte-identical to B1 (§4.5 Ledger).
- **B2 as built (2026-09-24): the render seats on the lane; the relaxation deleted**, predicted and measured byte-identical to B1b (§4.7 "Seat and clearance at render").
- **D (2026-09-24): census (i) re-staged** (`data/mined/nvoice/plan_census_2v/seat_clearance.yaml`), as predicted: re-octaves 10 -> 2 of 1,656 spun windows, the two left being prelude 24 bars 10 and 11 at w=1 -- the census's first-window comparator, not a render re-octave (the derived lanes are the render's seats); relaxations 0; every other census artefact unchanged. **Gate:** E010 zero on every moved piece; Bob, blind and on the same prompt, passed all three moved pieces (prelude 10, prelude 24, praeludium 8) where the before-control passed one of three, with no new fault class; the moved pieces are delivered alone (no A/B, ruled 2026-09-19). No hard stop fired: no refusal, no `parallel_perfect` or `exposed_second` introduced, no approved seed moved.
- **Hard stops:**
  - any refusal outside the reporter's list;
  - any `parallel_perfect` or `exposed_second` introduced (the S13.8 2b signal);
  - a refusal on a seed the P4 baseline approved (goes to the operator).

#### S1.4 D.solo non-runners tacet

- **Build.** The reporter (DP with and without solo nodes); then no DPSpan and no render for non-runners in solo spans; `dropped_after_render` flipped to T; the T-iff-None assertion; re-entry events; the S4.4 hard rule "a T seat is never the next runner", stated nowhere in code before S1.4 *(built at B2, then withdrawn by the operator, 2026-09-24: §4.4 Presence)*.
- **Prediction.** The reporter's neighbour windows; the solo figure note-identical. *(Restated on measurement, below: under the `motion_preludes` grammar a D.solo is the chain's TAIL -- it admits only {D.close, END} -- so the windows that can move are the whole WALK RUN before each block (the last run of chain spans coupled to the block's T voice), not a thread through the solo; the close can move only where the body floor changes and the final's line-source row floor-walks. The `preludes` table admits spans after a solo, but no shipped Form walks it; there the re-entry event and the next-runner rule go live.)*
- **Measured (the dark reporter, 2026-09-24; `tools/research/nvoice_s1_4_reporter.py`, staged `data/mined/nvoice/s1_4_solo/` at `e43b5cbee`).** Over the census population (82 plans: 78 solved, the 4 invention refusals of census (ii)), three solves per plan: HEAD; S14 = HEAD with each T walk bar's span replaced by production's voiceless `tacet_nodes`; GAPLESS = those spans deleted (diagnostic). T seats on 4 plans (prelude 9, 14, 19, 22), 8 windows, all w=0 and spun; walk runs b16-18, b15-23, b15-27, b14-22. HEAD presence faults 8 (one per T walk bar), S14 0, GAPLESS 0; S14 = GAPLESS on 78/78. **Moves: 8 in the blocks (the voided T windows themselves), 0 in the walk runs, 0 outside them; no body floor changes** (9: 44, 14: 45, 19: 40, 22: 40), so no close can move. No refusal, no ladder entry, no `reentry` row, no tacet-to-sounding boundary, no P4-approved plan touched; both cross-checks (census (iii) blocks and seats, census (i) T windows) match. **Prediction for B3: no note moves;** only the solo bars' R2 trace lines become TACET.
- **Gate.** E010 zero, Bob -> Chaz, then the moved pieces delivered ALONE (ruled 2026-09-19: never an A/B); a stage that moves no note has no listen and is logged (the S1.1b precedent).
- **B1 as built (2026-09-24): the tacet seat is not rendered; `dropped_after_render` retired** (§4.3 SpanTexture "As built at S1.4 (B1)", §4.7 Solo). A D.solo's non-runner is seated `(T, rest)`; the type refuses T without `rest`, `rest` without T, and a T principal that is not a D.solo's, is a pedal span's, or sits beside a sounding non-runner (the S4.4 hard rule, at every N, each half on its own message). `SpanTexture.runner_alone` (the principal T) is the one test of a solo span. `realize_spun_delegate` renders a span that is `runner_alone` as its runner alone (`render_spun_span(second_voice=None)`: `figure_seat`, no lane read, no second voice built) and refuses a T `spun_parallel` span; `render_spans` asserts no rendered note lies in a T voice instead of dropping it. In passing, `render_spun_span` became keyword-only and the five families' positional calls were rewritten by keyword (L020, byte-inert), `transform_block_cell`'s `block_drops_a_voice` became `block_rests_a_voice`, and the develop-trajectory assert moved from `pair_seats_at` into `figure_seat`, its subject. The move is not inert on every caller: `figure_seat` is also the plan's (`register_principal_clearance.runner_roots`, the A1 runner roots, run for every spun span by `register_script_costs_spans.figuration_bars`), so a develop span with no trajectory is now refused at the register plan as well as at the render -- where the A1 row had judged it against the plain target. Production stamps every trajectory in `build_spans` before the register plan, so no plan moves; `register_ladder_test`'s develop span carried none and now stamps it as production does (`stamp_figure_register`), each rung check still firing its rung. **Measured (Q1, the confirming compose against R):** exactly as predicted -- `.note` byte-identical on P, A, I, X, C and S (the raw figure is `figure_seat`, `pair_seats`' figure half; v1 was already dropped; the carry was already taken from the runner-only notes; and the spelling argued inert on the four major-key V/V -> V blocks holds on them), `.brief` identical everywhere, and `.trace` identical except exactly one line on prelude 9 (P) and 14, 19, 22 (S): the solo turn's TEXTURE line, `| v1 dropped_after_render principal` -> `| v1 rest principal` (200 files identical, 4 `.trace` lines moved). Moved notes: 0; no listen.
- **B2 as built (2026-09-24): a tacet seat is never the next runner, and a voice re-entering after its tacet enters by an event** (§4.4 Presence and §4.5 "Script and presence" and Events, "As built at S1.4 (B2)"). `planner.texture_plan.plan_texture` states the S4.4 hard rule once: a span whose runner the adjacent span before seats T is refused by its bars, naming the owner schedule as the fix. `planner.register_events` gains row A7 (register_authority_specs.md §4.3): per voice an adjacent span sounds that the span before seats T, one `entry` at the boundary carrying that seat's material, reading both spans' planned textures and refusing a span with an adjacent predecessor and none (L021); only a SOUNDING seat re-enters (a voice seated T again rests on); the next-runner rule keeps the runner out of it, so it never doubles the carrier-change entry, and `_reentry` stays bar-keyed. It is public, `tacet_reentries`, because the S1.4 dark reporter's tacet-to-sounding boundaries (`tools/research/nvoice_s1_4_plan.tacet_to_sounding`), written at R before any production statement existed, now read it instead of restating it (A007). Test fixtures that meet another span now carry the planned texture through one builder, `common.testing.dto_builders.a_textured` (which `tools/research/plan_census_solo_test.py`'s private copy became); `texture_plan_test`'s bass-solo fixture, whose soprano pedal took the figure from the resting v0, now hands on to a bass-led pedal, and the old shape is its must-reject. **Q1, predicted and measured (the confirming compose against B1):** every file byte-identical on every set, `.trace` included (204 of 204) -- no plan has an adjacent T -> sounding boundary (a D.solo is the chain's tail under `motion_preludes`), so R1's `events` count cannot change and the next-runner assert fires on no plan. Moved notes: 0.
- **B2's next-runner rule WITHDRAWN (2026-09-24, operator ruling, landed with B3).** B3's review found it refusing `tests/device_schedule_plan_tree_test.py`'s plan -- prelude 1000 in C on the `preludes` grammar, whose owner schedule hands the figure at bar 37 to the voice its solo rested. B2's confirming compose had passed because no confirming set or census plan walks that grammar. The assert is removed from `plan_texture`; the re-entry event now excludes the runner explicitly (a runner back from a tacet enters as the carrier change, once -- must-reject `register_events_test`); the rule is owed to the owner schedule at S2 (§4.4 Presence). No note moves: the refusal fired on no shipped plan.
- **B3 as built (2026-09-24): the tacet seat is not scripted; presence asserted** (§4.3 DPSpan and §4.5 "Script and presence", "As built at S1.4 (B3)"). `register_script_costs_spans.figuration_bars` reads the walk as the span's texture principal (asserted equal to the rank roles' walk voice, L021) and returns a span whose principal the texture seats T as production's voiceless `tacet_nodes` -- the node the dark reporter measured -- before `runner_roots`, so no apex or A1 hook is built there; the T decision is the texture's own one test of a solo span (`SpanTexture.runner_alone`), never the owner cause's (A007). `register_driver_step.run_register_plan` asserts presence (`register_presence.assert_presence`) right after the solve; `solo_tacet_test` holds that refusal by behaviour on a real solo plan (a must-reject with `runner_alone` read False), beside `register_wiring_test`'s read of the call site. The ladder's rung 2 skips a voiceless node, the one reader of `voices[0]`. The census tools follow the tool change and the R2 design edit (§10 S0 R2, the registration's R2 comment; token unchanged): `plan_census_seats` skips a T span (a tacet walk has no window) and drops its per-row `solo` flag and both pools' `solo` blocks; `plan_census_solo` reads a block's resting voice off the covering spans' `tacet_voices` (one voice, asserted), asserts the covering spans' lane door present and no lane on a T bar in it, and drops `seats_inside`. The S1.4 dark reporter now refuses by its structural precondition ("S1.4 has landed"), a pre-S1.4 instrument reproduced at its provenance commit; its census (i) cross-check pools the staged rows flagged `solo` through `plan_census_seats.pooled`, since the pool's `solo` block that used to count them is gone. **Q1, predicted (sharpened by the staged measurement: 0 walk-run moves, 0 outside, no body-floor change) and MEASURED against B2 (200 files identical; only the solo bars' R2 lines moved, `v1=(...)` -> `v1=TACET`, on prelude 9 b19-20, 14 b24-25, 19 b28-29, 22 b23-24; moved notes 0, so no listen, the S1.1b precedent):** every `.note` byte-identical on every set and `.brief` identical; `.trace` changes only on prelude 9 (P) and 14, 19, 22 (S), and only in the solo bars' R2 lines (the walk voice TACET there); no SCORES/FAULTS change, since no note moves.
- **D (2026-09-24): census (i) and (iii) re-staged on the tacet seat** (`data/mined/nvoice/plan_census_2v/`), exactly as predicted: `seat_clearance.yaml` windows 1656 -> 1648 and kept 1654 -> 1646 (prelude 9, 14, 19, 22 lose their 2 solo windows each; re-octave 2, relaxed 0, share .001), every row's `solo` flag and both pools' `solo` blocks dropped, self-checks applied 1478 -> 1470; `predictions.yaml` windows 1648; `solo.yaml` loses `seats_inside` (blocks, `dropped_voice`, re-entry reasons unchanged); the registration's new sha256 stamped. Every other census artefact byte-identical. The S1.4 reporter is not re-staged: it is reproduced at its provenance commit. **S1.4 is complete and moved no note.**

#### S1.5a Spun CompanionState (position only, within a seat class)

- *(DELETED, not archived, at the parts core's M1 (`figure_memory.md` §6, C9; item 179's inert-thread lesson). The
  companion thread is replaced by the line plan: each part's seam context is its own previous PLANNED notes, keyed by
  part (`figure_memory.md` S4.2), so B is never built. Deleted with it: `realizer/companion_state.py`
  (`companion_after`, `companion_seed`, `companion_label`), the `thread_companions` gate on both models and the loop,
  `SpunSpanRender` and the `seed` threading through `realize_span`, the reporter `tools/nvoice_s1_5a_{render,rows,
  reporter}.py` with its tests, and the staged `data/mined/nvoice/s1_5a_companion/`. The numbers below stand at their
  pin, `aaffec60b`, and git keeps the files ("either we address or delete", 2026-09-28). The leaping bass's
  `seat_choice` question was answered by the 2026-09-28 ruling item 1 (§9: a played note never chooses a seat), and
  the planned line keeps it closed (`figure_memory.md` A.2 item 5).)*

- *(Since S1.4, 2026-09-24: a D.solo span's principal is T -- not rendered, not scripted -- so it has no first principal note; census (vii)'s S1.5a candidates at the four solo span starts (prelude 9, 14, 19, 22) are excluded, and S1.5a threads no position into or out of a T span. The candidate definition itself is unchanged.)*

- **Build** (the S1.5a build plan, 2026-09-25; four commits).
  - **R0**, the exact MIDI-to-position inverse stated once: `theory.harmony_scale.diatonic_pos_of_midi` (None for a pitch that is no degree, L025), `solo_line_pitch.to_pos` its asserting reader. Byte-inert.
  - **R**, the companion thread stated once and inert, plus S1.5a's dark reporter. `realizer/companion_state.py` states the close (`companion_after`: one per sounding seat, its class off the planned texture), the seed (`companion_seed`: NONE, or the adjacent spun span's close of the same class re-expressed exactly in the new key -- `register.skeleton.key_midi_pos` -- declined as `not_degree` or `out_of_lane` of the principal's first planned lane, else SEEDED) and its one trace label (`companion_label`: the flat `L2c companion` line, the tree's realise leaf). `render_spun_span` takes a required `seed_pos` and returns `SpunSpanRender` (the notes and each sounding voice's last natural pitch); `realize_span` takes a required seed and returns the state; `render_spans` threads it behind a required `thread_companions` gate, which both spun-path models pass False (so every seed is NONE and nothing prints) and which B deletes. Folded in passing, byte-inert: the carrier comparison `handover_bars` and `register_events._carrier_changes` both read (`span_frame.carrier_changes`), the output stem (`driver_pipeline.output_stem`, which the publisher's staging now reads too), and the note-cell arithmetic the reporters repeat (`tools/research/nvoice_cells.py`). The reporter (`tools/nvoice_s1_5a_{render,rows,reporter}.py`) composes each spun-path plan of the S0 census population twice in process, A unthreaded and B threaded, re-renders each body through the loop, and lists per span the seed, the incoming carry, the moved notes and the swap joins, per decided start its lane, pinned-root and lean columns, per plan the fault instances and the `.trace` delta per line prefix (R3 among them), and R-data's stops; the starts where B decides anything but NONE must equal census (vii) less the solo starts (a set equality). Two checks are the instrument's own and are asserted, aborting the run before anything is staged: the body equality (stop 3: each loop render is the compose's body) and the plan identity (A and B are one plan, the thread acting at render only -- so the planned body floor of stop 9 is equal by construction, and stop 9 reads a move in the close or a pedal span). *Decision under delegation (D4/D5):* a seeded start where B LEANS is exempt from stop 7's octave half -- the suspension owns the window's pinned onset when it fires (`spin_bar_suspension`), re-striking the seed, which the lane admitted, so the root is not stated there by design; stop 6 judges that lean, and stop 7's lane half still applies. Beside its table it stages, per confirming-compose folder, the `nvoice_note_delta` listed set and the predicted per-cell changed counts.
  - **R-data**, the reporter's measurement staged (`data/mined/nvoice/s1_5a_companion/`), with the stops it fires.
  - **B**, the thread wired and the gate deleted -- the one audible commit, only if R-data fires no stop.

- **Prediction.** The first principal notes at spun span starts inside a tenure (census (vii)); toccata first strikes inside a tenure. Every V/V suspension-span start inside a tenure is listed as "a new downbeat suspension may sound here".
- **Gate.** E010 zero, Bob -> Chaz, then the moved pieces delivered ALONE (ruled 2026-09-19: never an A/B).
- **Hard stop:** any change at a swap bar (S13.8's swap register event must be untouched).
- **Measured (the dark reporter, 2026-09-25; `tools/nvoice_s1_5a_reporter.py`, staged `data/mined/nvoice/s1_5a_companion/` at `aaffec60b`).** Over the 57 spun-path census plans (prelude 1-24, praeludium 1-8, prelude_arch 1000-1024), each composed in process unthreaded (A = master) and threaded (B), no refusal: the 234 candidate starts (census (vii) less the four solo starts; the set cross-check matches) decide **81 seeded, 147 `out_of_lane`, 6 `not_degree`** -- the lane admission (§4.7 as written) declines most closes. **The audible effect is small:** 13 of 57 plans move, 2-11 notes each (prelude 3, 4, 7, 8, 11, 24; praeludium 1, 2, 4-8; no prelude_arch), 0.25-2.97% of a piece's notes; 6 of them P4-approved (prelude 3, 4, 8; toccata 2, 4, 5). Leans: 3 in A, 6 in B, every new lean's preparation consonant, a chord tone and the same pitch; no new fault instance, no close or pedal move, no determinism break. **Two stops fired:**
  - **swap_join** on prelude 11 (b5), praeludium 4 (b10) and 7 (b15): every move is on the HAND-OVER bar -- the outgoing tenure's own threaded line reaching its last bar -- and none on an entry bar. **Ruled under delegation (2026-09-25, operator away, /goal): accepted.** The stop's own reason is S13.8's swap register event, which is the INCOMING side; no swap span is seeded and no entry bar moved, so the event is untouched.
  - **seat_choice** on every toccata that moves (1, 2, 4, 5, 6, 7, 8): the leaping bass's outermost key, the move class from the previous strike (`spun_leapbass.py`), outranks its seat, so a seed makes the first strike's pinned root take another octave than HEAD's -- `prev` choosing a seat, which `planner_authority_rejected.md` §8 rejects. **The stop stands.** The design contradicts itself here: §5.2's toccata cell predicts exactly this ("each span's first strike inside a tenure leaps from the previous strike"). Resolving it changes the leaping-bass family (seat before move class at a seeded pinned root) or excludes it from the thread, and either is a DESIGN ruling, not a carve-out a session makes -- **asked of the operator, not filed.**
  - **Decision under delegation: B is NOT built now.** The thread (R) is on master, inert (`thread_companions` False in production); this measurement is staged. With the leaping bass excluded B would move only 24 notes across 6 preludes, three of them approved -- a structural switch with a marginal audible effect, which does not justify moving approved music without the operator. B waits on the leaping-bass ruling; S1.5b does not depend on it (its seam carry -- the SpunCarry/SpanCarry pair then, one `SeamCarry` since S1.5b R0 -- is not the companion position).

#### S1.5b One seam carry across spun and pedal spans

- *(The measurement's TOOLS were DELETED at the parts core's M1 (`figure_memory.md` §6, C9): `tools/nvoice_s1_5b_
  {reporter,seams}.py` with their tests, the staged `data/mined/nvoice/s1_5b_seam/`, and the reporters' shell helpers
  `spun_models`, `spun_population` and `provenance_record`. The numbers below stand at their pin, `4892475d6`, and git
  keeps the files. R0's `SeamCarry` stands, as the pedal seam LOG only: a spun span reads no carry since M1 (`spun_prior`
  and `window_close` deleted), and `realize_span` returns the span's `SpunEmit`. The pedal-seam count lives on as a
  column of the figure-memory reporter, `tools/research/figure_memory_report.py` (S7.2).)*

- **Build.** First, the dark render-time reporter: for every first pedal bar after a spun span, whether the drawn holder's candidates survive the veto against the carried pair. Then the voice-keyed carry, the pedal holder veto, and the walker seeded from the carried note.
- **Prediction.** The reporter's bars; refusals equal to its count of drone bars whose single candidate parallels the carry.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude A/B plus the prelude_arch GATHER list.
- **Hard stop:** any L030 outside the reporter's list.
- **As built (R0, 2026-09-25).** The voice-keyed carry, first and alone, as a byte-identical restatement: `realizer/seam_carry.py`'s `SeamCarry` replaces `SpanCarry` and `SpunCarry` (realize_seam.py and spun_carry.py deleted), the loop builds every span's close from its rendered notes, a spun span reads only a spun close, and a pedal span still only logs its seam against a pedal close (§4.7 "One seam carry"). `realize_span` returns `(notes, CompanionState)` and every span renderer's carry is required (L031). Tests: `tests/seam_carry_test.py` (S1.1b's two must-rejects kept), `tests/span_render_loop_test.py`. Predicted and MEASURED (the confirming compose against master `1d1c31806`, composed the same day): every `.note`, `.brief` and `.trace` byte-identical on P, A, I, X, C, S, T5, V and K (473 of 473 files; K = the 33 plans a pedal seam can reach). Moved notes 0; no listen. The pedal-holder veto and the walker seed are NOT built (the S1.5b plan's verdict, a decision under delegation: HEAD's bar-0 walk already sits on the planned pedal, so a veto could only move the holder off the planned pedal or refuse a drone -- a design ruling for the operator, with S1.5a's seat-choice question); the seam measurement (M) is next.
- **As built (M, 2026-09-25): the dark seam reporter, tools only.** `tools/nvoice_s1_5b_reporter.py` composes each spun-path census plan once, in process, as production composes it (A, through S1.5a's render layer and its body-equality assert), and `tools/nvoice_s1_5b_seams.py` reads EVERY consecutive span pair: its class (`plan_census_candidates.seam_class`: spun_spun, spun_pedal, pedal_pedal, pedal_spun) and whether it is adjacent. A pedal-entered seam (spun_pedal or pedal_pedal) also gets its planned holder per bar; `on_pedal` (A's first holder note on the pedal degree's pitch class); the entry parallel read TWICE, independently -- the pure seam check (`seam_carry.seam_parallels` of the previous span's rendered close) and A's own checker faults on the runner/holder pair -- both in the span's first bar, where only the entry vertical can add a D013 parallel over a static holder, and `agree` (L017); `acts` (a parallel under a walk), `refusal` (under a drone), `downstream` (the previous pedal-entered span acts or is itself downstream; a drone there is a `possible_refusal`); and the D7 ceiling and loose ceiling. The totals give the class counts, the gaps over every seam, the acting seams and the (possible) refusals with the P4-approved ones named, and E011's ceiling over the reachable plans less the refused ones, against 2% of their A notes (`probe_notes_moved.E011_MIN_SHARE`, now public), with per-piece shares in percent. The spun_pedal seams must EQUAL census (vii)'s S1.5b rows on the plans A composed (a set equality; a refused compose is its own stop, never a mismatch too); a mismatch and every stop (`disagree`, `off_pedal`, `gap`, `refusal`, `possible_refusal`, and a plan production refused) is printed loudly and staged under `data/mined/nvoice/s1_5b_seam/`. It reads A alone, so it asks no landed precondition of its own; but A is composed through S1.5a's render layer, which hands `render_spans` the `thread_companions` gate, so S1.5a's commit B, which deletes that gate, must re-point that layer, and this reporter follows it. The reporters' shell (`tools/research/nvoice_reporter_shell.py`) took over from S1.5a's reporter the spun-path models (`spun_models`) and population (`spun_population`, which now REFUSES a `--plans` genre no spun-path Form plans instead of silently measuring nothing), census (vii)'s rows read once with their digest (`staged_rows`), and the generic provenance record (`provenance_record`, which refuses a caller's column or census digest over a stamped one); S1.5a's reporter reads all of them from it, and every nvoice reporter reads the cross-check verdicts (`MATCH`, `MISMATCH`) from it. No production file changed; the measurement (M-data) is next.

- **Measured (M-data, 2026-09-25; `tools/nvoice_s1_5b_reporter.py`, staged `data/mined/nvoice/s1_5b_seam/` at `4892475d6`).** Over the 57 spun-path census plans, composed in process as master plays them, no refusal: 683 seams -- 620 spun->spun, 35 spun->pedal (census (vii)'s 35, walk 34 + drone 1 at prelude 15 b25; the set cross-check matches), 26 pedal->pedal (every prelude_arch GATHER->PEDAL, and prelude 21 b24->b25), 2 pedal->spun (prelude 7 and praeludium 7, b26->b30); no gap. The entry parallel is read twice (the seam check and A's checker) and the reads agree everywhere. **Two seams would act** (prelude_arch 1002 and 1008, b32, both pedal->pedal); **no drone would refuse** (prelude 15's drone entry does not parallel). **The veto's ceiling is 10 notes (170 counting the runner) against E011's 2% bar of 330 over the 33 reachable plans** -- refuted by E011: no listener has named a pedal-entry parallel, and a change that can move at most ~0.06% of the notes it reaches is not built. **One stop fired, `off_pedal`,** at three walk seams (prelude 7 b26, prelude 21 b24, praeludium 7 b26): the walk's first holder note is NOT on the planned pedal there, which falsifies the plan's premise that HEAD's bar-0 walk always sits on the pedal (the clean-rung pick moves it off where the pedal is not clean). It narrows the veto argument, not the decision: the E011 refutation and the design question stand. **Decisions under delegation (2026-09-25, /goal): the pedal-holder veto and the walker seed are NOT built at N=2; what gives way at a pedal entry (nothing / veto the approach / move the holder off the pedal as §4.7 is written) and whether a played note may choose a seat (with S1.5a's leaping bass) are the operator's rulings.** S1.5b is complete as R0 + M + M-data; it moved no note.

#### S1.6 Whole-set gates, then the S1 merge on approval

- **prelude:** the set vs master's set (same seeds, same stack).
- **praeludium and prelude_arch:** per Q2 item 4.
- **invention:** confirming composes + the refusal census (no ear).
- Bob -> Chaz on each set first. Log; ask to commit.
- **Run (2026-09-25, unattended /goal, master `82fc195ea`).** S1 landed on master stage by stage under the lane's standing commit+ff approval, so the "merge" is already made; S1.6 is the whole-set read. The P4-approved set as master composes it -- prelude 1-5, 8, 15, 23; praeludium 2-5; prelude_arch 1000, 1004, 1007, 1021 -- has **0 checker errors**. **Bob, blind and isolated per piece: 2 of 16 FIT** (praeludium 5, prelude_arch 1000). **Chaz: S1 introduced no fault class Bob names.** The four toccatas are byte-identical through S1 and refused 3 of 4 for the same classes, so the refusals are the approved baseline's; two S1 changes added INSTANCES inside carried classes: C30's beat parallels on prelude 1 and 3 (D013 blind across an intervening note, carried when C30 landed) and S1.1a's arch peer churn (`in_window` over `persist` in a 7-semitone lane -- S1.1a's open lane-width question). The top roots across the set, all pre-S1: (1) the figure tiled bar by bar with nothing carried from the previous statement (`spun_cell.spin_bar_figure`; ~15/16); (2) the harmony has no destination or resolution contract (the arch's tonic-withheld circle; `_drawn_chord` reads only `previous`; ~15/16); (3) D013 blind to parallels across an intervening note (`find_pair_beat_octaves` reads octaves only and the spun veto never calls it; 10/16). **Delivered alone** for the operator's whole-set hearing: `d:\downloads\serenda\s1_6_whole_set\` (the 16 pieces, `.mid` + `.note`). Decision under delegation: S1 stands as landed; the three roots and the lane width are the operator's to rank (each is a cross-genre, audible change on approved music), and S2 -- the N=3 plan, dark, moving no existing note -- may start.

### S1.B: Bach N=2 data A/Bs, only by ruling (after S1 merges; do not block S2)

One row per audition (§5.3): C1 clock, C2 strike rules, C3 density, C4 clearance, C5/C6 homes (after measuring more keys), C7 D.modulate role, C11 frame rows. Each runs on prelude seeds with its predicted window list, changes one preset row's source, and is decided by ear.

### S2: N=3 plan, dark (planner-level test, seeds 1-24, no render)

*(Revision 12: SUPERSEDED by the parts core. S2.0-S2.2b stand as built, their fates ruled (§9 "Ruled 2026-09-28" item 8, executed at K8); S2.3-S2.17 are harvested into the core or dropped, item by item, in `nvoice_parts_build.md` §5; keyboard N=3 is stage KB3.)*

**Starts after S1 merges.** If the operator wants S2 earlier, it may start after S1.3 lands. S2 is then rebased onto every later S1 commit with its full prediction set re-run; no S2 result carries across an S1 commit.

**Build** (data and draws on the existing one-path functions)
- `prelude3.yaml` (**{4/4}, R10(a)**, written as `metre_exclude` over the other six pool metres, #0478), `runner_companions_3v`, the `preludes_3v` rank rows (Q4; promoted from S0's staged `frame_ranks_3v`, floors read on `all_sounding_bars`), and the 3v texture grammar with backoff (promoted from `texture_3v`, the exchange table as re-staged). The artefacts are promotable as they stand; the one grammar field still under a ruling — `after_last_live_window_start_state`, and the ruling is the reset question, the rename having landed — is not read by any plan object (§10 S0).
- The clock draw (fig13's trading pieces; turn ratio 1.60; halving None).
- The role draw (pedal spans conditioned on the modal holder class).
- Hold patterns before the solve, with DP tie rows.
- Arcs and phi, with draw-time feasibility.
- No quotes (Q3 INCONCLUSIVE; S4 A/B only).
- Secondary nodes per window, pedal windows included. Such a node carries the runner's and the principal's planned seats as CONTEXT rows, priced already at their own nodes, so `DPSpan.free_voices` names the secondaries alone -- the hook's one reader (C11 built it inert).
- Member seats; allocation and the quality owner.
- A2, plan-level parallel and approach rows; RegisterScript and validator rows per window for secondaries.
- Companion rhythms (N=3), from the **fig13 + trusted4** profile, its floor counted in movement bars (R10).
- Sequence spans per **R15(a)**: the principal's HEAD family and the ordinary secondary draw. No sequence-specific code or row is built, so there is no S3d mechanism beyond confirming it.
- The render reads its seats from `SpanTexture` (runner, principal and the secondaries), retiring the render-time `span_roles(spec, layout)` re-derivation (realize_span.py; the checker reads `texture.runner` since C18, the mix resolves through `span_roles` since C21): at N=2 the two agree by construction, and the secondaries exist only in the plan (S1.0 Chaz pass, 2026-09-24).
- The device-schedule trace LEGEND (`tracer_tree.py`) names `v0 / v1 = upper / lower voice`: true of every two-voice genre it prints for at S1.0 (C19 left it), and generalised here, where prelude3 is its first three-voice reader. *(Done by the parts core's K9a: the legend is generated from the formation's labels and part count, `tracer_tree.legend`; `nvoice_parts.md` S10.6 item 94.)*

**Predictions**
- Exactly one R per body bar; roles constant per span (the holder per bar); owner changes only at span starts (a cause change may fall inside a span).
- **Clock:** each seed's realised owner-change rate equals the rate its drawn P gives over its actual trade blocks and migration run. At least 2/3 of the 24 seeds' realised rates fall within Bach's per-piece q10-q90.
- Turn-weighted C/H shares within 2 binomial SE of the backed-off, device-conditioned expectation.
- Zero order violations; every runner_clearance row passes at **R7(b)'s all-sounding floors**, pedal windows included. Under a top runner that row is an order (floor 0.0), so a violation there means the middle sits ABOVE the runner's bar extreme.
- The middle's mean target is lower under a top runner than under a bass runner on every seed with both states.
- The outer seat span matches the census cell for the ruled option (`R7=b_all_sounding`, R6(a): admissible .944, k=1 .628, median span 12).
- **The census's leash question is answered here, not tuned:** the dark reporter records, per `state` window, HEAD's joint cost |m - home| + |m - prev| against the census's +-7 leash, and reports how many windows the two disagree on. It is a measurement, and it changes no row.
- Companion pcs distinct >= 80% of strong window starts; every doubling on the bass pc; exactly one quality owner per quality slot.
- Planned tie shares within 2 SE of the 3v table; planned all-voice downbeat attack share <= Bach + 2 SE.
- Planned per-voice attacks per bar within Bach's p10-p90 (principal at its expected rate, lift bars exempt).
- Arc direction honoured on every admissible monotone turn, with exceptions traced.
- Ladder fires on <= 1 of 24 seeds; zero L030; DP <= 2 s per piece; top > 60 > bass planned medians.

**Hard stops:**
- any plan-time refusal;
- a ladder firing that HEAD's rungs cannot clear (a ladder redesign is its own ruled stage).

### S3: N=3 audible

*(Revision 12: superseded; keyboard N=3's audible gate is KB3's.)*

**Dark rendered sub-steps.** Diagnostic composes of seeds 1-5 are never delivered. Each has its prediction written first, and a hard stop on any exhaustion assert.
- **S3a:** C-line secondaries in D.trade spans; the search with re-requests and `excluded` (applied after family fallbacks, with reject fixtures). Predict: zero exhaustion asserts; re-requests <= 5% of windows, all traced.
- **S3b:** held secondaries and the hold exchange. Predict: realised ties within 15 points of planned.
- **S3c:** pedal secondaries in the N-voice pedal orchestrator. Predict: zero exhaustion at drone bars; seam veto counts as traced.
- **S3d:** sequence spans under R15(a) — no new mechanism, so this is a confirmation that a sequence span renders as ordinary texture, folded into S3a's run unless its windows differ.
- **S3e:** the N-line close through `draw_voices` in **4/4** (R10(a)), with the **(i) holdability filter** on the actuator_voices row and the bass-ceiling safety of §4.9, whose dark count comes first; the inner seat Instrument; `interior_spacing` and `hand_span` at the tiers R11(iv) keeps; names; the planned staff split; static mix; and one layout for fault names -- the checker names a crossing or unison pair by the voices it is handed (`from_present`), the console and trace prefix by the scoring's, which differ only where a seated voice never sounds (no genre at S1.0), so here the checker takes the scoring's layout from its callers (S1.0 Chaz pass, 2026-09-24).

**Ear gate:** prelude3 seeds 1-5 -> E010 zero errors -> blind Bob -> Chaz -> the operator's ear on the set.

**Predictions** (read from .note/.trace before audition)
- Zero exhaustion asserts; principal re-requests in <= 5% of windows, all traced.
- Realised ties within 15 points of planned.
- Secondary attacks per 4/4 bar p50 within Bach's C range and <= runner/2; co-attack/chance <= 0.9.
- Middle step share 50-65%, leaps > 5th <= 5%, approach <= an octave on every note.
- >= 70% of downbeats with 3 distinct pcs.
- Zero adjacent crossing warnings; **zero `hand_span` faults on the close, now that the (i) filter draws only holdable finals** — a fault there means the filter was not applied or a seat moved after it.
- Close lines in rank order, each residual within S0's p90 for the RULED metre at the frame's own target source: **R10(a) at fig13_ranks 8/7/11** (stated_2rank_gather 9/7/11), never the pooled 8/8/11 row (§3.4).
- #0415 replays counted on seeds 1-5 (every prelude3 seed is 4/4, so none keeps a triple bar clock).
- **The three cadence-scoped checker kinds are counted inside prelude3's own cadence spans** (R11(iv)); a count there is what would reopen the tiers, and a count outside them is not.
- Staves 2+1 with no engraving assert.
- Per turn, the companion median moves in its arc's direction on >= S0's monotone share - 10 points.

**Hard stop:** Bob names busy, mushy, noodling, "no line of its own", a wall of simultaneous attacks, or a middle bolted on.

### S4: N=3 A/Bs, only by ruling

*(Revision 12: superseded; any keyboard N=3 A/B is asked at KB3, by ruling.)*

One mechanism per audition, on its own salt: R6(b) docked top home; the R7 alternative; R4(d) middle excursions; R9(b) co-equal search; R12(b) no duck; the principal's 3-voice strike table (§8 item 17); quotes (Q3(b), only if a quote class is ever defined).

### S5: N=4, {4/4} only, after the S3 ear pass (ruling 3)

*(Revision 12: superseded; stage KB4.)*

- **S5-0 measurement:** FIG_SOLO cleaned (drop 606, 607, 852): owners, tenure, transitions, rests and placement; the inner runner's opening degree; the `keyboard_4v` rank artefact — which also gives four ranks their own gather, retiring the 2-rank INFERENCE the finals census had to use (§3.4). The 4-line final holdability at span 12 in 4/4 is ANSWERED by S0 (major .192, minor .50 on the 2026-09-23 re-stage; §6), and **the close is ruled (i)**, so prelude4 draws 821 and 862 in major and 945 and 639 in minor; S5-0 states whether two major finals are enough before the build.
- **Build:**
  - the `drawn_tenure` law and the owner-transition draw;
  - rank-keyed runner binding, trajectory home and opening offset for inner ranks (§6);
  - the principal's frame home in inner-runner turns;
  - the 4v grammar (low-n flag, backoff);
  - structural rests and the opening stagger;
  - `prelude4.yaml` (metre [4, 4] only);
  - staff split {S, A} / {T, B}; N=4 allocation -- with `score_source._register_stable_inner`, which relabels the inner voices by pitch at each onset, so a planned home keyed on voice index would land on a relabelled stream (S1.0 Chaz pass). *(`_register_stable_inner` was deleted at the parts core's K9a, `nvoice_parts.md` S10.6 item 91; the {S, A} / {T, B} split is KB4's `staff_of`, item 90.)*
- **Predictions** (seeds 1-5):
  - E010 zero; zero exhaustion;
  - inner-seat runner share within the cleaned band;
  - a resting voice in the share computed from planned opening turns and solo incidence;
  - complete triads on 50-70% of strong beats, root doubled first;
  - 2+2 staves;
  - outer-rank runner seats identical in rule to S3's (additive).
- **Gate:** Bob -> Chaz -> ear.

## 11. Risks and hard-stop signals

*(Revision 12: the N >= 3 risks are carried by `nvoice_parts.md` §11; the N=2 rows below stand.)*

1. **Restatement drift** (S1.0). A restated N=2 rule that is not exactly HEAD's.
   - Signal: any note difference under Q1's instrument.
   - Stop: the row, never the notes.
2. **Density wall** (N>=3).
   - Signal: planned or realised all-voice downbeat attack share above Bach's; Bob "busy/mushy".
   - Stop: re-examine hold patterns and presence planning; never thin density.
3. **Clearance bet, now taken** (R7(b) ruled at N>=3; S1.3 at N=2, where the principal's 8 is unchanged).
   - The bet is sharper than revision 5 stated it: on the ruled bar set the top->mid floor is **0.0**, so under a top runner the middle is only ORDERED below the runner, never cleared from it. #0244's ear rejected 1, 2 and 5 semitones for the 2-voice companion; this row says a THIRD voice under a running top may sit anywhere below it.
   - Signal: "a line inside the figure's octave", a lost middle, or refusals on the seeds the P4 baseline approved.
   - Stop: the census cell and the S4 (a)/(b) A/B, never a constant nudge.
4. **Hardening a ranked key** (the S13.8 2b lesson).
   - Signal: `parallel_perfect` or `exposed_second` errors, or exhaustion asserts after a stage.
   - Stop: only seat-level clearance, ties and secondaries' members are hard. `in_window`, RootPin and `clears_the_figure` stay ranked.
5. **Role flicker** (worst at N=4).
   - Signal: "no line to hum".
   - Stop: R4/R13 ruling.
6. **Directionless middle** (#0430).
   - Signal: Bob "fills/no line"; realised arcs below S0's share.
   - Stop: re-measure contour; never add cost terms.
7. **Over-constrained plan.**
   - Signal: ladder firings above the S2 prediction, or any L030 outside the census.
   - Stop: find which hard row Bach violates.
8. **Search exhaustion** (the arioso trap; drone holders under one seam carry).
   - Signal: any assert, or re-requests above 5% of windows.
   - Stop: the plan rows are wrong, not the search.
9. **Plan/realizer disagreement.**
   - Signal: realised ties or allocation > 15 points off plan.
   - Stop: find the plan row.
10. **N=2 drift outside a stage's prediction.**
    - Signal: any change outside the reporter's window list.
    - Stop: immediately.
11. **Unrealisable clock** (N=3).
    - Signal: realised rates outside Bach's band because blocks are short.
    - Stop: a clock-design question to the operator.
12. **Shelved-route re-entry.**
    - Signal: a step that populates `event_target` or walks the pre-cadence register (§13.10-§13.11).
    - Stop.
13. **Confounded A/Bs.**
    - Signal: an A side composed before P2, on another render stack, or at another commit's genre files.
    - Stop: recompose both sides in one session.
14. **Lost approvals. RETIRED by P3's ruling:** the pre-P2 folders are audio-only records and the P4 prelude baseline is the referent, so a folder that cannot be re-published is no longer a stop. What remains is the ordinary risk that the baseline hearing is never made, which risk 15 covers.
15. **Listening fatigue.**
    - Signal: stages queue behind unheard A/Bs.
    - Stop: Q2 item 4's granularity; never bundle mechanisms silently.
16. **Checker tiers** firing on Bach-legal texture: **ruled (R11(iv), keep the tiers)**, so the signal is now narrow — those three kinds firing inside prelude3's own cadence spans at S3, which goes to the operator before any tier moves. Five kinds are unmeasured, not clean (§4.11).
17. **Singleton or unplayable finals:** ruled, and what is left is named.
    - RETIRED by R10(a): 3/4's single close per mode, since prelude3 excludes the metre. (Re-staged 2026-09-23, 3/4 no longer closes on a single final in either mode; §9 R10.)
    - RETIRED by close ruling (i): the unholdable prelude3 draws (.282 major / .467 minor) and the .808 unholdable major prelude4 draws are not drawn (re-staged 2026-09-23; were .289 / .444 / .923).
    - **STILL PRESENT:** the pool the filter leaves is thin — prelude3 4/4 draws 9 major and 2 minor finals, prelude4 2 and 2 — and **the gathered shift still lacks a bass ceiling** (3v bass escapes .0007 of seatings at fig13_ranks:gather_p50 and .0101 at stated_2rank_gather, re-staged 2026-09-23). Thin 4-voice ground (R13) is unchanged.
    - Stop: S3e's dark bass-ceiling count and S5-0's verdict on the prelude4 pool, never a constant.
18. **Whack-a-mole tells**, each a hard stop: the first follow-on fault; reaching for a floor, band, window, weight, ratio, span or budget; a second recompose on one change.

## 12. Blast radius

**S1 edits on the executed path of the in-ruling genres** (line cites at `00dd0d069`; C1-C20 here, in §13 and in its Observed list are the S1.0 build commits, never §5.3's contradiction rows C1-C11)
- **composition_model:**
  - device_schedule_model.py (the owner schedule call on `plan_break`'s output blocks, between `:259-262` and the block loop `:263`; the stamp chain `:368-374` extracted; its render loop `:386-421` becomes a call to the shared loop) + new device_schedule_stamps.py;
  - prelude_arch.py (`_even_split` `:128-133`, the swap count and split `:214-215` and the soprano/bass alternation `:222-229` give way to `even_split`, and `_phase_spans` reads each span's `lead_role` off it; texture stamp; its loop `:360-389` becomes a call to the shared loop; its own two stamps `:343-353` stay);
  - base.py (`PlanSpans.owner_schedule`, RQ4; `CompositionModel.requires_texture`);
  - device_schedule_solo.py (`solo_figure_voice` `:43-52` moves to the shared loop; `solo_lead_role` is passed to the owner schedule; the `SOLO_LOWER_VOICE_PIECE_SHARE` read `:40` stays here, N-keyed at S2); device_schedule_tree.py (`voice_counts` `:29-35` moves to the shared loop); device_schedule_vm_route.py (`render_one_span` `:89-116` deleted); device_schedule_geometry.py (`solo_bars` `:179` takes `(brief, cadences, total_bars)` in place of HEAD's `(brief, plan)`, so `plan_texture` can mark `dropped_after_render` inside `build_spans`; as built, that core is `solo_bars_of(brief, cadences, total_bars)` beside `span_total_bars`, and `solo_bars(brief, plan)` stays as the same rule on a finished plan).
- **device_schedule:** `src/device_schedule/device_schedule_device_isa.py` (`realise_device(owners=...)` replaces the roles `_spin` computes inline, `:171-189`; `press_bar` `:76`, `_swap_roles` `:194`, `_migrate` `:215` and `_bass_led_bars` `:288` move to device_schedule_owner.py).
- **planner:**
  - new device_schedule_owner.py, texture_plan.py, register_lanes.py;
  - formal_planner.py (frame draw in `plan()` before `build_spans` at `:416`; grandfathered).
- **planner register:**
  - register_driver_step.py (reads `plan.register_frame` in place of the draw at `:52-53`, dropping `RegisterPlanResult.frame` `:37`; lane door; `_stamp_close_handover`'s gate `:226` over every `layout.present` voice);
  - register_script_costs.py (`free_voices`, read by S2's secondary window nodes; S1.3 candidate set) -- the
    derived half is NOT a DP node (`register_later_windows`, C12);
  - register_script_solve.py (hooks; L030 on an empty set) and register_ladder.py (`apply_ladder` re-assembles the script at `:76-77`): both call the one w>=1 seat derivation, never register_driver_step;
  - register_ledger_build.py and plan_invariants_register.py (per-(bar, w) rows with class and bound);
  - register_frame_draw.py and register_frame_load.py (rank rows; the rank-schema loader goes in a sibling of register_frame_load, at 72);
  - register_trace (windows).
- **register:** span_frame.py (rank roles in place of the register-name branch at `:63`; pedal seat function); new support_seat.py (the shared seat function for plan and render: `_support_octave` and `_bar_bases`' seat arithmetic from `spun_seat.py:58-103,143-181`) with `bar_windows` beside it (RQ11); skeleton.py (`_root_degree_in_frame` `:62` made public). *(Built at C10: `register/support_seat.py` `pair_seats` and `support_octave`, `register/chord_window.py`, `root_degree_in_frame`.)*
- **common:**
  - domain_span_texture.py and constants_texture.py (new; the name, §4.3);
  - domain_plan_figuration.py (`FigurationSpec.texture`; `pedal_walk_bars` `:78` and `pedal_scale_bars` `:85` deleted; `companion` `:160` retired, RQ7); domain_plan.py (lane door: `GaitVariant.lanes` replaces `walk_targets`/`walk_window`, `:259-260`) *(done at C14)*;
  - domain_form.py (`FormalPlan.owner_schedule`, RQ4; `FormalPlan.register_frame`);
  - domain_register.py (RegisterFrame.inner; RegisterScript windows);
  - domain_brief.py (`texture`); domain_cadence.py (RetrievedFinal provenance);
  - constants_planner_axes.py (owner salt); constants_figuration.py (the lead-role -> rank map).
- **realizer:**
  - new span_render_loop.py;
  - spun_seat.py (lane reads; `_support_octave` and `_bar_bases`' seat arithmetic move to support_seat.py; S1.3 relaxation deleted; legacy branch deleted at S1.1a) *(since C10 the lane reads, the relaxation and the legacy branch are support_seat.py's; spun_seat.py keeps `cell_seats_spans`; the legacy branch DONE at S1.1a, `support_target`; the relaxation DONE at S1.3 B2)*;
  - spun_dialogue.py (lanes);
  - spun_gesture.py (semantics off `elaborate` at S1.1b; CompanionState at S1.5a) *(the parts core's M1: the render EMITS the line plan, `render_spun_span` -> `SpunEmit`; the window walk, the family span renderers and the CompanionState are deleted, `figure_memory.md` S6)*;
  - spun_peer.py (its window-None path, `:247`, deleted at S1.1a) *(DONE at S1.1a: `window` required at both sites)*; spun_dialogue.py's `_NO_LANES` with it *(DONE at S1.1a)*;
  - no D011 edit in spun_peer.py, spun_support.py, spun_suspension.py or spun_leapbass.py: the key is on master (#0381, `bfebfd190`, 2026-09-21). `planner/root_pin.py:69-84` stamps `RootPinRule(voice=layout.bass)` *(since K6 `voice=Formation.foundation()`)* from `formal_planner.py:277`, and the four families read `owes_root` (spun_support.py:199, spun_suspension.py:174, spun_peer.py:346, spun_leapbass.py:96). At N=2 each family keeps computing its strike rule at render; the plan records the rule id (§4.6);
  - spun_carry.py (voice-keyed at S1.5b) *(DONE at S1.5b R0: spun_carry.py and realize_seam.py deleted, one voice-keyed `seam_carry.py`)*;
  - realize_span.py (pedal orchestrator; seam carry *(DONE at S1.5b R0: the required `SeamCarry`, the return `(notes, CompanionState)`; since the parts core's M1 a spun span returns its `SpunEmit` and reads no carry)*; walker seed; the holder read off `holder_by_bar` at `:151` with a phrase_index assert; `drone_holder=True` at `:220` wired per RQ16);
  - realize_emit.py (`:79-80`) and emission/bass_rhythm.py (`:41-42` take `holder_voice`): the silenced bass-rhythm detector wired in C6 (RQ16), log-only;
  - realize_plan.py (the span-Locus rule `:66-80` exposed for texture_plan); realize_companion_draw.py (the pick exposed to the planner);
  - realize_window.py (`bar_windows` `:39` moves to register/, RQ11) *(done at C10: `register/chord_window.py`)*;
  - realize_authored.py (`:45-64`, the chromatic probe's one-span plan, builds its own one-span SpanTexture, phrase_index 0).
- **cadence:** cadence_gesture_render.py (mean formula `:74-77`; row-keyed durations and seating; the line-count test `:194` re-keyed); cadence_retrieval.py (row-keyed filters and source: the `voice_count == 2` dispatch `:307-313`; `_appropriate`'s dead N-branch `:181-182` deleted) + new cadence_line_sources.py; data/cadences/line_sources.yaml; the rows' other readers final_coverage.py (`:32-37`), cadence_retrieval_voices.py (`seatable_in(shared=False)`, `:168`) and planner/cadence_final_draw.py (`refloor_final`, `:162,167,172-178`).
- **brief:** new brief_resolver_texture.py; brief_keys.py (the `:27-37` allowlist); brief_resolver.py (the sibling called inside `resolve`; grandfathered).
- **annotation and checker:** vocab.py (`voice_full(voice, layout)` replaces the 2-voice table, `:25,116-118`; since the parts core's K12: `voice_full(voice, present)`, the present parts' ascending tuple) and its readers build_header.py:61, piece_checker_crossing.py:215,234, piece_checker_render.py:86-88 and the tracer_tree.py LEGEND (`:33-43`); build_running.py is not touched (it names no voice); piece_checker_repetition.py (runner seat in place of the highest-mean lead, `:68-71`) and piece_checker.py (`check_piece(runner_by_bar=None)`; grandfathered), the map built by a driver.py helper keyed on SpanTexture.
- **output:** new staff_home_planned.py; staff_assign.py, staff_layout.py and engrave.py thread one argument `engrave_score` (engrave.py:88) -> `resolve_layout` (staff_layout.py:117) -> `assign_staves` (staff_assign.py:146) -> `_grand_staff` (:95), whose homes today come from the realised median (staff_assign.py:105-108).
- **data:**
  - prelude.yaml, praeludium.yaml, prelude_arch.yaml (`texture:`; `register_slice` and an explicit `contract: swap_dialogue` for prelude_arch, RQ8);
  - grammars/device_schedule/textures/{runner_companions_2v,leaping_bass_2v,arch_2v}.yaml: the `clock` names its law and, at N=2, references the values in their existing homes (RQ2: `base_recipes.yaml:88`, `constants_two_voice_texture.py:53,71`);
  - the re-keyed preludes and inventions register_frame.yaml (by hand, `schema: ranks`, RQ14);
  - not at S1: mined/preludes/texture_grammar_2v.yaml. Its promotion from S0's staged `nvoice/texture_2v`, and the TextureGrammar loader, move to S2 (RQ9): no N=2 reader exists, and prel2fig holds 15 members against the floor of 16 (`constants_planner_axes.py:93`) with no `floor_exception` ruled.
- **tools:**
  - S0's tools (§0 Measurements), built and committed (`759db5fcb`, `89066ef23`): `nvoice_corpus.py`, the `texture_grammar_*` modules, `mine_b3_change_beat.py`, `register_frame_ranks_load.py` (retired at S2.2 into `planner/register_frame_load`), `census_nvoice_seats.py`, `mine_quote_class.py`, `mine_sequence_trio.py`, `mine_companion_profile.py`, `nvoice_finals_census.py`, `nvoice_checker_calibration.py`, each with its `*_test.py`;
  - the N=2 census (revision 9): `census_nvoice_plans.py`, `nvoice_plan_read.py`, `nvoice_plan_blocks.py`, `nvoice_plan_population_load.py`, `nvoice_code_state.py` and the `plan_census_*` item modules, each with its `*_test.py`.
- **tools and tests that import what S1 moves or re-keys** (each ported in the commit that moves it):
  - owner arithmetic (C3): `tools/research/nvoice_plan_blocks.py:36,84-106`, whose census check (c) skips non-swap blocks (`:100-101`) and is extended to every bar and cause; `tools/research/plan_census_trade_roles.py:27-28`; `tests/device_isa_test.py:17-22,96`; `tests/spun_peer_test.py:128` (`_bass_led_bars`); `tests/solo_carrier_test.py:17` (`_spin`, `realise_device`); `tests/device_schedule_{swap_escalation,recipes,contract}_test.py` (`realise_device` with no owners);
  - render loop and solo drop (C1, C7): `tools/research/plan_census_candidates.py:103`, `tools/research/plan_census_seats.py:25-26,148`, `tools/research/plan_census_solo.py:9,134`; `tests/prelude_lead_swap_guards_test.py:28` (`solo_figure_voice`) and `:84` (`solo_bars`);
  - seat function, `bar_windows` and lanes (C10, C14): `tools/research/plan_census_seats.py:46-49,97`, `tools/research/plan_census_solo.py:70`, `tools/research/plan_census_arch.py` (it imports `_phase_spans` too, C3; since S1.1a's commit R its legacy column reads `pair_seats_at` at the legacy target, lanes or none), `tools/research/plan_census_seedset.py:32`, `tests/socket_coverage_test.py:22`, `tests/register_carrier_thread_test.py` (its must-reject at `:162-167`); in src, `device_schedule_plan_tree_block.py:24` and `device_schedule_plan_tree_break.py:13` import `bar_windows`;
  - frame (C8, C9): `tests/register_wiring_test.py:27-31` (`draw_frame(` leaves the step) and `:39-53` (`register_lanes` joins the forbidden list, C14); `tests/register_regime_test.py:55` and `tests/register_ladder_test.py:182,202` (`run_register_plan` reads `plan.register_frame`); `tools/research/nvoice_plan_read.py:44` (a frame refusal is raised in `plan`, not `register`); `tests/register_frame_test.py:81` and `tools/research/nvoice_finals_census.py:747-748` (the 2-rank `upper`/`lower` rows); `tools/research/mine_register_frame.py:210,229-230` (its `# regenerate:` header, RQ14, and the 2-rank writer);
  - line-source rows (C15): `tools/research/nvoice_finals_census.py:429,456,464` (the `voices == 2` branches read the row, L017); `tests/cadence_retrieval_test.py:189-193` deleted with `_appropriate`'s dead N-branch;
  - `swap_halves_at` readers: unchanged at S1, since RQ2 leaves the value in `base_recipes.yaml:88` and the preset only references it; they move with it at S2: `tools/research/mine_texture_grammar.py:46-48,183-192`, `tools/research/texture_grammar_clock.py:19`, `tools/research/texture_grammar_test.py:252-257`.

**Consumers**

| consumer | runs through | S1 outcome |
|---|---|---|
| prelude | everything above | audible at S1.3, S1.4, S1.5a, S1.5b; whole-set gate |
| praeludium | same Form, leap family, register driver, gathered close | audible at S1.3, S1.5a, S1.5b; gate per Q2 |
| prelude_arch | spun realizer, pedal path, phase clock, shared loop, template close | audible at S1.1a (built: the walk on the register plan), S1.1b, S1.3, S1.5a, S1.5b; gate per Q2 |
| invention | frame (rank rows, identical), imitative DP, rows, HEAD ladder, close handover, gathered 2-line close | predicted identical; confirming compose + refusal census |
| sinfonia | close draw (actuator_voices row, no gather), resolver, scoring, checker, layout names | notes unchanged; C19 names voice 1 'alto' and voice 2 'bass' in fault detail, `.trace` fault lines and the header gloss, where HEAD prints 'bass' and 'voice 2' (RQ6); confirming compose |
| accompanied canons / canon_engine / canon | canon degenerate frame, no-gather close rows, `keyboard_scoring`, layout names | notes unchanged; the 3-voice canons take sinfonia's C19 name deltas (RQ6); confirming compose (canon_third_accompanied) |
| duetto | landing_frame row without gather, checker | unchanged; confirming compose |
| cello_prelude | `FigurationSpec` type only: `solo_line_walk_grid.walk_grid` builds one per span for the harmonic grid; the solo_line Form's line is written at plan time by its line engine (the passage engine: `build_spans` -> `solo_line_passage.passage_line`; the weave's `draw_weave` was deleted at cello C1) and its render only emits it, never realize_span | unchanged; optional control compose (cello_prelude 1) at C5, where the type gains `texture` and loses `pedal_walk_bars`/`pedal_scale_bars` |
| dances (bourree, hornpipe, minuet, sarabande) | GaitVariant type only (`lanes` replaces `walk_targets`/`walk_window`, C14) | unchanged; **no compose**: every dance is SHELVED (`constants_taxonomy.py:110-115`, refused by `brief/vector_resolver.py:73-95`), and the 2026-09-21 ruling bars even a confirming compose (`constants_taxonomy.py:78-82`). The refusal sits in the CLI every confirming compose goes through (`tools/compose.py:218-223`); the engine stays able to compose them (`vector_resolver.py:80-84`). The periodic Form's five machinery tests (`tests/{gait,periodic,render_outputs,tempo_term,assembly}_test.py`) are the dances' only composes; `periodic.py:268` builds `GaitVariant` without the walk fields |
| chromatic probe (`src/chromatic/panel_render.py`, run by `tools/chromatic/generate.py`) | `panel_render.py:72-91` builds the specs; `realizer/realize_authored.py:45-64` builds the one-span plan and runs realize_span's pedal path with an empty carry | `realize_authored` builds the probe's one-span SpanTexture (phrase_index 0, C6); `tests/chromatic/compose_test.py:13` imports the spec builder; no behaviour claim |

'Unchanged' means note-identical. From C4 every genre's `.brief` gains a `texture:` line (`''` off the three presets; `brief_dump.brief_mapping` writes every field) and every engraved header's `brief` stamp changes (`annotation/provenance.py:27-32` hashes `astuple(brief)`). That is wider than R3's acceptance of the `texture` key for texture presets (§9). Dropping an empty key in `brief_mapping`, as it drops `instrumentation` under a consort (brief_dump.py:69-70), would keep other genres' `.brief` text but not their hash. **Decided at C4 (2026-09-23, under the operator's standing delegation): the key is dumped like every field.** The `.brief` is the piece's full provenance record (D003, #0506), an empty `texture:` line records that the genre names none, and W3's `cadence_vocabulary` set the precedent of a new field reaching every `.brief`. The header stamp is written only into a PDF compose's annotation.

**New at N>=3:**
- planner: companion_rhythm_source.py, companion_arc.py, hold_pattern.py;
- realizer: companion_search.py, companion_line.py, companion_held.py, companion_filters.py (no companion_quote.py: Q3), pedal secondaries in the pedal orchestrator;
- driver: driver_capability.keyboard_union_seat;
- checker: piece_checker_spacing.py, piece_checker_hand_span.py;
- cadence: the holdability field on the actuator_voices row and its reader in the shared walk, read by `draw_retrieved_final` and `final_coverage.final_drawable` alike (ruling (i); S3e);
- data: genres/prelude3.yaml (`metre_exclude` over the six non-4/4 pool metres), prelude4.yaml; mined/preludes_3v/*, keyboard_4v/*.

Each new module <= 80 statements and each function <= 30, measured directly.

**M008 pressure** (HEAD `00dd0d069`, counted with `check_m008._statement_lines`; measured before EVERY stage's gate, not at S1.0 only)
- **The cap binds only a module added after the cutoff.** `CUTOFF = "2026-06-29"` (`workflow/tools/lawcheck/gitdate.py:48`), and `check_m008.check` returns `[]` for an older module (`check_m008.py:82-83`). brief_resolver (added 2026-03-15), piece_checker and formal_planner (both 2026-06-10) predate it, so keeping them additive is a choice, not the law. Every other module below binds.
- **register_driver_step 80, at the cap (`run_register_plan` 22):** C8 nets 0 (the frame draw leaves for formal_planner and `RegisterPlanResult.frame` is dropped); the lane projection moves to register_lanes.py (about -17, C14); C17 re-keys `_stamp_close_handover`'s gate one-for-one.
- **cadence_retrieval 80, at the cap:** line-source rows in cadence_line_sources.py; the dispatch saves 2 and `_appropriate`'s dead N-branch 1, so C15 nets <= 0; provenance on RetrievedFinal outside it. `cadence_retrieval_voices` 69 and `final_coverage` 8 read the same rows.
- **prelude_arch 79 (`_phase_spans` 22):** its render loop moves to span_render_loop.py and its owner emission to device_schedule_owner.py at S1.0; C1 lands before C3 and C5.
- **device_schedule_model 78 (`build_spans` 28):** the render loop and the stamp-chain extract free room before the owner call adds 1 to `build_spans`.
- **cadence_gesture_render 78 (`render_retrieved` 28/30; 29/30 since C22):** the row-keyed duration and seating read goes into `_render_voice_line`'s caller data, and the line-count test (`:194`) is re-keyed one-for-one; no new statement in `render_retrieved`.
- **spun_peer 75:** the D011 key is already on master (#0381), so S1.0 adds nothing; S1.1a deletes the window-None path *(done: still 75, the required `window` a signature change and the rank one statement for one)*.
- **staff_assign 72 (`_grand_staff` 27): touched** by C20's one argument through `assign_staves` to `_grand_staff`; the planned homes live in staff_home_planned.py.
- **build_running 79:** untouched; it names no voice.
- **device_schedule_device_isa 72:** the owner builder and its four helpers leave for device_schedule_owner.py.
- **register_frame_load 72:** the rank schema goes in a sibling.
- **register_script_costs 63:** the inert hooks add about 3 (C11). *(Built: 68, the hooks' three fields and the `free_voices` guard.)*
- **Near or below the cap, measure at each gate:** domain_brief 72, domain_plan 71, constants_figuration 67, realize_span 67, domain_register 58, register_script_solve 54, domain_plan_figuration 32, span_frame 28.
- **brief_resolver 99 (`resolve` 28/30), grandfathered:** the texture parse is a sibling called from inside an existing keyword expression in `resolve`, adding no statement.
- **piece_checker 34 (`check_piece` 30) and formal_planner 58 (`plan` 25), grandfathered:** the runner-seat keyword is passed straight through, and the frame draw adds one statement to `plan`.

## 13. Doc drift owed in the build commits, and drift observed at HEAD

**Owed:**
- `docs/Tier3_Design/prelude_voices.md` rewritten from this design as built.
- docs/Tier4_Specs/register_authority_specs.md:
  - §13.7/§13.8 notes: the class-grain nodes with the derived half; plan-hard seat clearance; the legacy plan-less regime retired *(DONE at S1.1a, §13.8 items 2b and 4)*; per-(bar, w) rows; prelude_arch on the plan *(DONE at S1.1a, §13.8 item 1)*;
  - the rank-row artefact schema;
  - one ladder for every chain;
  - §13.11 cross-reference: gather stays inert at every N.
- register_authority.md §6.8(iv): hands are derived feasibility.
- spun_peer.py:78-83 docstring: strike rules are plan-recorded family data.
- support_seat.py's `support_octave` and `pair_seats` comments (spun_seat.py:56-103 and :150-156 before C10): relaxation and legacy regime gone *(the legacy regime DONE at S1.1a, `support_target` and the module's lift comment; the relaxation DONE at S1.3 B2)*.
- spun_vertical.py:90-111 docstring: note-level clearance stays ranked; seat clearance is plan-hard.
- spun_gesture.py:186-190 comment: `elaborate` no longer gates companion semantics.
- prelude_arch.py:50-56 docstring (seam veto on; register plan) *(both DONE: the register plan at S1.1a, the seam veto at S1.1b)*.
- ~~register_ladder.py:1-13 docstring: one rung list; only the scripted chain climbs it, and only its gate refuses (since `59cfc1a03`).~~ DONE at C24.
- ~~register_driver_step.py:1-13 docstring (the frame is drawn in formal_planner; the script is read by the prelude family's render).~~ DONE at C8 (the frame) and C24 (the readers).
- ~~spun_carry.py:35-37 "strictly two-voice".~~ DONE at S1.5b R0: the module is deleted, and `seam_carry.SeamCarry` carries a tail per voice of the piece.
- ~~realize_companion_draw.py docstring (the pick is planned).~~ DONE at C21.
- ~~cadence_gesture_render.py:189-199 comments (the two-line test is :194); cadence_retrieval.py:1-78 module docstring, :164-179 (`_appropriate`) and :289-306 (`draw_retrieved_final`) docstrings; cadence_retrieval_voices.py:3-14; final_coverage.py:1-13 (line-source rows, not voice count).~~ DONE: the retrieval and coverage docstrings at C15/C16, the render's comments at C22.
- ~~base_recipes.yaml:70-87 D.trade comment (the row is :88): `swap_period_bars` and `swap_halves_at` remain the one home of the ear-ruled N=2 clock, and the preset's `clock` references them (RQ2). They move into presets only when S2 adds N=3 rows.~~ DONE at C21.
- ~~constants_two_voice_texture.py:50-53 comment (2.27 is N=2 clock data, which the preset's `clock` references from here under RQ2; it is a different quantity from the turn ratio).~~ DONE at C21.
- voice_instrument_model.md:56 (R11); nvoice_checker_rules.md decision #6.
- harmonic_planner_dominant.py docstring.
- ~~harpsichord.yaml reach header (R8)~~ DONE at S2.2: the header states that the file's 10 is the general hand span, and that texture presets declaring `inner_seat` plan and render at R8's 12 through `inner_seat_reach`. *(Restated at the parts core's K8: R8's 12 is judged only through `playability_body_reach.body_reach`, the span its caller states, read today by the kept census tools alone until KB3.)* harpsichord3.yaml header (owed). *(2026-12-07: `harpsichord3.yaml` no longer exists; the keyboard consorts were consolidated into `data/consorts/harpsichord.yaml`, whose `three_fixed` layout carries the three-part formation `keyboard_3_rh`, 220d8dae1.)*
- ~~Tracer legend~~ DONE at the parts core's K9a (generated from the formation's labels and part count, `tracer_tree.legend`; `nvoice_parts.md` S10.6 item 94); humanisation.md §1.3.
- ~~domain_plan_figuration.py:36-41 M008 comment.~~ DONE at C5.
- unified_close.md: the 4-voice claim (:335-340), and the draw, seatability and render splits on `voice_count` or the line count (:100-101, :113-115, :123-128), which read the line-source row. prelude_break_plan.md: B3 refit (f) is kept per family (:743); A2's migration seam (:419-424) and B6's per-sub-block restart (:907-909) belong to the OwnerSchedule, not `_swap_roles`.
- ~~data/genres/_readme.md (`texture:` key).~~ DONE at C4.
- **From the S1.0 build plan (2026-09-23; every cite read at `00dd0d069`):**
  - Tier 1 (all three DONE at C4, 2026-09-23 -- save grammar.md's `FormalPlan.register_frame`, which arrived at C8 and was added at C24; the term is **owner**, `carrier` kept in its established names):
    - `vocabulary.md` §4 (:80-93), which defines none of them at HEAD, gains owner, turn, tenure law, runner and texture preset. It reconciles **owner** with the fingerprints W6 **carrier**, which is the same idea: which voice carries per bar (`fingerprints_w6_episodes.md` §3.5, :397-402, "the carrier's per-bar role exchange"; `EpisodeTexture.carriers` on the parked W6 branch, deleted 2026-09-28). That idea is already spelled carrier in `mix/mix_resolve_carrier.py:1`, `render_mix.md` §4.1 (:340-350) and the carrier swap (`CARRIER_SWAP_COPRIME_BARS`). W6 §5's release and arpeggio carriers are realisation paths (`render_carrier_ladder`), a second sense the entry keeps apart. One spelling wins and the other docs follow it.
    - `grammar.md`: the genre production (:195-298) gains `texture:` (one preset name; `/`, `\`, `.`, `..` refused). A TexturePreset production is added for `data/grammars/device_schedule/textures/*.yaml`. `ResolvedBrief` (:127-150) gains `texture`; `FormalPlan` (:117-125) gains `owner_schedule` and `register_frame`.
    - `definitions.md`: the preset names, kept apart from §Textures (:779-784, `polyphonic` / `homophonic`), which uses the same word.
  - Data readmes:
    - DONE at C4: `data/grammars/device_schedule/_readme.md`: the `textures/` presets. `swap_period_bars` / `swap_halves_at` (:103-105) are the N=2 clock the preset references (RQ2). The contract's swap switch-off (:110-113) is `period_pair` with the contract zeroing swap (device_schedule_contract.py:49-53).
    - `data/cadences/_readme.md`: `line_sources.yaml`. The two-voice / three-or-more split (:113-116) and the `final_drawable` request (:121-122) read the line-source row.
  - Code docstrings and comments:
    - final_seat.py:13-19 and cadence_final_draw.py:160-161: the shared seat and the body floor are the line-source row's flags, not the line count;
    - device_schedule_device_isa.py:113-119 (`lead_role` retires into the owner slice) and :162-166 (`_spin` reads the slice); :300 moves with `_bass_led_bars` into device_schedule_owner.py and is fixed there (Observed below);
    - mix_resolve_carrier.py:12-13: `lead_role` is scheduled by the OwnerSchedule, not `_swap_roles`;
    - spun_elaboration.py:24, relief_schedule.py:11,14 and constants_two_voice_texture.py:63-64,70: the role period and the coprime key's one reader are the `period_pair` law, not `device_isa._bass_led_bars`;
    - domain_form.py:78-83: the script is keyed (voice, bar, window), and `register_frame` and `owner_schedule` sit beside it *(done: the frame at C8, the owner schedule at C3, the key at C12)*;
    - domain_cadence.py:68-70: praeludium declares `register_slice` too (praeludium.yaml:16) and is stamped, so "today invention and prelude" is false at HEAD; from C17 the stamp needs a gather for every present voice *(done at C17)*;
    - register_script_solve.py:7-8: the edge is seam displacement only (`_edge_cost`, :64-65). The SEPARATION term it names is recorded REFUTED at :18-26, so the docstring is false at HEAD; C11 touches the module *(done at C11)*;
    - emission/bass_rhythm.py:38-40: the walk voice is the caller's `holder_voice`, not `1 - lead_voice`, once C6 wires the detector (RQ16). Until then its :8-10 claim is false: realize_span.py:220 passes `drone_holder=True`, and has since 398af4af6 (done at C6);
    - data/genres/sinfonia.yaml:14-20: from C9 the frame is rank-rowed (`schema: ranks`, `RegisterFrame.inner`), not a 2-voice upper/lower family *(done: the comment states the row schema since the parts core's K7, and since K8 no `RegisterFrame.inner`, which K8 deleted)*;
    - staff_excursion.home_staff (:46-55): the home is the planned rank home where the plan states one (C20), and the median otherwise *(done at C20)*;
    - vocab.voice_full and `_VOICE_FULL` (annotation/vocab.py:24-25, :116-118): names come from the layout (C19, RQ6) *(done at C19; since the parts core's K12: `voice_full(voice, present)`, the present parts' ascending tuple)*.
  - Specs: render_mix.md:345-346 (the carrier's `lead_role` comes from the OwnerSchedule); notation_output.md:412-413 (the home staff is the planned rank home) *(done at C20)*; canon_engine.md:1203-1204 (`bar_shape_repeat` reads the runner seat where a SpanTexture states one, C18 and RQ5; a canon states none and keeps the highest-mean lead). unified_close.md and prelude_break_plan.md are listed above.
  - Tools: tools/mine_cello_prelude_checkcal.py:193-194 (`bar_shape_repeat`'s lead is the runner seat where a SpanTexture states one). *(That tool was deleted with the cello weave, `cello_prelude_passage.md` §5.5, 2026-09-25.)*
  - The name clash: "Q1" means two things. It is §9's Q1 (the before/after compose read, ruled (c)). It is also register-authority's Q1 of 2026-08-27 (register_authority_specs.md:801, :1209; the figuration gate, register_driver_step.py:98-105). Qualify the register-authority uses still bare (§1's rulings list, §10 S1.0) by name, as §3.6, §4.5's gate and the Observed list below do.
- **From S0 (revision 5):**
  - `data/mined/_readme.md` names each `nvoice/` topic;
  - #0405 is amended to name BWV 966 as well as 873 (the work key is A minor, the movement C major);
  - #0471's cause is rewritten: a unison is stored once in the source MIDI, not a loader fault;
  - #0404's scope gains the span-stratified carrier result (§3.5, §3.2);
  - the cadence_retrieval.py:229-237 docstring says the gate exempts a retrieved span from "the grid chord checks". The checker scopes out only chord_not_stated, unrooted_arrival, and internal unprepared_dissonance and masked_resolution (piece_checker.py:138-143), not `unwarranted_chromatic`, which is the kind #0406 fired (that finding closed 2026-09-21 with #0425's re-cut; the checker scoping reading stands);
  - BWV 847.1 bars 30-32 (top voice to G#6, source max 92) are triaged as a possible octave displacement in the source MIDI;
  - the `bach_finals.json` `bwv: "126"` is BWV Anh. 126 for any printing reader.
- **From S0's fix workflow (revision 6):**
  - the owed `src/` and committed-tool name promotions, and the duplicate constants still to fold into `nvoice_corpus`, are listed in §10 S0 "Still open"; each is S1 work;
  - a finding is owed on the mid-movement metre-change hole outside `nvoice_corpus` (§10 S0);
  - three artefact-note corrections that move no number: `mine_b3_change_beat`'s re-stage note says "882 staged cells" where the file holds 872 measure cells beside 10 bar-kind rows; `mine_texture_grammar`'s write-up says "six module-level tables" and names seven; `nvoice_checker_calibration.py:142-147`'s prose calls the range expectation "PRE-STATED" (§4.11 states the requirement and reports the firing, but no pre-run 0-firing expectation) and its :155-156 comment calls CANNOT_RUN "kinds whose tier would list them", though three of the five are warnings.

**Corrected in revision 6** (revision 5 errors, each corrected against a staged artefact):
- "the +-7 state leash cannot flip the result" (§4.5): REFUTED — median outer span 12 leashed, 24 unleashed, and all 192 state cells move a measure;
- "A2 and R7(b) floors come from different bar sets" (§4.5): reconciled, both staged per bar set, and the design reads `all_sounding_bars`, where top->mid is 0.0 and mid->bass 1.1;
- "no check has been made that the analysis pipeline's bar numbers match the geometry for movements with an anacrusis" (§3.5): the check is made — 140 movements, 156490 notes, 0 disagreements, 49 with an upbeat — and the corpus-wide disagreements are all mid-movement metre changes;
- "runner changes not anchored to harmony (NOT yet measured)" (§4.3): measured — it holds at N=3 and is refuted at N=2 on prel2fig (p .0057, confounded with a bar period);
- §3.4's residual, holdability and range rows quoted one target source without naming it: they are now named, and the RULED rows differ between sources (R10(a) 8/7/11 at fig13_ranks against 9/7/11; R8 .6224 against .5803 on the 2026-09-23 re-stage);
- "fig13 rank targets give the same |residual| p90 and R8 .844-.853": true of the POOLED row only;
- the hold exchange's ".438 (n=32)" and ".516 (n=64)": re-counted with the state reset at owner changes to .452 (n=31) and .500 (n=62), over 149 rows;
- R7, R10, the close playability question, R15, R11(iv) and P3 printed as OWED: all six are ruled (§9).

**Corrected in revision 5** (revision 4 errors):
- §3.4 and §6's finals tables (false at HEAD after P2);
- "at two lines this IS `_octave_shift`" (true only when the top line spans <= 24 st);
- §3.5's rank-schema figures (-0.16 / -0.66 were motion2's);
- "the 96-id preludes slice" (92 staged, 102 live);
- the R7 census inference (refuted);
- the §4.6 3v-inside-2v profile test (fails its own N=2 control);
- "S0 re-runs §3.4 with draw_voices" (the census reads production `final_drawable` and the walks);
- the approved-seed referents (void since P2);
- the minor refusal at resolve (HEAD already has it);
- FACT citations re-anchored to `7f1345eb`: spun_seat +1, device_schedule_model +9, spun_vertical +10, cadence_retrieval and base.py restructured.

**Corrected in revision 4** (revision 3 errors):
- N=2 strike, root and suspension rows (§3.6, §4.6);
- window-grain DP (S1.2 withdrawn);
- the per-chain ladder and ladder frame redraw;
- "N=4 needs no new stage" (§6);
- "halving None at N=3" (undecided);
- "L021 forbids keeping the relaxation" (L021 names R014 relaxations as sanctioned; the relaxation's deletion is justified by plan-hard clearance and the census instead);
- prelude_arch's quality want described as inert (vii° bars carry a quality tone);
- the `RankFrame` type (RegisterFrame already serves);
- "the imitative chain is report-only" (its ladder terminal refuses).

**Observed at HEAD, outside this design** (outstanding-list candidates, not fixed here):
- `_bass_led_bars` docstring (device_schedule_device_isa.py:300): "a swap of 4 gives 1 and 5" contradicts its key, which returns 2.
- piece_checker_dissonance.py:100-104 says "briefer than an eighth"; `PIECE_VERTICAL_MIN_DURATION` is 1/16 (constants_piece.py:83).
- register_ladder.py:9-11 calls the figuration terminal "best-effort placement", but register-authority's Q1 gate asserts on a scripted plan (register_driver_step.py:104-105; the assert is plan_invariants_register.py:30).
- spun_gesture.py:189 names a `wtc_prelude` genre that has no genre file.
- spun_suspension.py's module docstring (:1-18) and the `_suspension`, `spin_bar_suspension` and `_suspension_support` (deleted at the parts core's M1) docstrings (:74, :120, :186) say the suspension "lives at the downbeat". Since B3 it fires at every chord window's first strike with a carried pitch (:145-153, `j == 0` over `window_strikes`, :191; spun_request.py:73-79).
- `solve_placements` raises a TypeError (register_script_solve.py:93, when a span before the last has no states) or a ValueError (:99, when the last span has none), not an L030 refusal. Unreachable at HEAD because every DPSpan builder asserts non-empty seats (register_script_costs.py:69, :170; episode_band_seats.py:92), but live once hooks exist; the assert lands with the hooks in C11 (RQ12). *(Done at C11.)*

## 14. The arch second voice DEVELOPS (2026-11-16, his ear)

**His ear** (arch C/1002 and Dm/1003, both on the planned key journey, harmonic_journey_spine.md S9): *"both pieces
start naively. after stating the arpeggio idea, C_1002 moves on to more complex rhythms and melodies. Dm_1003 just
keeps repeating the same idea ad nauseum, just changing hands."*

**Measured.** The FIGURE never varies in either piece: every figure bar is `111113111113` (16ths). What differs is
the SECOND voice, the hand not carrying the figure:

| Seed | Metre | Peer density drawn (x median) | Restate | Second voice after the head |
|---|---|---|---|---|
| C/1002 | 4/4 | 1.48 | 0.46 | 8th and 16th counter-melodies, many rhythms |
| Dm/1003 | 2/2 | 0.98 | 0.73 | crotchets and minims |
| C/1000 | 2/2 | 0.95 | 0.06 | crotchets and minims |
| Am/1001 | 3/4 | 0.28 | 0.15 | mostly long notes |

Three of four plod; C/1002's development is a LUCKY DRAW. Nothing in the arch plans that the second voice grows:
its level is one per-piece scalar from the whole mined population (`stamp_peer_grammar`: 251 movements, density
0.14-1.0), and a median or low draw keeps it an accompaniment throughout.

**And in 2/2 it is held to crotchets by notation.** Dm/1003's DRAWN patterns are busy (bar 17 draws slots 0, 2, 4, 6,
10, 12, 15; probe of `stamp_peer_grammar`), but it sounds three notes (`484`). `spun_peer_grid.figure_grid` (Bob's
"the left hand limps", C3 S17) keeps an onset off the metre's SUBDIVISION only inside a run at the figure's own
speed, and reads the NOTATED levels: in 2/2 the beat is the minim and the subdivision the crotchet, so every drawn
quaver is dropped. At his 2/2 Andante floor (half = 32, ruled 2026-08-19) the crotchet lasts as long as 4/4's at 59:
the same music in time, held a level coarser by its barring (the #0486 class: "a bar is a unit of notation, not of
time"). The 2/2 rate table is also Bach's ALLA BREVE (quaver slots ~0.35, semiquaver ~0.1, against 4/4's ~0.58 and
~0.2-0.28), measured where the minim moves fast.

**What the goal requires** (his sentence is the spec): after the head states the figure, the second voice MOVES ON
-- into more complex rhythms and a line of its own -- on every seed and in every metre the arch draws; the head may
stay the plain statement it is (BWV 846 opens so).

**Design.**
1. **The development is a PLAN FACT, from Bach's curves.** The rising sub-population's curves (`PeerRhythmTable.
   rising_shapes`, 87 movements) are normalised and multiplied onto the piece's drawn level -- which may sit far
   below the movement the shape came from (Am/1001: 0.28x the median under a shape whose source runs about 0.8x).
   The arch FLOORS its level at its source movement's own (`rising_curves`: shape and level from one row): a Bach
   shape is sounded at no less than the level Bach sounds it. A draw above the floor is kept (C/1002's 1.48x, the
   one he liked, is unchanged). Measured first: reading the ABSOLUTE curve outright puts the head at 0.83x and the
   last third at 1.11x the median (quartile medians) -- which would TAME C/1002 -- so the floor, not the curve.
   (The rate table, the coins and the rhythmic unit stay as they are.)
2. **The peer's grid reads the FIGURE's levels** (his choice, 2026-11-16: "change the peer grid"). C3 S17 measured
   Bach's slower voice UNDER A FIGURE (no 16th under an 8th figure, syncopation .015 under a 16th), so
   `figure_grid`'s beat and subdivision are four and two figure values wherever those are finer than the notated
   level and divide it: 4/4 and 3/4 at 16ths unchanged, 6/8 keeps its dotted beat (a crotchet does not divide it),
   2/2 at 16ths takes the crotchet beat and the 8th subdivision its time already has. Shared with `prelude`.

**Prediction** (four seeds, two major and two minor, one compose at a time): every piece 0 checker ERRORs; Dm/1003
and C/1000 (2/2) sound 8ths in the second voice through the spin where they sounded none; Am/1001's second voice
attacks more per bar in the spin than in its head; C/1002 changes little (its level is above its floor, its metre
4/4).

**Measured** (one compose at a time, output `develop/`; the second voice per bar, and its share of notes an 8th or
shorter), before -> after:

| Piece | Floor | Head | Spin, first third | Spin, last third |
|---|---|---|---|---|
| C/1002 | kept (0.889 > 0.5) | 2.8, 18% (unchanged) | 9.3, 94% (unchanged) | 9.1, 95% (unchanged) |
| Dm/1003 | kept (0.586 > 0.438) | 2.8, 0% | 2.5 -> 3.5, 0% -> 43% | 4.0 -> 4.4, 12% -> 29% |
| Am/1001 | raised 0.167 -> 0.5 | 1.8 -> 2.0, 0% | 3.4 -> 4.0, 74% -> 69% | 3.1 -> 3.5, 80% -> 71% |
| C/1000 | raised 0.571 -> 1.0 | 1.8 -> 3.8, 0% -> 27% | 3.1 -> 6.6, 28% -> 75% | 2.8 -> 6.9, 14% -> 76% |

The prediction held, 0 ERRORs each. Dm/1003 develops but stays under half C/1002's activity: its draw is above its
floor and the 2/2 rate table is the alla breve's. The grid change reaches `prelude`'s 2/2 pieces too; none was
composed here (E012's four went to the arch).

Bob read Dm/1003 and C/1000 blind: no BLOCKER in either. Both name ONE recurring cause of what is left: the spin
TRADES two fixed textures (the figure in the right hand; a slow tune over the figure in the left) in about three-bar
blocks -- "going round the block" (Dm/1003), "the changes are swaps, not growth: no rise in register or density"
(C/1000) -- and the figure itself never changes. The three-bar trade is `SPIN_SWAP_BARS`, his ear-tuning of
2026-08-19. Dm/1003 he reads as developing "partly"; both build to the pedal flourish and close thin. Renders of
Dm/1003 and C/1000 in d:\downloads\serenda\prelude_arch_develop\ for his ear.

**His ear on that Dm/1003: "still too placid".** Its draw (0.586) is a typical Bach prelude's (the 22 preludes in
the table: median about 0.58, the whole population 0.6), yet it realised 4.4 notes a bar under a figure of twelve:
the 2/2 RATE table (per-bar rates summing to about 5.2 attacks against 4/4's 7.0 over the same sixteen slots) is
read by the barring, as the grid was. 3. **The rates read the metre whose notated levels are the figure's**
(`peer_rhythm_source.rate_metre`): a 2/2 at 16ths, held to 4/4's levels by the grid, reads 4/4's rates; an 8th
figure in 2/2 and every metre the figure leaves keep their own. The coins stay the piece's own; only the thresholds
move. Recomposed, 0 ERRORs (output `rates/`): Dm/1003's spin 3.5 -> 4.6 and 4.4 -> 6.5 a bar, 8th-or-faster 59% and
77% (C/1002's 9.3 and 9.1, 95%); C/1000 9.4 and 11.5 a bar -- near its figure's twelve, read for lockstep.
Bob, blind, no BLOCKER in either: Dm/1003 "lively ... develops, audibly ... a real journey with a shape, not
wallpaper" (FLAWs: the bare two-note close, b35-36; the struck F2 neighbour under E major, b4; a pedal that turns
dominant only at b32); C/1000 never in lockstep ("the hands interlock: one runs while the other moves in quavers";
FLAWs: thirty bars in G with C reclaimed in three, the middle circling with literal repeats, a hollow close).
Renders in d:\downloads\serenda\prelude_arch_lively\ for his ear.

