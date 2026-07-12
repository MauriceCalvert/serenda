## 2026-07-11 (19:49) — banalyse WTC preludes (48) + corpus bar-corruption fix #0155

Ran banalyser on the 48 Bach WTC preludes (Books 1&2, BWV846-893; operator query
sourceFile LIKE '%1.prelude%' AND '%Well_tempered%'). New work-set wtc_prelude
(BWV-keyed, preludes-only regex). grammar depth: opening.js (59 agents, 0 err) +
form.js (58 agents, 57 ok, 1 form-verify agent hit the StructuredOutput retry cap).

Discovered + fixed a corpus data-integrity bug (finding #0155): tNote.bar/beat is
mis-computed for 31/48 preludes (confirmed vs raw MIDI via midi_to_note.py; e.g.
BWV846 claims 145 bars for a ~35-bar piece). form_digest now derives the window bar
from the reliable offset + header metre (form_windows.bar_of/rebar, _bar_len),
defensive against tNote.bar. Falsifiable tests: form_windows_test.py (pure corrupt-bar
fixtures) + form_digest_test.py::check_digest_rebars_corrupt_wtc_piece (DB-backed).
All 48 digests clean after the fix. Cross-checked metre against the new kern catalogue
(docs/Tier6_Reference/bach_catalogue): 44/48 exact, 4 editorial MIDI-vs-kern notation
diffs, BWV872 internal 4/4->3/8. Enriched the workflow args with authoritative catalogue
key/key_sig/meter_class (the inferred vPiece key is noise, e.g. BWV847 'A' -> 'C minor').

Results persisted + schema-validated under docs/Tier3_Design/wtc_prelude_analysis/
(opening/form result.json + dossier.md + README.md). Opening: 5 archetypes (carrier-swap
invention 22, broken-chord moto-perpetuo 15, concerted 4, cantabile 4, imitative 3).
Form: 6 types (through-composed fortspinnung 23, two-reprise binary 15, sectional toccata
4, rounded binary 3, ritornello 2, fast-slow 1). Vocabulary tiered generic/dialect/
never-reproduce. Reuse maps the 3 distinct picks to figuration/periodic/imitative models.

Faithfulness verified (adversarial + kern cross-check); musical value is the operator's
ear. Touched: analysis/form_windows.py, form_digest.py, workflows/opening.js+form.js
(also LF-normalised), tests, conftest, wtc_prelude.yaml, finding 0155. NOT committed.
