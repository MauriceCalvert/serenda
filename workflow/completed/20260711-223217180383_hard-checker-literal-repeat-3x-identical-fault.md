## 2026-07-11 (22:32) — Hard checker: literal-repeat (3x identical = fault)

Operator ruling 2026-07-11: "if you play the same set of notes, identically, 3 times
in a row, then it's a hard fault." Built it.

The existing repetition gate (checker/repetition.py) was WARNING-only and its idiom-
sparing floor (_MIN_CELL_DISTINCT_PITCHES=4) let a plain triad-arpeggio rut (3 distinct
pitches) slip through -- confirmed: the first wtc_prelude output looped a 10-event cell
10x across bars 17-27, byte-identical, and was never flagged.

- Parametrised the scanner with a `hard` mode (repetition_scan.literal_runs +
  repetition.find_loops/_voice_loops): copies>=3, period>=2 (pedal exempt), distinct>=2
  (drops the warning gate's 4-distinct / 3/4-bar idiom floors), no min bar-span. A
  broken-chord prelude over CHANGING harmony is spared automatically -- its pitches move
  bar to bar, so it is never a LITERAL loop; only an identical repeat bites.
- New src/checker/piece_checker_repetition._check_literal_repeats maps hard-mode loops to
  `literal_repeat` PieceFaults; wired into check_piece; added `literal_repeat` to
  PIECE_FAULT_KINDS + PIECE_ERROR_KINDS (ERROR severity, confirmed via check_piece).
- Falsifiable fixtures (piece_checker_test): 3 identical bars -> rejected; 2 identical ->
  pass; a reiterated pedal pitch -> pass. Verified end-to-end: the gate flags the rut
  output (2 error faults) and passes the current output (0).

Also this turn: plan_prelude_arc rut fix + <=2-bars/chord cap (harmonic rhythm), and the
arc tests updated. 89 tests pass (piece_checker+figuration+repetition). wtc_prelude and
plain prelude both compose 0 errors. The <=2-bar cap keeps the plain cell from literally
repeating; once the CELL is enriched (846 held inner voices) it can be relaxed.

STILL OPEN (the naive->Bach work): richer cell (846 voicing + emergent stepwise inner
lines) and richer harmony (7ths / applied dominants -> more chords, fills length with
fresh harmony instead of a long tonic-prolongation head). No commit yet.
