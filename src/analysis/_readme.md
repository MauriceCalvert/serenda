# analysis

The **banalyser harness** — the read-only half of the project. It extracts structure,
grammar and vocabulary from the corpus DBs; it never composes. `run.py` prepares the
argument payload the workflows consume.

**Nothing in this package is runnable.** Under A010 it is library code; every entry point
lives in `tools/analysis/` and imports back into it — `run_cli.py`, `features_cli.py`,
`form_digest_cli.py`, `piece_digest_cli.py`, `dossier.py`, `decorate.py`, `analyse.py`,
the `*_build*` builders, the miners, and the proof round trip. Run them by path with the
checkout's own interpreter; the `python -m analysis.*` route is gone.

**Inputs and plumbing**

- `io/` — the one analysis-grade corpus reader, the canonical-schema loader, and movement
  selection. A slice is named on the command line and addressed by CATALOGUE (`io/selection.py`);
  the six committed `worksets/*.yaml` descriptors are gone, because they pinned raw piece ids
  and ids do not survive a corpus rebuild.
- `workflows/` — the form and opening workflow definitions.
- `contract/` — the frozen result schemas plus the prose-dossier renderer.

**The tiered read**

- `decoration/` — Tier 1: per-note melodic/metric labels, sonority slices, verticals, motion,
  voice spans and figure shapes, written as parallel tables beside the pristine notes.
- `interpret/` — Tier 2 on top of it: key areas, harmonic grid, non-chord-tone roles,
  cadences and sections, thematic and interval-cell vocabulary, piece classification, and the
  mandatory `certify` faithfulness gate.

**Measurement**

- `features/` — per-voice and per-piece feature records.
- `form/` — whole-piece form digests and their windowing.
- `piece/` — the form-agnostic single-piece digest (surface profile, self-similarity, texture).

**Mining and proof** — SOURCE packages; these names never appear under
`data/mined/<slice>/`. What each writes there is a flat FILE, mapped phase-by-phase in
`data/mined/_readme.md`:

- `device/` — the device analyser proper: DECORATE → DETECT → RELATIONS, mining figures,
  devices and harmonic sequences from a work-set and turning the found vocabulary into a
  grammar. Writes `decorated/<id>.txt`, `detected_raw.json`, `grammar.json`,
  `grammars/<slice>.yaml`, `figure_recipes.yaml` + `figure_recipes.evidence.json`.
- `gesture/` — composer-character gesture mining and the gesture ruler. Writes
  `gesture_grammar.yaml`.
- `proof/` — the round trip: execute a mined `grammar.yaml` back into notes, then recover
  the grammar from them. An acceptance gate for COMPOSED output; it writes nothing into
  `data/mined/<slice>/`.

## Outputs

Everything a run reads or writes for a slice lands in `data/mined/<slice>/`, COMMITTED —
the pipeline's one data home (operator ruling 2026-08-02, `io/paths.py`). `data/mined/_readme.md`
maps every file to the phase that wrote it. The gitignored `runs/` tree is gone.

- **Into the corpus DB** — Tier-1 decoration and Tier-2 interpretation write dated-snapshot
  parallel tables and views (`tNoteDeco`, `tSlice`, `tVertical`, `tHarmony`, `tKeyArea`,
  `tCadence`, `tTheme`, `tPieceClass`, …), never touching the pristine note rows.
- **Decorated pieces** — one `.txt` per piece from the DECORATE pass.
- **Discovery** — a discovery-schema JSON per slice, `detected_raw.json` from the DETECT
  pass, plus `detect` acceptance scores (precision/recall) alongside it. A discovery's piece
  ids belong to the corpus generation it was mined from, so it carries that corpus's stamp
  and is REGENERATED against a rebuilt corpus rather than repointed.
- **Grammar and vocabulary** — `figure_recipes.yaml` + `figure_recipes.evidence.json`, the
  per-type device-schedule grammars, the relations grammar JSON, mined `span_beats`, and the
  composer gesture-vocabulary YAML.
- **Reports** — per-piece JSON feature records, whole-piece form digests, the single-piece
  structural digest, and the workflow record: one `<kind>_dossier.md` + `<kind>_result.json`
  pair per workflow run. Dossiers are analysis DATA and live in `data/mined/<slice>/` with
  everything else (operator ruling 2026-08-04), never under `docs/`.
- **Proof artefacts** — `out.note` from executing a grammar, plus the recovered grammar for
  round-trip comparison.

## Committed artefacts

- `docs/` — the harness's own README and pass notes (method, not measurements).
- `proof/` — the round-trip proof's hand-written `grammar_min.yaml` and its `out.note`.

The former `discovery/` and `reference/` trees — committed catalogues, raw discovery JSON,
decorated samples and reference studies — were DELETED with the corpus rebuild. Every number
in them was measured against the retired `bach.db`, and every piece id in them addressed that
DB's id space, which `canonical.db` does not share (the corpus-provenance gate refuses such an
artefact outright). Analysis RESULTS are regenerated against the live corpus, not repointed.
