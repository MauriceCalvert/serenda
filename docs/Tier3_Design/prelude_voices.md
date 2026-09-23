# Prelude voices: runner and companions on one N-voice path (2, 3 and 4 voices)

## 0. Status

- **Revision 9 (2026-09-23). S0's N=2 CENSUS HALF, (i)-(viii), is BUILT and staged** under
  `data/mined/nvoice/plan_census_2v/` by `tools/census_nvoice_plans.py`, over 82 plans (prelude 1-24,
  toccata_prelude 1-8, prelude_arch and invention 1000-1024) on master `aec053330`. Every pre-registered band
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
  `tools/nvoice_rank.py` states. Shared vocabulary folded with it: the companion class
  `runner`/`principal`/`secondary` and §4.4's `principal_rank` rule had three homes and now have one
  (`nvoice_rank`), and the p10/p50/p90 quantile had two implementations and now has one
  (`texture_grammar_stats`, which `mine_register_common` delegates to unrounded).
- **Revision 7 (2026-09-18). The SELECTION DATA left the code (operator ruling); P1 and P2 done; S0's corpus half built, its defects fixed and re-verified, uncommitted; all six S0 rulings taken; no src built.**
  - **Operator, 2026-09-18, verbatim:** *"tools
voice_corpus is a huge hard-coded mess, this must be yaml data, not code, the follow-up aim is to make the entire engine n-voice capable for all genres. fix this first."* Done, and §10 S0 records it: **`data/selection/`** holds the pinned populations with the recipe that re-derives each, and the bar-role thresholds, selection families and named selections that judge a movement; `tools/nvoice_corpus.py` is a 26-statement FACADE over sixteen siblings, each under M008's cap, and its opt-out marker is gone. **No measured value moved** -- every population reproduces on its design bar count and every population row is field-for-field what it was, and 62 of the 66 staged artefacts are identical bar the corpus stamp, the other four differing only in a cite string, a finding number and the Q4 waiver's single spelling.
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
    4. **No new frame type.** `RegisterFrame` is already keyed by voice (domain_register.py:52-58). Only `draw_frame`'s `_VOICES` (register_frame_draw.py:117) and the artefact schema are 2-role.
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
    - `mine_register_frame_ranks.py` + `register_frame_ranks_load.py`;
    - `census_nvoice_seats.py`;
    - `mine_quote_class.py`;
    - `mine_sequence_trio.py`, `mine_companion_profile.py`;
    - `nvoice_finals_census.py`, `nvoice_checker_calibration.py`.

    Each tool has a `*_test.py`. The repo miners (`mine_register_*`, `extract_peer_rhythm`, `feature_calc_inner`) were read and not reused: they are 2-role readers whose definitions differ from §3's.
- **A shelved route kept out.** `DPSpan.event_target` stays inert at every N. docs/Tier4_Specs/register_authority_specs.md §13.11 shelved the gather pull on 2026-08-28.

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
   - prelude and toccata_prelude;
   - prelude_arch, which runs the forked realizer (FACT): the plan-less seat, spun_seat.py:150-166; the per-span reset of the previous companion pitch, spun_gesture.py:123; and companion semantics gated on `elaborate`, spun_gesture.py:126, :139, :185-187;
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
- N differs only in data (the texture preset, the texture grammar, the frame's rank rows) and in how many companions that data seats.
- N=2 is the degenerate call: one runner, one principal, no secondaries.
- Where the ruling's genres differ from each other, the difference is Form data (a tenure law, a strike rule of a material family), never a regime keyed on voice count.

**What the path plans.** Every non-runner voice's plan is decided before any note exists: role, presence, strike rule or articulation, pitch-class claims, register seat and contour goal.
- The runner's register comes from its trajectory (S13.7).
- The runner's owner schedule is a planner object, built before any device is realised.
- The realizer renders all voices inside one chord-window loop, shared by both models:
  - the runner is the only frozen voice;
  - the principal is rendered by its ear-approved family;
  - at N>=3, secondaries are placed by one prioritised, conflict-directed search (R9(a));
  - all voices are spelled once.

**The one idea: the texture is a plan object over seats, at every N.** For each figuration span, every seat is one of:
- R: runner;
- C: companion line;
- H: held;
- T: tacet.

Each non-runner seat is also classed:
- **principal:** the register bass unless it runs, otherwise the top. It keeps the ear-tuned 2-voice material family at every N.
- **secondary:** every other sounding non-runner seat.

A pedal span's principal carries a class per bar (drone H or walk C), because HEAD draws the holder per bar (realize_span.py:151; realize_companion_draw.py:33-43). At N=2 the plan is PRODUCED for `prelude`, `toccata_prelude` and `prelude_arch`, for example:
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

**S0 (fig13 = the 13, 476 bars; `texture_3v`, `frame_ranks_3v`; fig3 = all 14 reproduces revision 2 exactly).** Where S0 moved a revision-2 number, the S0 value is given beside it below.
- **Selection:**
  - The live base holds 43 three-stream movements, where revision 2 counted 41. The extras come from the #0461 cello preludes and the newly genre-labelled 897 and 921-923; each is listed with its verdict in `populations.yaml`, and none is accepted.
  - 23 are accepted and 14 are figural.
- **#0405 sensitivity** (fig13 without 873 and 966, 11 pieces, 397 bars): no reported conclusion changes (dock 5 of 6 negative, turn ratio 1.59, secondary P(attack | tie legal) .141, 27/36 role cells back off).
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
  - **Late shortening NOT supported, so N=3 halving is None.** The pre-stated per-piece sign test gives late>early 3, late<early 2, p=.50. Tenure by third: 2.45/1.90/1.76, or 2.56/1.90/1.76 with the first turn excluded. The first turn is longer in 3, shorter in 3, equal in 7. fig3's first-third 3.22 is 846's 34-bar turn.
  - **Turn ratio for b(P): 1.60** (mean top lone tenure / mean bass lone tenure; median ratio 1.5; per piece .83/1.2/2.73). #0405 run 1.59. fig3's 1.94 is inflated by 846.

**Register**
- Per-piece homes: top 72.75, mid 65.75, bass 54.
- Bar-median gaps p10/p50/p90: top-mid 3/8/16; mid-bass 4/10/20; outer 12/19/28.
- The middle docks 4.75 st lower within a piece when the top runs.
- Apex fraction: top .65, mid .54, bass .47. This is the LAST occurrence of the highest pitch. §3.5's apex is the first occurrence, and the frame artefact's `apex_frac` is M1's first attaining body bar.
- **S0 rank frame on fig13** (`frame_ranks_3v/register_frame_ranks.yaml`, loaded by `register_frame_ranks_load.py`, `floor_exception` Q4 stamped):
  - Homes, rank schema: 73.0 / 66.0 / 54.0. M1 schema: 72.38 / 64.84 / 53.09. #0405 run: 72.5 / 65.5 / 54.
  - Bar-median gaps p10/50/90: top-mid 3/8/16, mid-bass 4/11/21, outer 12/19/28.
  - apex_h p50 10.66 / 11.16 / 12.26; M1 apex_frac p50 .278 / .40 / .444.
  - Gather p50 **-4.254 / -4.016 / -7.493**, the LINEAR-INTERPOLATION quantile (`frame_ranks_report.yaml` `summary.ranks.*.gather_q[1]`). §3.4's close targets quote the same frame's NEAREST-RANK p50 (-4.254 / -4.177 / -7.697), which is the estimator `nvoice_finals_census` reads and the only one that seats a close. The two agree at the top rank (11 movements state a gather, an odd n) and part at mid and bass (12 each).
  - Reach p05/p95: top -5.2/+5.0, mid -6.55/+6.3, bass -9.95/+6.4.
  - **Middle dock:** negative on 6 of 7 pieces with both lone states (0 positive, 1 zero), median -6.5. #0405 run: 5 of 6, -7.25. Inside the band, but **fragile**: it passes only at the 3-bar-per-state floor the wf3 probe used. At floor 1: 8/13, median -2.5. At floor 5: 4/5. Both fail.
  - **phi(mid) by runner state** (per-piece q10/50/90): under a top runner .307/.468/.681 (12 pieces); under a bass runner .532/.693/.745 (8, thin, backoff before use); no runner .526/.651/.727 (11); mid runner .425/.68/.77 (5).
  - **Floors (Bach p10), now keyed by the BAR SET they are read on** (`register_frame_ranks.yaml` `floors.{each_floor_own_bars, all_sounding_bars}`; the reconciliation and the bar counts are in `frame_ranks_report.yaml` `floor_bar_sets`):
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

**S0 plan-grain articulation** (strong beats + window starts, fig13, tolerance 1/48):
- Secondary P(attack | tie legal) .156 (14/90); tie illegal .736. #0405 run: legal .141.
- Principal .242 / .878.
- After a legal tie, the next window start attacks .455; after an attack, .722.
- Backoff kept 2 of 34 cells; the pooled legality split carries most cells.

**S0 hold exchange** (top runner, fig13; `articulation_plan_grain_tolerance.yaml` `fig13.hold_exchange`):
- The secondary attacks .408 when the principal attacks (n=125) and .875 when the principal holds a legal tie (n=16). These two are `given_principal_state` rows and did not move.
- **`given_previous_holders` is re-counted with its state reset at owner changes** (the S0 defect, fixed): 164 rows -> 149, 12 cells -> 10. When the secondary held last it ties again .452 (n=31, attack .452 too); when neither held it attacks .500 (n=62). **9 of the 10 cells back off, and only 7 reach the pooled `(all)` row** (attack .510, tie_legal .302, rest .168; n=149): `mid|secondary` keeps its own cell (n=6, tie_legal 1.0), and `mid|neither` (n=12) and `mid|principal` (n=1) back off only as far as `mid` (used_n 19, tie_legal .526). The draw reads a per-state cell in that one place, and the pooled split everywhere else.
- Holds are exchanged, and no row now carries a holder state across a runner hand-off.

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
  - Secondary-C bars per palette metre: 2/4 31, 3/4 49, 4/4 35, 6/8 10, 9/8 1, 2/2 0, 3/8 0. In movement bars, the unit of R10's evidence: 4/4 97, 3/4 97, 2/4 119, 12/8 72, 9/8 62, 6/8 29.
  - **Pooled, now staged per unit and per candidate population** (`companion_profile.yaml` `verdicts[metre].floor_units.candidates`): in 4/4 fig13 + fig4_solo_clean gives 185 movement bars (52 secondary-C voice-bars, 47 secondary-C bars) and fig13 + trusted4 gives 3315 (1008 / 719); in 3/4, 317 (174 / 132) and 808 (218 / 168). fig13 alone misses the 100-bar floor in 4/4 by 3 movement bars (97). **R10 ruled (a) with fig13 + trusted4 in movement bars** (§9 ruling 2): that pool clears the floor in all three units at 4/4 and disagrees with fig13 on no weak slot, where fig13 + fig4_solo_clean disagrees at slot 12.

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

**Quotes of the runner** (wf3 m5b_quotes_all.py, corpus3's Q0 definition: 4-interval sign x size-class + IOI grams, lag 0-2 bars)
- Middle C: near .143 (13/91) vs far window .066 (5/76). Non-generic: 7/91 = .077 vs 2/76 = .026.
- Top C: near .197 (12/61) vs .073 (3/41). Non-generic: 6/61 = .098 vs 1/41 = .024.
- One-sided Fisher exact test, computed in revision 4:
  - middle near vs far p = .087;
  - middle non-generic p = .136;
  - top non-generic p = .147.
- **None clears a conventional test.** Any threshold written now would be written knowing these counts, so a "pre-written" test on this population is no longer possible (Q3).
- **S0 port check:** `tools/mine_quote_class.py` reproduces these 12 counts exactly, and the Fisher p values too.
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
- trusted4: 94 movements, 2702 census full bars.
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
- **Keys (#0481):** every cell is drawn at each of the 12 home keys with PRODUCTION's compasses -- `voice_layout.body_compasses`, the checker's union [29,89] for every voice on the harpsichord, as `FinalCadenceRequest` carries them, never the per-hand seats the seating reads -- and each drawn final is seated only at its own key. **No cell refuses any key.** The only key-dependent draws are 2v major 4/4's BWV 51 and 541 (not at pc 4) and 595 (not at pcs 6-9). Shares below are means over the 12 keys.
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
  - **engine**: the 5 preludes4 renders (Bb_1 4/4, F_2 3/8, Bb_3 6/8, Bb_4 4/4, Eb_5 3/4) at `output\pruned_worktrees\prelude-b3-refit\refit_confirm`. These state the ear-approved values; they are never used to accept a change (E008).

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
- Bass companion under a top runner: downbeat .929 (210/226); strong beat .862; strong beat or window start .859.
- Top companion under a bass runner: downbeat .789 (105/133; .677 strictly aligned); strong beat .709; strong beat or window start .88.
- Non-attacks: legal tie 50-75%; rest 23-40% (late entry, typically 2 sixteenths); step-down suspension 0-12%; neither <= 8%.
- P(attack | tie legal): .644 under a top runner, .488 under a bass runner. P(attack | tie illegal): .976 and .918.
- motion2: .87-1.0 at every position. Engine: 1.0 (140/141).
- P(attack | tie legal) is .49-.64 at N=2 against .11-.35 at N=3 (§3.2). A secondary's table is therefore keyed by N. The principal's strike rule stays its family's (§4.6).
- **S0 ratified:** bass runner .488 (20/41; strict .439, triad .467); top runner .644. Tie illegal .918 / .976.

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

**Scoring and range**
- `keyboard_scoring` seats every non-bass voice on the right hand (driver_scoring.py:82-86), range [53,89].
- harpsichord3 is the consort of canon_engine, canon_fifth_accompanied and canon_third_accompanied.
- `assert_in_range` checks each note against its voice's own Instrument (range_guard.py:20-31), at `render_spun_span`'s exit (spun_gesture.py:145-149).

**Clock**
- D.trade's `swap_period_bars: 2` comes from the inventions census. `swap_halves_at: 0.65` is AUTHORED (base_recipes.yaml:70-88).
- `press_bar` = round(total_bars x 0.65) (device_schedule_device_isa.py:76-86).
- `_swap_roles` alternates soprano/bass and restarts on soprano per block (:194-212). `_migrate` is at :215-225.
- `_bass_led_bars` ranks the coprime role period first, then the 2.27 ratio (:288-317). Its docstring example ("a swap of 4 gives 1 and 5", :300) contradicts its own key, which returns 2 (INFERENCE by arithmetic; wf3 m1_clock.txt confirms a bass turn of 2).
- `swap_period` returns None under `fixed_leaping_bass` (device_schedule_contract.py:49-53).
- `realise_device`'s only caller is device_schedule_model.py:290. Invention does not run the owner schedule.
- prelude_arch has its own carrier-swap arithmetic: max(2, round(spin_total / SPIN_SWAP_BARS)) segments, an even split, alternating by index (prelude_arch.py:208-226; operator ear 2026-08-19).

**Roles**
- `span_roles` binds only top/bass, with targets 64/52 (span_frame.py:54-75).
- The runner trajectory home reads `roles.fig_target` (figure_register_trajectory.py:178, :333).
- The figure's opening offset is binary on `figure_is_bass` (spun_cell.py:78-92; spun_gesture.py:169).
- The walk home is `walk_target` + `BASS_LED_SUPPORT_LIFT` 12 (register_script_costs.py:103; constants_figuration.py:247): 52 under a top runner, 76 under a bass runner.
- The downbeat root obligation keys on `fig_is_upper`, a D011 soprano/bass branch (spun_peer.py:245; spun_support.py:190; spun_suspension.py:167; spun_leapbass.py:94).

**Frame**
- `RegisterFrame` is keyed by voice index in every field (domain_register.py:52-58). The canon's degenerate plan already builds it for N voices (register_driver_step.py:228-254).
- `draw_frame` hardwires `_VOICES = ((0, upper), (1, lower))` (register_frame_draw.py:117).
- Homes are quantile draws per voice. The upper voice's apex_h and opening are quantile draws; the lower voice's come from the hull blend. Gathers come from the hull blend. The apex span uses voice 0's shape.
- The frame's feasibility redraw (rung 0) is a bounded sub-seed loop INSIDE `draw_frame`, which throws naming the infeasible field (register_frame_draw.py:122-135).
- The contracted axes are operator ruling Q1.
- Salts are `SEED_REG_*_SALT + REG_VOICE_SALT_STRIDE x voice`.
- `run_register_plan` returns None without a `register_slice` (register_driver_step.py:48-50). Only invention, prelude and toccata_prelude declare one (invention.yaml:16; prelude.yaml:23; toccata_prelude.yaml:15). Canon briefs route to `_canon_plan` (:42-43).
- The loader refuses a population under `HULL_MIN_POPULATION` 16 unless a `floor_exception` ruling is stamped (constants_planner_axes.py:84; register_frame_load.py:128-130). Precedent: invention's 15, operator ruling 2026-08-27 (data/mined/inventions/register_frame.yaml:10).

**Register DP, validator, ladder**
- One DPSpan per BAR for the walk voice only, from the downbeat slot's root (register_script_costs.py:88-112). Candidates are root octave seats inside `fig_seat_window` at reach (2,2), with a ceiling reserve (:59-85).
- The imitative chain builds per-span DPSpans over entries and episodes (:103-132).
- `solve_placements` has no empty-state path: a span with no states leaves `best` None, and the read raises a TypeError, not an L030 refusal (register_script_solve.py:174-197). `voice_candidates` asserts on an empty seat set (:57-62).
- `DPSpan.event_target` is populated by nothing (:40).
- `RegisterScript` holds one `BarWindow` per voice per bar (domain_register.py:95-128). `_reach`, `_pairs`, `_apex`, `_compass` and `_reentry` iterate per bar (plan_invariants_register.py:36-101).
- `_pairs` judges a pair only where both voices are scripted, against the constant 8 (:64-77). At HEAD the prelude's runner is unscripted, so no prelude pair is judged.
- **ONE ladder for both chains.** `apply_ladder` rebuilds the chain's DPSpans and runs the same `_RUNGS` for the figuration chain and the imitative chain (register_ladder.py:59, :74-94). Its rungs are blanket transforms (:26-55).
- **Only the figuration chain can refuse (since `59cfc1a03`).** `run_register_plan` climbs the ladder only when the plan is scripted (`scripted = bool(plan.figurations)`, register_driver_step.py:78, :85-96), and only the scripted gate asserts (Q1, :103-104). The imitative chain traces its `R4 Ladder entry` violations (:79-84) and is judged report-only, so an unprovable invention register plan never refuses the seed. The ladder's own terminal (`assert not entries`, register_ladder.py:95-97) is unreachable from production, because a scripted chain carries no entries. The trace tag (`script` / `legacy`) follows `bool(plan.figurations)` (:105-107). S0 census (ii) measures it: invention 1000-1024 trace 76 entry violations over 15 plans, with 0 rung firings and 0 register refusals.
- **The imitative script has no note reader.** `attach_register_plan` stamps the close handover from the FRAME's gather target, then returns when a plan has no figurations (register_driver_step.py:134-170). Invention's notes read only `frame.gather`.
- HISTORICAL, not a current fact: the ladder fired 0 times on Bb 1-24 at S13.8 (2026-08-27, before B3, the B3 refit, #0394 and the close-draw work). S0 re-measures it.

**Realizer**
- **Each chord window is seated on its own root.** The span loop calls `_seat` per window (spun_gesture.py:127-135, :165, :195-200). The support's target is the BAR's walk seat, `walk_targets[bar-1]` (spun_seat.py:157-164). Its octave is the nearest seat of that window's root among those clearing the figure root by 8 on its own side (:58-95, :167-180). So the half's seat is taken nearest the bar's seat: the approved B3 refit's "bass stepping into it".
- **At-or-below for a bass-led support.** A bass-led (upper) support takes the clearing seat at or below its target, falling back to the nearest clearing seat (spun_seat.py:85-94).
- **The widest-gap relaxation.** If no seat clears, the widest gap is taken and logged at DEBUG (spun_seat.py:96-103). Its docstring claims L021's sanctioned R014 relaxation.
- **The legacy plan-less target.** An empty `walk_targets` gives `walk_target`, +12 when bass-led (spun_seat.py:165-166). prelude_arch runs it.
- **Strike sets, by family.**
  - Held support and suspension: every strong beat of the window plus the window's start, whether or not the figure attacks there (spun_request.py:65-71; spun_support.py:180-196; spun_suspension.py:336-368).
  - Moving peer: every strong-beat FIGURE onset is mandatory (spun_peer.py:92). Drawn slots are added highest-rate first, capped at the figure's onset count (:95-98). A bar with no figure onset returns its downbeat (:85-86). A window starting inside the bar is always attacked (spun_dialogue.py:103-114).
  - Leaping bass: every beat, a short strike (spun_leapbass.py:80-100).
  - Parallel shadow: locked to the figure (spun_parallel.py:1-24).
- **Root obligation, by family.**
  - Held support and suspension owe the root at the first strike of EVERY chord window (`state_root = fig_is_upper and j == 0` over `window_strikes`; spun_support.py:190; spun_suspension.py:167).
  - The peer owes it only on a window that starts the bar (`is_downbeat = j == 0 and not change_pcs`, spun_peer.py:336; spun_dialogue.py:88-90). This is the B3 refit (f).
  - The leaping bass owes it on the bar's first beat (spun_leapbass.py:94).
- **The suspension is decided at render.** At each window's first strike with a carried previous pitch, the family leans on that pitch if it clears the figure, is dissonant against the sounding figure note, and resolves down a diatonic step to a chord tone at the beat's midpoint without planing a parallel (spun_suspension.py:70-108, :141-158). A span's first bar has no carried pitch (spun_gesture.py:123).
- **The peer rhythm is one seeded stream** (`peer_rhythm_source.stamp_peer_grammar`, :193-217 at 2026-09-23):
  - first, a dialogue span whose figure an operator ruling refuses throws before any draw (`_assert_served`, :189-190; 8ths in 3/8, peer_rhythm_grammar.md §6);
  - a density drawn on `SEED_AXIS_PEER_SALT`, and a tilt (:193-194);
  - a RISING shape pinned by operator ruling 2026-08-15, drawn on its own salt (`PeerRhythmTable.rising_shapes`; :199-200);
  - then one `rng.random()` per 16th slot per bar, in order, strong slots included (:204-208);
  - then the A4 seam lift sets every slot on lift bars (:216-217).
- **The peer's direction** restarts every bar on purpose (spun_peer.py:318-320).
- **The peer's scripted window** is read per BAR, for both halves of a split bar (spun_dialogue.py:80).
- **Peer candidates fall back to the seat** when the band is empty (spun_peer.py:126-137).
- **Quality tones.**
  - The peer and the suspension "want" a quality tone the figure did not sound in the bar (spun_peer.py:328; spun_suspension.py:335).
  - `quality_tone_pcs` removes root, thirds and the perfect fifth, so a diminished triad keeps its diminished fifth (theory/chord_spelling.py:65-81).
  - prelude_arch's SPIN circle includes degree 7 (constants_phase_bank_arch.py:27), so its vii° bars carry a quality tone.
- **`elaborate` gates companion semantics:** the seam carry (spun_gesture.py:126, :139), the raised-pc exclusion and the quality bias (:185-187), and the relief bars, snap and weave (spun_bar.py:114-137). device_schedule sets it (device_schedule_device_isa.py:342); prelude_arch does not (prelude_arch.py:143-146; docstring :50-56, which says turning the seam veto on "wants the operator's ear").
- **Pedal spans.**
  - The holder is drawn PER BAR by a deterministic `Dist` over `Locus.stream_index`: walk 93 / drone 7 (realize_span.py:151; realize_companion_draw.py:33-43).
  - The raw voices are exactly runner and holder (realize_span.py:202).
  - The walker token is seeded from the planned pedal pitch (:204-207).
  - Seam parallels are only warned (:218-225).
- **The spun carry holds two tails** (spun_carry.py:35-37). `_first_parallel_free` asserts on exhaustion.
- **Two model render loops.** device_schedule_model.py:386-420 renders each span and then DROPS non-figure voices in solo bars (:404-412). prelude_arch.py:354-383 has its own loop, with no solo handling.

**Close**
- **Line source by voice count.** `draw_retrieved_final` takes the #0394 landing-voice frame at 2 and actuator voices at >= 3 (cadence_retrieval.py:288-302; the >= 3 draw is cadence_retrieval_voices.py:145-206). Since P2 both walks are generators shared by the draw and by `cadence.final_coverage.final_drawable` (final_coverage.py:25-40), which keys the same `voice_count == 2` branch and is read at resolve by `brief_resolver_metre.metre_palette` (brief_resolver_metre.py:78-88).
- **Line-count rules inside the draw:**
  - the soprano lands on the tonic at 2, on any triad pc at >= 3 (cadence_retrieval.py:179-181);
  - the unwarranted-chromatic filter runs only on the 2-voice walk (:228-253, applied :349);
  - pair distinctness runs only on the 2-voice walk (:133-135, applied :344);
  - the surface filters (`closes_a_matching_body`, `keeps_running`) are shared by both walks, not keyed by line count;
  - the >= 3 walk prefers a final that sounds the third, then falls to the full set (cadence_retrieval_voices.py:145-171).
- **Seating** is keyed on `is_two_voice_frame = len(lines) == 2` (cadence_gesture_render.py:173):
  - a 2-line frame takes the whole-gesture shift and holds its last note to the barline (:113-114, :125-127);
  - >= 3 lines seat each line in its own compass, with Bach's durations (:115-119).
- **The shift** is the gathered 2-line mean when a gather target exists, else the top-floor rule (cadence_gesture_render.py:67-85). Its lowering safety checks only the BASS floor (:80-83). `gather_target` is read only at :152.
- **No HEAD genre reaches a gathered >= 3-line close.** Sinfonia declares no `register_slice`, and canons return before the handover (register_driver_step.py:48-50, :150-151).
- prelude_arch takes a template final unless its affect is running (`final_running_subdivision`, base.py:173-191); under a running affect it draws the 2-line row with no gather.
- **Resolve-time refusal at HEAD.** `metre_palette` offers only metres whose final is drawable for the piece's mode, surface and voice count, and asserts when none is (brief_resolver_metre.py:78-88). An unclosable minor key is therefore already refused at resolve. `final_cadence_request` asserts that the scoring seats exactly `voice_count` voices (base.py:206-209).

**Checker**
- `bar_shape_repeat` audits the highest-mean voice (piece_checker_repetition.py:65-68).
- Names are `{0: soprano, 1: bass}` (annotation/vocab.py:25).
- Interior spacing is defined on adjacent interior pairs only, N>=3 (nvoice_checker_rules.md:109-115).
- R015 skips a pair only below 1/16 (constants_piece.py:83).

**Imitative voice-count branches, in functions no in-ruling genre calls**
- progression_planner.py:184 withholds diminished degrees at 2 voices.
- episode_planner_register.py:64 applies pull_to_middle at 2 voices.
- episode/render_repetition.py:59 takes the certified-arpeggio path at 2 assignments.

**Other consumers**
- `tools/chromatic/generate.py` -> `chromatic/panel_render.py:24` -> `realize_authored.render_authored_arpeggio_span` -> `realize_span` with an empty carry (realize_authored.py:60).
- The frame's single planning call site is `formal_planner.py:415` (`model.build_spans`).

**P2 at HEAD** (FACT, `975e5b9e`; the wf4 drift probe against `8603c1cb`)
- **Close-draw guarantee landed.** It changed `prelude.yaml` (2/2 and 9/8 unlocked), `prelude_arch.yaml`, `toccata_prelude.yaml`, `data/cadences/bach_finals.json`, the surface filter (`finals_surface`, `common.currency`) and compound-metre tempo (6/8 and 9/8 count per dotted-quarter beat).
- **Every prelude seed 1-24 draws a new metre and close.** preludes4 seeds 1-5 now resolve Bb 3/8, F 3/4, Bb 4/4, Bb 3/8, Eb 2/4; they were approved as 4/4, 3/8, 6/8, 4/4, 3/4. Toccata: 7 of 8 seeds changed metre, including unheard 2/2 and 9/8. prelude_arch keeps its metres, but its 6/8 and 9/8 now play faster, so 1007 and 1021 were approved at the old tempo. P2 also changed the closes of invention, sinfonia, canon_third_accompanied and duetto.
- **One attack rule: `theory.cell_attack`.** A cell must attack every chord window's start. It is read by the head draw (`spun_seat.cell_seats_spans`), the panel transforms (`device_schedule_seat._rederive_cell`) and the relief gate (`relief_schedule._relieved_bar_statable`). `figure_clear_midi` asserts on a window with no figure note (spun_vertical.py:73-77).
- **Re-publishing refuses changed notes.** `tools/publish_folder.py` re-composes a folder from its `.brief` and exits 1 on a `.note` mismatch. So every pre-P2 prelude and toccata folder, preludes4 included, now fails to publish (§10 P3). A `.brief`'s stated metre is not read on a pool genre (#0478).

**M008 at HEAD** (statement counts measured with the M008 tokenize rule, `wf3/build_m008.py`)
- At or near the cap:
  - staff_assign 80 (`_grand_staff` 27);
  - prelude_arch 79, not grandfathered (added 2026-07-12);
  - build_running 79;
  - device_schedule_model 78 (`build_spans` 28);
  - cadence_retrieval 78 (cadence_retrieval_voices 67, final_coverage 8);
  - spun_peer 75 (`_ranked_peer_positions` 26);
  - register_driver_step 74;
  - device_schedule_device_isa 72;
  - cadence_gesture_render 72 (`render_retrieved` 25).
- brief_resolver 90, grandfathered, over the cap and growing (`resolve` 24/30).
- relief_schedule `_relieved_bar_statable` 27/30.
- Below the cap: realize_span 67, plan_invariants_register 61, spun_suspension 59, domain_register 58, register_script_costs 50, spun_seat 43, spun_gesture 46. (Revision 5 re-measured at `7f1345eb`.)

## 4. Architecture end to end

### 4.1 Pipeline

**Presets** (a separate file per voice count and genre)

| preset | form | contract | texture | voice_count | register_slice |
|---|---|---|---|---|---|
| `prelude.yaml` | device_schedule | swap_dialogue | `runner_companions_2v` | 2 | preludes |
| `toccata_prelude.yaml` | device_schedule | fixed_leaping_bass | `leaping_bass_2v` | 2 | preludes |
| `prelude_arch.yaml` | prelude_arch | (swap_dialogue default) | `arch_2v` | 2 | preludes (NEW key, S1.1a) |
| NEW `prelude3.yaml` | device_schedule | swap_dialogue | `runner_companions_3v` | 3 | `preludes_3v` (Q4) |
| NEW `prelude4.yaml` | device_schedule | swap_dialogue | `runner_companions_4v` | 4 | `keyboard_4v` |

prelude3 uses the harpsichord3 consort and metres **{4/4}** (R10(a), ruled 2026-09-17). prelude4 uses harpsichord4 and metres {4/4} (second-set ruling 3).

**Stages**

| # | stage (HEAD site) | every N | N-keyed data |
|---|---|---|---|
| 1 | resolve (driver.py:231) | A sibling `brief_resolver_texture.py` parses `texture:` and loads the TexturePreset, asserting its voice_count and contract equal the brief's. A spun-path Form (device_schedule, prelude_arch) without `texture:` is refused at ANY voice count. An unclosable mode x metre x N is already refused by HEAD's `metre_palette` through `final_drawable` (§3.6); no second minor refusal is built. The metre rulings — **R10(a) prelude3 {4/4}** and prelude4 {4/4} — are written as `metre_exclude: [[2,2],[2,4],[3,4],[3,8],[6,8],[9,8]]`, every other metre of the prelude pool, because a pool genre never reads its `metre:` (#0478). `metre_palette` subtracts them from the mined pool before the close filter (brief_resolver_metre.py:62-70) and asserts if an exclusion empties the palette (:73-77). ResolvedBrief gains `texture`. | preset per (N, contract) |
| 2 | scoring (driver.py:241) | `keyboard_scoring` for outer seats; inner seats ride the preset's `inner_seat` (R14; built at S3), producing exactly `voice_count` assignments (base.py:206-209 asserts it) | N=2: no inner seat |
| 3 | final draw (#0346) | `draw_retrieved_final` AND `final_coverage.final_drawable` (the resolver's metre palette) read the close line-source row for N (§4.9) | 2: landing_frame; >=3: actuator_voices |
| 4 | frame | `draw_frame` over the artefact's rank rows, with its internal sub-seed feasibility loop; drawn ONCE in `formal_planner` just before `model.build_spans` (:415) for every brief with a `register_slice`, and stored on `FormalPlan.register_frame`; `run_register_plan` reads it and never redraws | 2-rank rows (existing artefacts re-keyed); `preludes_3v`; `keyboard_4v` |
| 5 | build_spans (device_schedule_model.py:203-385) | tiling, phrases, break plan -> **plan_owner_schedule** -> `realise_device` consumes owners -> grid, auto-texture, `seat_spun_cell` -> extracted stamp chain: `handover_bars` -> `stamp_figure_register` -> `stamp_relief_bars` (content_rng, same order; keeps the `_rederive_cell` -> relief-gate order that `theory.cell_attack` relies on) -> `stamp_peer_grammar` (unchanged) -> **plan_texture** (roles, holder classes, and at N>=3 secondaries' roles, hold patterns and arcs) -> **stamp_companion_rhythms** (secondaries only) -> `apply_gather`. prelude_arch: its phase bank emits the OwnerSchedule, then the same stamps and `plan_texture`. | clock, device table, grammar |
| 6 | attach_register_plan (driver.py:322) | figuration chain: DP over class-grain nodes (§4.5) -> ledger rows per (bar, window) -> HEAD ladder -> gate -> lane door -> close handover over every present voice -> trace. Imitative material: its own spans through the same solver, ladder and validator. | rows per (N, pair class) |
| 7 | render | ONE shared span-render loop, called by both models, threads a voice-keyed CompanionState, one seam carry and solo presence. Per chord window: runner -> principal family -> (N>=3) prioritised search over secondaries -> one spell -> range guard. Pedal spans use an N-voice orchestrator. | secondaries exist at N>=3 |
| 8 | close (cadence_gesture_render.py:136-183) | whole-gesture shift whenever the gather covers every present voice; durations and no-gather seating from the line-source row | 2 lines = HEAD formula |
| 9 | gate (driver.py:362) | `check_piece`; rules keyed on pair class and calibration data | interior pairs at N>=3 |
| 10 | outputs (driver.py:370) | planned rank staff homes for texture presets; names from the layout; static mix (R12) | split per N |

### 4.2 One path: the functions and their data by N

Each row is ONE function. "E" marks an N=2 value that restates HEAD's ear-approved behaviour exactly. "C#" points to the §5.3 contradiction with Bach's N=2 data.

| function | N=2 data | N=3 data | N=4 data (S5) | N=2 consumers |
|---|---|---|---|---|
| `plan_owner_schedule` -> OwnerSchedule | tenure law `period_pair`: one-point clock P=2, ratio 2.27, halving 0.65 (E; D018 debt; C1); under `fixed_leaping_bass` swap is None. prelude_arch: tenure law `even_split` (Form data) | `period_pair`: per-piece P from fig13's trading pieces' rates (881 and 883 non-trading, §8 item 3; S0 staged q .11/.37/.54 with them in, so the trading-only quantiles are owed); turn ratio 1.60; halving None (S0) | tenure law `drawn_tenure` + owner-transition draw (new law, §6) | prelude, toccata, prelude_arch |
| rank-keyed runner binding; RootPin keyed on "principal is the register bass" (D011) | runner top or bass (= span_frame.py:54-75) | same | + inner runner ranks (S5 code, §6) | all spun-path genres |
| `plan_texture` -> SpanTexture; device table (one principal column) | principal family = recipe (E; C7); pedal holder class per bar = the same `Dist` picks (E); D.solo non-runner `dropped_after_render` until S1.4 | + secondary role draw per turn (R5) | + structural rests | prelude, toccata, prelude_arch |
| principal strike rule | per family, = HEAD (E; C2): held and suspension strike strong beats + window start; peer: mandatory strong-beat runner onsets + window start + a silent bar's downbeat, drawn slots added; leap every beat; shadow locked | same (the principal keeps its family) | same | same |
| principal rhythm | `stamp_peer_grammar` unchanged (E; C3) | same | same | same |
| secondary articulation + hold pattern, drawn BEFORE the seat solve | none (no secondaries) | S0 plan-grain table (legal .156, illegal .736); hold exchange conditioned on the principal's state (.875 vs .408) | pooled table | — |
| secondary weak-slot rhythm | none | mined companion profile of **fig13 + trusted4**, floor in movement bars (R10 ruled) | pooled 3v+4v | — |
| `draw_frame` (rank rows) | 2-rank rows = the existing `preludes` / `inventions` artefacts re-keyed, values and M1 provenance unchanged (E; C11) | `preludes_3v` | `keyboard_4v` | invention; prelude, toccata; prelude_arch from S1.1a |
| home(rank, runner state) | runner: trajectory (S13.7); principal under an outer runner: `walk_target` + lift (E; C5, C6) | + inner companion by phi(runner state) | inner runner: frame home; principal during an inner-runner turn: frame home (R6(a)) | same |
| DP (one solver, co-equal costs) | figuration: principal node per bar (downbeat window); second window of a split bar DERIVED by HEAD's seat rule (E) | + a node per window for every sounding secondary, pedal windows included | same | same + invention (imitative spans) |
| principal candidates | HEAD reach window (register_script_costs.py:59-85) until S1.3; the render's seat set (spun_seat.py:167-169) from S1.3 | same | same | same |
| admissible rows | A1 principal_runner 8 on both windows (E; C4), hard from S1.3; empty admissible set = L030 assert | + companion_runner at **R7(b)'s all-sounding floors** (ruled: top->mid 0.0, mid->top 2.0, mid->bass 1.1, bass->mid 2.0), A2 (p10 3), A3 allocation, tie rows, approach | + A4 holdability, A5 staff side | same |
| ladder | HEAD rungs, one list (register_ladder.py:59) | same | same | + invention |
| lane door `lanes[voice][(bar, w)]` | principal, HEAD values | + every secondary, pedal windows | same | prelude, toccata, prelude_arch |
| companion search (R9(a)) | principal family called once (= HEAD call) | + secondaries, re-requests, `excluded` | same | same |
| quality owner | principal's family want (E) | runner owns in-window 7ths; else one drawn owner, since S0 finds no strong principal/secondary preference | same | same |
| CompanionState | position threaded within a seat class (S1.5a); direction stays family-owned | same | same | same |
| seam carry | voice-keyed, spun and pedal (S1.5b) | same | same | same |
| solo presence | non-runner T (S1.4) | same | same | prelude, toccata |
| close line-source row (read by the draw AND `final_coverage.final_drawable`) | 2 lines: landing_frame (E) | actuator_voices + the R8 holdability field, applied because prelude3 declares `inner_seat` (ruling (i)) | same | prelude, toccata, invention, prelude_arch under a running affect; every genre's metre palette at resolve (duetto, 2-voice canons: same row, unchanged; sinfonia and the 3v canons read the row without `inner_seat`, so the holdability field is inert for them) |
| gathered close shift | mean over 2 lines = cadence_gesture_render.py:71-84 (equal to §4.9's rule only when the top line spans <= 24 st, S0) | mean over N lines | same | prelude, toccata, invention |
| inner seat Instrument | none | keyboard union seat (R14) | same | — |
| staff home | planned rank home (engraving only) | same, <= 2 natives per staff | {S, A} / {T, B} (R18) | texture presets |
| checker keys | `bar_shape_repeat` on the runner seat | + interior pairs, `hand_span` | same | texture presets |

**Keyed on something other than N** (no operator question; each stays because no in-ruling genre forks through it):
1. **Tenure law (Form data).** device_schedule's `period_pair` and prelude_arch's `even_split` (its declared structural clock, `SPIN_SWAP_BARS`, operator ear 2026-08-19) are two laws of one function, selected by the Form. Every consumer reads the OwnerSchedule, never the arithmetic. The N=4 `drawn_tenure` law is added at S5 (§6).
2. **DP material.** Figuration material gives class-grain window nodes; imitative material gives entry and episode spans (register_script_costs.py:115-180). The solver, costs, ladder and validator are already one (register_ladder.py:68-74). The imitative script has no note reader (register_driver_step.py:134-170), so invention changes only through the frame and the close. Moving invention onto window nodes would re-solve a plan nothing plays.
3. **Gate trace tag.** Only the figuration chain refuses an unprovable plan: its gate asserts (register_driver_step.py:103-104), while the imitative chain never climbs the ladder and is report-only (:85, since `59cfc1a03`). The `script` / `legacy` tag follows whether the walk is stamped (register_driver_step.py:80-84). It is kept as a trace fact, not a regime.
4. **Close line-source rows** (§4.9). Data by line count inside one draw, one drawability predicate (`final_coverage.final_drawable`) and one renderer. Duetto, the 2-voice canons, sinfonia and the 3-voice canons read the same rows and are unchanged by construction; so are the metre palettes `metre_palette` offers.
5. **Canon degenerate frame** (register_driver_step.py:228-254). Keyed on the brief's canon lock. It already builds the same `RegisterFrame` type for N voices, and canons are closed; untouched.
6. **Imitative voice-count branches** (§3.6). In planner and episode functions the prelude path never calls; untouched.
7. **Inner seat for non-texture consorts.** Keyboard consorts without a texture preset (the harpsichord3 canons) keep `keyboard_scoring` (driver_scoring.py:82-86), because they declare no `inner_seat`.

### 4.3 Plan objects

All objects are frozen plain data (A009), drawn in the planner (A005), and live in `common/domain_texture.py` unless marked.

**TexturePreset** (`data/grammars/device_schedule/textures/{runner_companions_2v, leaping_bass_2v, arch_2v, runner_companions_3v, runner_companions_4v}.yaml`; exact-key loader with reject fixtures at S1.0)
- `voice_count` and `contract`. The resolver asserts both against the brief. `contract:` stays a genre key (ruled a preset 2026-09-15).
- `inner_seat` (R14): `keyboard_union` at N>=3, absent at N=2.
- `clock`:
  - the tenure law;
  - the owner-change population reference and its source;
  - the turn ratio;
  - `halving` (a fraction or None).
- The device table: ONE principal family per device, plus the secondary role-draw inputs.
  - N=2 principal rows restate `base_recipes.yaml`.
  - Sequence rows follow **R15(a), ruled 2026-09-17**: the principal's row is HEAD's own family (`spun_parallel` / `spun_suspension`) at every N, and there is no sequence-specific secondary row.
- Per-row source and provenance. N=2 rows name their ear ruling. A Bach-grammar source replaces a row only by an S1.B ruling.
- Grammar and artefact references.

**TextureGrammar** (`data/mined/preludes/texture_grammar_2v.yaml` from prel2fig; `data/mined/preludes_3v/texture_grammar.yaml`; `data/mined/keyboard_4v/texture_grammar.yaml`; exact-key, throws on missing keys)
- **Staging (S0).** S0's tables are staged under `data/mined/nvoice/texture_{2v,3v}/` and are not yet these files: `clock.yaml`, `roles.yaml`, `secondary_roles.yaml` (3v), the four `articulation_*.yaml`, `presence.yaml` (3v), `arcs.yaml`, `quotes_q0.yaml`, `density.yaml`, `attack_totals.yaml`, `entries.yaml`, `melodic_profile.yaml` and `approach.yaml` (3v), `quality_tones.yaml`, `strong_beat_members.yaml`, `co_attack.yaml` (3v), `non_trading.yaml`, **`harmony_anchor.yaml`** and **`negative_results.yaml`**, with `predictions.yaml` and `provenance.json` beside them. They are promoted into the engine-read paths at S1.0/S2, now that S0's artefact defects are fixed (§10 S0). They are never written over the pre-rebuild `data/mined/preludes` artefacts (#0484).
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

**OwnerSchedule** (`planner/device_schedule_owner.py`)
- Per body bar: the runner seat rank.
- Per turn: its cause (swap_turn, migration, solo, develop, pedal, gather, opening, phase).
- Built before the device loop at every N.

**SeatRole**
- `role` in {R, C, H, T}.
- `klass` in {runner, principal, secondary}.
- `material` in the closed set {figure, peer, held, suspension, shadow, leap, pedal_holder, line, dropped_after_render, rest} (`quote` removed: Q3). `dropped_after_render` exists only from S1.0 to S1.4.
- `cause`.

**SpanTexture** (`FigurationSpec.texture`; every reader on a spun-path Form asserts it is set, L021)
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

**WindowLane** (the lane door's element)
- `target`, `lo`, `hi`.
- `members`: the allocated pitch-class set at the window start. At N=2 it is the chord's members.
- `tie_from_previous: bool` (secondaries).
- `quality_owner: bool`.
- `derived: bool`: the principal's second window of a split bar.

**GaitVariant** (domain_plan.py:202-215)
- `walk_targets` and `walk_window` are replaced by ONE voice-keyed door: `lanes: Mapping[int, Mapping[tuple[int, int], WindowLane]]`, keyed (bar, window index).
- The runner keeps `register_targets`.
- The only readers are spun_seat.py:157 and spun_dialogue.py:138.

**FigurationSpec**
- Removes `pedal_walk_bars` and `pedal_scale_bars`: nothing reads or writes them (domain_plan_figuration.py:78, :85).
- Adds `texture: SpanTexture | None = None`. The None default serves non-spun constructors; spun-path readers assert.
- `lead_role` is rank-keyed. Soprano and bass keep their spelling; inner ranks are added at S5.
- `elaborate` keeps ONLY runner elaboration (relief bars, snap, weave) from S1.1b.

**RegisterFrame** (common/domain_register.py; the EXISTING type)
- It gains `inner: Mapping[int, InnerRank]`, empty by default. `InnerRank` holds phi per runner state, reach and adjacent gap quantiles.
- **S0:** the 3-rank artefact exists, staged (`data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, `schema`-checked by `tools/register_frame_ranks_load.py`, `floor_exception` Q4 stamped, population as triples, **floors keyed by bar set**). Its loader defects are fixed, so it is promoted to `preludes_3v` at S2 as it stands.
- The canon's degenerate constructor call is unchanged (default empty).
- `draw_frame` reads rank rows from a `schema: ranks` artefact.
- The `preludes` and `inventions` artefacts are re-keyed to rank rows with their values and M1 provenance unchanged. The loader keeps HULL_MIN_POPULATION, the work-share and `floor_exception` gates.
- `FormalPlan` gains `register_frame: RegisterFrame | None`.

**RegisterScript** (domain_register.py)
- Keyed (voice, bar, window). A bar with one window has w=0 only.
- `window()` gains the window index.
- The validators iterate windows. A split bar's w=1 entries appear from S1.0 (the derived principal seat) and are judged from S1.3.

**DPSpan**
- Gains `admissible`, `edge_admissible` (None = full product) and `free_voices`, the voices whose node cost counts at this node.
- `event_target` stays inert (§13.11).

**Exclusion** (built at S3)
- (onset, kind, value), with kind in {pitch_class, at_or_below, at_or_above, interval_class_with_voice}.
- Principal family entry points gain `excluded: tuple[Exclusion, ...] = ()`, including through the closures at spun_dialogue.py:31-92, spun_gesture.py:203-211 and spun_suspension.py:375-385.
- An exclusion is applied AFTER every family fallback (spun_peer.py:126-137 falls back to the seat). An excluded fallback asserts.

**Salts** (new primes, registered in `AXIS_SALTS` outside every existing window, constants_planner_axes.py:52-76)
- At N=2: `SEED_AXIS_OWNER_PERIOD_SALT`, consumed by a one-point population, which returns the same value for any draw.
- At N>=3 only: `SEED_AXIS_TEXTURE_ROLE_SALT`, `SEED_AXIS_COMPANION_RHYTHM_SALT` + stride x slot, `SEED_AXIS_ENTRY_OFFSET_SALT`, `SEED_AXIS_ARTICULATION_SALT`, `SEED_AXIS_ARC_SALT`, `SEED_REG_RANK_{PHI,GAP}_SALT`.
- At N=4: `SEED_AXIS_TEXTURE_OWNER_SALT`.
- None touches `content_rng`, `SEED_AXIS_PEER_SALT` or `SEED_AXIS_PEER_SHAPE_SALT`. The frame draw keeps today's `SEED_REG_*` + stride x rank.

### 4.4 Owner schedule and texture state

**WHO runs: `plan_owner_schedule`**, called before the device loop (device_schedule_model.py:285-302) at every N.
1. Read the Form's tenure law.
2. `period_pair`:
   - draw one per-piece P by inverse CDF from the preset's clock population, on `SEED_AXIS_OWNER_PERIOD_SALT`;
   - take b(P) from `_bass_led_bars`' ranked key with the preset's turn ratio;
   - read `halving`;
   - build per trade block with today's functions: `_swap_roles` (restart on the top per block), `_migrate`, the D.solo lead role (`SOLO_LOWER_VOICE_PIECE_SHARE`, keyed by N), soprano-led develop rosalias, and top-run pedal and gather.
3. `even_split`: prelude_arch's phase bank (prelude_arch.py:208-226) emits the same object with cause `phase`. It draws nothing.
4. `drawn_tenure` (S5): §6.

**Data by N**
- **N=2 (E; C1):**
  - The population is one point, P=2, with ratio 2.27 and halving 0.65, so the schedule is today's arithmetic for any draw.
  - This keeps a D018 debt (an axis identical at every seed) and the authored halving, both stated in the preset's provenance.
  - Under `fixed_leaping_bass` the contract returns swap None, so the schedule is all top apart from migration.
- **N=3 (R4(b)):**
  - The population is fig13's per-piece rates less the non-trading class S0 decided (846 is its own texture; 881 and 883 are non-trading, §3.2). The trading-only quantiles are owed; S0 staged them with 881 and 883 included (q .11/.37/.54, X2/df 3.46).
  - **Turn ratio 1.60** (S0; top:bass mean lone tenure), not 2.27.
  - **Halving None** (S0: late shortening not supported, §3.2).
  - **The realised rate is not the nominal rate** (§3.5 worked example). S0 (v) computes, per seed, the realised per-piece rate each P gives over that seed's actual trade blocks and migration run. If Bach's per-piece rates cannot be realised over the engine's block lengths, that is a clock-design question for the operator before S2, never a band tweak.

**`realise_device`** reads `owners` for a trade (A005: it still draws nothing). `_trade_specs` cuts a span per (owner, develop) run, as today, so turns start only at span starts.

**Principal and secondaries.** The principal is the register bass unless it runs, otherwise the top. At N=4 an inner runner leaves the bass as principal. Secondaries are the rest, in rank order; there are none at N=2.

**Companion roles (R5(b))**
- N>=3: one draw per turn start of the secondaries' role vector, from the backed-off grammar, on `SEED_AXIS_TEXTURE_ROLE_SALT`. It is conditioned on the principal role the device table fixes, and on a pedal span on the modal holder class (walk, 93%).
- N=2: nothing is drawn. The principal role is the recipe family (E; C7).

**Device table** (one principal column at every N; N=2 rows are today's recipes)

| device | principal (every N) | secondary (N>=3) |
|---|---|---|
| D.trade / D.imitate | `spun_dialogue` peer (C) | C line or H held (turn draw given principal C; no quote, Q3 S0) |
| D.sequence.up/down | `spun_parallel` shadow (C); `spun_suspension` on V/V (auto-texture). **R15(a), ruled 2026-09-17:** the principal keeps HEAD's family at every N, so no N=2 row moves and there is no S1.B row | the ordinary backed-off C/H turn draw; **no sequence-specific row** (R15(a)) |
| D.modulate | `spun_gesture` held (H) | C or H |
| D.pedal / gather | holder, per bar walk 93 / drone 7 | C line |
| D.solo | T (not scripted, not rendered; S1.4) | T |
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
  - a T seat is never the next runner.

**Contour (perceptual target §2; R16(b)).**
- Each SECONDARY gets one CompanionArc per turn.
- The shape class is drawn from the grammar's shares keyed by turn length (§3.2, §3.5). The goal is the turn-start home plus a signed displacement drawn by quantile, and an arch peaks in the rank's apex window.
- The arc sets the per-window HOME the DP's co-equal node cost measures against. This is the encoding §13.11 found co-equal; there is no new cost term.
- **No reversal veto** (S0 did not confirm one: Bach reverses on 3/17 turns of 3-4 medians, and on .89 at N=2 and .625 at N=3 of turns >= 5 bars).

**Conversation (R16(b)).**
- Runner hand-offs.
- The hold exchange, drawn before the solve (§4.6).
- **No quotes** (Q3 INCONCLUSIVE, pre-chosen branch (b), S0). They return only as an S4 A/B. At N=2 the share is 0.

**Break events.** The seam lift touches the principal's peer slots only (`stamp_peer_grammar`'s lift). The swell is runner diminution. At the handover (#0333 Part 2), the seat that runs next gets the approach key.

**Pre-close.** The gather D.pedal block has the top running, the bass holding the dominant pedal per bar class, and secondaries as C lines on planned pedal-window lanes (§4.5). The appended retrieved final supplies the last bar. Nothing pulls toward the gather.

**Trace (D003)**, one line per turn at every N:
- `Texture turn b9-10: runner v2 (swap_turn, P=4) | v0 C line arc fall 67->62 | v1 peer principal | drew C w=.73`.
- At N=2: `Texture turn b1-2: runner v0 (opening, P=2 E) | v1 peer principal`.
- Pedal spans add `holder b17 walk, b18 drone`.

### 4.5 Register authority

**Frame.** `draw_frame` (§4.1 row 4) is pure and salted, so moving its call to `formal_planner` changes no value.
- At N=2 the rank rows are the existing artefacts re-keyed, so it draws the frames it draws today for prelude, toccata and invention (construction; confirmed per Q1).
- The feasibility redraw stays inside the draw. No ladder rung redraws the frame, phi or arcs, and no rung touches owners, presence, articulation or the runner.

**Homes: one function home(rank, runner state).**
- **Runner, outer rank:** the trajectory mechanism, untouched (S13.7). **Inner rank** (N=4): the frame's rank home in seat space (R6(a); S5).
- **Principal under an outer runner:** `walk_target` + lift (register_script_costs.py:103), 52 under a top runner and 76 under a bass runner (S13.8 decision 2; C5, C6).
- **Principal during an inner-runner turn** (N=4): the frame's rank home (R6(a)).
- **Inner companion:** lower active outer home + phi(rank, runner state) x (upper active outer home - lower active outer home). phi is drawn per piece by quantile, with a bounded feasibility redraw inside its draw. S0 phi(mid): under a top runner .307/.468/.681, under a bass runner .532/.693/.745 (8 pieces, backed off before use).
- **Arcs** move secondaries' homes within a turn.

**Runner lane (plan data).**
- Spun bars: `register_targets` + cell reach through `fig_seat_window` (seat_window.py:75-79).
- Pedal bars: the shared pedal runner seat function, the exact computation of realize_span.py:113-122.

**DP nodes (one solver, co-equal costs, class-keyed grain).**
- **Principal, figuration material:** one node per bar, its downbeat window. This is HEAD's grain (register_script_costs.py:105-111).
  - Its second window in a split bar is DERIVED at plan time by HEAD's render rule: the second chord's root seat nearest the bar seat among those clearing the planned figure root by 8 on its own side, at or below for a bass-led (upper) principal, widest gap if none clears (spun_seat.py:58-103, :157-180).
  - That rule moves into one shared seat function read by the planner and the render (A007). The derived seat's node cost is not counted (`free_voices` excludes it), so the downbeat optimum is HEAD's.
- **Secondaries (N>=3):** a node per chord window, pedal windows included. The runner's and the principal's planned seats are context rows at each node.
- **Imitative material:** entry and episode spans, as HEAD (:103-132).
- **Edges.** Continuity edges join nodes sharing a voice. At a carrier swap the principal's edge drops because it changes voice index (S13.8 decision 2). A secondary keeps its edge across an outer swap.

**Candidates**
- **Principal:** chord-root octave seats (#0336).
  - Until S1.3: HEAD's reach-window set (register_script_costs.py:59-85).
  - From S1.3: the render's own seat set, `octave_seats(root, key, 0, sounding_low, sounding_high)` (spun_seat.py:167-169). Plan and render then seat from one set, and a window's clearance is infeasible in the plan exactly when the render would relax.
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
- **An empty admissible set is an explicit L030 assert** in the solver, naming the window, voices and failing rows, with a reject fixture. Today it would raise a TypeError (register_script_solve.py:189-195).

**`edge_admissible(prev, cur)`:**
- **Tie rows** (N>=3): a secondary whose hold pattern ties into this window keeps the same seat, and that seat's pc lies in both windows' `chord_pcs`.
- **Plan-level parallels:** no two companions move between consecutive nodes by the same perfect interval class. Note-level D013 stays at render.
- **Approach:** for SECONDARIES, approach <= an octave. S0: Bach holds this on .992 of sounding secondary notes, but only on .909 of re-entries after at least a beat (4 of 44 exceed it, q90 11). The row is kept as written, stricter than Bach on re-entries, and recorded as a goal gap (§8), not loosened after the data.
- **Arc reversal:** none (S0 did not support it).

**Script and presence.**
- The runner is never in `script.bars`. SpanTexture seats are the authority for R/C/H/T.
- A companion's None in the script = T, asserted against the texture plan from S1.4.
- D.solo non-runners are None from S1.4. Re-entry emits a per-voice entry event, as `_reentry` requires (plan_invariants_register.py:93-101).

**Ledger**
- `_pair_rows` emits rows per (bar, window) with class in {principal_runner, companion_runner, companion_companion, line_line} and a bound. `_pairs` reads `row.bound`.
- Figuration chain: runner_clearance rows gate from S1.3.
- Invention: line_line rows with bound 8 evaluate the inequality `_pairs` evaluates today (plan_invariants_register.py:72-76), so its validator output is identical (construction).
- The max-gap row at mined p90 only reports (R11).

**Gate.** A figuration plan that cannot be proven after the ladder refuses (Q1 ruling 2026-08-27; register_driver_step.py:85-104). The imitative chain is report-only: it never climbs the ladder and never refuses (:85, :103-104; since `59cfc1a03`), and the ladder's terminal (register_ladder.py:95-97) is unreachable from production.

**Ladder.** HEAD's `_RUNGS`, one list, for every chain at every N; unchanged.
- S2 predicts its firing rate at N=3.
- If blanket rungs cannot clear N=3 plans, that is a hard stop. A ladder redesign would then be its own ruled stage, applied to every chain.

**Events.**
- Turn-boundary entry for the incoming runner.
- Role change.
- Per-voice entry at every T->sounding.
- Continuation for companions across swaps (same voice index).
- Per-rank seam bound (S0: continuation p99 top 9.9, mid 17.6, bass 12.5).
- The gather event stays a ledger and trace marker with no pull, at every N.

**Lane door** (`planner/register_lanes.py`)
- Writes `lanes[voice][(bar, w)]` for every companion of every spun and (N>=3) pedal window.
- `spun_seat._bar_bases` and the peer read the lane of the window they render.
- The principal's w=1 lane carries the derived seat. Its `lo`/`hi` are the bar window, as the peer reads today (spun_dialogue.py:80).
- The plan-less branch (spun_seat.py:165-166) and the peer's window-None path are deleted at S1.1a, when prelude_arch reads a planned lane.

**Close handover.** `_stamp_close_handover` over every present voice.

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
- Held support and suspension strike every strong beat of the window and the window's start, whether or not the runner attacks there (spun_request.py:65-71).
- The peer attacks every strong-beat runner onset, then its drawn slots highest-rate first up to the runner's onset count. It always attacks a window that starts inside the bar, and a bar with no runner onset gets its downbeat (spun_peer.py:83-104; spun_dialogue.py:103-114).
- The leaping bass strikes every beat. The shadow is locked.
- The principal's rhythm is `stamp_peer_grammar`, unchanged: the density and tilt, the pinned rising shape, the per-bar coin per 16th slot in order with strong slots included, and the A4 seam lift (peer_rhythm_source.py:118-159).
- At N=2 the families keep computing these rules at render against the frozen runner; the plan records the family and its rule id.
- Bach's 3-voice principal attacks less (bass C .87, top C .55; §3.2; S0 plan grain: principal P(attack | tie legal) .242). That difference is an S4 A/B, not N=3 data.

**Suspension (every N): a family pitch decision, not an articulation option.**
- The suspension family decides its lean at each window's first strike with a carried pitch, against the frozen runner (OD-1), by HEAD's rule (spun_suspension.py:70-108, :141-158).
- The lean is exempt from member allocation: its resolution is the allocated member.
- Secondaries are placed after the principal (R9(a)), so they see the lean.

**Secondaries (N>=3).**
- **Articulation grain:** every metric strong beat and every chord-window start, the same positions for every secondary. These are plan data, independent of the runner. **S0 measured it (fig13):** P(attack | tie legal) .156 (14/90), tie illegal .736; next window start after a legal tie .455, after an attack .722. Keyed by N; most cells back off to the legality split.
- **Options:** attack, or tie. A tie is legal iff the pc lies in both windows' `chord_pcs`, and the DP enforces the same seat.
- **Hold pattern:** drawn BEFORE the seat solve, on `SEED_AXIS_ARTICULATION_SALT`, from `P(attack | runner seat, rank, role, tie legal)`. Tie legality is read from the grid's common tones between consecutive windows. The draw is conditioned on the principal's strike rule and, for the hold exchange, on the other secondary's pattern and on who held last. S0: the secondary attacks .875 when the principal holds a legal tie vs .408 when it attacks; after its own hold it ties again .452 (n=31). **The exchange table is re-staged with its state reset at owner changes** (164 `given_previous_holders` rows -> 149, 12 cells -> 10; §3.2), so no cell carries a holder state across a runner hand-off. 9 of the 10 back off and 7 reach the pooled split; `mid|secondary` keeps its own cell (n=6, tie_legal 1.0), and `mid|neither` and `mid|principal` back off only as far as `mid` (used_n 19).
- **Proof:** the DP proves each tie by edge rows (§4.5). An infeasible tie is removed only by the ladder or refused, never silently.
- **Weak onsets:** per-slot coins on the secondary's slot salt, at a per-piece density keyed by (N, class), from a mined companion profile. A metre is admitted at 100 bars (`analysis.device.peer_currency_profile.MIN_PROFILE_BARS`, which admits AT the floor; it moved there from `extract_peer_rhythm` on 2026-09-23).
  - **S0: the comparison test as written is dropped.** Revision 4 used the 3-voice profile only if it lay inside the 2-voice profile's sampling interval. That test fails for Bach's own N=2 prelude companion in every metre (4/4: 14/14 weak slots outside, because `peer_rhythm.yaml` pools about 3000 all-genre bars, giving an interval of about +-.02), so it measures a definition difference, not N.
  - **Population and unit, RULED with R10 (2026-09-17): the profile is fig13 pooled with trusted4, and the 100-bar floor is counted in MOVEMENT bars**, the unit R10's own evidence counted. In prelude3's ruled metre that pool holds 3315 movement bars (1008 secondary-C voice-bars, 719 secondary-C bars) against fig13's 97, and it disagrees with fig13 on no weak slot. All three units and all three candidate pools stay staged beside the ruled one, each with the verdict it gives, in `companion_profile.yaml` `verdicts[metre].floor_units` — S0's tool chose neither.
- **Co-attack:** a secondary's weak slots are re-weighted against the principal's expected onsets by the mined co-attack ratio (S0 fig13: .814).

**Totals (N>=3 only).**
- Planned per-voice attacks per bar are compared with Bach's per-configuration totals (keyed by N). The principal counts at its expected rate: slot rates x tilt x shape. Lift bars are exempt.
- A plan sum above Bach's is a planning defect, never a density knob.
- Nothing is checked at N=2: the ear-approved rising peer and the seam lift are not judged against Bach's totals except by an S1.B ruling (C3).

### 4.7 Realizer

**Orchestration.**
- One shared span-render loop (`realizer/span_render_loop.py`), called by `device_schedule_model.render_model_body` and `prelude_arch.render_model_body`. It threads a voice-keyed CompanionState, one voice-keyed seam carry and solo presence.
- prelude_arch's phase bank supplies only its OwnerSchedule (M008: prelude_arch is at 79).
- No RNG, and no invented roles, rests or octaves (A005, L025).

**Per chord window:**
1. **Runner:** seat and notes unchanged (`_bar_bases` figure seat, `_bar_fig_notes`, weave, refit).
2. **Principal:** its family's entry point, called once, as HEAD calls it, with:
   - the planned lane;
   - `quality_pcs` narrowed by the claim order;
   - `prev` from CompanionState.
   Its ranked keys stay ranked at every N: `in_window` under the safety keys (S13.8 2b), `clears_the_figure` (spun_vertical.py:90-111), RootPin (§4.8).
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
   - **Conflict-directed re-request.** Secondaries backtrack among themselves first. When a secondary exhausts at onset o, the failed filters name a conflict class against the principal's note at o (pitch class, register side, interval class), and the principal family is re-called with that Exclusion.
     - Exclusions apply after every family fallback, and an excluded fallback asserts.
     - They grow monotonically over a finite candidate set, so the search terminates.
     - Exhaustion asserts (L030, #0278). Every re-request is traced.
4. **One `spell_and_emit`** over all raw voices (emit.py:29-56), then `assert_in_range` per voice Instrument.

**Seat and clearance at render.**
- Until S1.3: HEAD.
- From S1.3, `_support_octave` returns the lane's own seat and asserts it clears; the widest-gap relaxation (spun_seat.py:96-103) is deleted. The change is gated by:
  - a property test that the plan's figure root per window equals `_bar_bases`' `fig_base` (spun_seat.py:144-149) and that `_support_octave` returns the lane seat;
  - the S0 census (i), which counts the windows where HEAD relaxes today.

**Companion semantics no longer read `elaborate`** (S1.1b).
- The seam carry seeding (spun_gesture.py:126, :139), the raised-pc exclusion and the quality bias (:185-187) apply on every spun-path Form.
- `elaborate` keeps runner elaboration only (spun_bar.py:114-137).

**CompanionState** (S1.5a).
- Per voice: the last diatonic position, threaded across span starts while the voice's seat class is unchanged.
- Direction is NOT threaded: the peer's per-bar direction restart (spun_peer.py:318-320) stays family data.
- A voice whose class changes starts unseeded: at a carrier swap (R<->C), which keeps S13.8's swap register event, and at T->sounding.
- `prev` only ranks voice-leading inside the planned window; it never chooses a seat (planner_authority_rejected.md §8).

**One seam carry** (S1.5b).
- Voice-keyed, serving spun and pedal spans, and replacing `spun_carry`'s two tails (spun_carry.py:35-37).
- The pedal holder's candidates are vetoed against it through `_first_parallel_free`. A drone has one candidate, so a parallel against the carry asserts (L030); S1.5b's dark reporter counts these first.
- The pedal walker is seeded from its own voice's carried last note where that voice was sounding (realize_span.py:204-207 otherwise).

**Pedal spans (N-voice orchestrator).**
- The runner seats through the shared pedal seat function.
- The principal holder's class per bar comes from `holder_by_bar`; its seat hint is the planned pedal pitch (realize_span.py:175).
- Secondaries (N>=3) join the search with pedal-window lanes.

**Sequence spans:** per R15(a) — the principal's own family (`spun_parallel` shadow, `spun_suspension` lean) and secondaries through the ordinary search. No sequence-specific producer exists.

**Solo** (S1.4): runner only. Non-runners are T: not rendered, no longer rendered-then-dropped (device_schedule_model.py:404-412). The solo figure's notes do not read the support (spun_seat.py:143-149), so they are unchanged.

**Not reused:** the flattening companion consumers (realize_companion_ctx.py:62-71) and `episode.solve_voice`.

### 4.8 Harmony allocation

**Harmonic plan** unchanged: one downbeat root per bar, the half-bar clock, drawn qualities, and the V/V bloom. The V/V skip on `spun_dialogue` and pedal spans (harmonic_planner_dominant.py:23-31) holds.

**Claim order, per window, at every N:**
1. **The runner states the chord.** Its elaboration weaves owed quality tones (spun_bar.py:128-137).
2. **The root obligation is per family**, keyed on "principal is the register bass" (D011, replacing `fig_is_upper` at spun_peer.py:245, spun_support.py:190, spun_suspension.py:167 and spun_leapbass.py:94; equivalent at N=2):
   - peer: on the downbeat window only (the B3 refit (f));
   - held support and suspension: at the first strike of every window;
   - leaping bass: on the bar's first beat.

   The obligation is carried by a planned `RootPin` per window, with the family's onset rule stamped as a `RootPinRule` on the span (#0381, built on master 2026-09-21; `realizer.spun_request.window_root_pin` resolves it, `owes_root` names the onset). S1.0 re-keys that rule on D011 rather than re-building it. It stays a RANKED key: S13.8 2b showed that hardening a ranked key empties the parallel veto. A bass runner states the root by its seat. Secondaries carry no root obligation.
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

| row field | landing_frame (= HEAD at 2 lines) | actuator_voices (= HEAD at >= 3 lines) |
|---|---|---|
| lines | the landing voices of any appropriate final (#0394; cadence_retrieval.py:124-130, walked at :331-355) | per-actuator voices reduced by register (`draw_voices`) |
| soprano landing | tonic (:166-168) | any tonic-triad pc |
| chromatic filter | figural-only (:215-240) | warranted (none) |
| pair distinctness | applied (:313) | strata fit (`_lines_fit`) |
| last note | held to the barline (cadence_gesture_render.py:125-127) | Bach's durations and rests |
| seating without a gather | whole shift by the top-floor rule (:69-70) | per line in its own compass (:115-119) |
| holdability | none (a 2-line close needs no hand test) | **R8 span 12, applied only where the preset declares `inner_seat`** (ruling (i), 2026-09-17) |

- **Gathered seating (either source):** whole-gesture shift whenever the CadenceSpec's gather target covers every present voice.
  - `ideal = mean over lines of (gather_target[v] - resolving note of line v)`; `shift = round(ideal / 12) * 12`.
  - Raise while any line's lowest note is below its Instrument floor. Lower while the top line's peak exceeds its ceiling and no line falls under its floor.
  - At two lines this equals cadence_gesture_render.py:71-84 only when the top line spans <= 24 st: HEAD's lowering safety checks the bass floor alone (:80-83), this rule every line's floor (S0 port test).
  - **No bass-ceiling safety (S0).** A wide bass line lands above its seat's ceiling: 3v bass escapes **.0007 of seatings at fig13_ranks:gather_p50** (.0101 at stated_2rank_gather; re-staged 2026-09-23, was .0512), and 212.4 is no longer drawn (§3.4). S3e designs the safety with a dark count on the ruled metre; it must be a no-op on every 2-line close.
  - For actuator_voices this is new behaviour, but no HEAD genre reaches a gathered actuator-voices close (§3.6). Only prelude3/4 consume it.
- **Close playability filter (ruling (i), 2026-09-17; built at S3e).** The actuator_voices row carries a holdability field, and a preset that declares `inner_seat` — the keyboard 3- and 4-voice texture presets, and only those — draws only finals two hands can hold at R8's 12-semitone span (RH [53,89] / LH [29,65], <= 3 notes a hand, any two-hand assignment, any seat). What it keeps (§3.4): **prelude3 4/4 9 of 13 major finals and 2 of 3 minor (945, 956); prelude4 4/4 2 of 5 major (821, 862) and 2 of 3 minor (945, 639)** (re-staged 2026-09-23), the prelude4 pool to revisit at S5-0.
  - **Sinfonia and the canons are untouched**, because they declare no `inner_seat` and so never read the field; the filter is a preset-keyed row of the same draw, not a second walk.
  - The alternatives were (ii) exempting the appended close from `hand_span` and (iii) letting those seeds fail E010; both are refused by this ruling.
  - **`final_coverage.final_drawable` reads the same filtered row** (since P2 it and the draw are one generator, §3.6), so the resolver's metre palette is computed on what the genre can actually draw and no seed resolves a metre whose finals the filter emptied.
  - The filter must not empty a cell: an empty holdable set is an L030 refusal naming the cell, with a reject fixture, never a silent fall back to the unfiltered pool. On the ruled cells none empties (10 / 2 at three voices, 2 / 2 at four).
- **Out-of-ruling genres are unchanged by construction:** duetto and the 2-voice canons read landing_frame without a gather; sinfonia and the 3-voice canons read actuator_voices without a gather, and neither declares `inner_seat`.
- **The seam into the final** is a pure function of plan data (the shift). The last body window's reach row is proven at plan time.
- **prelude_arch's template close** (base.py:173-191) is unchanged; it never reads `gather_target`.

**Opening**
- The first turn has the top running (device_schedule_device_isa.py:202).
- The register bass attacks beat 1 by its family's rule (Bach 14/14 at N=3).
- N=3 secondaries enter within bar 1 at the drawn offset. N=4 inner seats may be T for the opening turn.

### 4.10 Keyboard scoring, outputs, trace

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
- Texture presets take their staff home from the voice's planned rank home against middle C, with each staff holding <= 2 natives (staff_assign.py:72-83; a sibling module, since staff_assign is at 80). Excursion handling is unchanged.
  - N=2: engraving only. The S1.0 prediction counts voices whose realised median sits across middle C from their rank home.
  - N=4: {S, A} / {T, B} (R18).
- Other genres keep realised-median homes.

**Names:** from the layout (soprano/bass; soprano/alto/bass; S/A/T/B). Identical at N=2 (vocab.py:25; build_running at 79 takes a sibling module).

**Mix and humanisation** (R12): static at every N (voice 0 lead, others -5 dB, LH seat -3 dB; humanisation melody voice 0).

**Trace**
- per-turn texture lines and holder classes;
- per-window lanes per voice, with members, ties and arcs;
- DP vetoes that bit;
- ladder firings;
- search re-requests with exclusions;
- close: BWV, source row, shift, targets, residuals;
- a legend from the layout.

### 4.11 Checker

- `bar_shape_repeat` audits the planned runner seat wherever a SpanTexture exists (piece_checker_repetition.py:65-68; S1.0). At N=2, warnings move from the highest-mean voice to the runner in bass-led bars. This is a D012 warning, not audible.
- `interior_spacing` (decision #6; S3): adjacent INTERIOR pairs only (nvoice_checker_rules.md:109-115). A bar-median gap above the preset's mined p90 is a WARNING. There is no interior pair at N=2.
- `hand_span` (S3): wraps `vertical_veto`, error tier where the preset carries calibration, with reject fixtures (E007). Vacuous at N=2.
- Max-coincident-attacks (voice_instrument_model.md:56): retired for keyboard textures (R11).
- Tier calibration at S0: `check_piece` over Bach's figural-13 and cleaned FIG_SOLO. Any error kind firing on Bach beyond its 2-part calibration (constants_piece.py:120-134) goes to the operator before S3.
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
| `toccata_prelude` | same Form; leap family on every spin device; no swap; bar clock; register driver and gathered close | S1.3, S1.5a, S1.5b |
| `prelude_arch` | spun realizer (plan-less seat, per-span reset, non-elaborate companion semantics); pedal path; own phase clock and render loop; template close | S1.1a, S1.1b, S1.3, S1.5a, S1.5b |
| `invention` | frame draw, imitative DP, ladder terminal, close handover, gathered 2-line close; no owner schedule, no spun realizer | none: S1.0 re-keys its frame and rows with identical values |

**Outside the ruling, unchanged by construction:**
- sinfonia, every canon and the canon degenerate plan;
- duetto;
- the dances, which share only the GaitVariant type and never read its walk fields;
- the chromatic probe tool, which passes an empty carry and its own SpanTexture.

Each reads only rows or branches whose values for it are HEAD's (§4.2 list, §4.9).

### 5.2 Mechanisms, stage by stage

Every stage's window list comes from a dark reporter (Q1). The reporter solves the stage's old and new plan side by side in one run and lists every window whose seat, strike or presence differs, downbeats included.

| stage | mechanism | prelude | toccata_prelude | prelude_arch | invention | how it is heard |
|---|---|---|---|---|---|---|
| S1.0 | restatement: OwnerSchedule; rank roles; D011 root key; SpanTexture with HEAD rows (families, strike rules, holder classes, `dropped_after_render`); stamp-chain extract; RegisterFrame rank rows (identical values) drawn in formal_planner; RegisterScript (bar, w) with the derived w=1 seat; lane door with HEAD values; line-source rows; close mean formula; shared span-render loop; checker runner seat; planned staff homes | predicted note-identical | predicted note-identical | predicted note-identical | predicted note-identical | not heard. `.brief` gains `texture`; trace gains texture lines; `bar_shape_repeat` warnings move; engraving staff homes may move |
| S1.1a | prelude_arch onto the register plan: `register_slice: preludes`, DP, gate, lanes; plan-less seat branch deleted | none | none | bass-led SPIN walks move from the legacy at-or-below-76 seat to the DP seat nearest 76 (an octave up where the roots straddle 76; S0 (vi) list); soprano-led walks become DP-continuous around 52; the peer gains the scripted-window rank; the Q1 gate may refuse seeds | none | prelude_arch labelled A/B: "the figure is identical; listen to the other hand at these bars" |
| S1.1b | companion semantics split from `elaborate` | none (already elaborate, device_schedule_device_isa.py:342) | none | the span-seam parallel veto; the quality want on vii° SPIN bars (S0 (vi) count); raised exclusion inert | none | prelude_arch A/B if its list is non-empty |
| S1.2 | WITHDRAWN (revision 4): the principal keeps bar-grain seats and the derived half; no change | — | — | — | — | — |
| S1.3 | plan-hard seat clearance: principal candidates = render seat set; A1 on both windows; relaxation deleted; L030 on an empty admissible set | windows where HEAD re-octaved or relaxed (census (i)) and their continuity neighbours; refusals exactly where the compass has no clearing seat | the leap floor seat in listed bars | listed bars | none (imitative rows unchanged) | A/B per genre with a non-empty list |
| S1.4 | D.solo non-runners T | walk seats adjacent to each solo block (the DP loses its thread through the solo); re-entry via an entry event. The solo figure is note-identical | same | none (no D.solo) | none | prelude A/B on seeds drawing D.solo |
| S1.5a | spun CompanionState: position threaded within a seat class across span starts | first principal notes at spun span starts inside a tenure (develop and key-seam cuts); a V/V suspension-span start inside a tenure may now LEAN (a new downbeat dissonance; listed) | each span's first strike inside a tenure leaps from the previous strike | same-class SPIN span seams | none | prelude A/B (+ toccata and prelude_arch lists) |
| S1.5b | one voice-keyed seam carry across spun and pedal spans (veto); walker seeded from the carried note | first pedal bars after a spun span; refusals where a drone's single candidate parallels the carry (reporter count) | same | GATHER entry bar | none | prelude A/B (+ prelude_arch list) |

**Not stages:**
- **F11 gather pull:** removed at every N (§13.11).
- **F19 close line source:** data rows, identical at N=2.
- **F26 imitative branches:** untouched.

### 5.3 Where Bach's 2-voice data contradicts an ear-approved behaviour (S1.B)

**Every row reverses or changes a recorded ear verdict; none is corrective.** Each is decided only by the operator's ear on a labelled A/B, one row per audition. The 2026-09-16 rule (no blind A/B for corrective, corpus-grounded changes) does not apply to these rows, nor to any S1 mechanism stage.

| # | ear-approved behaviour (E, kept as N=2 data) | Bach N=2 (§3.5) | the change, if ruled | how it would be heard |
|---|---|---|---|---|
| C1 | D.trade clock P=2 (change .667; 1.0 after the press); ratio 2.27; halving 0.65 | per-piece median .32 (P≈4), q .09-.65, X2/df 5.38; no late halving; top share per piece .46-.84 | per-piece P from prel2fig; halving None; top-share draw | runner turns lengthen differently per seed; halving-affected bars per seed from S0 (iv) (0 on the 5 approved renders). This re-tiles the runner, so it is a whole-set change, and it reopens the coprime-lock argument (device_schedule_device_isa.py:293-307) |
| C2 | principal strike rules (held strikes regardless of the runner; peer mandatory strong-beat attacks) | bass under a top runner .93; top under a bass runner .79 (strict .68), P(attack \| tie legal) .49; motion2 .87-1.0 | the N=2 conditional table for the principal | holds on common tones in about 10-20% of strong beats in bass-led bars |
| C3 | peer rhythm grammar (density p50 6 per whole note, rising shape, seam lift) | C p50 8 (motion2 8) | the N=2 companion density population | a busier other hand, about a third more attacks |
| C4 | 8-semitone clearance (#0264; engine G1 p50 17-19) | G1 p50 8-8.5; C > 4 attacks p50 5; G3 >= 8 in .94-.95 | a relaxed note-level clearance | a moving companion within the figure's octave. #0244's A/B rejected 1, 2 and 5 st. **R7(b) does not touch this row:** it bounds runner-adjacent SECONDARIES at N>=3 only, and the principal keeps 8 at every N |
| C5 | bass/walk home 46-52, outer gap p50 24 | homes 71/54, gap p50 18 | rank-frame homes | a higher bass. 3 of 5 renders are in Bb: measure more keys first |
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
- **The owner clock** (E): P=2, 2.27, 0.65, restart on soprano, migration.
- **Principal strike rules** (E): per family, exactly as §4.6.
- **The peer rhythm grammar** (E), exactly: density and tilt, the pinned RISING shape (operator 2026-08-15), the per-slot coin stream in order, the A4 seam lift, and the cap at the figure's onset count.
- **Root obligations** (E), per family, including the B3 refit (f) for the peer and the per-window root for the held and suspension families.
- **The suspension decision** (E): the render-time lean on the carried pitch.
- **Walk register:**
  - the walk home `walk_target` + lift (S13.8 decision 2);
  - bar-grain principal seats, with the half-bar seat nearest the bar's seat (the B3 refit's "bass stepping into it");
  - the swap register event;
  - the peer `in_window` as a ranked key over the bar window (S13.8 2b);
  - `clears_the_figure` ranked at note level.
- **Clearance** 8 (#0264): kept, and hardened at seat level at S1.3.
- **The close:** the gathered 2-line frame shift, the last note held (#0394), the close handover.
- **Pedal and solo:** the pedal holder's per-bar walk 93 / drone 7; the solo figure note-identical.
- **toccata_prelude:** BWV 850 leap order; attack every beat; seat as floor; root on beat 1 (ranked); no hand-over.
- **prelude_arch:** phases and 3-bar swaps (`SPIN_SWAP_BARS`); the moving `spun_dialogue` follow; the richened pedal arpeggio; template close; relief bars off.
  - **NOT kept, and stated:** its legacy at-or-below-76 bass-led walk seat (S1.1a) and its seam-veto-off state (S1.1b). prelude (S13.8, preludes4 approval 2026-09-16) and prelude_arch (2026-08-19) currently disagree here, and one path keeps one rule: prelude's, the more recent approval. prelude_arch's change is heard.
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
- **Known faults in the approved state:** B3 follow-ons, #0404, #0407, #0399, #0415. Retrieved-close fault #0407 (re-verify after #0394) is named in every P4/S1 close brief. **#0425 is FIXED (2026-09-21)** -- all 405 stored endings are re-cut on the barline, so a close brief no longer needs to name a window phase; any close heard before that date was heard on the old cut.
- **Gate per mechanism stage (S1.3, S1.4, S1.5a, S1.5b):** a labelled A/B.
  - A = the previous stage's commit, B = this stage's, both composed fresh in one session on the current stack.
  - WIP condition: unhumanised .mid, forced to harpsichord.
  - Delivered with the reporter's window list and "the figure is identical; listen to the other hand at these bars".
  - Before delivery: E010 zero errors, then Bob -> Chaz on B.
  - A stage whose list is empty on every seed has no listen.
- **Seed set,** chosen at S0's census half (not yet built) from plan properties on master: >= 2 duple half-bar seeds, 1 triple, 1 drawing D.solo, 1 with migration, plus seeds 1-5 and 8/15/23 as they compose on master.
- **Whole-set gate (S1.6):** the one-path prelude set against master's current set — the P4 baseline, by P3's ruling — on the same seeds and stack, judged as a set ("approved" or named faults), never note for note.
- **Decided by ear only.** Every S1 mechanism stage and every S1.B row is decided only by the operator's ear. No stage here is "decided on principle".

**toccata_prelude**
- **Approved state:** none. B1a was built on 2026-09-16, judged NOT FIT by blind Bob on 3 seeds, and never auditioned. Open: #0407, #0404, and #0415 (Bob heard verbatim bars on seeds 1-3; the toccata runs a bar clock). #0415 goes into its P4 and S1 Bob briefs; no #0415 fix lands between S0 and S1.6. Since P2, 7 of 8 seeds draw a new metre, including unheard 2/2 and 9/8.
- **Gate:** per Q2 item 4.

**prelude_arch**
- **Approved state:** 2026-08-19 (C_1004 3/8, C_1007 6/8, D_1000 2/2; richened pedal C_1007 and C_1021 9/8).
- **Not re-approved since:** re-planned 35 -> 38 bars on 2026-09-02; the ninth-prelude gate is open; #0361's close A/B was "impossible to tell". P2 left its metres unchanged but made 6/8 and 9/8 play faster (1007, 1021).
- **Gate:** per Q2 item 4. The recommended gate is a labelled A/B per mechanism stage (S1.1a, S1.1b, S1.3, S1.5a, S1.5b) on 1004/1007/1000/1021 against a baseline hearing of master's set (P4). Close-only A/Bs are useless here: its close does not change.

**invention**
- **Approved state:** "two_voice_close approved" (2026-09-15, C/1000); the gesture-floor set "all very pleasant" (2026-09-16). Five commits since are unheard.
- **Gate:** no ear stage.
  - S1.0 confirming compose on C/1000, one minor seed and Eb/1084, against a written prediction: zero note change, identical R1/R2 frame lines and identical ladder lines, confirmed per Q1.
  - **The minor seed** is picked from the rebased before-compose, with its HEAD E010 count and any render-time refusal stated verbatim. #0472 (episode crossing refusal) fires there. **#0406 (minor close leading tone) is CLOSED (2026-09-21)**, by #0425's re-cut: both its Am/1003 and Em/1105 repros now compose error-clean.
  - Plus a plan-time refusal census over seeds 1000-1024, counting plan-time and render-time refusals separately.
  - **#0466's fix stays out of the S1 window.** Giving the imitative chain a reader would falsify §4.2 item 2.
  - Any difference is a hard stop, not an audition.

## 6. Four voices

**Built only after the 3-voice set passes the operator's ear (ruling 3); prelude4 metres {4/4} only.**

**What they are.** The same functions on 4-voice data:
- one runner per body bar among S/A/T (B only by migration);
- the bass principal (the frame home during an inner-runner turn, R6(a));
- two secondaries;
- inner seats on the keyboard-union Instrument (Bach's tenor, 53/59/64, sits below the right-hand floor of 53).

**What N=4 adds in CODE (revision 3's claim that the one path already carries everything N=4 needs was wrong; FACT):**
1. **Owner schedule:** the `drawn_tenure` law, i.e. tenure draws plus an owner-transition draw over S/A/T. It is a new law of `plan_owner_schedule` that N=2 and N=3 never exercise, with its own tests and reject fixtures. `_swap_roles` alternates only soprano and bass (device_schedule_device_isa.py:194-212).
2. **Runner binding:** `span_roles` binds a runner only to top or bass (span_frame.py:54-75). S5 adds rank-keyed binding for inner ranks. Outer-rank values stay unchanged (additive).
3. **Runner home:** the trajectory reads `roles.fig_target` 64/52 (figure_register_trajectory.py:178, :333). An inner runner reads the frame's rank home.
4. **Figure opening:** `figure_opening_offset` is binary on `figure_is_bass` (spun_cell.py:78-92; spun_gesture.py:169). An inner runner's opening degree is measured at S5-0, then keyed by rank.
5. **Principal home in inner-runner turns:** from the frame (R6(a)).
6. **SecondVoiceRequest side:** `fig_is_upper` is binary (spun_request.py). At N=4 the principal's side is read from rank order.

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

**Engraving (R18).** {S, A} / {T, B}, because realised-median homes put three natives on one staff whenever A and T fall on the same side of middle C (staff_assign.py:78).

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
3. **Register.** Docked by runner state inside phi, solved in the same DP state as the principal, pedal windows included.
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
- **No whole parameter vector from one movement.** phi, arcs and density are quantile draws per axis.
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
    - **The engine is N-voice at its normative and seat layers and 2-voice at every PRODUCER layer.** `voice_count` is already data (every `data/genres/*.yaml` declares it; 13 at 2, 5 at 3, none at 4, and `brief_resolver_genre.py:157` validates against the literal set {2, 3, 4}), and `common/voice_layout.py` is a real N-voice register abstraction (`top`/`inner`/`bass`/`other_outer`). Below the brief there is no "set of lines": the block realizer's per-bar contract is the figure and ONE second voice (`SecondVoiceRequest`, with a BOOLEAN `fig_is_upper` rather than a rank — the shape D011 forbids at N voices, and `fig_is_upper` appears about 62 times across 13 spun modules), and every span orchestrator emits a two-key `RawVoices`.
    - **The drawn register frame is 2-voice IN THE MINED DATA, not only in its reader.** `data/mined/preludes/register_frame.yaml` and `data/mined/inventions/register_frame.yaml` key every row `upper:`/`lower:`, and `register_frame_draw._VOICES` is `((0, "upper"), (1, "lower"))`. A third or fourth voice has no home band, shape class, apex, opening or gather to draw — a MINING gap, not a refactor, which is why §4.5's rank-keyed frame and the S0 3-rank artefact are the load-bearing part of this design.
    - **The one shipped 3-voice genre opts OUT rather than extending.** `sinfonia.yaml` declares no `register_slice` and says why in its own prose; the counterpoint solver is pairwise by construction (`SolvedPair`, `enumerate_pairs`) and hard-capped at 3, with the third voice ADDITIVE on a frozen pair at a literal index (`VOICE_CS2 = 2`). A fourth voice needs a new pair set, a new frozen-voice law application and a new library index.
    - Already N-voice and NOT obstacles: the checker (all-pairs), the retrieved close (it reduces a Bach final to N lines; the `>= 3` arm exists and works), scoring and consorts, and `keyboard_scoring(voice_count=...)`, whose default of 2 is a tell rather than a wall.

## 9. Rulings: settled, taken on the S0 report, and what is still open

| # | question | disposition | what one path changes |
|---|---|---|---|
| R1 | runner definition | (a) 16th coverage, adopted | used at N=2 too (§3.5). S0: population SELECTION stays revision 2's figural test (R1-figural keeps 11 of 14, §3.1) |
| R2 | mining populations | (a)/(a) adopted | extended to N=2 with the same selection code: prel2fig; motion2, inv2fig and lute are sensitivity only. The non-trading class is decided once for all N at S0. **S0 settled it:** N=3 846, 881, 883; N=2 848, 924, 850, 995, 997, 999 (§3.2, §3.5) |
| R3 | N=2 confirmation; `.brief` key | superseded by ruling 1. `.brief` `texture` key accepted for texture presets | how the no-change claims and window lists are confirmed under E008: **Q1** |
| R4 | clock | (b) adopted at N=3 | the same function at N=2 with E one-point data (C1 by ruling). N=3 halving is decided by S0's test, not assumed None: **S0 settled it, None**; turn ratio 1.60. Realised rates are checked over real blocks (§4.4; census (v) not yet run) |
| R5 | roles and presence | (b) adopted | no secondaries at N=2; the device table stays authored there (C7) |
| R6 | outer homes | (a) adopted | the walk home is already a runner-state dock. The inner-runner clause (frame homes for the inner runner and for the principal during its turn) is kept and built at S5. C5/C6 by ruling |
| R7 | runner-adjacent clearance | **(b) RULED 2026-09-17**, on the `all_sounding_bars` floors (below) | one seat geometry at every N; the N=2 principal bound stays 8 (E), hard from S1.3, and R7(b) binds secondaries only |
| R8 | hand span | (b) 12 st adopted | vacuous at N=2 |
| R9 | window realisation | **(a) RULED 2026-09-17** (second set) | the principal family is called once at N=2 (the HEAD call) |
| R10 | metres | **(a) RULED 2026-09-17: prelude3 in {4/4}**, with the weak-slot profile from fig13 + trusted4 and the floor in movement bars (below) | metre rulings are written as `metre_exclude` (#0478) |
| R11 | checker | (i)-(v) adopted; **(iv) RULED 2026-09-17: keep the tiers**, revisited only on S3's dark renders (below) | interior pairs only (none at N=2) |
| R12 | mix | (a) static, adopted | same at every N |
| R13 | four voices | **(a) RULED 2026-09-17** (second set), after the 3v ear pass; prelude4 {4/4} | S5's code additions are listed (§6) |
| R14 | inner seat | (b) adopted | built at S3; non-texture consorts keep `keyboard_scoring` |
| R15 | sequence trio | (d) measured first; S0 found no option supported, and **(a) RULED 2026-09-17** (below) | **the one-path constraint resolves to "no change":** the principal keeps HEAD's family (`spun_parallel` / `spun_suspension`) at every N, so there is no S1.B row, and the secondary takes the ordinary backed-off C/H draw with no sequence-specific row |
| R16 | direction/conversation | **(b) RULED 2026-09-17** (second set), stop if no quote class | **Q3 resolved by its pre-chosen branch: the held-out test was INCONCLUSIVE (S0), so no quote class**; arcs and the hold exchange only; quotes only as an S4 A/B. The N=2 quote share is 0 |
| R17 | regime forks | **(c) RULED 2026-09-17: one path now** (second set) | branches keyed on something other than N are named with evidence (§4.2); none needs an operator exception |
| R18 | engraving | (b) adopted | planned rank staff homes for texture presets |
| close | N-line close playability | **(i) RULED 2026-09-17** (below) | the actuator_voices row gains a holdability field, read only by presets declaring `inner_seat`; no 2-line close is touched |

**Ruled on revision 4** (operator, 2026-09-17):
- **Q1: (c).** A one-time uncommitted before/after compose read for the no-change and listed-window claims, deleted after reading. Never committed, never a test or guard.
- **Q2 item 1: (1a).** `s/close-draw-guarantee` is merged or dropped by the operator BEFORE S0; then P1 rebase, then S0. **Done:** merged as `975e5b9e`, rebased onto `7f1345eb`.
- **Q2 items 3-4: (3a) + (4a).** Baseline hearings first: toccata_prelude 1-3 and prelude_arch 1004/1007/1000/1021 on master's stack after P2. Then a labelled A/B per mechanism stage for prelude and prelude_arch. toccata_prelude gets checker + Bob per stage and one whole-set listen after S1.5b.
- **Q2 item 2:** publishing approved folders is asked before the first one-path merge.
- **Q3: (a), with (b) pre-chosen.** Pre-register the quote definition, test and placement anchor on the cleaned 4-voice FIG_SOLO inner voices. If the held-out test fails or is inconclusive, the first 3-voice audition carries arcs and the hold exchange without quotes; quotes return only as an S4 A/B.
- **Q4: (a) by default** (no objection raised). A floor_exception for the 13 figural 3-voice preludes (846 kept out), stamped in the artefact as invention's 15 were. **S0: stamped** in `frame_ranks_3v/register_frame_ranks.yaml`.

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

**Still open after these rulings** (none blocks S1.0; each is named where it bites):
- **The RESET question on the `after_last_live_window_start_state` carry** in the staged articulation tables (§10 S0). The rename has LANDED (the field was staged as `window_start_persistence`, a name that claimed a previous window START it never read); what is left is the reset alone. The carry is one state per VOICE and survives an owner change, so its `after_<state>` condition is that voice's state at the last chord-WINDOW-START position at which it was live (a non-runner that is not tacet, so a held voice counts), many bars back on a return to an earlier owner. Resetting it at owner changes — as the hold exchange's `last_holders` does, that one naming a CLASS — would drop 335 of 1715 rows at N=2 (34 cells) and 412 of 3218 at N=3 (148 cells), summed over the four staged articulation runs per topic. A ruling before S2 reads the grammar; no plan object reads the field.
- **The B3 change-beat widening** (§3.5): both readings are staged and labelled; the ruling on whether the widened population may inform design is still owed. S1 acts on none of it.
- **The census geometry question** the leash sensitivity opened (§4.5): HEAD's state bar minimises a joint cost that needs a previous bar, so only S2's dark reporter can read it.
- **The realised-clock question** if census (v) shows Bach's per-piece rates cannot be realised over the engine's blocks (§4.4): a clock-design question to the operator before S2.
- **The trading-only clock quantiles at N=3** (§4.4): S0 staged fig13's per-piece rates with 881 and 883 included (q .11/.37/.54), and the population the clock draws from excludes the non-trading class. The quantiles owe that re-read before S2 draws a P.

## 10. Staged build plan

Each stage ends in ONE confirming action with its prediction written first. A failed prediction, a surprise, a follow-on fault or a second recompose on one change is a hard stop (way_of_working.md).

### Preconditions

- **P1. DONE:** rebased onto `7f1345eb`.
- **P2. DONE:** merged as `975e5b9e` (Q2). It changed metres, finals, the surface filter, tempo and the three genre files S1 edits.
- **P3. RULED 2026-09-17 (§9 ruling 6): the pre-P2 folders are audio-only records.** Every pre-P2 prelude and toccata folder, preludes4 included, re-composes in a different metre and close, so `tools/publish_folder.py` refuses it; none is re-published, and no S1 claim rests on one. P3 no longer blocks the first one-path merge.
- **P4.** Baseline hearings per Q2 before the toccata_prelude and prelude_arch gates, **plus the prelude baseline hearing of master's current set** (seeds 1-5 and 8/15/23 as they compose now). By P3's ruling that hearing **is the referent**: census (i), census (iv), S1.3's refusal stop and the S1.6 whole-set gate are judged against it (§5.5). Every P4 and S1 Bob brief names the known faults: #0415 (prelude AND toccata), #0404, #0407 (closes), #0399. #0425 was on that list and is FIXED (2026-09-21). **Heard and approved on 2026-09-18** (the operator: *"all approved"*): prelude 1-5, toccata_prelude 2-5 and prelude_arch 1004/1007/1000/1021, composed on master on 2026-09-17. Toccata 1 was left out for its close's 12 range errors (#0482). The delivery folder, `d:\downloads\serenda\baseline_2026-09-17`, has since been cleared, and this line is the record. **Heard 2026-09-23** (renders `d:\downloads\serenda\p4_prelude_8_15_23`): **seeds 8 and 23 APPROVED** (*"nice enough"*); **seed 15 REFUSED** (*"weird, lots of parallel rhythm"*) -- its moving peer struck its running-8th figure's onsets in 15 of 29 bars. Fixed by the operator's 3/8 refusal (peer_rhythm_grammar.md §6, master `8de88d0c6`): a dialogue piece never runs its figure in 8ths in 3/8, so 15 now draws a 16th figure (lockstep bars 0/29) and is a different piece; delivered alone for his re-hear (`d:\downloads\serenda\p4_prelude_15_peerfix`). Blind Bob refuses it on the prelude engine's standing faults, not its rhythm. **Re-heard and APPROVED** by the operator the same day. Seed 4's approval (2026-09-18) predates the refusal, which moved its bars 17-19 (the augmented close now plays the 16th head).
- **P5.** Q1-Q4 RULED 2026-09-17, and the six S0 rulings taken the same day (§9). What is still open there ("Still open after these rulings") blocks nothing before S2.

### S0: measurement and census (tools/ and data/mined only; no src edits; calls HEAD production functions)

**Status (revision 9): the N=2 census half is BUILT** (`data/mined/nvoice/plan_census_2v/`,
`.venv\Scripts\python.exe tools\census_nvoice_plans.py`). It is a measurement, never a gate: it exits 0 and
states its verdicts in `predictions.yaml`.

*How it reads HEAD.* There is no plan-only entry point in `src/`, and "no new code" forbids adding one, so
`tools/nvoice_plan_read.py` mirrors `driver.compose`'s plan prefix step for step (resolve, tension curve,
scoring, pair, `formal_planner.plan`, `attach_register_plan`) and stops before the render. The mirror was
**proved plan-equal** to `compose(...).plan` on prelude 3, toccata_prelude 1, prelude_arch 1004 and invention
1000 (whole `FormalPlan` equal, gait variants included). Re-run that proof whenever compose's plan prefix
changes. `FormalPlan` does not carry the device blocks, the break plan or the press bar, so
`tools/nvoice_plan_blocks.py` re-derives them with HEAD's functions and the same seeds `build_spans` uses. It
then ASSERTS the result against the plan: the block bars equal the figuration body bars, each span lies inside
one block, and every swap-block bar's re-derived role equals the plan's `lead_role`. That covers 482 bars over
32 device plans. The registration is read before any plan is built and is pinned by sha256 in `provenance.json`,
with HEAD and an empty dirty draw path.

*The definitions the design did not state* (build plan R1-R10). Each was taken at the plan's recommended default
under the operator's delegation, 2026-09-23, and each is a `definitions` token in the registration:
- **R1, the plan path:** a tools-side mirror (above), not a `plan_piece()` extracted from `src/`.
- **R2, (i)'s band population** (`dp_seated_pooled`): the pooled DP-seated windows of prelude and toccata_prelude.
  prelude_arch is a reference row, because its seat is the legacy target that S1.1a replaces. D.solo windows are
  flagged and counted.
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
  S2's work.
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

**S0 N=2 census, outcome** (82 plans, 78 planned, 4 refused; every number from the staged artefacts):
- **(i) seat clearance, IN BAND.** Re-octave is .004 of the DP-seated spun windows: 4 of 909 over prelude and
  toccata_prelude: 3 on prelude 24 (bars 10-12, each the second window of a split bar) and 1 on toccata_prelude 7
  (bar 10, its first window). Relaxations are 0 on seeds 1-5 and 8/15/23, and 0 anywhere. None of the 3,861
  self-check applications failed. The P4 half of the relaxation stop is clear: 0 relaxations on the approved
  seeds 1-5. Three of the four
  re-octaves exist only under R3's comparator, HEAD's at-or-below rule for a bass-led support: at each, the seat
  nearest the target already clears and HEAD takes it. A nearest-only comparator gives 1 of 909. The verdict holds
  either way.
- **(ii) ladder.** It fires on 7 of 24 preludes and 1 of 8 toccatas, and every firing clears at rung 1. Invention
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
- **The selection data is DATA** (operator ruling 2026-09-18). `data/selection/populations.yaml` pins the twelve populations with the recipe that re-derives each -- a base or a parent, a named selection, number-set and movement-set narrowings -- and `data/selection/families.yaml` holds the bar-role thresholds, the two selection families with their gates, and the named selections. Both have exact-key loaders that ship the fixtures they refuse (19 reject fixtures, E007). `tools/nvoice_corpus.py` is a facade over sixteen siblings, each under M008's 80-statement cap, so the opt-out marker that was an open review gate is gone. What stays code, and why, is stated in `data/selection/_readme.md`.
- **Nothing measured moved.** Every population reproduces on its design bar count; every population row -- members, bars, cite, each reject with its reasons and shares -- is field-for-field identical to the run before the move; 62 of the 66 staged artefacts are identical bar the corpus stamp, and the other four differ only in prose. The artefact's `criteria` block is now the two data files echoed rather than a code-side transcription under python names, its `notes` are derived per base and per voice count, and the family `lines4` is `lines`.

**Status (revision 6):**
- The corpus half is BUILT and verified, staged uncommitted under `data/mined/nvoice/`, and **its defects are fixed and re-verified** (2026-09-17). Outcome, outcomes table and what is still open are below.
- The N=2 census half, (i)-(viii), was NOT built then. It is since revision 9 (above).
- #0484: every tool selects by (catalog, number, ordinal) and maps device labels through each staged run's own `args.json` feats. Stored `movement_id`s are never joined.

**N=2** (prel2fig; sensitivity motion2, inv2fig, lute, plus850). Ratify wf3 into:
- `tools/mine_texture_grammar.py --voices 2`:
  - clock, tenure by position, first-turn length, top share per piece;
  - runner-set shares including two-runner bars; roles including R' by device;
  - articulation by legal option at both alignments; density;
  - arcs by turn length; quotes; attack totals;
  - who carries the quality tone (7th);
  - the upper voice's strong-beat member distribution over a bass runner.
- `tools/mine_register_frame_ranks.py --voices 2`: the rank schema vs `register_frame.yaml`, gaps, dock, clearance G1-G3 in seat geometry. Reported only; the rows stay re-keyed M1 values (C11).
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
- **N=2, all in band:** pooled change .340; lone top .637; P(attack | tie legal, bass runner) .488; C density p50 8.0 / 8.0; homes 71.0 / 54.0; G3 .939 / .951; quote near <= far (bass 1/131 vs 3/127; top 0/58 vs 1/55).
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
| secondary articulation | plan grain P(attack \| tie legal) .156, illegal .736; exchange .875 vs .408 | §3.2, §4.6 | the hold-pattern draw, with the exchange state reset at owner changes |
| register | phi by runner state; A2 floor 3.0; per-rank seam p99 9.9 / 17.6 / 12.5 | §3.2, §4.5 | `RegisterFrame.inner`, A2, the seam bound per rank |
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

**S0 defects: fixed, and what is left.** Revision 5's defect list (shared module, texture, frame and census, quotes, sequence and profile, finals, calibration, docs) is **closed and struck**: the fix workflow of 2026-09-17 **fixed or reported** every entry — what it reported rather than decided is the Still-open list below — each fix was re-verified independently, and each re-staged artefact carries a `restaged` note. What the fixes moved: `clock.yaml` lost its duplicate non-trading verdicts; the N=3 `hold_exchange.given_previous_holders` rows were re-counted (164 -> 149, 12 cells -> 10); BWV 1011.1's N=2 shares were withdrawn as wrong; `harmony_anchor.yaml` and `negative_results.yaml` are new; the frame's floors are keyed by bar set; the census gained 150 `R7=b_all_sounding` cells and the `leash_sensitivity` block; the finals census gained `ruled_metre_residuals`, both target sources and its own schema bump; the sequence trio's interval class was made directed where the definition is directional (one beat moved: fig13 dissonant_vs_bass 2nd 17 -> 16, 7th 26 -> 27). **No other measured value moved, and no registered verdict changed.** **Since then (2026-09-18):** the one real duplicated constant is folded — the ruled R8 hand span 12 was written twice, as `census_nvoice_seats.R8_HAND_SPAN` and `nvoice_finals_census.R8_SPAN`, and now lives once as `nvoice_corpus.R8_HAND_SPAN`, which both read. Revision 6's duplicate-constants list was otherwise FALSE and is struck (it named `census_nvoice_seats.py:98`, `nvoice_finals_census.py:96-97`, `texture_grammar_line.py:52-54`, `texture_grammar_artic.py:51` and `mine_b3_change_beat.py:53-54`): those files already read `nc.OCTAVE` / `nc.PITCH_CLASSES`, and `STEP_MAX`/`THIRD_MAX`/`FIFTH_MAX`, `ATTACK_TOLERANCE`, `CHORD_BEFORE`, `PITCH_BEFORE`, `SUSPENSION_STEPS`, `SIXTEENTHS_PER_WHOLE`, `TRITONE` and `GRID` are each defined exactly once, at their own module's minimal scope.

**Still open (the fix workflow reported each rather than deciding it):**
- **`after_last_live_window_start_state`** — RENAMED from `window_start_persistence` in every staged articulation artefact at both N, and no number moved with the name. Its reading, exactly: it is counted at WINDOW-START positions only, over every non-runner voice that is not tacet — held voices included, since a companion is read whether or not it attacked — and the `after_<state>` condition is that voice's state at the last chord-WINDOW-START position at which it was live (a non-runner that is not tacet, so a held voice counts), which on a return to an earlier owner is many bars before the window the row names, because the carry is one state per voice and survives an owner change. **What is still owed, before S2, is the RESET ruling**: should the carry reset at an owner change too, as `last_holders` does? Measured, not assumed: resetting drops 335 of 1715 rows at N=2 (34 cells) and 412 of 3218 at N=3 (148 cells), summed over the four staged articulation runs per topic. It is a reference field no plan object reads (§4.3 lists the tables that are read).
- **The B3 widening** (`mine_b3_change_beat.py`): both the thin prel2fig reading (n=8) and the widened one (n=72, dominated by 893 and the lute) are staged and labelled; the ruling on whether the widened population may inform design is owed. S1 acts on neither.
- **The `mine_half_bar_clock` helpers are COPIED, not promoted**, and pinned to the original by a test that fails if either side changes. The committed tool is outside this work's file scope; promoting the four helpers and deleting the copy needs a ruling.
- **Owed `src/` and committed-tool promotions (S1 work, no `src/` edits at S0):** `composition_model/device_schedule_cells.py::_load_vocab`; `planner/figure_register_trajectory.py::_REGISTER_LEASH` and `::_DEVELOP_HOME_LIFT`; `realizer/spun_seat.py::_support_octave`; `register/skeleton.py::_root_degree_in_frame`; `analysis/proof/corpus_check::_GENERATOR_CALIBRATED`; and in committed tools `mine_register_frame.py::_dispersion, ::_ols, ::_seam_bound_rows`, `mine_register_m1.py::_voice`, `mine_register_m5.py::_voice`, `mine_register_m4.py::_bar_notes, ::_sequence_step, ::_exchanged`. Each is one rename plus its callers. Until then the S0 tools read a private name across a module boundary, exactly and knowingly.
- **The selection data is in `data/selection/`** (revision 7), so this list's "which movements" and "by what criteria" questions are now asked of two YAML files with their own loaders and reject fixtures. `data/selection/_readme.md` states the schema, the recipe verbs and the data/code line.
- **The metre-change hole: audited, closed, and one finding filed.** `select_streams` accepted a mid-movement metre change until the S0 fix, which is how BWV 1011.1's shares were staged wrong. Every S0 tool's bar arithmetic was then audited: all bar through `nvoice_corpus.NVoicePiece`, whose two selection families refuse a metre change on the `tMovementMetre` RELATION and then assert the bar clock note by note, except `nvoice_finals_census`, which bars through `extract_bach_finals._final_gesture` at one bar length. No member of any pinned population changes metre, so nothing staged here is affected. **The twelfth population is no longer outside the census** (revision 7): `accepted_2v_preludes` lived as a python literal in `mine_b3_change_beat` and escaped both the re-derivation and the metre-change census; it is declared in `data/selection/populations.yaml` like the other eleven, reproduces (19 members, 981 bars) and changes no metre -- the conclusion that stood unmeasured is measured. The six COMMITTED `bach_finals.json` entries that did (BWV 212.4, 212.6, 212.20, 245.24, 599.1, 649.1) are **FIXED** (#0525 with #0425, 2026-09-21): the miner takes its bar clock from the metre RELATION through `analysis.io.canonical_grid`, cuts the window on the BARLINE, stores the WINDOW's metre and refuses by name a window no single bar length governs. Measured on the rebuilt corpus, two of the six were wrong -- BWV 212.4 and 212.6 close in 4/4 under a 3/4 head signature, and both are among the seven movements now refused -- and the other four were cut at the right bar length after all. 212.4 was the sole 3-voice major 3/4 candidate, and losing it was the ruling's accepted cost.
- **Verifier notes, every cite re-checked against the code 2026-09-18; none of them moves a number.** RESOLVED since revision 6: `census_nvoice_seats.py`'s empty-compass assert (`Rows.__post_init__`, `:357-359`) now ships the reject fixture it lacked, `census_nvoice_seats_test.py::check_an_empty_compass_is_refused`; and `_spun_runner_seats`' docstring (`:275-282`) no longer calls the leash-off pass "HEAD's geometry" — it says outright that neither reading is HEAD's own pick and that the two BRACKET the state bar. STILL STANDING: the A2-floor agreement between the two bar-set readings is now stated as prose (`companion_companion_has_one_reading`, pinned by a test) rather than as a boolean that could not be false -- A2 is computed once and handed to both readings, so the number is right and nothing is being checked; `nvoice_finals_census.py:829`'s `import_closure_scan_roots` names the roots the dirty scan is bounded to, not a bound on the import closure it is keyed beside; the port-boundary claim (ambit <= 24) is one semitone conservative, the first divergence being at 26; and at N=3 the strict and tolerance articulation artefacts are byte-identical, so they are one reading staged twice, not two confirmations.

### S1: the one path at N=2

#### S1.0 Restatement (predicted note-identical for every consumer)

Built as a sequence of commits, each confirmed by Q1's instruments.

**Build**
- `plan_owner_schedule` + OwnerSchedule with the `period_pair` and `even_split` laws; N=2 E preset rows; prelude_arch's phase bank emits the object; `realise_device` takes `owners`.
- Rank-keyed `span_roles` (top/bass values unchanged); the root obligation keyed on the register-bass principal (D011) in the four families.
  - **#0381 choice, stated -- and BUILT ON MASTER 2026-09-21 under the operator's own ruling, so S1.0 inherits it rather than building it: wire `RootPin` now as a planner pin that carries HEAD's per-family onset rule** (peer: the bar-starting window; held and suspension: every window's first strike; leap: the bar's first beat). The four families read the pin instead of the inline `state_root` flag. It is note-identical by construction and gives one home (L017), per the operator's 2026-09-15 "wire it" ruling. S2's claim order reads the same pins and adds no third home.
  - Wiring `plan_root_pins` AS BUILT would pin every slot onset, undo the B3 refit (f) and trip the note-identity stop, so its onset rule becomes family data first.
- TexturePresets `runner_companions_2v`, `leaping_bass_2v`, `arch_2v`; the `texture:` key in the three genre files; `brief_resolver_texture.py`, `ResolvedBrief.texture`, and the refusal of a spun-path Form without texture.
- `plan_texture` / SpanTexture on every spun and pedal span:
  - family and strike-rule ids;
  - `holder_by_bar` from the same `Dist` picks;
  - `dropped_after_render` for D.solo non-runners.
- Stamp-chain extract (same order, `content_rng` consumers unchanged). `stamp_peer_grammar` untouched.
- `RegisterFrame.inner` (empty); `draw_frame` over rank rows; the re-keyed 2-rank artefacts; the frame drawn in `formal_planner` before `build_spans` and stored on `FormalPlan.register_frame`; `run_register_plan` reads it.
- RegisterScript (bar, w) with the derived w=1 principal seat from the shared seat function; validators still judge w=0 only.
- Per-(bar, w) pair rows with class and bound; DPSpan hooks (None) and `free_voices`.
- The lane door with HEAD values and its readers (prelude_arch keeps its plan-less branch until S1.1a).
- Line-source rows, read by the draw AND by `final_coverage.final_drawable` (the resolver's metre palette); `RetrievedFinal` provenance; the close mean formula; `_stamp_close_handover` over every voice.
  - The rows live in `cadence_line_sources.py`, net zero statements in cadence_retrieval (78/80).
  - No second minor refusal: `metre_palette` already refuses.
- The shared span-render loop, called by both models, threading HEAD's state (per-span prev reset, two-tail carry, solo drop) unchanged.
- Checker runner seat; names from the layout; planned staff homes (sibling module).
- `FigurationSpec` field changes. The chromatic probe passes a SpanTexture.

**Not in S1.0** (N=2 never executes them): Exclusion and re-request, secondaries' producers, claim allocation among companions, the inner seat Instrument, interior checker keys, `hand_span`.

**Tests** (targeted, at the gate)
- The one-point clock population returns P=2 for any draw; `_swap_roles` output is reproduced by the `period_pair` law and prelude_arch's by `even_split` (under Q1(b)).
- The planner's `holder_by_bar` equals the render's per-ordinal picks.
- The derived w=1 seat equals `_support_octave`'s choice for that window.
- The 2-rank frame draw consumes `SEED_REG_*` + stride x rank and the Q1 contracted-axis sources.
- line_line rows at bound 8 report exactly the bars where the target gap < 8.
- Brute-force DP property test with hooks None, and with hooks (tacet gaps, a tie row, an exchange).
- Structural call-order test of the moved chain.
- Reject fixtures:
  - the TexturePreset and TextureGrammar loaders on a missing key, an extra key, and a population under the floor without `floor_exception`;
  - a device_schedule brief without `texture:` at N=2;
  - a preset contract mismatch.
- M008 measured directly for every touched module (§12).
- `tests/close_coverage_guarantee_test.py` (every genre x affect x mode) on the gate.

**Confirming compose:** prelude (S1 seed set), toccata 1-2, prelude_arch 1004/1007/1000/1021, invention C/1000 + one minor + Eb/1084, sinfonia C/1000, canon_third_accompanied 1, duetto G/1000, bourree 1.
- **Both sides of every Q1 before/after read are composed on ONE base commit with ONE subject library.** Never compare against older outputs: P2 changed these closes, and the main checkout holds an uncommitted re-sweep of the whole subject library.
- The invention minor seed is chosen per §5.5 (#0472, #0406).

**Prediction**
- E010 counts as before.
- Plan decision lines computed on paper from the plan arithmetic (owner roles per bar, frame values from the artefact and salts, holder classes).
- Checker differences only: `bar_shape_repeat` warnings moved to the runner seat.
- `.brief` gains `texture` for the three texture presets only; per-turn texture lines in the trace.
- Engraving: staff homes differ only where a voice's realised median sits across middle C from its rank home (counted).
- `metre_palette` returns identical palettes for every genre x affect x mode x voice count.
- No note differs anywhere.

**Hard stop:** any note difference.

#### S1.1a prelude_arch onto the register plan

- **Build.** First, the dark reporter: prelude_arch's legacy seats and its DP seats for the same plan, listed per bar. Then `register_slice: preludes`; DP, gate and lanes for its spans; delete spun_seat.py:165-166 and the peer's window-None branch.
- **Prediction.** prelude, toccata and invention unchanged. prelude_arch changes exactly at the reporter's bars: the census (vi) octave moves, DP continuity around 52 and 76, the peer's scripted-window rank. Refusals as the reporter counts.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude_arch labelled A/B per Q2.

#### S1.1b Companion semantics split from `elaborate`

- **Build.** The seam carry, raised-pc exclusion and quality bias read no Form flag; `elaborate` keeps runner elaboration only.
- **Prediction.** prelude and toccata unchanged (already elaborate). prelude_arch: span-seam veto changes and the quality want on the census's vii° bars; the list comes from the Q1(c) read.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude_arch A/B if the list is non-empty.

#### S1.2 WITHDRAWN (revision 4)

The principal keeps bar-grain seats with the derived half (§4.5). No N=2 change.

#### S1.3 Plan-hard seat clearance

- **Build.**
  - First, the dark reporter: the old and new principal solve per plan; every window whose seat differs; every window with an empty admissible set.
  - Then: principal candidates = the render seat set; A1 rows on w=0 and w=1; `_support_octave` returns and asserts the lane seat; the relaxation is deleted after its parity test; L030 on an empty admissible set.
- **Prediction.** The reporter's window list and refusal list, equal to census (i) on HEAD-reachable windows. invention unchanged.
- **Gate.** E010 zero, Bob -> Chaz, then an A/B per genre with a non-empty list (seeds 8/15/23 as they compose on master included for prelude).
- **Hard stops:**
  - any refusal outside the reporter's list;
  - any `parallel_perfect` or `exposed_second` introduced (the S13.8 2b signal);
  - a refusal on a seed the P4 baseline approved (goes to the operator).

#### S1.4 D.solo non-runners tacet

- **Build.** The reporter (DP with and without solo nodes); then no DPSpan and no render for non-runners in solo spans; `dropped_after_render` flipped to T; the T-iff-None assertion; re-entry events.
- **Prediction.** The reporter's neighbour windows; the solo figure note-identical.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude A/B on seeds drawing D.solo.

#### S1.5a Spun CompanionState (position only, within a seat class)

- **Prediction.** The first principal notes at spun span starts inside a tenure (census (vii)); toccata first strikes inside a tenure. Every V/V suspension-span start inside a tenure is listed as "a new downbeat suspension may sound here".
- **Gate.** E010 zero, Bob -> Chaz, then the prelude A/B, plus the toccata and prelude_arch lists per Q2.
- **Hard stop:** any change at a swap bar (S13.8's swap register event must be untouched).

#### S1.5b One seam carry across spun and pedal spans

- **Build.** First, the dark render-time reporter: for every first pedal bar after a spun span, whether the drawn holder's candidates survive the veto against the carried pair. Then the voice-keyed carry, the pedal holder veto, and the walker seeded from the carried note.
- **Prediction.** The reporter's bars; refusals equal to its count of drone bars whose single candidate parallels the carry.
- **Gate.** E010 zero, Bob -> Chaz, then the prelude A/B plus the prelude_arch GATHER list.
- **Hard stop:** any L030 outside the reporter's list.

#### S1.6 Whole-set gates, then the S1 merge on approval

- **prelude:** the set vs master's set (same seeds, same stack).
- **toccata_prelude and prelude_arch:** per Q2 item 4.
- **invention:** confirming composes + the refusal census (no ear).
- Bob -> Chaz on each set first. Log; ask to commit.

### S1.B: Bach N=2 data A/Bs, only by ruling (after S1 merges; do not block S2)

One row per audition (§5.3): C1 clock, C2 strike rules, C3 density, C4 clearance, C5/C6 homes (after measuring more keys), C7 D.modulate role, C11 frame rows. Each runs on prelude seeds with its predicted window list, changes one preset row's source, and is decided by ear.

### S2: N=3 plan, dark (planner-level test, seeds 1-24, no render)

**Starts after S1 merges.** If the operator wants S2 earlier, it may start after S1.3 lands. S2 is then rebased onto every later S1 commit with its full prediction set re-run; no S2 result carries across an S1 commit.

**Build** (data and draws on the existing one-path functions)
- `prelude3.yaml` (**{4/4}, R10(a)**, written as `metre_exclude` over the other six pool metres, #0478), `runner_companions_3v`, the `preludes_3v` rank rows (Q4; promoted from S0's staged `frame_ranks_3v`, floors read on `all_sounding_bars`), and the 3v texture grammar with backoff (promoted from `texture_3v`, the exchange table as re-staged). The artefacts are promotable as they stand; the one grammar field still under a ruling — `after_last_live_window_start_state`, and the ruling is the reset question, the rename having landed — is not read by any plan object (§10 S0).
- The clock draw (fig13's trading pieces; turn ratio 1.60; halving None).
- The role draw (pedal spans conditioned on the modal holder class).
- Hold patterns before the solve, with DP tie rows.
- Arcs and phi, with draw-time feasibility.
- No quotes (Q3 INCONCLUSIVE; S4 A/B only).
- Secondary nodes per window, pedal windows included.
- Member seats; allocation and the quality owner.
- A2, plan-level parallel and approach rows; RegisterScript and validator rows per window for secondaries.
- Companion rhythms (N=3), from the **fig13 + trusted4** profile, its floor counted in movement bars (R10).
- Sequence spans per **R15(a)**: the principal's HEAD family and the ordinary secondary draw. No sequence-specific code or row is built, so there is no S3d mechanism beyond confirming it.

**Predictions**
- Exactly one R per body bar; roles constant per span (the holder per bar); turn starts only at span starts.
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

**Dark rendered sub-steps.** Diagnostic composes of seeds 1-5 are never delivered. Each has its prediction written first, and a hard stop on any exhaustion assert.
- **S3a:** C-line secondaries in D.trade spans; the search with re-requests and `excluded` (applied after family fallbacks, with reject fixtures). Predict: zero exhaustion asserts; re-requests <= 5% of windows, all traced.
- **S3b:** held secondaries and the hold exchange. Predict: realised ties within 15 points of planned.
- **S3c:** pedal secondaries in the N-voice pedal orchestrator. Predict: zero exhaustion at drone bars; seam veto counts as traced.
- **S3d:** sequence spans under R15(a) — no new mechanism, so this is a confirmation that a sequence span renders as ordinary texture, folded into S3a's run unless its windows differ.
- **S3e:** the N-line close through `draw_voices` in **4/4** (R10(a)), with the **(i) holdability filter** on the actuator_voices row and the bass-ceiling safety of §4.9, whose dark count comes first; the inner seat Instrument; `interior_spacing` and `hand_span` at the tiers R11(iv) keeps; names; the planned staff split; static mix.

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

One mechanism per audition, on its own salt: R6(b) docked top home; the R7 alternative; R4(d) middle excursions; R9(b) co-equal search; R12(b) no duck; the principal's 3-voice strike table (§8 item 17); quotes (Q3(b), only if a quote class is ever defined).

### S5: N=4, {4/4} only, after the S3 ear pass (ruling 3)

- **S5-0 measurement:** FIG_SOLO cleaned (drop 606, 607, 852): owners, tenure, transitions, rests and placement; the inner runner's opening degree; the `keyboard_4v` rank artefact — which also gives four ranks their own gather, retiring the 2-rank INFERENCE the finals census had to use (§3.4). The 4-line final holdability at span 12 in 4/4 is ANSWERED by S0 (major .192, minor .50 on the 2026-09-23 re-stage; §6), and **the close is ruled (i)**, so prelude4 draws 821 and 862 in major and 945 and 639 in minor; S5-0 states whether two major finals are enough before the build.
- **Build:**
  - the `drawn_tenure` law and the owner-transition draw;
  - rank-keyed runner binding, trajectory home and opening offset for inner ranks (§6);
  - the principal's frame home in inner-runner turns;
  - the 4v grammar (low-n flag, backoff);
  - structural rests and the opening stagger;
  - `prelude4.yaml` (metre [4, 4] only);
  - staff split {S, A} / {T, B}; N=4 allocation.
- **Predictions** (seeds 1-5):
  - E010 zero; zero exhaustion;
  - inner-seat runner share within the cleaned band;
  - a resting voice in the share computed from planned opening turns and solo incidence;
  - complete triads on 50-70% of strong beats, root doubled first;
  - 2+2 staves;
  - outer-rank runner seats identical in rule to S3's (additive).
- **Gate:** Bob -> Chaz -> ear.

## 11. Risks and hard-stop signals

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

**S1 edits on the executed path of the in-ruling genres**
- **composition_model:** device_schedule_model.py (owner schedule call; chain extract; calls the shared loop) + new device_schedule_stamps.py; prelude_arch.py (OwnerSchedule emission; texture stamp; calls the shared loop).
- **planner:**
  - new device_schedule_owner.py, texture_plan.py, register_lanes.py;
  - formal_planner.py (frame draw before build_spans);
  - device_schedule/device_schedule_device_isa.py (owners argument).
- **planner register:**
  - register_driver_step.py (reads the plan frame; lane door);
  - register_script_costs.py (`free_voices`; derived half; S1.3 candidate set);
  - register_script_solve.py (hooks; L030 on an empty set);
  - register_ledger_build.py and plan_invariants_register.py (per-(bar, w) rows with class and bound);
  - register_frame_draw.py and register_frame_load.py (rank rows);
  - register_trace (windows).
- **register:** span_frame.py (rank roles; pedal seat function); new shared seat function (the `_support_octave` rule for plan and render).
- **common:**
  - domain_texture.py and constants_texture.py (new);
  - domain_plan_figuration.py; domain_plan.py (lane door);
  - domain_register.py (RegisterFrame.inner; RegisterScript windows);
  - domain_brief.py (`texture`); domain_cadence.py (RetrievedFinal provenance);
  - constants_planner_axes.py (owner salt).
- **realizer:**
  - new span_render_loop.py;
  - spun_seat.py (lane reads; S1.3 relaxation deleted; legacy branch deleted at S1.1a);
  - spun_dialogue.py (lanes);
  - spun_gesture.py (semantics off `elaborate` at S1.1b; CompanionState at S1.5a);
  - spun_peer.py, spun_support.py, spun_suspension.py, spun_leapbass.py (D011 key; rule ids);
  - spun_carry.py (voice-keyed at S1.5b);
  - realize_span.py (pedal orchestrator; seam carry; walker seed);
  - realize_companion_draw.py (the pick exposed to the planner).
- **cadence:** cadence_gesture_render.py (mean formula; row-keyed durations and seating); cadence_retrieval.py (row-keyed filters and source) + new cadence_line_sources.py; data/cadences/line_sources.yaml.
- **brief:** new brief_resolver_texture.py; brief_keys.
- **annotation and checker:** vocab + a sibling beside build_running (names from layout); piece_checker_repetition.py (runner seat).
- **output:** new staff_home_planned.py beside staff_assign.
- **data:**
  - prelude.yaml, toccata_prelude.yaml, prelude_arch.yaml (`texture:`; `register_slice` for prelude_arch);
  - grammars/device_schedule/textures/*;
  - mined/preludes/texture_grammar_2v.yaml (promoted from S0's staged `nvoice/texture_2v`);
  - the re-keyed preludes and inventions register_frame.yaml.
- **tools:**
  - S0's tools (§0 Measurements), built and committed (`759db5fcb`, `89066ef23`): `nvoice_corpus.py`, the `texture_grammar_*` modules, `mine_b3_change_beat.py`, `register_frame_ranks_load.py`, `census_nvoice_seats.py`, `mine_quote_class.py`, `mine_sequence_trio.py`, `mine_companion_profile.py`, `nvoice_finals_census.py`, `nvoice_checker_calibration.py`, each with its `*_test.py`;
  - the N=2 census (revision 9): `census_nvoice_plans.py`, `nvoice_plan_read.py`, `nvoice_plan_blocks.py`, `nvoice_plan_population_load.py`, `nvoice_code_state.py` and the `plan_census_*` item modules, each with its `*_test.py`;
  - the chromatic/panel_render.py caller (passes a SpanTexture).

**Consumers**

| consumer | runs through | S1 outcome |
|---|---|---|
| prelude | everything above | audible at S1.3, S1.4, S1.5a, S1.5b; whole-set gate |
| toccata_prelude | same Form, leap family, register driver, gathered close | audible at S1.3, S1.5a, S1.5b; gate per Q2 |
| prelude_arch | spun realizer, pedal path, phase clock, shared loop, template close | audible at S1.1a, S1.1b, S1.3, S1.5a, S1.5b; gate per Q2 |
| invention | frame (rank rows, identical), imitative DP, rows, HEAD ladder, close handover, gathered 2-line close | predicted identical; confirming compose + refusal census |
| sinfonia | close draw (actuator_voices row, no gather), resolver, scoring, checker | unchanged; confirming compose |
| accompanied canons / canon_engine / canon | canon degenerate frame, no-gather close rows, `keyboard_scoring` | unchanged; confirming compose (canon_third_accompanied) |
| duetto | landing_frame row without gather, checker | unchanged; confirming compose |
| dances | GaitVariant type only | unchanged; confirming compose (bourree) |
| tools/chromatic probe | realize_span pedal path, empty carry | caller passes its SpanTexture; no behaviour claim |

**New at N>=3:**
- planner: companion_rhythm_source.py, companion_arc.py, hold_pattern.py;
- realizer: companion_search.py, companion_line.py, companion_held.py, companion_filters.py (no companion_quote.py: Q3), pedal secondaries in the pedal orchestrator;
- driver: driver_capability.keyboard_union_seat;
- checker: piece_checker_spacing.py, piece_checker_hand_span.py;
- cadence: the holdability field on the actuator_voices row and its reader in the shared walk, read by `draw_retrieved_final` and `final_coverage.final_drawable` alike (ruling (i); S3e);
- data: genres/prelude3.yaml (`metre_exclude` over the six non-4/4 pool metres), prelude4.yaml; mined/preludes_3v/*, keyboard_4v/*.

Each new module <= 80 statements and each function <= 30, measured directly.

**M008 pressure** (HEAD counts, §3.6; measured before EVERY stage's gate, not at S1.0 only)
- **prelude_arch 79 (not grandfathered):** its render loop moves to span_render_loop.py and its owner emission to device_schedule_owner.py at S1.0.
- **device_schedule_model 78 (`build_spans` 28):** the stamp-chain extract frees room.
- **staff_assign 80:** untouched; planned homes in a sibling.
- **build_running 79:** layout names in a sibling.
- **cadence_retrieval 78 (revision 5; was 76):** line-source rows in cadence_line_sources.py, net zero here; provenance on RetrievedFinal outside it. `cadence_retrieval_voices` 67 and `final_coverage` 8 read the same rows.
- **cadence_gesture_render 72 (`render_retrieved` 25):** the row-keyed duration and seating read goes into `_render_voice_line`'s caller data, not new statements in `render_retrieved`.
- **spun_peer 75:** the D011 key replaces a term; measure.
- **register_driver_step 74:** the frame draw leaves; the lane projection moves to register_lanes.py.
- **device_schedule_device_isa 72:** the owner builder lives in its own module.
- **brief_resolver 90** (revision 5; grandfathered but over the cap and growing; `resolve` 24/30): the texture parse is a sibling called from inside an existing keyword expression in `resolve`, adding no statement to the module.

## 13. Doc drift owed in the build commits, and drift observed at HEAD

**Owed:**
- `docs/Tier3_Design/prelude_voices.md` rewritten from this design as built.
- docs/Tier4_Specs/register_authority_specs.md:
  - §13.7/§13.8 notes: the class-grain nodes with the derived half; plan-hard seat clearance; the legacy plan-less regime retired; per-(bar, w) rows; prelude_arch on the plan;
  - the rank-row artefact schema;
  - one ladder for every chain;
  - §13.11 cross-reference: gather stays inert at every N.
- register_authority.md §6.8(iv): hands are derived feasibility.
- spun_peer.py:77-82 docstring: strike rules are plan-recorded family data.
- spun_seat.py:56-103 and :150-156 comments: relaxation and legacy regime gone.
- spun_vertical.py:90-111 docstring: note-level clearance stays ranked; seat clearance is plan-hard.
- spun_gesture.py:178-181 comment: `elaborate` no longer gates companion semantics.
- prelude_arch.py:50-56 docstring (seam veto on; register plan).
- register_ladder.py:1-13 docstring: one rung list; only the scripted chain climbs it, and only its gate refuses (since `59cfc1a03`).
- register_driver_step.py:1-13 docstring (the frame is drawn in formal_planner; the script is read by the prelude family's render).
- spun_carry.py:35-37 "strictly two-voice".
- realize_companion_draw.py docstring (the pick is planned).
- cadence_gesture_render.py:168-173 comment; cadence_retrieval.py:1-78 module docstring, :163-178 (`_appropriate`) and :288-296 (`draw_retrieved_final`) docstrings; cadence_retrieval_voices.py:3-14; final_coverage.py:1-13 (line-source rows, not voice count).
- base_recipes.yaml D.trade comment: N=2 clock rows are ear-ruled preset data.
- constants_two_voice_texture.py:53 comment (2.27 is N=2 clock data, a different quantity from the turn ratio).
- voice_instrument_model.md:56 (R11); nvoice_checker_rules.md decision #6.
- harmonic_planner_dominant.py docstring.
- harpsichord.yaml reach header (R8); harpsichord3.yaml header.
- Tracer legend; humanisation.md §1.3.
- domain_plan_figuration.py:36-41 M008 comment.
- unified_close.md 4-voice claim; prelude_break_plan.md (B3 refit (f) kept per family).
- data/genres/_readme.md (`texture:` key).
- **From S0 (revision 5):**
  - `data/mined/_readme.md` names each `nvoice/` topic;
  - #0405 is amended to name BWV 966 as well as 873 (the work key is A minor, the movement C major);
  - #0471's cause is rewritten: a unison is stored once in the source MIDI, not a loader fault;
  - #0404's scope gains the span-stratified carrier result (§3.5, §3.2);
  - the cadence_retrieval.py:229-237 docstring says the gate exempts a retrieved span from "the grid chord checks". The checker scopes out only chord_not_stated, unrooted_arrival, and internal unprepared_dissonance and masked_resolution (piece_checker.py:126-131), not `unwarranted_chromatic`, which is the kind #0406 fired (that finding closed 2026-09-21 with #0425's re-cut; the checker scoping reading stands);
  - BWV 847.1 bars 30-32 (top voice to G#6, source max 92) are triaged as a possible octave displacement in the source MIDI;
  - the `bach_finals.json` `bwv: "126"` is BWV Anh. 126 for any printing reader.
- **From S0's fix workflow (revision 6):**
  - the owed `src/` and committed-tool name promotions, and the duplicate constants still to fold into `nvoice_corpus`, are listed in §10 S0 "Still open"; each is S1 work;
  - a finding is owed on the mid-movement metre-change hole outside `nvoice_corpus` (§10 S0);
  - three artefact-note corrections that move no number: `mine_b3_change_beat`'s re-stage note says "882 staged cells" where the file holds 872 measure cells beside 10 bar-kind rows; `mine_texture_grammar`'s write-up says "six module-level tables" and names seven; `nvoice_checker_calibration.py:136-149`'s prose calls the range expectation "PRE-STATED" (§4.11 states the requirement and reports the firing, but no pre-run 0-firing expectation) and calls CANNOT_RUN "kinds whose tier would list them", though three of the five are warnings.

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
- register_ladder.py:9-11 calls the figuration terminal "best-effort placement", but the Q1 gate asserts on a scripted plan (register_driver_step.py:103-104).
- spun_gesture.py:180 names a `wtc_prelude` genre that has no genre file.
- spun_suspension.py:1-17 and :267-282 docstrings say the suspension "lives at the downbeat"; since B3 it fires at every chord window's first strike with a carried pitch (:141-147 via `window_strikes`).
- `solve_placements` raises a TypeError, not an L030 refusal, if a span ever has no states (register_script_solve.py:189-195). Unreachable at HEAD because `voice_candidates` asserts non-empty, but live once hooks exist; S1.3 owns the assert.
