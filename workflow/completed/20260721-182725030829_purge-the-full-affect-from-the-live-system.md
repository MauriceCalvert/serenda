## 2026-07-21 (18:27) — Purge the Full affect from the live system

Removed the `Full` affect (the non-rhetorical permissive baseline) from the live
system, per operator: "replace all the full with something plausible" -> "eliminate
full completely, everywhere".

Genre defaults (12 that pinned Full) now carry a plausible characterful affect,
chosen so all EIGHT real affects are exercised (Zorn was previously unused anywhere):
  dialogue/prelude_imitative/rameau_moto -> Sehnsucht; fortspinnung/fortspinnung_form/
  prelude_fortspinnung -> Stolz; minuet/prelude_figural -> Freude; prelude/wtc_prelude
  -> Zaertlichkeit; prelude_cadential -> Seufzer; prelude_solo -> Zorn. Each with a
  one-line rationale comment.

Deleted data/rhetoric/affects/full.yaml plus the orphaned `full`-family scaffolding
(tests/fixtures/genres/full.yaml + full.brief.yaml, tools/lab/presets/full.yaml).
Live briefs (figtrade/prelude/minuet _probe.yaml) and every NON-LAB test that pinned
affect Full were repointed to Freude (Freude has Full's exact interval vocabulary, so
structural assertions hold; mode is home_key-forced in those tests).

tempo_term_test: Full was the ONLY unmarked (tempo_term:null) affect; re-anchored the
"unmarked prints no marking" coverage at the pure-function boundary (the null path
stays as live defensive handling) and dropped the Full-compose integration test.

Docs: definitions.md affect catalogue (Full row+paragraph removed), annotation.md;
composition_guide/digests.json affect references fixed and the guide HTML rebuilt
(added music4dummies/zorn.html so the guide has 0 dead links).

Archive (workflow/archive, findings/archive) left intact -- history, not live.

GATE: 162 targeted tests pass. 13 failures are ALL in melody_core_test, from a
PRE-EXISTING master bug: GestureSeed (theory/gestures_seed_build.py) lacks the
`minor_affinity` field that melody_head.py:76/154 require. src/ is untouched by this
change; flagged separately for its own fix.

NOT DONE (operator ruling "forget lab, it will be rewritten"): lab left untouched.
lab_manual_help_test still lists "full" in _AFFECTS and will fail until the lab rewrite.
