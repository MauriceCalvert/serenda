## 2026-07-14 (17:47) — Device-schedule composer built (mined per-type grammar)

Built the mined-grammar composer (operator direction 2026-07-14), replacing the
shelved BaroqueGrammarModel. The FORM is now DATA: a per-type device grammar.yaml
walked through ONE general executor (A002/A003).

WHAT LANDED (branch s/grammar-engine, commits 07b0cfd, 0364e15, ffd35cb):
- Specs: grammar_yaml_schema.md schedule model rewritten -- full-empirical
  start/transitions (incl END), the R length knob (continuation: running
  continue-chance x R per transition; R->0 short, R->1 long, R=1 forbidden;
  auto-fixes device coverage), the lambda fidelity dial (single-BWV degenerate
  <-> type aggregate; lambda=0 = "mold of X", form only), per-TYPE grammars.
- analysis/extract_type_grammars.py: slices discovery_raw.json into the 5 prelude
  types -> data/grammars/device_schedule/<type>.yaml (real mined counts + members[]).
- src/device_schedule/: defensive loader + the walk (R + lambda), deterministic.
- src/composition_model/device_schedule_model.py: build_sections walks the
  schedule, tiles devices into figuration spans split at key boundaries (the piece
  TRAVELS I->V->I, no literal repeat); the SPIN devices spin the piece's invariant
  mined cell (spun_gesture, drawn LAW-compliantly via generate_subject_cell), the
  others contrast with scales. render_body reuses the shared figure engine +
  cadence. Length is emergent from R.
- Wiring: registry, brief fields (schedule_type/r/lambda/mold), legality, planner
  geometry, genre prelude_fortspinnung. 25 tests pass (walk/loader with MUST-REJECT
  fixtures + end-to-end gate-clean/traveling/no-repeat/deterministic).

AUDITION: seed 1000, C. Plan sequence.down->trade->sequence.down->pedal->close ->
spin the cell (2,-3) in C (bars 1-6), episode lifts to G, restate the cell in G
(11-16, transposed), scales home, PAC. 21 bars, 287 notes, 0 errors/0 warnings.
Rendered harpsichord -> D:/Downloads/prelude_fortspinnung_C_1000.{flac,mid}.

BOB (perceptual): a coherent, characterful little fortspinnung with a real
motivic identity and a satisfying statement->depart->restate-transposed->return->
close arc. A clear step up from anonymous figuration. Faults: harmonically plain
(textbook circle of fifths, no chromatic bite / suspensions); the scalar episodes
are filler that connect but don't develop the cell; the cell states+restates but
never DEVELOPS (no inversion/fragmentation); only two textures. Presentable as a
miniature; a statement, not yet an argument.

CHAZ (architectural): the full thesis is realized -- mined schedule (data) ->
walk -> device-tiled spans -> spun mined cell, one executor, no new counterpoint
core. Top debts: (1) the device->family map is coarse (7 devices -> 2 families:
trade/pedal/solo all collapse to scalar), so the mined device distinctions don't
reach the surface; (2) the cell is threaded only through SPIN spans, not episodes,
so episodes don't develop it; (3) D.modulate is folded into the shared I->V->I
journey, not driving its own harmonic op; (4) the round-trip acceptance gate
(executor->notes->analyser->grammar' ~= grammar) is not yet run on this output.

NEXT (ranked): develop the cell in episodes (fragment/sequence) not generic
scales; distinct device realizations (trade=carrier-swap, pedal=pedal, solo=solo);
harmonic interest; wire the round-trip gate; extend to the other 4 types. Awaiting
the operator's ear-verdict on the audition before merging (not merged to master).
