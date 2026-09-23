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
- `device_recover.py` — round-trip: recover the device chain from a *generated* `.note`.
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
