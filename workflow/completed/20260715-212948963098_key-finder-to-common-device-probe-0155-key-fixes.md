## 2026-07-15 (21:29) — Key-finder to common + device_probe #0155/key fixes + wtc_prelude discovery re-run

Second batch on s/industrialise-analysis (on top of the restructure @4902e30):
the key-finder move, the device_probe correctness fixes, and a fresh, consolidated
wtc_prelude discovery.

## Key inference -> common (operator: "infersignature is canonical")
Moved the Krumhansl-Schmuckler key finder from gestures/source/utility/inferkeysignature.py
to `common/keysignature.py` (a shared foundation utility; numpy + tonal profiles, stripped
of the barok datalayer coupling). `device_probe.guess_key` now delegates to it via
`common.keysignature.infer_key`; the gestures file is a thin re-export (its dead barok
postgres CLI removed). Analysis now needs `src` on PYTHONPATH for `common`
(run device CLIs with `PYTHONPATH="<wt>/src;<wt>"`); pytest already has it.

## device_probe correctness (both would have poisoned discovery)
- #0155 re-bar: decorate + total_bars re-derive bars from offset+metre (reusing the form
  rebar authority + the same floor(offset/bar_len)+1 formula). BWV846 was 145 bars -> 35.
- piano-range filter: guess_key/decorate ignore out-of-range marker notes (a stray G9
  had hijacked BWV846's key to G; now correctly C). 847 was E minor -> C minor.
- decorate() now takes a conn (any work-set DB); new `decorate_workset.py` batch driver
  writes `discovery/<ws>/decorated/<idx>.txt`.

## M008 splits (pre-existing debt surfaced by touching these files)
- device_probe -> device_probe (orchestrator) + `device_labels.py` (the per-note/half-bar
  labelling primitives). Verified byte-identical decoration across 1..4-voice pieces.
- device_relations -> device_relations + `device_bars.py` (parse_bars / span / total_bars).
- extract_type_grammars: emit() compacted (list literals) under the cap.

## wtc_prelude discovery re-run + consolidation
Decorated all 48 WTC preludes (correct keys/bars) -> 48-agent model discovery ->
`discovery/wtc_prelude/discovery_raw.json`. The .x frontier forked badly (isolated agents
coined ~11 names for moto-perpetuo, ~14 for reprise), so a per-category consolidation pass
merged synonyms to canonical (99 -> 49 distinct; R.x.motoPerpetuo now a single entry at 16;
some .x promoted to known slugs). Auto-generated catalogue.json/md. Relations ->
device_grammar.json: containment 90%, D.close->END 1.0, chronology now correct
(D.close 0.92, was 0.57 under the corrupt-bar total_bars).

Tests: 35 analysis tests pass (incl. new device_probe_test + device_bars_test #0155 guards);
all decorations byte-identical after the split; lawcheck clean.
