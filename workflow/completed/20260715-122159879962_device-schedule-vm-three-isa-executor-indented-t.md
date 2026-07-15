## 2026-07-15 (12:21) — device-schedule VM: three-ISA executor + indented trace tree

Implemented docs/Tier3_Design/device_schedule_executor.md on s/grammar-engine.

WHAT
- The device-schedule executor is now a real three-ISA VM driven by data:
  base_recipes.yaml (verbs/devices/rules) + the per-type schedule. New modules:
  grammar_recipes/recipe_types/recipe_device_parse (defensive loader), verb_isa,
  device_isa (policy->realise, replacing the hardcoded _realize if-ladder),
  device_rules, verb_schedule, plan_tree/plan_tree_block/plan_tree_op, tracer_tree
  (TraceNode + render_tree + LEGEND + TraceTreeSink).
- resolve_total_bars is a clean sum of recipe span_bars over the walked chain (R the
  sole length knob); dropped the hardcoded span table + cadence allowance.
- D.sequence.up ASCENDS, D.sequence.down DESCENDS (a develop rosalia; spin_bar_ascend
  mirrors spin_bar_descend), compass-safe by octave-wrap (born-in-compass); they no
  longer fold together.
- The .trace is ONE indented box-drawing tree (legend + PIECE/GRAMMAR/WALK/KEY + a
  block per device with rules/op/per-bar verbs/realise counts + close tells +
  FAULTS/SCORES footer). Per-bar harmony is a LETTER chord name, never roman (L026).
  Built in render_body with counts baked in (S13).
- Fixed a latent shared-support drift bug the rosalia exposed (a register band so the
  support re-octaves instead of plunging to F1 then leaping a 26th at a seam).

VERIFY: round-trip gate green; 68 device-schedule/tracer + 74 shared-module tests pass;
lawcheck clean on new/fixed files (tracer_pipeline refactored to a TraceTreeSink to
stay <=80). wtc_prelude not regressed. Findings 0162 (pedal scale deferred) + 0163
(pre-existing spun_gesture parallels/seat crash, NOT introduced here) filed.

BOB (seed 1000 C): a real descending sequence (C-B-A-G openings) over descending
fifths, carrier-swap to the bass at b9-10, a gathering dominant pedal, a PAC with bite.
Directed, not inert. 0 faults; soft taste notes (bare-octave final, static b10 top).
CHAZ: data-driven VM (A002/A003/A008); D003-honest trace (never claims an unrealised
verb/rule); determinism + round-trip hold; M008 clean. Clean.

AUDITION -> d:\downloads\prelude_fortspinnung_C_1000\ (.flac + mechanical .mid + .trace).
