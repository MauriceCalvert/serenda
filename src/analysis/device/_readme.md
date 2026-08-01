# analysis / device

The **device analyser** — the harness's mining engine, and the largest package here. It runs
in three moves: DECORATE a work-set, DETECT figures/devices/rules over the decorated pieces,
then derive RELATIONS that turn the discovered vocabulary into a grammar.

**Part 1 — DECORATE**

- `device_probe.py`, `device_labels.py`, `decorate_workset.py` — decorate one piece or a whole
  work-set for discovery.
- `deco_context.py`, `db_structured.py` — the structured intermediate, with per-note offsets.
- `decorated_read.py`, `discovery_io.py` — read back a decorated `.txt` set and a
  discovery-schema JSON. Both paths are caller arguments: the committed
  `analysis/discovery/<workset>/` trees were deleted with the corpus rebuild (bach.db ids), so
  there is deliberately no work-set-name default that could resolve to a path which cannot exist.

**Part 2 — DETECT**

- `detect.py`, `analyse.py` — decorated piece → the discovery-schema dict; the single-pass
  DB → decorate → detect driver.
- `detect_rules.py`, `detect_devices.py`, `detect_seq.py`, `detect_texture.py`,
  `detect_modulate.py` — the substrate rules, structural devices, harmonic sequences, the harder
  texture/imitation detectors, and the held key-area shift (`D.modulate`).
- `detect_figures.py`, `figure_shapes.py`, `figure_shapes_osc.py`, `figure_run.py` — the figure
  layer: per-cell shape partition, the oscillate family, and the shared melodic predicates.
- `detect_eval.py` — falsifiability: precision/recall of the deterministic detector against
  the model's own discovery.

**Figure mining**

- `figure_mine.py`, `figure_measure.py`, `figure_gates.py`, `figure_recipes.py`,
  `mine_figure_recipes.py` — the pure mining core, the measurements over each claimed run, the
  acceptance gates, and the emitter.
- `mine_span_beats.py` — beat-valued `span_beats` per figure, mined from the DB.

**Part 3 — RELATIONS**

- `device_relations.py`, `device_relations_cli.py`, `device_bars.py` — vocabulary → grammar.
- `extract_type_grammars.py` — per-type device-schedule grammars from the pooled discovery.
- `device_recover.py` — round-trip: recover the device chain from a *generated* `.note`.

## Outputs

- One decorated `.txt` per piece.
- A discovery-schema JSON per slice (the DETECT pass writes `runs/<label>/detected_raw.json`).
- `figure_recipes.yaml` + `figure_recipes.evidence.json`.
- The relations grammar JSON, the per-type device-schedule grammar files, mined
  `span_beats` JSON, and detector acceptance scores.
