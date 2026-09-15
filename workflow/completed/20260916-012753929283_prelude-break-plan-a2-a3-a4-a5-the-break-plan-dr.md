## 2026-09-16 (01:27) — Prelude break plan A2+A3+A4+A5: the break plan drawn per piece -- migration, swell as a drawn event, the seam lift, no flat swap-dialogue piece

Steps 3 and 5 of docs/Tier3_Design/prelude_break_plan.md, built as ONE draw. planner/break_grammar_vocabulary.py
loads data/mined/<slice>/break_grammar.yaml into per-piece members (the mine's rows now carry `bars`);
planner/break_plan.py draws ONE member's event set on its own stream (SEED_AXIS_BREAK_SALT 719) -- the
kinds co-occur as Bach's do, never a pooled kind rate -- keeps the realisable kinds (swell, migration,
seam; loosening is B5 measured-not-built, staircase B4), refuses a flat set on the swap dialogue
(decision 2) and allows it on a self-carrying contract, and snaps each crest (the source's span
fraction rescaled) to the nearest block seam. composition_model/device_schedule_break.plan_break
replaces the model's climax call at zero added statements (the model is at the M008 cap): the
diminution wave fires only as a drawn SWELL at the climax-eligible block nearest its crest (decision
6: the universal far-point diminution is retired; device_schedule_climax.sustain_climax is the shared
sustain half); the MIGRATION is placed into the merged swap ground with room for its run and realised
by device_isa._migrate as a bass-led run whatever the swap schedule says (the "bass turn never
outruns" contract lifted for a migration piece, decision 4, its dispersion condition met by the mine);
the SEAM lifts the moving peer to the figure's onset cap over the last body bars
(peer_rhythm_source.stamp_peer_grammar lift_bars). The trace tree gains a BREAK node (the drawn set,
and why an event left no mark); decision lines never reached a device-schedule trace (tree mode
replaces them), and the tree now tiles with the spine's forced seams like build_spans, ending the
block disagreement the seam lens had noted.

CONFIRMING COMPOSE prelude seeds 1-5 (three runs: draw; trace node; migration placed in the ground):
0 errors on every run. Drawn: 860 {swell@22, migration@9}, 860 {swell@19, migration@9}, 901
{migration@8}, 899 {swell@8}, 863 {swell@19, migration@9}. Realised: four-bar bass-led runs at bars
8-12 / 8-12 / 8-11 / 9-12 on seeds 1/2/3/5; diminution panels at 20-21 (seed 1) and 17-18 (seed 5);
seeds 3 and 4 no longer diminish (seed 3 did, at its far point). Two swells unrealised: a 21-23-bar
piece has no climax-eligible block after its 15-bar ground (every tail block ends past the 0.75
closing bound and the last one is the liquidation) -- stated on the BREAK node. A first placement
snapped seed 1's migration to bar 16 (past the ground) and seed 2's to 14: the migration's carrier is
the swap ground, so its crest now snaps to the ground seam with room (`_place_migration`, shared with
the trace's re-derivation). No seed drew a seam (2 of the 11 event-carrying members).

Not auditioned. Next: the blind Bob panel on these five, then B2 (the derived companion).
