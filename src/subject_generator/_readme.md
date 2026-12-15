# subject_generator

The **DCP subject bridge** plus the shared subject infrastructure. The old hand-authored
subject engine (kopfmotiv / cell / CP-SAT solver / continuation / countersubject / transform /
scorer / objective machinery) was **retired** (retirement Phases 2–5): a piece's thematic
material now comes from the corpus-grounded DCP counterpoint solver (`src/counterpoint/`) via
the bridge below, selected through `DcpSubjectSource` (`src/subject_source*.py`). This package
holds only the bridge, the shared checkers/library, and a few keep-modules the bridge relies on.

**Current DCP sweep**

`subject_dcp_compose_pool` runs the library composer (`counterpoint.subject_library_compose`) once per
total length and hands its lines on, unmetered. `subject_dcp_stage_one` shares those parallel batches
across frames. `subject_dcp_mapping` assigns frozen lines to compatible frames before the bridge
tries countersubjects. `subject_dcp_subject_progress` persists each subject and all its certified
combinations as it completes. `subject_dcp_sweep_records` owns the run plan and progress record.
The separate `tools/dcp/dcp_pack_subjects.py` pass exports a flat library manifest. See
[the meter-agnostic sweep design](../../docs/Tier3_Design/subject_search_meterless.md).

**Historical DCP bridge and committed-frame tooling**

- `subject_dcp_supervised_pool.py` + `subject_dcp_pool_runs.py` + `subject_dcp_worker_channel.py` (the sweep's process pool, 2026-11-29: one fresh spawned process per unit under a watchdog that polls pipe and process handle, so a worker that dies or goes silent is killed, re-run twice, then failed as `WorkerLost`; it cannot stall, and replaces `ProcessPoolExecutor(max_tasks_per_child=1)`, which hung a finished 256-unit sweep), `subject_dcp_worker_pool.py` (the callers' entry),
  `subject_dcp_bridge.py`, `subject_dcp_pool.py`, `subject_dcp_stream.py` (the streaming pool: a MemoryError-killed unit re-runs once; one killed twice is logged and the sweep completes), `subject_dcp_run.py`, `subject_dcp_search.py`,
  `subject_dcp_frame.py`, `subject_dcp_brief.py` — resolve a brief to a `counterpoint` frame and collect
  invertible-double-counterpoint pairs, which `subject_dcp_complex.py` builds (product B: composed subjects, each
  frozen against a solved countersubject, or on a LINE frame against countersubjects constructed by
  `counterpoint.cs_build_*` from the countersubject figure mine). The joint head-first solve and its head pool
  were retired in 2026-09 (Session 4). Since 2026-09-30 its subjects are the LIBRARY composer's
  (`counterpoint.subject_library_compose.compose_batch`: Bach's voice-faithful heads, a drawn operation chain, a
  close onto Bach's endings; subject_quality_first.md P6), subject i of a unit on
  `hashdraw.stream_rng(home_key, opening_degree, seed, i)` and the countersubjects on the unit's own `"cs"`
  stream (addendum A8), so the old `seed * 12` stride is gone. `subject_dcp_search`
  also holds the survivor gate: a pair is kept only if it is statement-clean, invertible at
  >= 1 distance (at the octave on a LINE frame, `invertible: false`), AND its countersubject
  clears the hard rhythmic-motion floor
  (`MIN_CS_ONSETS_PER_BAR`, in `subject_dcp_statement_gate`) — a drone CS is refused, never
  promoted. In the LIBRARY SWEEP its `_statement_clean` also refuses a CS1 re-striking more than
  R1's cap (`counterpoint.line_restrikes.restrikes > restrike_max`; operator ruling 2026-09-29).
- R1's re-strike cap is a REQUIRED `restrike_max` (L031), threaded, never defaulted:
  `subject_dcp_run` binds `LIBRARY_LINE_RESTRIKE_MAX` into its pool task (`partial(search_one)`) and
  `subject_dcp_layered` into `partial(layer_one)`; it flows `search_one -> search_seed ->
  collect_pairs -> collect_pairs_via_solver -> subject_dcp_complex.collect_complex_pairs` (and on to
  `fill_library` / `constructed_pairs`) and `search_seed -> evaluate_pair -> _statement_clean /
  triple_admitted`, and on the layered sweep `layer_one -> layer_cs2_on_survivor -> solve_layered`.
  The import path passes `None` (`subject_dcp_bridge.frozen_subject_pairs`,
  `subject_dcp_import.solve_imported`, `subject_dcp_import_layer.layer_import`), as does the
  compose-time `counterpoint.inversion_counter`: R1 binds the library sweep only. The cap is BOUND
  ONCE per sweep (addendum A10, D003): `subject_dcp_run` hands the same value to its gates and to the
  manifest stamp (`subject_dcp_provenance.sweep_subject_source(brief=, restrike_max=)`, REQUIRED), so the
  record cannot disagree with what was gated; `subject_dcp_layered` reads the committed 2-voice frame's
  stamp and refuses to layer onto it unless it records the same cap
  (`subject_dcp_provenance.assert_swept_at`: a frame with no `restrike_max`, or another, is re-swept first).
- `subject_dcp_provenance.py` — WHICH composer built a sweep's rows: the header's `subject_source` stamp
  (`product`, `archetype`, `rhythm_source`, `head_rhythms`; a line frame adds `countersubject: constructed`)
  and, since 2026-09-30, the library composer's words -- `head_source: voice_faithful`, `spin:
  operator_chain`, `laying: metric_grid`, `unit_stream: key_degree_seed`, `endings: bach_full` -- and
  `restrike_max`, the stamp's one count-valued key (a bare non-negative int, never a bool). A foreign or
  retired stamp (`product: joint`) is refused wherever it is read; a manifest older than the stamp reads
  `product: unrecorded`. `emit_row_provenance` writes each row's `gesture:` and `faults:`.
- `subject_dcp_layered.py` — the 3-voice sinfonia sweep (design S8): LAYER a third invertible
  line (CS2) onto the committed 2-voice frame (`solve_layered`, streamed via `pool.layer_one`),
  gate + admit the triples, and write into the `_3v` frame folder. `run_search` dispatches to it
  for `voice_count == 3`; `subject_dcp_bridge.layer_cs2_on_survivor` is the per-survivor driver.
- `subject_dcp_triple_gate.py` — the CS rhythmic-life measures (CS1 and CS2) and the CS2 TRIPLE
  gate: `triple_admitted` (both new pairs statement-clean, a moving third line, and
  `counterpoint.certify.certify_triple` admission). `evaluate_pair` calls it for a cs2 pair. Its
  `_cs2_statement_clean` refuses a CS2 over R1's cap when `restrike_max` is set.
- `subject_dcp_result_rank.py` — ONE ROW PER SUBJECT, then delegates the order (2026-09-29, rulings
  R5/Q2). `_one_row_per_subject` keeps, in an invertible or 3v frame, each subject's most capable
  countersubject by `_capability_key` (the renamed `_rank_key`: rung, grail joint quality, ... — the
  countersubject choice ONLY), and in a LINE frame (`invertible: false`) its first-drawn one; it also
  asserts one frame kind. HARMONY leads that choice (2026-12-15): the fewest off-chord beats (`off_chord_of`)
  first, then capability or sweep order. `rank_results = quality_order(_one_row_per_subject(results),
  prior=library_prior())`. `rank_countersubjects` (the `.mid` import) is unchanged; `rung_of` stays.
- `subject_dcp_off_chord.py` — off-chord beats read from stored lines (a pair or a committed row): the
  diatonic reading of `counterpoint.law_off_chord`, ranked first by the per-subject choice, the receipt's kept
  combinations (`subject_dcp_combinations`) and the audition (`subject_dcp_audition_choice`).
- `subject_dcp_resolve.py` — re-solve ONE committed 3-voice subject line (`resolve_rows`: the sweep's own
  2-voice search on the frozen line, `rank_results`, `layer_one`) and swap its rows into the frame manifest
  (`replace_rows`) and the catalogue (`replace_entry`); driven by `tools/dcp/dcp_resolve_subject.py`.
  `subject_dcp_pool.row_subject` builds the frozen Subject from a row for both.
- `subject_dcp_quality_order.py` — the LIBRARY ORDER, SUBJECT QUALITY FIRST: fault-free subjects
  (`subject_faults` empty) before faulted ones, one boolean; inside each stratum head classes
  alternated at the given prior; inside a (stratum, class) group note counts at the group's own
  shares; inside one count `sweep_order` (seed, mode, opening degree, ordinal). An ORDER, never a
  screen: every row is listed. Also holds `head_class_of` (moved here from result_rank, which imports
  this module), `result_faults` and `QUALITY_ORDER` (the `order:` stamp's value).
- `subject_faults.py` — the LISTENER-FAULT LEDGER: `FAULT_LEDGER` of `Fault(id, sentence, source,
  bound)` — `restruck`, `within_a_third`, `one_pitch_half`, `sequenced_thrice` — each one operator- or
  Bob-named sentence made one boolean over the subject line (`subject_faults(pitch_levels=,
  alteration=)`, ids in ledger order; no weight, no count). A CHANGED PREDICATE TAKES A NEW ID, so a
  stored id never changes meaning; `stored_fault_disagreements(rows=)` reports every row whose stored
  `faults` a live recount no longer gives (a row with no stored `faults` counts as disagreeing).
- `subject_dcp_certify.py`, `subject_dcp_answer.py`, `subject_dcp_promote.py`,
  `subject_dcp_entry.py`, `subject_dcp_campaign.py` — certify pairs at the octave/tenth/twelfth,
  derive the answer, and promote survivors into the committed library.
- `subject_dcp_output.py`, `subject_dcp_render.py`, `subject_dcp_report*.py`,
  `subject_dcp_progress.py` — serialisation, rendering (incl. the streamed-prize safety
  net and lossless row->result rebuild), and the sweep manifest / reports. Since 2026-09-29 a sweep
  manifest's header states one `_ORDER_QUALITY` comment and the quality stamps (`order:
  quality_first`, `fault_ledger`, `fault_free_subjects`, `fault_free_by_class`, `listed_by_class`);
  an IMPORTED tree states its own `_ORDER_IMPORT` comment and no quality stamp.
  `subject_dcp_provenance.emit_row_provenance` writes each row's `gesture:` and its `faults: [..]`;
  `subject_dcp_readme` adds a `faults` column to `_readme.csv`, counted LIVE from each row's subject
  line. `subject_dcp_output.rank_stems` names every ranked survivor at its rank
  (`survivor_stem`) -- the ONE naming the final `write_top_n` and, since 2026-09-29, EVERY
  incremental manifest rewrite of `subject_dcp_run` and `subject_dcp_layered` share, so a killed run's
  record names every row exactly as a completed run would, an unlisted grail included (its rank is
  recorded nowhere else).
- `subject_dcp_finalize.py` (behind `tools/dcp/dcp_finalize_manifest.py`) — completes a killed run's
  manifest in place from the manifest alone, no re-solve: names every row of both spans by its RANK
  in the whole library order (`prize_ranks`: a listed prize takes its ranked copy's position in the
  `subjects:` span, an unlisted one its sweep name's `NN`, which must lie beyond the listed span —
  under the quality-first order a grail's place in the prize span is not its rank), renders the demo
  family of every prize whose `.mid` / `.note` / `.yaml` are not all present, stamps only `stem:
  null` lines (every row body and the header verbatim) and rewrites `_readme.csv`. It refuses a name
  that disagrees with its rank (`_names`), a prize span not rising in rank, a subject listed twice, a
  non-grail in the prize span or a listed grail missing from it, a prizeless manifest, and a LEGACY
  all-null killed manifest holding an unlisted grail ("re-run the sweep": its rank is in no file).

**The `.mid` IMPORT -- the operator's own subject through the same pipeline**

A subject the operator wrote is read from a monophonic `.mid` and FROZEN exactly where a composed
one is, so everything downstream is the sweep's own code, unchanged (operator request 2026-09-19;
`tools/dcp/dcp_subject_import.py`, `data/counterpoint/imported/_readme.md`).

- `subject_import_read.py` -- the mido edge: one file -> one monophonic line, refusing a chord, a
  second channel or an unreleased note. `subject_import_grid.py` -- the solver's 1/16 grid and the
  bar-exact frame; each duration is the inter-onset interval, the release only says where the line
  ends. `subject_import_degrees.py` -- pitches -> degrees + contour + alterations, the exact
  INVERSE of `theory.harmony_scale.diatonic_pos_to_midi`, obtained by enumerating it so the two
  cannot drift. `subject_import_zones.py` -- the head's note count, the one number
  `pair_export.subject_zones` needs. `subject_import_build.py` -- the frozen `Subject`, refusing
  what the machinery cannot survive (opening degree, ambitus) and REPORTING every other
  `gesture_legal` rule the line breaks.
- `subject_dcp_import.py` -- the run: every skeleton the subject's close admits, the countersubject
  fill against the frozen subject (`subject_dcp_bridge.frozen_subject_pairs`), the sweep's own gate
  and certification, ranked per COUNTERSUBJECT (`subject_dcp_result_rank.rank_countersubjects`).
  `subject_dcp_import_layer.py` -- CS2 over this import's rows, via the sinfonia sweep's own
  per-survivor task. `subject_dcp_import_write.py` -- the MERGE into the accumulating imported
  tree (a re-import drops exactly its own stems, `import_<name>_NN`; a prefix match used to delete every import whose name extends it). `subject_dcp_tune_raises.py` -- the gate `admitting_skeletons(tune_raises=True)` adds when a GIVEN tune is harmonised (the partite): each raised note licensed in its slot by the checker's warrant, and no natural form of it in a neighbouring slot's chord. `subject_dcp_import_run.py` -- the shell that wires them and reports. The skeletons and the
  CS2 rows are independent, so both run on `subject_dcp_in_order.in_order` (a process pool, `--workers`,
  gathered in index order so the ranking is the serial run's).

**Keep-modules (relocated from the old engine, Phase 2)**

- `subject_dcp_harmony.py` — the harmonic-skeleton builders.
- `subject_dcp_stretto.py` / `subject_dcp_stretto_offsets.py` — per-offset stretto consonance
  scoring, and the offset-walk / selection over it.
- `subject_dcp_stretto_rank.py` — stretto-richness ranking.
- `subject_dcp_statement_gate.py` — the statement realiser + the `statement_pair_faults` D013/R015
  authority.
- `subject_dcp_rhythm_life.py` — rhythm-variety / dovetailing CS scoring.
- `subject_dcp_fixedvoice.py` — the `FixedVoice` solver-input dataclass.

**Shared infrastructure**

- `subject_checker_voices.py` / `subject_checker_pitch.py` — the falsifiable parallel-fault
  checks (voice events, common offsets, intervals) and the realisation under them. A line is
  realised by SEATING its head in the reference register and following that line's own composed
  contour (`pitch_levels`, required), never by re-deriving a contour that fits inside the
  register — #0519, which is what made the certifier's melodic direction a fiction.
  `subject_checker_voices` also owns the interval-class sets more than one module reads:
  `PERFECT_INTERVALS_MOD12` and `INVERTIBLE_CONSONANCE_ST`. (`WEAK_CONSONANCE_ST` stays with
  the gate in `subject_dcp_stretto` — only the gate reads it.)
- `subject_checker_lockstep.py` — the DIATONIC lockstep fault (#0509): the diatonic reading of
  each check point, and the run test over it. A sibling of `subject_checker_voices` rather than
  part of it because the two faults do not share a unit — the parallel-fault check reads SEMITONE
  classes, and a chain of tenths alternates 15 and 16 semitones, so a semitone class cannot
  express this one at all. Both read `subject_checker_voices.sounding_index`.
- `subject_checker_suspension.py` — the prepared SUSPENSION, the one strong-beat dissonance the
  stretto gate admits (#0511, operator ruling 2026-09-21: the suspension ONLY). Three conditions,
  none optional: a suspendable class first (so a bare perfect fourth or fifth keeps the
  unconditional reject), the figure held by the voice whose figure it is (the 7-6 and its
  inversion the 2-3, admitted together, with upper/lower read from the realised MIDI and never
  from the register), and the held note consonant at its own attack. The resolution is read in
  `subject_checker_pitch.diatonic_positions`, the unit #0519 made available.

The tonal / real / octave answer transform is `counterpoint.answer` (wrapped by
`subject_dcp_answer.py`); the retired duplicate `answer_generator.py` and the unused
`subject_library*.py` / `subject_checker` facade were removed in the Stage F dead-code sweep.

MIDI / `.note` / YAML serialisation (the former `subject_writer*`) moved to `src/midi/`
(retirement Phase 3).

## Outputs

`GeneratedSubjectPair` objects and the committed DCP subject library under
`data/counterpoint/subjects/`, which `DcpSubjectSource` draws from at compose time.
