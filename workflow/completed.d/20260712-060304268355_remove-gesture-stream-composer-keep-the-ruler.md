## 2026-07-12 (06:03) — Remove gesture_stream composer (keep the ruler)

Removed the ear-rejected gesture_stream note-making layer (finding #118 D3),
keeping the MEASURING half. Operator: "remove the gesture stream entirely (keep
the ruler)"; on the D2 fork operator chose to keep the grammar mining as
standalone corpus tooling. Branch s/rm-gesture-stream.

DELETED
- src/gesture_stream/ (deploy, grammar, grammar_verbs, __init__)
- src/composition_model/gesture_stream{,_direction}.py (GestureStreamModel)
- src/common/domain_gesture_stream.py (GestureStreamPlan)
- src/figuration/figuration_gesture{,_figures}.py (the realiser)
- tests/gesture_deploy_test.py, tests/gesture_realize_test.py
- data/genres/gesture_stream{,_telemann}.yaml

REWIRED (removed the 3 hooks + genre/knob plumbing)
- composition_model/__init__.py: dropped the import + registry entry
- common/domain.py: dropped the GestureStreamPlan re-export
- common/domain_plan.py: dropped FigurationSpec.gesture_stream
- common/domain_brief.py + brief/brief_resolver.py: dropped gesture_composer knob
- planner/formal_planner.py: dropped both gesture_stream length entries
- data/taxonomy/legality.yaml: dropped the gesture_stream Form + occasion
- tests/gesture_grammar_test.py: stripped the stream-loader cases, kept D2 mining

KEPT (survives as analysis tooling)
- ruler D1: analysis/gesture_{ruler,regions,features,stats,verbs}.py + gesture_ruler_test
- grammar mining D2: analysis/gesture_{grammar_verbs,mine}.py + data/gesture_grammar/*.yaml
  + gesture_grammar_test (mining cases)

DEVIATION from the todo's junk-list: KEPT sg_gestures_test.py and
gesture_vocab_port_test.py -- they test the older theory.gestures / kopfmotiv /
melody_head machinery (unrelated to the stream, still live). Deleting them would
drop coverage of surviving code.

VERIFICATION
- grep: zero residual references to any removed symbol in src/tests/tools/data
- python -m compileall src/: OK
- targeted pytest: 56 passed / 4 skipped (corpus-gated) + 54 brief/domain/legality
  tests green
- workflow/tools/validate.py: OK (150 findings valid)
- pipeline: compose --genre prelude C seed 1000 -> 35 bars, 429 notes, 0 errors
- byte-identity: prelude .note diffs IDENTICAL vs master tip (removal is inert for
  surviving genres; no Bob/Chaz audition needed)

Findings #118 and #157 -> wontfix (resolutions appended). #151 (blocked_by 118)
left for operator: its block on #118 is now stale.

Design doc docs/Tier3_Design/gesture_stream_method.md carries a REMOVED banner.
