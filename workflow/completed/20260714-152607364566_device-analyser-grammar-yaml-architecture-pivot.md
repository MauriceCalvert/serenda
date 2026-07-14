## 2026-07-14 (15:26) — Device analyser + grammar-YAML architecture (pivot from grammar-engine)

Pivoted from the inert BaroqueGrammarModel (hardcoded verb bodies) to a mined-grammar architecture.

The grammar-engine texture rework (spun_dialogue peer, descending rosalia, per-verb bodies,
texture_gate) was built and audition-tested but judged a failure by the operator ("frightfully
boring") -- diagnosis: the engine tiles one cell uniformly and forces a PAC; the verbs collapse
to ~4 behaviours. Root cause: grammar hardcoded in Python (violates A002/A003).

New direction (operator-led): mine the grammar from the corpus into YAML, run it through ONE
general executor. Built the DEVICE ANALYSER (analysis/device_probe.py decorate; a discovery
workflow -> verbs/devices/rules; analysis/device_relations.py -> chronology/hierarchy/schedule/
verb-order). Ran it on 54 mode-balanced keyboard preludes -> analysis/prelude_devices/ (catalogue
+ grammar.json). Drafted the generative grammar.yaml schema (docs/Tier3_Design/grammar_yaml_schema.md,
device_analyser.md). PROVED the round-trip end-to-end (analysis/prelude_devices/proof/): a tiny
grammar.yaml -> minimal executor -> notes -> analyser recovers every element. Objective gate,
no ear needed. NEXT: mine verb realization recipes, grow the executor (two-voice counterpoint
core), single-pass analyser + fold into banalyser.
