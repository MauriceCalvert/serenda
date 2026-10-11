# common

The **shared foundation** — the domain vocabulary every layer speaks, and the constants
carrying normative force. Nothing here imports upward; this is the bottom of the dependency
direction the layering law enforces.

**Domain types**

- `subject_stem.py` — `stem_names`: a pinned subject name (`--subject`, `subject_stem`) names a
  library row's `stem` ignoring case (operator ruling 2026-09-28); the one rule the pin lookup, the
  trace's provenance and the `.brief` dump all read.
- `episode_transposition.py` — where an episode repetition is transposed: the per-rep drift plus a
  same-key D.sequence panel's per-unit offset (W6 section 3.1); the one function the rep frame, the
  cross-rep boundary and the checker's exchange recovery read.
- `domain.py` — the facade. Behind it: `domain_brief.py` (the resolved brief),
  `domain_form.py` and `domain_plan.py` (the formal plan and its span specs — entries,
  episodes, gait, figuration; `domain_skeleton.py` holds the episode's `PairedSkeleton`),
  `domain_harmony.py` (the functional grid),
  `domain_subject.py` (the subject material: the pair, whose `line_count` is the complex's own line count, and
  the product-A subject) with the scorer's report `domain_subject_score.py` (`SubjectScore`, split out by M008 at
  the parts core's K10), `domain_cadence.py`, `domain_exordium.py`, `domain_note.py`,
  `domain_instrument.py`, `domain_scoring.py`, `domain_surface.py` (the surface-algebra
  recipe), `domain_arioso.py`, `domain_walk_plan.py` (`WalkPlan`, the Protocol of exactly the ten plan
  fields the solo line's harmonic walk reads) with the plan parts it reads in `domain_model_parts.py` (arch,
  phase, region and pedal; the name is the model plans', kept because other code imports its
  `PITCH_CLASSES`), `domain_line_note.py` (`LineNote`, one note of the planned line -- `FormalPlan.line`),
  `domain_frame.py` (the passage engine's key-free `FrameDraw`, its placed `FramePlan` with its
  `Passage`s, and `FrameWalkView`, the frame as a `WalkPlan` with its walk conditioning) with the typed
  frame rules it is drawn from in `domain_frame_rules.py` and the surface they sound in
  `domain_passage_rules.py` (`SurfaceRules`: the grain, each passage's figure as a per-beat cycle of ranks,
  the re-fits, the openings, the summit and the last bar -- the figures, openings and summit run keyed by
  metre -- holding the figure invariants, the fall's bass clock among them). The weave's plan types -- its
  model plan, bass, top, clock, weave and figure, and the rules layer's archetypes, form rules, devices and
  synthesised spans, ten modules -- were deleted with it (`docs/Tier3_Design/cello_prelude_passage.md` §5.5).
  `domain_owner_schedule.py` holds the `OwnerSchedule`: which PART owns the figure in every body bar, and
  why (`FormalPlan.owner_schedule`; its turns' co-owner and hand-off marks, `lead_by_bar()`); a span names
  its owner as `FigurationSpec.lead_part`, the same part (nvoice_parts.md S4.1, K3).
  `domain_presence.py` holds the `PresenceRest`: one part's planned silence below span level (S4.7; cause `entry`, the
  trio's drawn `entry` mark, T1d.2e; `FormalPlan.presence_rests`). `domain_formation_specs.py` holds the
  formation's leaf specs (part, body, home group, home and gap sources, presence), re-exported by
  `domain_formation.py` (an M008 split).
  `domain_corun.py` holds the CO-RUN's plan types (A3b): `CoRunMaterial` (member, B/F/C pace, direction,
  candidates; `SpanTexture.corun`) and `CoRunTurn` (fill 2's derivation over a turn). `domain_break_plan.py` holds
  the break plan's types (`BreakPlan`, `PlannedEvent`, `DroppedEvent`, re-exported by `planner.break_plan`) and the
  swell's `SwellOutcome` (`BreakPlan.swell`, `FormalPlan.break_plan`).
  `domain_span_texture.py` holds a spun-path Form's planned texture: each span's `SpanTexture`
  (its seats' roles and materials -- `FigurationSpec.texture`; a pedal span's holder per bar and a D.solo
  span's tacet voices, which the render reads -- a T seat rests, `(T, rest)`, and is never rendered, S1.4
  B1, nor scripted, S1.4 B3 (`planner.register_script_costs_spans.tacet_nodes`); `runner_alone`, a T principal,
  is the one test of a solo span; each seat's root-anchor seat target, `SeatRole.target`, read as
  `runner_target` / `principal_target`, K4; and `runner_above`, whether the runner sits above its principal,
  the side `Formation.partner_side` gives, K5), built by `seated_texture`. The render and every planner step
  after the texture plan read a span's runner, principal and side off it (`register.span_frame.texture_of`),
  never re-deriving them from the formation.
  `domain_seat_targets.py` holds a Form's SEAT TARGETS (nvoice_parts.md §3.3, the parts core's K4): the
  `SeatTargetTable` as written (a concert-MIDI target per owner selector and the principal lift) and its
  resolution on a formation, `SeatTargets.by_part` (`SeatTargetTable.on`), which `register.span_frame.seat_target`
  reads part by part; loaded from `data/seat_targets/` by `seat_targets_load.py` (`piece_seat_targets` resolves
  a file on the piece's formation).
  `domain_lane.py` holds the register plan's LANE: `WindowLane`, one voice's planned seat in one chord
  window, and the `LaneDoor` it is keyed in (`GaitVariant.lanes`, S1.0 C14).
  `domain_line_plan.py` holds the LINE PLAN (docs/Tier3_Design/figure_memory.md S3.5, the parts core's M1): every
  planned note of every spun chord window, per part, keyed part -> (bar, w) in the `LinePlanDoor`
  (`GaitVariant.line_plan`, the `LaneDoor` shape); each `PlannedWindow` carries its seat class and role and its
  provenance -- a runner's `RunnerPlan` (planned seat and bar shift, opening member, each starting statement's
  anchor), a
  principal's `LinePlan` (family, solver, the `Departure`s and `Residual`s, each naming its `MemberRef`), and the
  phrase breath touching it (`breath`, a `BreathTouch`; a window holding its landing lands there jointly) -- and
  `RawNote`, the spun engine's (onset, duration, natural MIDI, degree), has its one home here. Plain data, imported
  by the render and the planners alike (A009).
  `domain_breath.py` holds the PHRASE BREATH (stage BR; `docs/Tier5_Guides/breath_and_attention.md` §5): a
  `BreathSite` (a suitable phrase end, its tier and geometry in whole notes and its landing's seconds), the
  `PhraseBreath` the walk took (with the motion before it and the plain phrase end a comma was preferred over),
  every event invariant asserted, and fill 1's resolution of it, the `BreathTouch` (the runner's mode, the carrier
  of the approach rhythm, the runner's landing member, the rhythms; `landed`, the joint landing); `domain_breath_plan.py` the `BreathPlan` the trace prints (every phrase end's
  `PhraseEndVerdict`, the breaths), carried `PlanSpans.breath_plan` -> `FormalPlan.breath_plan`. Not a
  `PresenceRest` (`vocabulary.md`, "phrase breath").
  `domain_leapbass.py` holds the praeludium's DRAWN BASS (stage M1w, `figure_memory.md` S4.2 "M1w"): `BassOnset`
  (a 16th slot, `detached`, the model's contour move) and the per-piece `LeapBassGrammar` (the hull's models and
  weights, one drawn unit per bar, the `BassRun`s that drew them), drawn by `planner.leapbass_rhythm` for the
  leaping-bass `FigurationSpec`, read by the realizer as plain data (A009). LIVE since design C on every 2/4, 3/4 and
  4/4 praeludium; a 6/8 one keeps BWV 850's every-beat bass.
  `domain_texture_preset.py` holds the genre's texture PRESET (`texture:`; the tenure law's clock and
  where each value's home is, its seat-target file, `seat_targets`, its figure entry, `figure_entry`, and its
  hand-off palette, `HandoffPolicy`, among them), loaded by `planner/texture_preset_load.py` (the hand-off key
  parsed by `planner/texture_preset_handoffs.py`); `domain_figure_entry.py` holds one bar's planned figure ENTRY
  (`FigureEntry`: the member it opens on and its octave shift, and the leash's shift set `FIGURE_ENTRY_SHIFTS`),
  planned by fill 1 of the line plan (`planner/spun_runner_entry.py`) and recorded on the bar's runner window
  (`RunnerPlan`);
  `constants_rank.py` holds the corpus-rank vocabulary of the kept S0/S2
  tools (top, mid, bass, the orders by voice count, S1.0 C9, and `ROW_OF_RANK`, the artefact row a miner writes
  each rank under), read by no engine module since the parts core's K7; `artefact_gates.py` holds the
  exact-key and population-floor gates every loaded artefact passes, and its typed-value gates (a finite number, an optional one, a count, an ascending row).
  `domain_formation.py` holds the FORMATION, the ensemble class read as players (parts, bodies, home groups,
  presence; docs/Tier3_Design/nvoice_parts.md S2), loaded from `data/formations/` by `formation_load.py`,
  its structural rules in `formation_rules.py` (among them, from K6: the one foundation is the LAST part and the
  last of its body's order), its foundation `Formation.foundation()` (the part the root pin, the close floor and
  the template close's bass read, K6), its principal rule `Formation.principal_of` (S4.5, the K3 texture
  planner's), its side rule `Formation.partner_side` (S4.5, K5: above or below, from the body's declared order
  within a body and the part order across bodies until the home windows; both they and `free` are T1's), its pair relation
  `Formation.pair_class` and its `order_pairs()` (adjacent parts in each body's order: the seam ledger's only
  order pairs, K5); its `FormationBinding` (`domain_formation_binding.py`: the formation and each part's
  instrument and actuator) is what the planner receives from a consort (`mix.consort_loader`), or from
  `formation_binding.py`'s default binding for a genre that names none, and the scoring reads it
  (`driver_scoring.scoring_from_formation`, from the parts core's K1). `formation_binding.py` also reads the
  default rows' humanise `profile:` apart, as a consort's render half is read (`load_default_profiles`), and
  builds the tools' `--humanise` default from them (`default_humanise_profile`; K9b), and from K10 hands the
  plan header a consort-less piece's instrument (`default_instrument`) and the exordium the row and body of the
  default formation's first part (`default_first_part`), whose planning band is the shared-body frame
  (`exordium.exordium_octave.shared_body_frame`; nvoice_parts.md S10.6 items 120, 128).

- `domain_deviation.py` (the CLOSED plan-fidelity vocabulary: `Deviation`, each member Lawful with its dated
  ruling, Unlawful with its refusing producer, or Pending a ruling R1-R23), `domain_realisation.py` (the woven
  record's note level: owners, `EditKind`, `NoteEdit`, `BodyNote`, the material roles and `is_full_subject`) and
  `domain_realisation_entry.py` (its block level: entry, line, stamp, episode and spelling rows, `WovenRecord`) --
  `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S3-S4.

**Time type**

- `ticks.py` — `Ticks`, a whole-note-unit duration / onset / offset as ONE int on the 3840-per-whole
  tick grid (`constants_ticks.py`), bit-identical to the equal `Fraction` (`==`, `hash`, `str`,
  `float`, every operator; `tests/ticks_identity_test.py` pins each against `Fraction` itself) and
  2-4x faster on the hot ops; the drop-in that replaces `Fraction` for time (design
  `docs/Tier3_Design/ticks_duration.md`). Its operators live in `ticks_arith.py` (mixed-operand and
  cold: `**`, `round(x, n)`, `limit_denominator`, format specs) and `ticks_order.py` (`< <= > >=`);
  `ticks_identity.py` holds the three identities (`fraction_hash`, `fraction_str`, `ticks_of` -- the one
  conversion onto the grid, which REFUSES an off-grid value rather than round it). The slot `ticks` is
  PUBLIC and read raw by the hot loops (`TICKS_KEY` is the C-speed sort key); `Note.onset` and
  `Note.duration` are Ticks since 2026-10-08, `domain_note.Note.__post_init__` being the migration seam
  that lands a producer's Fraction on the grid once, at construction.

**Constants**

- `constants.py` — the facade, split by reach into `constants_cadence.py`,
  `constants_duration.py` (the note values output may use), `constants_ticks.py` (the tick grid
  `Ticks` lives on and the hash constants that make it hash as a `Fraction`), `constants_figuration.py` (since
  2026-09-29 also the subject library's operator-ruled line bounds `LIBRARY_LINE_RESTRIKE_MAX` and
  `SEQUENCE_STATEMENTS_MAX`, the spin operation names `SPIN_OPERATIONS` / `SPIN_RESTATEMENT_OPERATIONS`, the head
  selections `HEAD_SELECTIONS` / `LIBRARY_HEAD_SELECTIONS` and `NOTE_VALUE_IRREGULAR`, each bound with its
  D018/E007 record),
  `constants_form.py`, `constants_humanisation.py`, `constants_notation.py`,
  `constants_piece.py`, `constants_phase_bank_arch.py` (the normative WTC-prelude arch geometry),
  `constants_taxonomy.py`, `constants_root.py`, `constants_two_voice_contract.py` (the two-voice
  contracts a device-schedule genre pins), `constants_texture.py` (the texture plan's closed
  vocabularies: why a bar has its owner, the hand-off marks, the figure entries `FIGURE_ENTRIES`; the line plan's:
  the solvers `LINE_SOLVERS`, L's protections `LINE_PROTECTIONS` and a residual's blocks
  `LINE_BLOCKS`, figure_memory.md S3.5, S4.3; R8's ruled keyboard hand span moved into `keyboard_3.yaml`'s `hand_span` at KB3.0), `constants_formation.py` (the formation file vocabularies: part functions and bands,
  home and gap kinds, staves, tacet causes; the pair relation, shared or distinct, and the partner side,
  above or below), `constants_subject_library.py` (the subject library's mined-head vocabulary, split
  from `constants_figuration` at its M008 cap on 2026-09-29: `HEAD_START_DOWNBEAT` / `_BEAT` /
  `_HALF_BEAT` / `_FINER` and `HEAD_STARTS`, where a head's Bach opening starts in its bar -- written
  by the voice-faithful heads mine, read by `counterpoint.subject_heads_library`, which draws rhythms
  only from heads started on a beat), `constants_breath.py` (the phrase breath's, stage BR: his 30 s and the 10 s
  comma preference, the census's 65 s ceiling, the exemplar's span and its cap, the release share and floor, the
  comma's two felt beats, the leading tone's approach, the tiers and the phrase-end kinds; and BR.1's runner modes,
  carriers and the chord members a breath lands, holds and avoids; fill 2's role, segment and last-onset kinds; and
  the parallel shadow's seat octaves), and
  `constants_phrase_grammar.py` also names the two close names no menu draws (`PHRASE_CLOSE_TERMINAL`,
  `PHRASE_CLOSE_BY_FINAL_PREP`). A constant used
  by one module lives in that
  module, not here.

**Primitives and services**

- `note_event.py` — the `.note` / `.mid` output primitive and pitch naming.
- `keysignature.py` — key-signature inference by tonal profile plus cadence weighting.
- `currency.py` — the surface CURRENCY: the note-value class a passage is written in, one definition
  shared by the prelude break-grammar mine and the Bach-finals vocabulary and draw.
- `figure_currency.py` — a FIGURE's governing currency, a different question from `currency.py`: its
  modal note value binned 8th/16th/32nd/other. The one rule the cell's currency draw, the peer's
  refusal gate (`serves_figure`) and the peer-rhythm mine share.
- `range_guard.py` — the born-in-compass exit guard for generators.
- `hashdraw.py` — stable-hash deterministic draws (A005): `unit_interval` / `weighted_choice` hash a token
  built from the drawing site's own coordinates (the one md5 draw; `episode.figure_select_geometry` and
  `counterpoint.diminish` share it), and, since 2026-09-29, `stream_rng(*parts)` -- a `random.Random` seeded
  by the same hash of ORDERED, type-tagged coordinates, so equal parts give an equal stream in every process
  and any changed or reordered part another (subject_quality_first.md addendum A8). Never `hash()`, which is
  salted per process. The library sweep draws subject i of a unit on `stream_rng(home_key, opening_degree,
  seed, i)` (`counterpoint.subject_library_compose`) and its countersubjects on `stream_rng(home_key,
  opening_degree, seed, "cs")` (`subject_generator.subject_dcp_complex`): V001, the seed varies everything,
  and no seed stride is needed.
- `close_order.py` — the CLOSE ORDER (docs/Tier3_Design/nvoice_parts.md S02/S48, the parts core's K6): the
  order a close's lines map onto a piece's parts, top line first -- each body's order, the bodies by their
  first part, the foundation last. `close_parts` (the seated parts in that order) is the retrieved final's
  render pairing (`cadence.cadence_gesture_render.render_retrieved`: line k sounds in the k-th of them) and
  `close_compasses` (their checker compasses, `Scoring.voice_compass()`) the draw's seat filter
  (`FinalCadenceRequest.compasses`): one order for both (L017). The last compass is the foundation's, which
  `cadence.final_seat.floored_compasses` floors.
- `imitative_parts.py` — the imitative Form's PART RULES (docs/Tier3_Design/nvoice_parts.md S10.6 items 121-122,
  the parts core's K10), read off the formation's topology alone (`first_in_order`, `foundation`, `eligible`,
  `partner_side`; never `principal_of`): `lead_cycle` (the `eligible` parts in part order, the lead schedule's
  input; the exposition takes its first pass), `companion` (the part an entry seats beside its lead, and an
  episode's follower: the foundation for the first part, else the first part), `episode_lead` (the foundation,
  unless it led the entry before, then the first part) and `vertical_order` (parts top to bottom in part order,
  refusing a formation whose body order contradicts it, which is T1's). Read by the imitative model, the entry
  planner, the episode planner (which plans `EpisodeSpec.follower_voice` from it) and the compass-overlap guard,
  so it sits in `common/` (A009). And `entry_parts`, which reads a planned ENTRY, not the formation: its lead and
  the companion the plan seated there (`EntrySpec.octaves`' key order), the one seating rule the entry renderer
  sounds, its stretto record (`entry_renderer.rendered_strettos`) writes and the checker's attests read (item 164).
- `entry_window.py` — an imitative entry's SOUNDING window (docs/Tier3_Design/nvoice_parts.md S10.6 item 165, the
  parts core's WS2): its claimed bars, entered late by `start_offset` (#0526) and reaching `overhang` past them
  (#0500), the end measured from the claimed bar. The statement (A007) the entry renderer stamps into, the
  checker's span grid (`driver_spans.plan_spans`) judges against and the mix's subject-statement exemption
  (`mix_resolve_timeline.entry_lead_intervals`) spans, so it sits in `common/` (A009: the mix may import neither
  the renderer nor the driver). `checker.entry_attest.span_shortfalls` measures the same end as a grant from the
  claimed bar, the quantity its report prints.
- `grip_eligibility.py` — which onsets of a bar may carry a GRIP, a hand's chord
  (docs/Tier3_Design/scarlatti_grips/design.md S6.3): on the grip grid with a value of at least the shortest grip
  value, both read from the mined grip table (3/8: the 8th). `is_eligible` (an onset), `eligible_indices` and
  `cell_signature` (a figure-plan cell), `table_key` (the grip table's `subsets` keys). The one definition the
  miner (`analysis.keyboard_grips`), the grip planner and `FigurePlan` read (L017), so it sits in `common/` (A009).
- `grip_classes.py` — the CLASS of a grip (the RH interval below its line, the LH shape above its bass, the bass's
  band, the role names, and `chord_role` -- the line's ROLE in a chord given its members, the one role reading the
  miner calls with an expert label and the candidates with a slot chord): the one definition the miner counts by and
  the surface's grip candidates are priced by (L017; moved from `analysis.keyboard_grips_shape` by G3d B8, A009;
  `chord_role` by review R); `RESTRIKE_MIN_GRIPS`, the grips a left-hand bar strikes before it can re-strike (G3d.2,
  read by the miner and the planner).
- `domain_grip_plan.py` — `GripPlan` (per piece-bar the gripped cell indices of each hand and the RH passage class,
  and -- ruling D2 -- `lower_u`, one target uniform in [0, 1) per LH grip onset; the eligibility; each hand's
  `GripHabit`, with -- ruling D1 -- its `redraws`; the `GripStyle` tables, whose `target(band, u)` maps a uniform
  through the cumulative P(shape | band) to the LH target shape) and `grips_fit` (the fit `FigurePlan` asserts: a
  grip only on an eligible onset of its own cell, one u in [0, 1) per LH grip onset). G3d.2 adds `lower_keep` (one
  keep uniform per LH grip onset), `lower_restrike` (per bar; only on a bar of `RESTRIKE_MIN_GRIPS` LH grips), and to
  `GripStyle` the role table and per-class persistence with `lower_cell` / `lower_target` (`SPARSE_CELL`,
  `KEEP_FLOOR`). `domain_surface.GRIP_NONE` is the chordless grip key.
- `domain_two_tune.py` — `TwoTuneBar`, one bar's plan of one hand's two interleaved tunes (rule, start, which tune
  opens, cell, move, the fixed tune, the held degree; docs/Tier3_Design/scarlatti_two_tunes.md S5), carried per
  piece-bar on `FigurePlan.two_tunes`; `two_tune_faults`, the one statement of what makes the choices a two-tune
  figure. `two_tune_separation.py` — `min_notes`, the topic length the ear needs to hear two tunes by their spacing
  (the operator's listening test), read by the analysis and the planner alike.
- `treatment_table.py` — loader for `data/treatments/treatments.yaml`.
- `testing/` — fixture builders and fakes for the value contracts and ports.

The sectional Form's constants and plan types (docs/Tier3_Design/toccata.md S6d-S6h):

- `constants_sweep.py` — The SECTIONAL Form's section families (docs/Tier3_Design/toccata.md S6d): the free line a
  capriccio opens on and the running line over a struck support that follows it, and the Adagio's chordal body (S6h).
- `domain_chordal.py` — The CHORDAL BODY of an Adagio (docs/Tier3_Design/toccata.md S6h.3): four parts struck
  together, every part a voice, the top passing where it moves a third and any part but the bass suspending (Bach's
  durezze).
- `domain_support.py` — The STRUCK SUPPORT under a running line (docs/Tier3_Design/toccata.md S6d.2 item 5, S6d.3):
  the Adagio opening's texture, and the chord technique's producer (S4).
- `domain_sweep.py` — The SWEEP's per-piece draw and plan (docs/Tier3_Design/toccata.md S6c.3, S6d): the free line a
  capriccio opens on, decided at plan time from the seed so the render stays deterministic (CLAUDE.md: no RNG through
  the engraved music).
- `section_parts.py` — The ROLES of a sectional piece's parts (docs/Tier3_Design/toccata.md S6e.4 item 1): the LEAD
  (the formation's first part: the sweep's upper hand, the Adagio's runner), the FOUNDATION (the bass: the sweep's
  lower hand, the support's bass) and the INNER parts ...

## Outputs

None — this is a library. It produces the typed values everything else is built from.
