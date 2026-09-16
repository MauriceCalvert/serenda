## 2026-09-15 (23:51) — #0375 retire-all: occasions, idioms, codetta, archetype_bias_refinement, slots_by_model

Operator rulings 2026-09-15 on #0375, RETIRE ALL. Branch s/f0375-retire-all, uncommitted, pending approval.

Retired (each verified inert or unreachable first; nothing retired was live):
- legality.yaml: the 15 preset-less occasions. Their rows are recorded in the header with the restore
  recipe (preset first); the song group is now empty; suites.yaml stays parked.
- VALID_IDIOMS: 7 -> 5 remain (fortspinnung, chromatic, scalar, pedal, suspension_chain, bariolage,
  arioso gone). suspension_chain left CONTINUOUS_FLOW_IDIOMS. FORTSPINNUNG_IDIOM and PEDAL_IDIOM deleted.
  A request naming a retired idiom is refused with its reason (vector_resolver._RETIRED_IDIOMS).
- codetta: moved to brief_resolver_genre._RETIRED_KNOBS with its reason. Removed from ModelKnobs,
  ResolvedBrief, VALID_CODETTA, brief_keys, the 11 presets and the L029 registry.
- archetype_bias_refinement: removed from the 8 affect files and their docs. No loader refusal was built.
- slots_by_model: table, parser, validation, CadencePolicy field, slots_for_model and its test removed.
  load_policy refuses the key and requires by_position to define final. Placement-layer claims corrected.
- Leftovers: 8 prose sites; GROUND_* constants; exordium_events.py (whole module dead); exordium_writer
  imports; tools/exordium/exordium_all_keys.py.
- Kept: tools/exordium/exordium_checker.py is NOT dead. It reads any .note via the live header and
  invokes no CLI. Operator call.

Prediction (written first): no note changes; each .brief loses only its codetta line.
Confirmation, one compose each on master 33f7155e and the branch: invention C/1000, prelude C/1000,
sinfonia C/1000 (prize_C_1010_13), bourree C/2000. .note, .mid, .human.mid and .trace byte-identical;
.brief differs by codetta: optional (invention, sinfonia) / none (prelude, bourree) only. All 0 errors.

Guide: digests.json and frags 03/05/07/17 updated; composition_guide.html rebuilt.
Gate: lawcheck --new-only clean; M008 max 80 (device_schedule_model, unchanged); validate OK.
Tests: 23 targeted files, 395 passed, 1 failed. The failure, lawcheck M006 duplicate model.py
(src/annotation/model.py vs tools/weave_prototype/model.py), fails identically on master; not this change.
Note: the committed weaver anchors' .brief snapshots still carry `codetta: optional`; a re-compose
drops that one line.
