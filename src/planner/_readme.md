# planner

The **planner** — where every decision and all randomness live. It turns a resolved brief and
a subject pair into a validated `FormalPlan`; the executor downstream is deterministic.

**The free opening** (the sectional Form, `docs/Tier3_Design/toccata.md` S6d)

- `opening_witnesses.py` — the loader of the mined witness rows a sectional genre's `plan_models:` slice holds (free
  lines, hand-overs, Adagio openings; each row with its metre), validated by exact key sets; its row types and
  parsers are `opening_witness_rows.py`, their scalar fields `opening_witness_fields.py`.
- `opening_draw.py` — the per-piece draw: a bass landing, an Adagio-opening row (its rates) and a low-ending free
  line, each taken whole on its own salt, from the piece's metre only.
- `support_plan.py` — the struck support's plan: one strike per harmony slot, its bass, its voice-led triad
  members, and the runner's one note value.

**Assembly**

- `formal_planner.py` — the assembler: brief + subject pair in, validated plan out (the piece's register
  frame drawn before the spans, `FormalPlan.register_frame`, S1.0 C8);
- The LINE PLAN (docs/Tier3_Design/figure_memory.md, the parts core's M1): every note of every spun chord window
  is planned here, into the door `GaitVariant.line_plan` (`common.domain_line_plan`), and the render emits it.
  - `spun_runner_plan.py` — FILL 1, the runner (`plan_spun_runners`), the last planning pass of the device
    schedule's `stamp_spans` and, on the arch, after `plan_texture`: every runner window of every spun span, per
    part, CARRIED (figure memory's stage M1c, figure_memory.md S3.0): `spun_runner_carry.py` chooses every
    statement before any window is built, by the preset's `figure_carry` -- LINE (`spun_runner_line.py`: the
    step, the cost and b0, the ear-approved entry programme's own layer; `spun_runner_line_nodes.py`: the nodes
    and `plan_line`; `spun_runner_pins.py`: the shift-0 bars) on the prelude and the praeludium, or `rotation`
    (today's figure, the arch; CHORALE was deleted when M1p closed, figure_memory.md S3.6); one solver, `spun_runner_solve.py`. `spun_runner_entry.py` holds the voice-led
    flag, the rows and the bars a breath frees. Each window's notes are built by today's figure builder
    (`realizer.spun_bar`, reading the planned anchors) through `spun_runner_geometry.py` (a window's facts, its seat
    and kept rungs at the bar's shift), and recorded with its `RunnerPlan` (seat, shift, opening member, each
    starting statement's anchor). It builds the plan's PHRASE BREATHS at source (stage BR.1, below): in each window
    a breath touches, the figure stops at the approach P (`today_notes`' limit), the runner's part of the breath
    follows, and the `RunnerPlan` records only the statements starting before P; those windows are pinned to b0's
    choice, and LINE prices no barline a breath frees (`spun_runner_entry.free_bars`).
  - `spun_lines.py` — FILL 2, the principal (`plan_spun_lines`), called by `driver.compose` right after
    `attach_register_plan`, by the plan mirror's `lines` stage and by the figure-memory reporter: G, today's
    ranker line restated at plan time per onset (`spun_line_span.py`, over the families' adapters
    `spun_line_families.py`). G's line is the principal (the L line kernel was DELETED 2026-10-07 (survey_2026-10-07_constraints S4, his answer 8): it made ONE departure in the whole Q1 (prelude_F_14 b9, curing one metric_parallels WARNING), far under E011's 2%). It refuses a spun
    span with no `root_pin` or no `spun_cell` (#0381's guard). Since stage M1w (figure_memory.md S4.2 "M1w") a
    dialogue span's peer is SOLVED once before G walks it, and G walks the solved note first (so is a leaping-bass
    span under a drawn Bach bar, design C, its `seesaw` tier pricing a rocking bass):
    - `spun_line_chain.py` — the chains of known successors, solved last-first; G's order bound per span
      (`bind_solved`).
    - `spun_line_problem.py` — one span's solve assembled: onsets, facts, candidates, pinned picks, the close.
    - `spun_line_skeleton.py` — the exact solve over one span, a weighted sum in checker warnings (forward pass, close, backtrack, the
      unpruned re-run, L030).
    - `spun_line_solve_types.py` — the solve as data: `Problem`, `Close`, the state.
    - `spun_line_ahead.py` — a span's windows and onsets AHEAD through the wrapped family; how its successor is known.
    - `spun_line_planned.py` — the PLANNED successor: the first notes of the pedal span or closing cadence a dialogue
      span runs into, read by its close as a known successor (M1w.2).
    - `spun_line_facts.py` — the pitch-independent facts per onset (row, level, D013 pair, grid pairs, drawn move).
    - `spun_line_runner.py` — the runner's planned notes as the solve reads them, written and sounding.
    - `spun_line_memo.py` — the class memo: the earlier notes a later grid pair reads, compressed exactly.
    - `spun_line_rock.py` — the drawn BASS's rock (design C): the state that prices a pitch-class see-saw or pivot
      on the `seesaw` tier, unless the model rocks there itself; seeded across a seam by `spun_line_ahead.rock_seed`.
    - `spun_line_gates.py` — the apex test (the `apex` term), the comma's approach chord tones, BR's role preference and
      BR's role rules as a hard transition.
    - `spun_line_tiers.py` — the TERMS and their per-note and per-move charges: the catalogue.
    - `spun_line_weights.py` — their WEIGHTS (the unit, Bach's rates, the plan's per-move rate, the ONE leap cost by
      size), read from `data/mined/inventions/spun_cost_rates.yaml`, and the families' step caps.
    - `spun_line_moves.py` — what one move and the close cost.
    - `spun_line_peer.py` — the solved peer's adapter: the solved order, L's per-row prefix, the pinned pick.
    - `spun_line_bass.py` — the drawn leaping bass's adapter: candidates in the peer's band, its prefix (LIVE,
      below).
    - `spun_line_profile.py` — the LINE PROFILE each solved family hands the solve (the peer, the drawn bass, the
      co-run, A3b.2/A3b.3): pin, contour, step cap, tritone scopes, floor or lane, `attack`, the turn rule, the
      rock (the bass's `rocks`), the solved-order binder.
  - `leapbass_table.py` / `leapbass_population.py` / `leapbass_rhythm.py` — the praeludium's drawn bass (M1w,
    design_c3.md S6; LIVE since design C, `output/nvoice_parts/bass/design_c.md`): the mined artefact
    `data/mined/_corpus/leapbass_bar_rhythm.yaml` loaded and validated; its population (every model's SLOWER units)
    and the hull of `HULL_BLEND_K` Bach bass models; then per RUN of leaping-bass bars one model (hull weight times
    coverage), each bar one of its units, the previous bar's rhythm restated at the model's own rate, as a
    `LeapBassGrammar` (`stamp_leapbass_grammar`, called by `device_schedule_stamps`; a metre under the hull floor,
    6/8, draws nothing and keeps BWV 850's every-beat bass). Bob refused the first draw (2026-10-01) and preferred
    design C to 850's strike on D_7, G_4 and D_1 (2026-10-02).
  - `episode_lines.py` / `episode_cascades.py` — the imitative EPISODES realised at plan time (M3a,
    `output/nvoice_parts/m3/design.md` S3), called by `driver.compose` right after `plan_spun_lines` and by the
    plan mirror's `episode_lines` stage. `episode_cascades` renders the stamps once (`driver_pipeline.stamp_notes`)
    and runs today's cascade per episode in time order over them and the earlier episodes, every trace into a
    recording (`tracer_buffer.TraceRecording`), replaying them onto the compose's tracer if anything refuses;
    `plan_episode_lines` stores one door per episode (`FormalPlan.episode_lines`). It returns a WOVEN plan
    (`is_woven`) and a plan with no episode unchanged.
  - `spun_line_door.py` — the door's stamp and completeness, stated once for both fills.
  - The LINE KERNEL, part-agnostic (no `FigurationSpec`, no `realizer.spun_*` import): `line_kernel.py` (the
    family contract and G's walk) and `line_kernel_types.py` (`Place`). L, its Viterbi and its ten modules, and
    `spun_line_solve.py` / `spun_line_spelling.py` were deleted 2026-10-07 (survey S4, his answer 8).
  - `handoff_mark_draw.py` — the trio's hand-off marks drawn from its formation's Bach shares (ruling (B), T1d.2e):
    only `entry` is drawn on the woven Form, stamping the turn and planning a `PresenceRest` (the incoming owner
    silent the beat before its turn); `echo` is reported, `yield` not realisable at an entry turn.
  - `echo_stamp.py` — the reported `echo` hand-off mark, by cell identity (S5), run where each model hands its
    owner schedule to `PlanSpans`, after fill 1; a statement a breath cuts at P is not FULL.
- The PHRASE BREATHS (stage BR of the N-voice parts lane; `docs/Tier5_Guides/breath_and_attention.md` §5), placed
  before fill 1 by `stamp_spans` and the arch's `build_spans`, carried on `PlanSpans.breath_plan`, and built at
  source by fill 1 (the runner, below) and fill 2 (the principal).
  - Fill 1's part (BR.1): `phrase_breath_runner.py` (per tier, the plain gesture, the residual landing at P,
    `BreathTouch`) over `phrase_breath_approach.py` (the approach rhythm, the window's opening, the slowed walk,
    the held root avoided), `phrase_breath_clausula.py` (built toward the landing; the no-repeat rule and the
    encircling clausula), `phrase_breath_comma.py` (the hold; 2 -> 7 -> 1 into the tonic),
    `phrase_breath_thinning.py` (the arrival and the settle onto the third) and `phrase_breath_seat.py` (the planned
    seat's anchor, the identity lookup across two spans' keys); `phrase_breath_held.py` holds what the breath holds
    (the hold continuing its own strike, fill 1's and fill 2's; the breath's fixed points held for L).
  - Fill 2's part (BR.1): `phrase_breath_line.py` -- `BreathAdapter`, each adapter family (the peer, the held
    support, the leaping bass) read through the breath's role table as its calling family (its onsets, onset
    contexts, candidates and order kept to the role, G's breath veto, the window's fixed points held for L), and
    `breathing`, the wrap `spun_lines._lines` applies to the families' table; the role table, its filters and veto
    are executor-layer geometry in `realizer/` (`spun_breath*.py`), which the fixed families read in their own
    window steps. `spun_line_span` hands each window the runner window's breath; `spun_lines._window` copies it.
  - The gesture is built at source and NOT re-asserted after fill 2: the post-hoc audit (`phrase_breath_assert*.py`,
    `phrase_breath_parts.py`, ~20 asserts restating the source filters) was deleted 2026-10-07 (survey S4, his
    answer 8). Whether a planned breath is heard is the breath report's MISSED line (`checker/breath_report.py`).
  - `phrase_breath_ends.py` — the phrase ends the plan states: the device walk's interior closes, block seams at a
    key or runner change and owner-turn hand-overs; the arch's (`arch_phrase_ends`): its head's end, the circle's
    seams (where its progression reaches ii) and the spin's end -- BR.1b's one arc reversed by his answer 6,
    2026-10-07.
  - `phrase_breath_suit.py` — which phrase ends are suitable (a felt beat of W, a perfect fifth, an approach in the
    outgoing runner's window: at a hand-over a plain landing moves a felt beat inside it, his answer 6; never in a
    one-felt-beat bar) and their tier: the comma, the thinning comma, plain.
  - `phrase_breath_geometry.py` — the geometry in felt beats and seconds: the span, the release, the landing, the
    arrival, the approach; `assert_span` / `assert_release` state S4.1's rule as checks.
  - `phrase_breath_plan.py` — the WALK (30 s of motion, then the first suitable phrase end, a comma within 10 s
    preferred), the walk's verdict on every phrase end, the placement re-checked, `plan_breaths`.
  - `phrase_breath_trace.py` — the `L2br` lines, one text for the arch's flat trace and the device walk's tree.
- `register_later_windows.py` — a split spun bar's later principal windows, derived by the one seat rule
  against the window's PLANNED runner root (S1.0 C12; figure_memory.md S3.4); `register_lanes.py` — the LANE DOOR: the solved script's walk seat per chord window,
  stamped on `GaitVariant.lanes` for the render (S1.0 C14); `register_principal_clearance.py` — A1, the walk's
  plan-hard clearance from its runner over HEAD's own candidates: the runner roots, the `admissible` hook on
  every chord window and the hook composition (prelude_voices.md §10 S1.3; wired at B1 into `figuration_bars`,
  after C29's apex hook, which is why it imports nothing from `register_script_costs`; measured first by
  `tools/nvoice_s1_3_reporter.py`); `register_presence.py` — the PRESENCE rule, T iff None: the texture's seats
  are the authority for R/C/H/T, so the runner is never scripted and a non-runner is None in the script exactly
  where its seat is T; each fault a `PresenceFault` naming its seat (voice, bar) (prelude_voices.md §4.5 "Script
  and presence", §10 S1.4; asserted in `run_register_plan` right after the solve since S1.4 B3, where a T walk
  became a voiceless `register_script_costs_spans.tacet_nodes` node; measured first by `tools/nvoice_s1_4_reporter.py`);
- `part_home_draw.py` — the PART HOME draw (nvoice_parts.md S3.1; T1c, O.0): once per piece, each `bound` or
  `mined` part home, in one pass over the formation's home groups (each member within G of the previous), on its own
  per-part stream; `bound_end_homes` gives the seed-blind subject register gate both ends. `part_homes_load.py` —
  the loader of a class's PROMOTED per-movement part homes (`data/mined/nvoice/part_homes/<class>.yaml`, written by
  `tools/promote_part_homes.py`; stage O), read for a `mined` home (one part's positions) and a `mined` gap (one
  pair's p90);
- `register_frame_load.py`, `register_rank_rows.py`,
  `register_frame_axes.py`, `register_frame_draw.py`, `register_frame_floors.py` — the register hull artefact in the ROW schema (`rows:
  [upper, lower]`, keyed by the row names a formation's `artefact_row` homes read, the first row carrying the apex
  span; the parts core's K7, nvoice_parts.md S10.6 items 70-71; one loader at every N, the seam bounds per row
  from three rows; the promoted 3-row `data/mined/preludes_3v/register_frame.yaml` is read here too since S2.2,
  the S0 census tools with it; the file name every slice holds it under is stated once, `REGISTER_FRAME_FILE`),
  its hull axes, and the per-piece frame drawn from it by PART (each part on its declared row, the salt its part
  index; the home clearance over `Formation.order_pairs()`, each pair at its own floor -- 8, or Bach's tightest home
  gap of the pair where tighter, `register_frame_floors`; the 3-row artefact drawn since KB3.5, its movements keyed by
  catalogue triple and mapped back by position). The S2 rank
  fields (runner-state homes and bars, phi, bar-median home and reach, the outer gap, the rank floors) and
  `register_rows_inner.py` that parsed them left the engine at the parts core's K8 (S9.1 S43-S44): they are
  staged in `data/mined/nvoice/frame_ranks_3v/register_frame_ranks.yaml`, read by the kept census tools only
  (`tools/register_frame_ranks_load.py`) -- save two that returned at KB3.8a.1 (S10.6 item 224): each row's
  `member_band` and the ruled `companion_floors`, parsed and projected onto parts (`RegisterFrame.pair_floors` /
  `companion_floor` / `member_band`) by `register_companion_floors.py`;
  `formal_planner_trace.py` its harmony-grid trace.
- `plan_invariants.py`, `plan_invariants_checks.py` — the runtime invariants, mirroring the
  formal plan specification.

**Tonal plan**

- `key_planner.py`, `key_planner_journey_shape.py`, `key_planner_arrival_jitter.py` — bar
  allocation for the key journey, proportional placement (`JourneyShape`; `HISTORICAL_SHAPE`
  35 % / 80 % by default), and arrival jitter with re-clamp. The clamp's bounds are the model's
  (`JourneyBounds`): a uniform area, the last area, the first arrival, and per-area extras
  (`area_extra_bars`) -- the imitative far point's pile -- and the room SOME area must hold
  (`any_area_extra_bars`, the imitative walk's shortest sequence panel), on which the draw is
  conditioned: drawn again on its own stream until an area holds it (S4g.2); `minimum_total_bars`
  solves the same bounds for the body's length floor.
- `journey_station_shape.py` — ruling (b): the `JourneyShape` a `device_grammar` slice measures
  (its `entry_spacing.yaml` station shares), and `journey_shape_for`, the one choice the executor
  and the route guard both read.
- `key_journey_resolver.py` — an abstract journey plus a concrete home key → concrete keys. Its `ROMAN_OFFSETS`
  labels read from the home's degree: `VI` is the major key +9, `bVI` (the cello's third minor middle key) +8.
- `harmonic_planner*.py` — the per-bar / sub-bar functional grid: prototypes from the sounding
  line and from cadence-owned bars (whose harmonies start where the stamped template's bass
  moves, #0393), the dominant-preparation override, the function table loaded from data, the
  proto slots, the resolve pass and the half-bar clock split (`harmonic_planner_clock.py`). A
  block-rendered entry bar (invention, duetto) gets one slot per harmonic window -- its half bars,
  cut at a tonal answer's key windows (#0436) -- each chosen from every note the entry sounds so that
  every non-figural chromatic is a chord tone (`harmonic_planner_windows.py`,
  `harmonic_planner_sounding.py`, #0462); the woven sinfonia's entry bars, whose surface is laid after
  planning, keep the whole-bar best fit of the subject (`harmonic_planner_lines.py`, and
  `harmonic_planner_answer.py` for its tonal answer). A Form may also place applied dominants up
  front (`plan_harmonic_grid(secondaries=...)`, stamped by `harmonic_planner_dominant.
  apply_planned_secondaries`; the solo line's S3b, cello_prelude.md S8.12).
- `half_bar_clock.py` — the half-bar harmonic clock's mined move tables, the per-piece draw
  context and the admitted draw (prelude break plan B3; the pivot and no-repeat rules are the B3
  refit, applied in `harmonic_planner_clock.py`).
- `progression_planner.py` — composed functional progressions.
- `binary_plan.py`, `binary_plan_load.py` — the periodic Form's measured BINARY PLAN (scarlatti_genre.md S4 G1):
  the loader validates `data/mined/<slice>/binary_plan.yaml`; the draw takes the medial (a key, or a half close at
  home), the double bar, where the first half settles in the medial key and where the second regains home, each
  from the measured sample truncated to what the form admits. `periodic.plan_spine` reads it when a genre names
  its table as `plan_models:`, and its invariant re-derives the same pure plan.
- `binary_phrases.py`, `binary_phrases_load.py` — the phrase plan's P1 (scarlatti_phrase_design.md S2.1): the loader
  validates `data/mined/<slice>/binary_phrases.yaml`; the draw places each half's INTERIOR closes at the experts'
  measured gaps (the structural close is the half's last gap) and gives each its measured type (HC / PAC / IAC / DC)
  by third of the half. `periodic.plan_spine` stamps them as light (carried) interior cadences when a genre names
  `plan_models:`. Not `phrase_plan.py` (the harmonic-grammar campaign's grid-only phrase closes). P2: each phrase is
  NEW or a RETURN of an earlier one (measured rates by third of the piece, the rhyme), a return keeping its source's
  length and close; never a third consecutive statement of one material (D019).
- `phrase_material.py` — P2 applied: a return's bars take its source's figure-plan and grip rows and, span for span,
  its progression.
- `phrase_line.py` — P4: each span's arch (peak position and height from the measured phrase shapes) and the FREE bars
  that arpeggiate (the measured leap persistence).
- `two_tune_plan.py`, `two_tune_shape.py`, `two_tune_load.py` -- the TWO-TUNE topics (scarlatti_two_tunes.md S5.1,
  S12-S14): the loader validates `data/mined/<slice>/two_tunes.yaml` (`tools/mine_two_tunes.py`); `two_tune_shape`
  sets the piece's targets (at least his rates: topics, bars in topics, restated topics) and draws each topic's
  shape; `two_tune_plan` places topics in the figuration spans until every target is met (salt 971), each return
  carrying its source's topics whole (S15), an assertion
  where the spans cannot hold them. `phrase_figures.py` -- the returns restate their sources' figures, then the
  two-tune draw, one call for `periodic`.
- `phrase_head_owners.py`, `binary_phrases_heads.py` — H1 (scarlatti_phrase_design.md S11): per phrase, the phrase
  whose subject's head it sings (a new phrase its own, a return its source's, a measured share reopening an earlier
  head); the loader's `heads` block -- those counts and the bounds a head keeps within (reach, repeated notes).
- `grip_plan_phrases.py` — P3: the grip walk BY PHRASE (whether each hand chords, where it starts, how it persists);
  replaces the stay/enter walk when the plan names phrases. `grip_plan_habit.py` — a walk's habit (split, M008).
- `grip_plan.py`, `grip_plan_load.py` — the GRIP plan (G3d, docs/Tier3_Design/scarlatti_grips/design.md S6.3-S6.4):
  the loader validates `data/mined/<slice>/grip_plan.yaml` (exact keys, anonymous consistent rows, coverage of the
  figure plan's cells; the lower hand's G3d.2 keys, `LOWER_TEXTURE_KEYS`, named in its key set and not read here); the draw, per hand on salts 923/929, takes one measured sonata's row, walks the chain of
  chorded body bars (stay / enter) -- conditioned on at least one grip onset per hand, a walk that grips nowhere
  redrawn (the row kept) on a derived stream, bounded by an assert (ruling D1) -- copies a restated bar's grips at the
  measured rate, draws each grip bar's onsets from its signature's subsets and each RH passage's class, draws one
  target uniform per LH grip onset (salt 937, ruling D2), and carries the style tables to the surface on
  `FigurePlan.grips`; G3d.2: `grip_plan_lower_load` validates the lower hand's texture keys (the role table,
  class persistence, each row's longest passage and re-strikes, "[0, 0]" none measured) and `grip_plan_lower` draws
  the keep uniforms (salt 947). Drawn only when the genre's surface grips (`grip_body_bars`; `grip: none` draws nothing);
  traced once as `L1 Grips`.
- `figure_plan.py`, `figure_plan_load.py` — the right hand's measured FIGURE PLAN (scarlatti_genre.md S2.7, S4
  G3): the loader validates `data/mined/<slice>/figure_plan.yaml` for the piece's metre; the draw gives every bar a
  role (state the head, restate the bar before, or run free), a rhythm cell, a restatement shift and the lower part's
  cell (on its own stream), each at its measured rate. `periodic.build_spans` stamps it on the spans of a genre whose
  surface sings a head.
- `fixed_roots.py`, `phrase_close_fit.py` — the roots a body walk does not DRAW (`FixedRoot`: the
  final prep's V/V and V, a seam pivot, the gather's arc) and the one law binding them to the bars it
  does, over pitch-class root sets (`legal_after`, the final approach); and the phrase-close draw
  conditioned on them (#0527). The walk is `harmonic_grammar.py`, phrased by `phrase_plan.py`.
- `episode_sequence_draw.py` — WOVEN EPISODES draw their sequence step (a genre's `episode_sequences`, 2026-10-03):
  every same-key episode a sequence, its step one of four register-safe types (a folded fifth or a step, either way)
  weighted by Bach's bar-unit runs in the slice (`data/mined/nvoice/episode_sequences`), never the previous
  episode's; `progression_planner.assign_episode_progressions` builds it, the weave's march follows the roots.
- `sequence_progression.py` — a same-key D.sequence panel as a sequence (W6 section 3.1): its
  per-unit step drawn from the slice's floor-3 runs under the drift cap, and its harmony, one
  model shifted by the line's offset every unit.
- `root_pin.py` — the planned ROOT-STATEMENT rule (#0381; docs/Tier3_Design/root_pin.md): the per-family
  `RootPinRule` stamped on every spun span (`stamp_root_pins`) and the home-chord rule on every imitative
  episode (`stamp_episode_root_pins`, ruling 2026-09-28). The pinned part is the formation's FOUNDATION
  (nvoice_parts.md S38, the parts core's K6). The every-slot planner `plan_root_pins` was deleted at K6 (no
  production caller); the `RootPin` type stays.

**Rhetoric and shape**

- `arc_planner.py` — the dramaturgic arc from named tension-curve templates.
- `cadence_planner*.py` — cadence placement at key arrivals, the interior budget and its
  demotion, and per-note octave seating for the two cadence voices: the soprano on the formation's
  first part, the bass on its foundation (`cadence_planner_octaves._octaves_for`; the parts core's K6).
  The retrieved final's close floor is the foundation's too (`register_driver_step._stamp_close_handover`).
- `cadence_final_draw.py` — the FINAL cadence's own seeded draw, known before the body: the one
  draw the spine builds the final from and `--bars` / the mined length route narrow a piece by
  (#0346), plus the plan-time gate that the two agree.
- `tempo.py` — affect-sourced tempo: term → bpm, plus the engraved marking.
- The CO-RUN (A3b, `output/nvoice_parts/a3b/design.md`): `swell_corun.py` (the swell's placement, the comma's
  precedence, the direction, the trace clause), `swell_corun_grammar.py` (the mined `swell_corun.yaml`),
  `swell_corun_pace.py` (B/F/C per bar), `texture_corun.py` (stamp 5's co-run spans and material),
  `register_corun.py` + `register_corun_turns.py` (the register's reach -- the head's --, homes, prices and pin),
  `spun_corun_plan.py` + `spun_corun_tiers.py` (the member's shape over the turn: the vetoes, the marks; A3b.3),
  `spun_corun_fill.py` (fill 2's turn: the shape SOLVED over the turn),
  `spun_line_corun.py` (the co-run as fill 2's third solved family: the head's rhythm, no drawn contour, the
  register's reach band -- an outline's the chord tones --, the root pin, the exit filter, the turn rule), `spun_corun_known.py` (its first note, a peer's known
  successor) and `spun_corun_successor.py` (the following shadow's landing and exit probes).
  `register_script_costs_spans.py` holds the figuration walk's nodes and `build_dp_spans` (split from
  `register_script_costs.py`, which keeps the candidate core). `register_rank_bounds.py` holds the ledger's reach
  bounds by voice (corpus-wide at two rows; its per-row branch reads a 3-row artefact, which no genre loads since
  KB3). KB3.8a.2's joint secondary nodes (`register_secondary_nodes.py`, `register_companion_rows/alloc/edges.py`)
  and KB3.8b's companion ledger rows (`register_companion_ledger.py`, `register_companion_pairs.py`) were deleted 2026-10-07 with KB3's dark code (KB3 WONTFIX 2026-10-06; survey_2026-10-07_constraints S4).
- `texture_plan.py` — each figuration span's planned texture (`FigurationSpec.texture`): the runner, the
  principal companion's role, material and strike-rule id, and the owner cause (S1.0 C5; recorded, not
  yet read), plus two things the render reads: a pedal span's holder per bar, drawn by the render's own
  pick (C6), and a D.solo span's non-runner seated T, `(T, rest)` (C7; not rendered since S1.4 B1; not
  scripted since S1.4 B3, `register_script_costs_spans.tacet_nodes`), and each seat's root-anchor seat target
  (`register.span_frame.seat_target` over the Form's seat-target file; nvoice_parts.md §3.3, K4), which the
  register DP's walk home (`register_script_costs.walk_home_centre`, the principal's) and the pedal render read,
  and the side between the runner and its principal (`SpanTexture.runner_above`, from `Formation.partner_side`;
  nvoice_parts.md S4.5, the parts core's K5), which the spun families, the A1 clearance, the seam ledger's
  `principal_runner` rows and the principal's seat-target lift read -- the render and every planner step after
  this one read the span's runner, principal and side through its texture (`register.span_frame.texture_of`),
  never re-deriving them from the formation. It
  does NOT state the S4.4 rule that a T seat is never the next span's runner: built at S1.4 B2, it was
  withdrawn by ruling (2026-09-24) and is owed to the owner schedule at S2 (prelude_voices.md S4.4). Its
  `turn_line` is the one writer of the turn lines, in tree and flat modes, each printing its turn's hand-off
  marks after the cause (figure_memory.md S5). A span seats its runner and its principal only: KB3.6a's secondary
  (`texture_secondary.py`, `texture_secondary_roles.py`) and KB3.3's yield seat (`texture_yield.py`) were deleted 2026-10-07 with KB3's dark code (KB3 WONTFIX 2026-10-06; survey_2026-10-07_constraints S4).
- `texture_preset_load.py` — a genre's texture preset (`data/grammars/device_schedule/textures/`),
  loaded with every key checked exactly, `assert_tenure_law`, the Form's side of the law contract, and
  `texture_seat_targets`, the seat targets the preset names (`data/seat_targets/`) resolved on the piece's
  formation (K4) -- or, where the table names an inner part none, every part at its drawn register-frame home with
  no principal lift (KB3.6a; the frame reaches the Forms through `build_spans(register_frame=...)`). Its hand-off key, `handoffs`, with its must-rejects and the realisability table, is parsed by
  `texture_preset_handoffs.py` (figure_memory.md S5, the parts core's M1).
- `device_schedule_owner.py` — WHICH PART carries the running figure in every body bar of a spun-path
  Form, and why (the `OwnerSchedule`, prelude_voices.md S4.4, nvoice_parts.md S4.1): the `period_pair`
  law for the device walk (the carrier swap over the preset's rotation, its halving, the break plan's (kept)
  migration on a contract that admits one -- it refuses one elsewhere --, the D.solo part) and `even_split` for the
  arch's phase bank. Planned before any span
  exists; the device ISA reads it. `held_corun` holds a realised swell panel on its first bar's owner.
- `spun_owner_plan.py` — the ONE dispatch by the preset's tenure law (`plan_spun_owners`): the Form and the plan
  mirror (`tools/nvoice_plan_blocks`) both call it.
- `owner_clock.py` — the owner laws' inputs: the `period_pair` clock (`PeriodClock`, `two_voice_clock`)
  and `owner_parts`, a texture preset's owner selectors resolved to parts on the piece's formation.

**Material and entries**

- `figure_rhythm_sections.py`, `cell_beat_rhythm.py`, `figure_rhythm_load.py` — the running figure's SECTIONAL
  RHYTHM: the device walk's blocks grouped into sections, each after the first restating the head cell in a drawn
  one-beat rhythm from the texture preset's `figure_rhythm` grammar (`data/grammars/device_schedule/figure_rhythms/`).
- `cell_transforms.py`, `thematic_transform.py` — the transformation vocabulary of baroque
  motivic development. (The derivation ledger that once consumed it -- `material_ledger.py`,
  `derivation_pool.py`, `derivation_scheduler.py`, `derivation_regions.py`, test-only since their
  Form `prelude_derivation` was deleted at T1 -- and its written-out mordent `ornament_cell` were
  deleted at the parts core's K3, address-or-delete.)
- `entry_planner_veto.py` — the entry grid's distinct-pair veto (stage M4): fusion and collision the grid's first
  rank term, a best candidate that still carries one refused.
- `entry_planner*.py` — bars, voices, treatments, registers and explicit octaves for every
  entry: the lead schedule, per-span placement across exposition / development / peroration,
  key-arrival alignment, register fitting, the seam context and the realisation gate with its
  register-collision scoring; the exposition's answer entry keyed to the dominant, a tonal answer's
  fourth-answered runs kept in the home key (`entry_planner_answer.py`, #0436).
- `entry_material_line.py`, `entry_line_seats.py` -- WHICH line each voice of an entry sounds
  (the treatment -> line map, plus the mirror an inversion lead actually plays), and the octaves
  at which that line fits its own hand. They are what the register DP is handed for an imitative
  span (#0514): the seat stays the chord root so a seam against an episode span measures a
  register move and not a change of anchor convention, and only the WINDOW is the line's. They
  exist because the figure-cell seat budget (`register.seat_window.fig_seat_window`) reserves a
  SNAP cushion a melodic line has no use for, and on a subject descending eight diatonic steps it
  leaves no seat at all.
- `episode_band_seats.py` -- where an EPISODE span may sit: the width of the band its renderers
  seat into (`EpisodeSpec.register`), carried to a chord-root seat so the seam against an entry
  measures a register move. Its docstring holds the measurement that refuted building the window
  from the episode's own material instead (#0515).
- `entry_seat_ledger.py` -- the seats the piece has already sounded. The anchor grid returns the
  first candidate that renders perfectly and that candidate does not depend on the bar, so two
  entries alike in `(key, treatment, lead)` used to render note-for-note identical bars; among
  EQUALLY clean candidates the grid now prefers an unspent seat. Never at the price of a fault --
  a piece with no clean alternative repeats its seat and logs the bar (#0466 is why it can happen).
- `figure_register_trajectory.py` — the per-bar figure register: which OCTAVE each bar's figure
  sits in, stated as an exact target so the seat has no choice left to make (L025). Absolute-bar
  indexed over the whole piece, so the line is continuous across span boundaries by construction;
  it replaced a proximity re-octave applied after the notes existed (#0229). Its docstring records
  the measured ceiling of the lever, which is small — read it before driving anything from it. Its home is
  the runner's seat target (`register.span_frame.seat_target`, the Form's data since K4). Its leash,
  develop lift, per-bar pick (`seated_root`), seat window (`span_seat`) and entry classification
  (`bar_marches`) are public since S2.2, so the S0 seat census and the S2 reporter read HEAD's rule, never a copy.
  Each spun bar's decision -- the home it was seated against, the compass seats, the root chosen -- is one
  statement, `plan_bar_seats` / `BarSeat`, which the trajectory and fill 1 of the line plan both read; the
  octave shifts the leash admits on it are `admitted_shifts` (moved here from the entry programme at the parts
  core's M1, beside `REGISTER_LEASH`).
- (`figure_entry_plan.py`, the figure ENTRY programme, was DELETED at M1c: LINE's b0, `spun_runner_line.approved_line`,
  equalled it on all 201 voice-led rows and replaced it; `praeludium_figure_entry.md`.)

**Plan fidelity, plan time** (`docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S7)

- `woven_plan_fields.py` -- the woven plan's FIELD WHITELIST: every plan / arc / entry / episode / cadence / brief
  field is read on the woven path (its reader named), empty, or pending a named ruling.
- `woven_plan_contract.py` -- R4 (the whitelist), H6, H7, Q1-Q4, E13's plan half and E15's plan half, reported per
  woven plan.
- `plan_pair_agreement.py` -- E12: each pair-derived plan field re-derived for the PLAYED pair (a substitute can
  differ from the draw the plan was built on): PLAN_PAIR_RESIDUE, pending R17.

The sectional Form's planners (the capriccio, docs/Tier3_Design/toccata.md S6d-S6n and toccata/toccata_implement.md),
and the woven fugue's variation hooks (S4c):

- `arioso_plan.py` — The ARIOSO's plan (docs/Tier3_Design/toccata/toccata_implement.md S4f; the operator, 2026-10-08:
  *"yes, do the arioso"*): ONE SIGH carried through the whole body and passed between the top and the bass, its rhythm
  renewed every stretch, ornamented in 32nds at ...
- `arioso_accompaniment.py` — The arioso's ACCOMPANIMENT (docs/Tier3_Design/toccata.md S6v): the inner line one inner
  part walks under the sigh, drawn from Bach's where the sigh's own inner line is none an inner part plays.
- `arioso_struck.py` — The ARIOSO's STRUCK ARRIVALS (docs/Tier3_Design/toccata/toccata_implement.md S4f item 5; the
  operator, 2026-10-08: *"i hear no struck chords"*).
- `body_draw.py` — The Adagio body's per-piece draw (docs/Tier3_Design/toccata.md S6h.2): which of Bach's chordal
  Adagios the body after the opening takes its measurements from, decided once from the seed (A005).
- `body_witnesses.py` — Loader for the Adagio BODY's witness rows (docs/Tier3_Design/toccata.md S6h): one
  `adagio_body` row per chordal Adagio of Bach's manualiter toccatas, mined into a `data/mined/<slice>/` file by
  `tools/mine_toccata_adagios.py`.
- `cell_rows.py` — The CELL vocabulary of the toccata Adagios (docs/Tier3_Design/toccata.md S6i.3): Bach's half bars
  taken WHOLE -- the top line and the bass line (each's onsets inside the half bar and its semitone steps from its
  head through every note it attacks) and the ...
- `chordal_bass.py` — The BASS LINE of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3, the critique's
  M10): planned before the heads, from the strikes and each half bar's cell.
- `chordal_cost.py` — The COSTS of a chordal body's choice at a strike (docs/Tier3_Design/toccata.md S6h.3, S6i.3,
  S6f), one unit each, read by the executor (`planner.chordal_search`) beside every checker warning the lines carry.
- `chordal_cost_arioso.py` — The ARIOSO's own costs of a chordal choice (docs/Tier3_Design/toccata.md S6u, S6v): a
  literal return of the top's half bar, and the walker and the top moving together in seconds or sevenths.
- `chordal_figure.py` — A cell's LINE realised from a part's head (docs/Tier3_Design/toccata.md S6i.3, the critique's
  F2): one half bar of an idea in the top or the bass.
- `chordal_heads.py` — The HEADS of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3, S6i.3): at every
  strike -- one each half bar -- each part, the top (the formation's lead) and the inner parts top first, sounds a
  head, struck with the bass.
- `chordal_keys.py` — A KEY CANNOT BE STRUCK WHILE IT IS HELD (toccata.md S6l.14), and the hands hold every onset of
  a strike (`strike_holds`, plan_execute.md S7.2): playability, so HARD.
- `chordal_lands.py` — The LANDING fact of an Adagio's chordal body (docs/Tier3_Design/plan_execute.md S7.2): a part
  ends a strike on a dissonance only where the next strike resolves it in a set it can play; a struck 2nd left open is
  owed to the next strike; read backward, memoised, before each choice.
- `chordal_lines.py` — The LINES of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3): the parts' notes
  from the strikes, each half bar's cell and the heads chosen so far (`planner.chordal_heads.Step`).
- `chordal_search.py` — The PLAN and the EXECUTOR of an Adagio's chordal body (docs/Tier3_Design/plan_execute.md
  S4.1, S7.2): half bars that no set plays alone give way first; then strike by strike the cheapest passing choice whose
  next strike can play is committed. No search: a strike with no choice asserts.
- `chordal_strikes.py` — The STRIKES of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6i.3): one each HALF
  BAR -- every part sounds a head there, and the half bar's cell moves them after it -- inside each harmony slot, with
  the slot's root for the bass.
- `chordal_suspend.py` — The SUSPENSIONS of an Adagio's chordal body and the choices at a strike
  (docs/Tier3_Design/toccata.md S6h.3, S6i.3), split out of `planner.chordal_heads` at the M008 gate; the rules are
  stated there.
- `chordal_why.py` — WHY a chordal body's half bar holds its chord (docs/Tier3_Design/toccata.md S6n.4): the trace's
  reading of each hold the plan made, on the request before any hold.
- `idea_kinds.py` — The KINDS of an Adagio body's idea (docs/Tier3_Design/toccata.md S6k.5, S6n; the operator,
  2026-10-07: *"rhythm should speed up and slow down at each idea (a slow for a few bars, faster for a few, a few
  sudden unexpected heavy chords, a light sprint, and so ...
- `idea_plan.py` — The Adagio body's IDEAS (docs/Tier3_Design/toccata.md S6k.5; the operator, 2026-10-07: *"toccatas
  are for showing off ... rhythm should speed up and slow down at each idea"*, *"the most important thing is
  variety"*, *"in a capriccio, anything goes, let rip"*; ...
- `ornament_devices.py` — The ARIOSO's ORNAMENTS (docs/Tier3_Design/toccata/toccata_implement.md S4f item 3; the
  operator, 2026-10-08: *"bach uses 1/32 to add rhythmic variety, we have none"*): a written 32nd figure on the sigh's
  note, as Bach writes his trill on the appoggiatura ...
- `rhythm_devices.py` — The RHYTHMIC DEVICES of an Adagio body's idea (docs/Tier3_Design/toccata.md S6k.5; the
  operator, 2026-10-07: *"cross-rhythm, metric displacement, written-out broadening, phrase extension and elision,
  dotted rhythms and notes inegales, Lombard rhythm"*, and ...
- `sigh_rates.py` — The arioso sigh's RATES (docs/Tier3_Design/toccata.md S6t.2): the one sigh at three speeds -- the
  quarter appoggiatura, the eighth, the sigh divided in 16ths -- so the arioso's surface rate renews every stretch
  while its figure stays.
- `support_inner.py` — The INNER PARTS of a struck support (docs/Tier3_Design/toccata.md S6e, S6e.4, S6f): the members
  as voices.
- `support_inner_rank.py` — The RANKING of a struck support's head sets at one strike (docs/Tier3_Design/toccata.md
  S6e.4, S6f): the sets the walking part reaches by STEPS from its previous head, then those it reaches only with its
  one consonant SKIP (toccata_implement.md S4h), each tier ranked the same way.
- `support_inner_plan.py` — The PLAN of a struck support's inner parts (docs/Tier3_Design/plan_execute.md S7.2): each
  strike's plausible head sets, read backward -- held by the hands with the runner's reserve, the walk arriving.
- `support_inner_search.py` — The EXECUTOR of a struck support's inner parts (docs/Tier3_Design/plan_execute.md S4.1,
  S7.2): strike by strike, the cheapest plausible set passing the hard checks whose walk goes on is committed.
- `support_reserve.py` — What the HANDS reserve for the runner while a support's inner parts are planned: ONE note a
  strike, at its floor, its room or the triad tone its heads need (docs/Tier3_Design/toccata/toccata_implement.md S4n.1).
- `entry_pairs.py` — Middle entries in PAIRS, one key at a time (docs/Tier3_Design/toccata/toccata_implement.md S4c
  item 7; keys S3 rule 10: 911 states two entries in each key).
- `entry_variation.py` — The woven MIDDLE STATEMENTS VARIED (docs/Tier3_Design/toccata/toccata_implement.md S4a, V;
  his 2026-10-08 "we repeat simply by transposition -- predictable. bach changes either the pitches or the rhythm
  slightly every bar or 2", "the next bar is a variation, ...
- `key_arrivals.py` — Episodes that MODULATE (docs/Tier3_Design/toccata/toccata_implement.md S4c item 4; keys S3 rule
  12: 45 of Bach's 106 key changes in the nine toccata fugues come out of an episode, no entry in the three bars
  before; mined by `toccata_keys.episode_changes` into ...
- `episode_variation.py` — The walked episodes' AUTHORED variation, drawn at plan time
  (docs/Tier3_Design/toccata/toccata_implement.md S4c items 2, 5 and 6; the capriccio's fugue alone, where its brief
  names a restatement slice; "" plans the walk as before).
- `link_rules.py` — The sequence LINK rules: how Bach's sequences restate, vary and break their units
  (data/mined/manualiter_toccata/sequence_links.yaml, mined by tools/toccata_links.py; docs/Tier3_Design/toccata/
  toccata_implement.md S4c items 2 and 5 -- item 9's reader, the capriccio's ...

## Outputs

One validated `FormalPlan` — the complete specification of the piece — plus its trace. A seed
must vary everything: a seed-invariant melody is a defect, and the fix belongs here, not
downstream.

## The `development_*` family — where a development entry goes, and why

`entry_planner_grid.py` (a density clock) and `entry_planner_alignment.py` (a snap that moved the
key journey onto that clock) are DELETED (fingerprints W1, 2026-09-19). What replaces them:

- `development_grammar.py` — which promoted grammar this genre's development walks
  (`ResolvedBrief.device_grammar`), and how long each device runs.
- `development_walk.py` — one draw of the walk and the two tests that are the walk's own (a ground
  block, enough exchange-capable panels), plus the walk's length budget (`tileable_bars`,
  `affordable_devices`). The walk is the prelude's own (`device_schedule_walk.walk_schedule`),
  called unchanged.
- `development_draw.py` — THE CONDITIONED DRAW (the W1 layout settle): walk, panel spans, layout,
  pile, cells and ruler per attempt, on three salted streams, accepted only when all five
  conditions hold (a ground; the owed exchange panels; the key areas seat the panels; every area
  holds its slice; no W1 run of equal gaps above Bach's bound), else a refusal naming them.
  `pile_opener` is the one statement of the far point's opening ground (the pile the ledger owes
  and an episode), read by the draw, its refusal and the journey's reservation.
- `development_panels.py` — a panel's SIZE: its departing statement plus a span drawn from the
  slice's mined run-length histogram (`data/mined/<slice>/panel_layout.yaml`), never the median
  and never raised to a floor. The loader refuses a histogram that is not the grammar's own
  population, and reads the two key-area caps.
- `development_spread.py` — which KEY AREA holds which panels: caps from the corpus (no area holds
  three; the home area only a sequence into the first arrival), a divisor apportionment that
  leans away from the home key, and contiguous walk slices.
- `development_tiler.py` — the geometry: the key areas themselves (`segments_of`, an interior
  cadence owning its bars) and each area's ordered blocks with the FIT check (`lay_out`). NOT the
  prelude's proportional tiler, which cannot respect a journey it did not derive (that module's
  header carries the measurement).
- `development_ground.py` — the ground REALISED: panels keep their drawn bars and each ground
  block is sized by its cells, so an area has one undrawn remainder, not one per block.
- `development_links.py` — the trade link drawn from the slice's measured entry spacing, in
  SUBJECT LENGTHS rendered at the piece's subject, blended over k works with the register frame's
  hull discipline.
- `development_cells.py` — a ground block as `[entry][link][entry][link]...`: the one-cell lead
  block, the area's last block, and the far-point pile (a pile of n is n entries).
- `development_ruler.py` — THE RULER: a period in the plan's entry list, in subject lengths, against
  Bach's own longest run over the slice. A run made only of forced journey gaps is the key
  planner's, named and never conditioned.
- `development_stations.py` — the tonal far point and the tonic return, off the planned journey.
  The far-point rule is stated once over bare keys (`far_point_index`, which the journey's
  reservation reads before the arrivals have bars) and read by `far_point_bar` over the arrivals.
- `development_placer.py` — the development plan: calls the draw, stamps each block's journey
  station, gives every entry a CAUSE, and writes the `L1 Development` trace.
- `exhibition_ledger.py` — the piece's certified device x offset combinations, in build order, each
  placed exactly once (fingerprints W2). `ledger_for` is the one builder from a brief and pair,
  shared by the journey's reservation and `ImitativeModel.build_spans`.
- `plan_invariants_development.py`, `plan_invariants_exhibition.py` — the falsifiable half of both.
