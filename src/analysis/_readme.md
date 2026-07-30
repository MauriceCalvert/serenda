# analysis

The **banalyser harness** — the read-only half of the project. It extracts structure,
grammar and vocabulary from the corpus DBs; it never composes. `run.py` is the driver that
prepares the argument payload the workflows consume.

**Inputs and plumbing**

- `io/` — the one analysis-grade corpus reader, the canonical-schema loader, and work-set selection.
- `worksets/` — a YAML per corpus slice (`bach_prelude`, `wtc_prelude`, `telemann_fantaisie`, …).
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

**Mining and proof**

- `device/` — the device analyser proper: DECORATE → DETECT → RELATIONS, mining figures,
  devices and harmonic sequences from a work-set and turning the found vocabulary into a grammar.
- `gesture/` — composer-character gesture mining and the gesture ruler.
- `proof/` — the round trip: execute a mined `grammar.yaml` back into notes, then recover the
  grammar from them.

## Outputs

- **Into the corpus DB** — Tier-1 decoration and Tier-2 interpretation write dated-snapshot
  parallel tables and views (`tNoteDeco`, `tSlice`, `tVertical`, `tHarmony`, `tKeyArea`,
  `tCadence`, `tTheme`, `tPieceClass`, …), never touching the pristine note rows.
- **Decorated pieces** — one `.txt` per piece from the DECORATE pass.
- **Discovery** — `discovery_raw.json`, `catalogue.json` / `catalogue.md` and a frontier map
  per work-set; `detect` acceptance scores (precision/recall) alongside them.
- **Grammar and vocabulary** — `figure_recipes.yaml` + `figure_recipes.evidence.json`, the
  per-type device-schedule grammars, the relations grammar JSON, mined `span_beats`, and the
  composer gesture-vocabulary YAML.
- **Reports** — per-piece JSON feature records, whole-piece form digests, the single-piece
  structural digest, and the prose dossier rendered from a validated workflow result.
- **Proof artefacts** — `out.note` from executing a grammar, plus the recovered grammar for
  round-trip comparison.

## Committed artefacts

- `discovery/`, `reference/` — checked-in catalogues, raw discovery JSON, decorated samples,
  and reference studies.
- `docs/` — the harness's own README, handoff and pass notes.
