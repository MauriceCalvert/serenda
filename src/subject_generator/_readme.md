# subject_generator

The **DCP subject bridge** plus the shared subject infrastructure. The old hand-authored
subject engine (kopfmotiv / cell / CP-SAT solver / continuation / countersubject / transform /
scorer / objective machinery) was **retired** (retirement Phases 2–5): a piece's thematic
material now comes from the corpus-grounded DCP counterpoint solver (`src/counterpoint/`) via
the bridge below, selected through `DcpSubjectSource` (`src/subject_source*.py`). This package
holds only the bridge, the shared checkers/library, and a few keep-modules the bridge relies on.

**The DCP bridge — brief → frame → composed subject → invertible pair**

- `subject_dcp_bridge.py`, `subject_dcp_pool.py`, `subject_dcp_run.py`, `subject_dcp_search.py`,
  `subject_dcp_frame.py`, `subject_dcp_brief.py` — resolve a brief to a `counterpoint` frame and collect
  invertible-double-counterpoint pairs, which `subject_dcp_complex.py` builds (product B: composed subjects, each
  frozen against a solved countersubject, or on a LINE frame against countersubjects constructed by
  `counterpoint.cs_build_*` from the countersubject figure mine). The joint head-first solve and its head pool
  were retired in 2026-09 (Session 4). `subject_dcp_search`
  also holds the survivor gate: a pair is kept only if it is statement-clean, invertible at
  >= 1 distance (at the octave on a LINE frame, `invertible: false`), AND its countersubject
  clears the hard rhythmic-motion floor
  (`MIN_CS_ONSETS_PER_BAR`, in `subject_dcp_statement_gate`) — a drone CS is refused, never
  promoted.
- `subject_dcp_layered.py` — the 3-voice sinfonia sweep (design S8): LAYER a third invertible
  line (CS2) onto the committed 2-voice frame (`solve_layered`, streamed via `pool.layer_one`),
  gate + admit the triples, and write into the `_3v` frame folder. `run_search` dispatches to it
  for `voice_count == 3`; `subject_dcp_bridge.layer_cs2_on_survivor` is the per-survivor driver.
- `subject_dcp_triple_gate.py` — the CS rhythmic-life measures (CS1 and CS2) and the CS2 TRIPLE
  gate: `triple_admitted` (both new pairs statement-clean, a moving third line, and
  `counterpoint.certify.certify_triple` admission). `evaluate_pair` calls it for a cs2 pair.
- `subject_dcp_result_rank.py` — dedup and the listed order (rung, head class, note count); a LINE frame
  (`invertible: false`, swept by the complex product) keeps each subject's first-drawn countersubject in sweep
  order instead.
- `subject_dcp_certify.py`, `subject_dcp_answer.py`, `subject_dcp_promote.py`,
  `subject_dcp_entry.py`, `subject_dcp_campaign.py` — certify pairs at the octave/tenth/twelfth,
  derive the answer, and promote survivors into the committed library.
- `subject_dcp_output.py`, `subject_dcp_render.py`, `subject_dcp_report*.py`,
  `subject_dcp_progress.py` — serialisation, rendering (incl. the streamed-prize safety
  net and lossless row->result rebuild), and the sweep manifest / reports.

**The `.mid` IMPORT -- the operator's own subject through the same pipeline**

A subject the operator wrote is read from a monophonic `.mid` and FROZEN exactly where a composed
one is, so everything downstream is the sweep's own code, unchanged (operator request 2026-09-19;
`tools/dcp_subject_import.py`, `data/counterpoint/imported/_readme.md`).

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
  tree. `subject_dcp_import_run.py` -- the shell that wires them and reports.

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
