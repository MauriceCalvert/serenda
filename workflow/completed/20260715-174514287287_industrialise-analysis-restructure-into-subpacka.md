## 2026-07-15 (17:45) — Industrialise analysis: restructure into subpackages

Restructured the `analysis/` harness from a flat 25-module pile + scattered
outputs into a clean, industrial layout on branch `s/industrialise-analysis`
(roadmap item 3, structural half).

## Layout
- `worksets/` — inputs (the descriptor yamls); dropped the dead `data/` layer.
  Promoted `corpus_ids.json` (54 curated preludes) to `worksets/bach_prelude.yaml`
  via the ad-hoc `pieces:` route (no regex reproduces the curated set).
- `io/` (corpus_reader, worksets), `features/`, `form/`, `gesture/` (7 modules),
  `device/` (probe, recover, relations, relations_cli, extract_type_grammars),
  `contract/` (schema, schema_form, schema_opening, dossier).
- `discovery/<workset>/` — committed model-authored Part-2 discovery (bach_prelude
  moved here from prelude_devices/discovery).
- `runs/<workset>/` — gitignored deterministic outputs (one rule now, was two).
- `docs/`, `reference/`, `proof/` — the ex-prelude_devices docs/data/proof.
`prelude_devices/` is dissolved. Retired the regenerable `discovery/grammar.json`.

## Debts fixed at source (not carried across)
- `device_probe`: removed the `sys.path.insert(0,"analysis")` hack + bare import;
  both hardcoded absolute `bach.db` paths (device_probe, extract_type_grammars)
  now resolve via `io.worksets.default_corpus()`.
- Every `__file__`-relative resolver re-anchored for the new package depth
  (workset_path, default_corpus, extract_type_grammars _ROOT/_DISCOVERY, test _WS_DIR).
- All intra-analysis imports rewritten to the subpackage paths; banalyser SKILL,
  Tier3 docs, and module docstrings updated (doc-drift is a defect).

## Verification
- All analysis .py compile; 28 analysis/tests pass; the proof round-trip HOLDS
  from its new home; the CI gesture/device tests import cleanly.
- Caught + reverted 203 files of accidental CRLF->LF churn from an over-broad
  sed, so the diff is exactly the restructure (41 renames, ~16 edits, 7 new, 1 del).

Next (same branch): re-run discovery on wtc_prelude, mine verb realization
recipes (item 1), audit the already-built src/device_schedule executor (item 2).
