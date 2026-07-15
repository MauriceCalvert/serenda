## 2026-07-15 (16:18) — Excise BaroqueGrammarModel + fortspinnung opening/ending ear-iteration + device_relations into banalyser

On s/device-cleanup (off master@baec1d8). Three operator asks.

1) EXCISE the old BaroqueGrammarModel entirely (the shelved grammar-inheritance engine,
   superseded by device_schedule). Removed: composition_model/baroque_grammar_model.py, the
   whole src/baroque_grammar/ package, composition_model/grammar_deploy/ (deploy_sections +
   verb bodies + tonal/sizing/away_poles), the two baroque_prelude genres, 11 baroque_grammar
   tests, and the engine/verb-contract design docs. The one LIVE helper grammar_deploy/
   subject_cell.generate_subject_cell (used by device_schedule) relocated to
   subject_generator/spun_cell.py. Dropped the dead brief.grammar_node field + DEFAULT_GRAMMAR_NODE
   + brief_resolver line + the two formal_planner budget/range entries. Renamed the still-live
   two-voice-dialogue grounding doc (baroque_grammar_dialogue_rework.md -> dialogue_texture_grounding.md;
   figuration_spun_dialogue cites it). Registry loads 9 models; pipeline composes 0-error.

2) prelude_fortspinnung ear-iteration on seed 1000 (the "passable" audition):
   - bpm: NOT a live bug. The .mid was always 96 bpm / 60s and the current render pipeline is
     correct (fresh render 62.9s@96 for the 24-bar version; _set_project_tempo pins the fx_source's
     TEMPO 120 -> 96). The delivered 45.9s FLAC was a stale/bad render (~1.37x fast), not reproducible.
   - opening bar: was 4 crotchets over a held tonic; now a MINIM REST anacrusis then the descending
     tetrachord (C5 B4 A4 G4) as four QUAVERS ending the bar, UNACCOMPANIED (figuration_head_descent).
   - ending: removed the last 2 bars (the plagal IV->I amen tag "after the PAC doesn't work").
     Excised the plagal machinery at source; arrival_bar = total_bars, so the piece ends on the
     V->I PAC. 24 -> 22 bars.
   - rerendered: harpsichord, 57.97s @ 96 (22 bars). Delivered .flac + mechanical .mid + .note +
     .trace to d:\downloads\prelude_fortspinnung_C_1000\.

3) INTEGRATE analysis/device_relations.py (device-analyser Part 3 RELATIONS) into the banalyser
   harness: dropped the hardcoded _DB, made it corpus-parameterised (resolves via analysis.worksets
   as run.py) and work-set aware; split the CLI into analysis/device_relations_cli.py (M008), and
   documented the move in the banalyser SKILL.md. RAN on the wtc_prelude workset: 44 of the 48 WTC
   preludes are covered by the existing 54-piece discovery -> analysis/runs/wtc_prelude/device_grammar.json
   (schedule: START->D.trade/sequence.down; D.close->END=0.97; + verb-order).

TESTS: updated figuration_head_descent_test (quaver anacrusis + unaccompanied) and
device_schedule_model_test (total-bars drops the plagal frame). 41 targeted tests pass
(head_descent + device_schedule model/plan_tree/roundtrip/isa + spun_peer); round-trip gate green.
LAWCHECK: clean except the pre-existing device_schedule_model.py >80 (REDUCED by this change);
device_relations split to <=80.

BOB: bar 1 now breathes -- two beats of silence, then a bare falling C5-B4-A4-G4 in quavers picks
up into the spin (a real curtain-up, not diving into the sequence). The body is the prior passable
spin (descending fifths, develop rosalia, carrier-swap at b10, dominant-pedal gather). The close
now lands on the V->I PAC and stops -- the limp plagal tag that dragged after it is gone. At a
correctly-paced 96 the surface no longer races. Carried taste notes (pre-existing, finding 0163):
the state-chunk register drop and the bare-octave final.
CHAZ: the opening rhythm change is confined to the head_descent family; the intro bar stays
reserved from the tiling (never recovered) so the round-trip holds. The plagal tag is excised at
source, not suppressed (no dead code); arrival_bar = total_bars. The excision relocates the one
live helper rather than stranding it, drops the orphaned brief field, and renames (not deletes) the
doc that still governs live code. device_relations is now a clean harness move (pure core + CLI
shell, corpus via worksets). A005 determinism + M008 intact. UNCOMMITTED on s/device-cleanup
(awaiting operator ear + commit approval).
