# analysis / device

The **device analyser** — the harness's mining engine, and the largest package here. It runs
in three moves: DECORATE a work-set, DETECT figures/devices/rules over the decorated pieces,
then derive RELATIONS that turn the discovered vocabulary into a grammar.

**Part 1 — DECORATE**

- `device_probe.py`, `device_labels.py` — decorate one piece or a whole
  work-set for discovery.
- `deco_context.py`, `db_structured.py` — the structured intermediate, with per-note offsets.
- `decorated_read.py`, `discovery_io.py` — read back a decorated `.txt` set and a
  discovery-schema JSON. Both paths are caller arguments: the committed
  `analysis/discovery/<workset>/` trees were deleted with the corpus rebuild (bach.db ids), so
  there is deliberately no work-set-name default that could resolve to a path which cannot exist.

**Part 2 — DETECT**

- `detect.py`, `detect_slice.py` — decorated piece → the discovery-schema dict; the single-pass
  DB → decorate → detect driver.
- `detect_rules.py`, `detect_devices.py`, `detect_seq.py`, `detect_texture.py`,
  `detect_modulate.py` — the substrate rules, structural devices, harmonic sequences, the harder
  texture/imitation detectors, and the held key-area shift (`D.modulate`).
- `detect_figures.py`, `figure_shapes.py`, `figure_shapes_osc.py`, `figure_run.py` — the figure
  layer: per-cell shape partition, the oscillate family, and the shared melodic predicates.
- (`tools/analysis/detect_eval_workset.py`) — DETECT's label-level precision/recall against a
  discovery JSON.
- *Retired 2026-09-15:* the `detect_eval` and `prescribe` modules, T5a's LAYER-2 round-trip (the scorer
  and the prescription reader), deleted with the engine-side `realizer/realize_prescribe`
  because no compose path ever wrote the prescription (operator ruling, survey tranche B).

**Prelude-cell mining**

- `extract_cell_vocab.py`, `prelude_suitability.py` — mine each source movement's INVARIANT
  CELL (the figure it tiles) from one slice, then a SUITABILITY selection over those mined cells.
- `cell_bar_shapes.py` — the BAR-CELL READ both of those mines share: a movement's bars reduced
  to their statement and bucketed on the (contour, rhythm) pair a listener segments on, never
  the exact intervals (which follow the chord and admit 0 of 96 preludes). `extract_cell_vocab`
  takes the modal bucket; moved out of it unchanged, so the two artefacts cannot disagree.
- `figure_inventory.py`, (`tools/mine_figure_inventory.py`) — a movement's FIGURE INVENTORY: the
  RANKING of those same buckets, so its second figure is read beside its first and compared on
  the nested rhythm / note-count / contour axes (#0508). Rank 1 is the committed invariant cell
  itself, asserted row by row. Writes `data/mined/<slice>/figure_inventory.yaml`.

**Figure mining**

- `figure_mine.py`, `figure_measure.py`, `figure_gates.py`, `figure_recipes.py`,
  (`tools/analysis/mine_figure_recipes.py`) — the pure mining core, the measurements over each claimed run, the
  acceptance gates, and the emitter.
- (`tools/analysis/mine_span_beats.py`) — beat-valued `span_beats` per figure, mined from the DB.

**Peer-rhythm mining**

- `extract_peer_rhythm.py`, `extract_peer_rhythm_io.py`, `peer_rhythm_types.py`,
  `peer_density_curve.py`, `peer_currency_profile.py`, (`tools/mine_peer_rhythm.py`) — the two-voice
  PEER RHYTHM grammar over the two-actuator clavier corpus: the pure core over plain rows, its DB
  reader + YAML emitter, its records, the density admission floor with the per-position density
  CURVE, and the 100-bar profile floor with the per-metre build and the split by the FIGURE's
  currency (`currency_profiles`, measured and read by no draw -- peer_rhythm_grammar.md §6). The
  curve is the shape the per-movement median discards, and it is what lets a consumer give the peer
  a trajectory instead of one stationary level. Stages `data/mined/_corpus/peer_rhythm.yaml`.
- `extract_peer_restate.py` — the peer's bar-to-bar RESTATEMENT (his Q2 ruling, 2026-10-02): per movement, the
  share of consecutive two-voice bars whose peer attacks the bar before's 16th slots, over `extract_peer_rhythm`'s
  own bars and peer; the per-piece population the peer's rhythmic unit draws (`planner.peer_rhythm_source`; the
  praeludium's drawn bass restates at its own model's rate instead). Written by `extract_peer_rhythm_io.emit_restate` to
  `data/mined/_corpus/peer_restate.yaml`.

**Countersubject-figure mining**

- `extract_countersubject.py`, `extract_countersubject_streams.py`, `extract_countersubject_tables.py`,
  `extract_countersubject_motion.py`, `extract_countersubject_io.py`, `countersubject_types.py`,
  (`tools/mine_countersubject_figures.py`) — Bach's GENUINE countersubjects: the line the first voice plays
  against the first answer in the inventions, sinfonias and WTC fugues (the answer window, its skips), the
  streams and key shift it reads, the per-beat tables (attacks against the answer's, 16th-slot patterns,
  figures by attack count), the motion tables (strong-attack verticals, the beat-line skeleton, note moves,
  leap sizes), the corpus reader + YAML emitter, and the records. Writes
  `data/mined/_corpus/countersubject_figures.yaml`, the figures the line countersubject composer designed in
  sg_engaging_subjects_solution.md §4.7 draws from (that composer is held unlanded at its hard stops).

**Subject-opening (head) mining** (subject_quality_first.md P2, rulings R2/Q1 2026-09-29)

- `extract_subject_openings.py`, `extract_subject_restatement.py`, `extract_subject_openings_io.py`,
  `subject_heads_table.py`, (`tools/mine_subject_openings.py`) — J.S. Bach's opening HEADS read
  VOICE-FAITHFULLY: a part is one actuator, its single-line prefix stops at its first chord or its first
  attack under a held note of its own, and the SUBJECT PART is the first bar-1 candidate another part
  restates within twelve bars (`imitated`, with `answer_onset`), else the `melody` (the highest first note
  entering within a beat of the first attack), else `one_part`. The restatement test (same attack gaps,
  same diatonic intervals, the first allowed one step off for a tonal answer) is its own module; the reader
  keeps preferred BWV movements only, keys on `tMovement.key` else `tWork.work_key`, and COUNTS every skip
  by reason; the table is the JOINT distribution of heads n = 3..6, one row per (shape, rhythm, selection,
  chromatic_unison, start), no top-N cut, and each provenance row records `start`, `start_offset` and
  `start_metre`. Writes `data/mined/_corpus/subject_heads.yaml`, loaded by
  `counterpoint.subject_heads_library` (its `library_prior` orders every sweep frame, and the library
  composer, `counterpoint.subject_library_compose`, draws its heads from it). Reuses the countersubject mine's timing/spelling
  conventions. `opening_of(row, notes, *, bwv, title, metre)` takes the movement's METRE MAP as a REQUIRED
  argument: the subject part's bar, beat, imitation window and opening bars are read in the metre IN FORCE at
  the origin, never the header's (a `tMovementMetre` row at the origin overrides it: BWV 78's opening chorus
  is headed 4/4 and barred in 3/4). `extract_subject_openings_io` reads that map through
  `analysis.io.canonical_grid.movement_grid`, the corpus's own bar authority. Each `SubjectOpening` carries
  `start` (a `HeadStart`: where its first note sounds in its bar), `ending` (its subject's last note, or
  None) and `close` (that note with the one before it, or None).
- `extract_subject_extent.py` — a subject part's opening in TIME (the metre/seam extension of 2026-09-29):
  the beat (`beat_of`, moved here from `extract_subject_openings`: 3/den in a compound metre, else 1/den),
  where the head STARTS in its bar (`head_start` -> `HeadStart(offset, metre, cls)`, read in the metre
  segment in force at the part's first note, not the header's alone; `cls` one of
  `common.constants.HEAD_STARTS` -- downbeat, beat, half_beat, finer; the heads table's `start` key) and
  where the subject ENDS (`subject_ending`: the line's last note before `answer_onset`, read UNCAPPED, or
  None when no part imitates it or the line stops before the answer). Called by `extract_subject_openings`.
- `subject_endings_census.py` — Bach's SUBJECT ENDINGS (operator ruling 2026-09-29, E1): over the
  `imitated` openings, `by_opening[d0][d]` counts the subjects opening on scale degree d0 whose last note is
  degree d (degrees of the subject's own key, read by letter, so a raised leading note is 7), all 49 cells
  written; a subject whose line stops before the answer is skipped and counted. Emitted as the `endings`
  section of `data/mined/_corpus/subject_spin.yaml` (with meta `endings_population`), loaded by
  `counterpoint.subject_endings`.
- `extract_subject_close.py`, `subject_close_census.py` — Bach's subject CLOSES (addendum A5, 2026-09-29):
  `subject_close` reads a subject's last two notes before the answer (the LEAD and the FINAL, the final
  being `subject_ending`'s) with their values speed-normalised like the head's; the census counts the
  signed diatonic interval into the final with the semitones Bach wrote (`approach`) and the two notes'
  note-value classes (`values`), the unison measured and never offered, as the `close` section of
  `subject_spin.yaml` beside `endings`, loaded by `counterpoint.subject_endings`. A subject whose only note
  before the answer is its first has no lead: skipped and counted (13 of 508, most of them echoes or doublings
  the five-note imitation test takes for an answer). Its report (how Bach reaches his last note, the public
  `close_kind`: step, tonic-triad skip, other leap, repeat) is printed, never written.
- `note_value_class.py` — the ONE snap of a measured corpus duration to its note-value class (log-space
  tolerance; `NOTE_VALUE_IRREGULAR` kept as a bucket, dropped by every draw). Moved unchanged out of
  `tools/corpus/analyse_subject_geometry.py`, which imports it back, so `subject_geometry.yaml` is
  byte-identical.

**Spin census** (subject_quality_first.md P4, ruling R4 2026-09-29)

- `spin_parse.py`, `spin_parse_cells.py`, `spin_parse_figures.py` — the SPIN PARSER: a subject's continuation
  after its head as the minimum-cost chain of spin operations (`common.constants.SPIN_OPERATIONS`). The cell operations (seq,
  inv, retro, seq_mod, frag, seq_new) read `theory.cell_sequence`'s one "stated in sequence" rule, run
  continuation excluded; the figure operations are osc (a pedal's moving notes lie a third or more from it; the
  two-pitch alternation is counted, never drawn), leap_fill, neigh (neighbour/turn4/turn5), arp (one triad or
  seventh) and run. seq_mod's "scaled" is the x2 stretch only. Integer costs, ties to the first option.
- `spin_census.py`, `spin_census_params.py`, `spin_census_report.py` — Bach's SPIN CENSUS over the
  `imitated` openings, each to its `answer_onset` (16 notes at most), one table per head length h = 3..6 (a
  subject enters h only with h + 3 notes; nothing pooled): the chain tables (roles, distinct operations k by
  continuation-duration band, rhythm_kept, hold/hold_role/hold_operation on notated values), the per-operation
  parameter marginals (entry intervals, run, neigh, arp, leap_fill, osc, seq, seq_new, seq_mod, retro), and
  the report (headlines read back through the loader; OTHER share, occurrences, family change and operation
  bigrams PRINTED, never written). No interval, level or operation list is stored. Writes
  `data/mined/_corpus/subject_spin.yaml`, loaded by `counterpoint.spin_table` (read by the library composer's
  operation chain).
- `library_census.py`, `library_census_report.py`, `library_census_lines.py` — the LIBRARY COMPOSER'S CENSUS
  (subject_quality_first.md P6 verification item 2 and addendum A11), the pure half of
  `tools/subject_library_census.py`: `unit_records` composes one of compose_batch's own sweep units through the
  composer's own attempt loop (`subject_library_compose.library_attempts`) and measures each call (every
  draft's refusals; for the admitted draft its re-strike sites, ledger faults, operations, SEQ steps with their
  drawable expectation, hold, ambitus, close, ending, metre, and its operations and broken chords as Bach's own spin
  parser, `spin_parse`, reads them); the two report modules aggregate one frame length into printed lines,
  every stop rule with its verdict beside the number and Bach's side from his tables or the addendum's
  measurements. The distinct-operation comparison with Bach's band is a DIAGNOSTIC, printed and not gated
  (addendum A6 as amended 2026-09-30). Nothing is written; nothing is tuned toward.

**Part 3 — RELATIONS**

- `device_relations.py`, `device_bars.py` — vocabulary → grammar.
- `extract_type_grammars.py` — the SLICE's device-schedule grammar from its discovery. It
  split the pool into five prelude types by an if-chain over device presence until
  2026-08-02; the operator ruled that away (closed, total, order-dependent, and it
  relabelled a genre slice with another genre's names). The slice is the category now, and
  sub-families are discovered by the workflows with evidence. The module keeps its name for
  the moment; the name is stale and the docstring says so.
- `extract_span_bars.py` — how long each device RUNS, mined per slice and emitted into the
  slice's grammar as `span_bars`, where it overrides the shared authored `base_recipes.yaml`
  per device. Reads runs, never the min–max envelope; separates the slice's GROUND texture
  (detected across nearly the whole movement — `D.trade` at a median 95.5% over the fifteen
  inventions) from the EPISODES cut into it, and gives the ground the residual the episodes
  leave. Declines any device whose detector reports a point rather than a duration
  (`D.imitate`, `D.close`) and says so in the emitted comments. `span_runs` is the per-episode
  run-length HISTOGRAM the median is taken from (one computation): `tools/mine_panel_layout.py`
  writes it into `panel_layout.yaml`, where the imitative development draws a panel's span from
  it. `extract_type_grammars.slice_members` is the member rule both read.
- `device_recover.py` — round-trip: recover the device chain from a *generated* `.note`. It reads every row
  of a track raw (*line reading*, G3d `docs/Tier3_Design/scarlatti_grips/design.md` S13.2 risk 1: its bass track by
  mean pitch, its density by row count), so a same-voice chord's members count as notes of their track -- as the
  duetto's unmarked Device D doubles always have. Off the grip path: it serves the genres with a device schedule
  (duetto, invention), and the essercizio genre, the one that grips, declares none; a gripping `.note` must be read through
  `check_piece_cli.load_note_csv` (its `.lines` sidecar) and `theory.voice_line` first.
- `extract_canon_rhythm.py` + `extract_canon_rhythm_table.py` + `extract_canon_rhythm_io.py` +
  `extract_canon_rhythm_emit.py` (types in `canon_rhythm_types.py`) — how Bach's canonic voices
  BREATHE: the per-voice measurement (inter-onset values, the gaps that are rests, sliding 2-bar
  windows), the pooling into one table per metre class and role, the corpus reader and the YAML
  emitter. Driven by `tools/mine_canon_rhythm.py` into `data/mined/_corpus/canon_rhythm.yaml`, which
  the subject composer draws its duration window, seam breath and close arrival from.

- `detect_seq_runs.py` — the sequence search under `detect_seq`, with the run kept WHOLE and
  its floor a PARAMETER. The flat bar list the DETECT pass returns cannot tell one six-bar
  run from two three-bar ones and throws away the STEP; and its three-bar floor hides Bach's
  two-bar sequences from every measurement (campaign item 5). `detect_seq` keeps the pass's
  floor and delegates here, so one walk serves both.

## Outputs

All of it into `data/mined/<slice>/` (see that directory's `_readme.md`).

- One decorated `.txt` per piece, under `decorated/`.
- A discovery-schema JSON per slice: the DETECT pass writes `detected_raw.json`.
- `figure_recipes.yaml` + `figure_recipes.evidence.json`.
- The relations grammar JSON, the slice's device-schedule grammar file, mined
  `span_beats` JSON, and detector acceptance scores.
