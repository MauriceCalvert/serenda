## 2026-09-16 (15:07) — #0397 closed key sets for the duetto/surface blocks and the affect files

#0397 implemented on branch s/f0397-nested-unknown-keys (operator ruling 2026-09-16: extend #0380's
unknown-key refusal to the nested genre blocks and the affect files). Validation only; no notes change.

Closed key sets, each beside its reader:
- `duetto:`: brief_resolver._DUETTO_KEYS (deploy_exchange, deploy_mirror_stretto, pseudo_third_voice,
  implied_polyphony).
- `surface:`: surface_recipe._FAMILIES, now read off SurfaceRecipe's fields.
- Affect files: brief_resolver_affect.AFFECT_KEYS, one group per reader (parser / tension curve / the lab's
  `name`). The nested block: INTERVAL_VOCABULARY_KEYS, the IntervalVocabulary fields.

`load_affect_data` is now the one validated affect read, shared by resolve_affect and
driver_scoring.resolve_tension_curve. Each refusal names the file, the block, the key and the legal set.

Dead keys:
- `key_character` was read by nothing and is removed from the eight affect files.
- The affect `name` is read only by the lab, so it is kept and open for the operator.
- contour, notes_per_bar, sequenceability_weight and interval_vocabulary are parsed but inert downstream.
  Filed as #0440.

Evidence: duetto, invention and prelude C/1000 were composed from a git-archive HEAD baseline and from the
branch in the same checkout. All 25 output files are byte-identical (.note .mid .human.mid .brief .trace .ly
.mxl .artefacts, plus batch_summary). All three pieces have 0 errors.

Targeted tests: 100 passed, 1 failed. The failure is pre-existing: tempo_term_test's invention C/42 refuses
in the exordium dodge since d2e9e51d (#0408). It passes at d2e9e51d^ and fails identically on the untouched
baseline. Filed as #0441.
