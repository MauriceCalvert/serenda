## 2026-09-02 (14:19) — Canon engine Stage 2 built — cell solver composes, A/B delivered

Stage 2 of the canon engine (canon_engine.md section 11) BUILT on worktree s/canon-solver
@e3393f76 (NOT integrated — Stage 2's gate is the operator's ear). Additive: shipped canon
C seed 1000 = 26 bars / 386 notes / 0 errors, byte-unchanged.

The engine now COMPOSES. The dux GENERATOR is built cell by cell from subject slices
(Fortspinnung) by a forward-checking DFS (canon_solver) so its images are gate-clean
against each other (canon_window, 2-bar lookback); the derived voices are minted from it
(canon_image), so the derivation invariant holds by construction. Modules: canon_vocab,
canon_order, canon_cost, canon_generator (mutable builder), canon_window, canon_admit,
canon_candidate (fast anchor-corrected cell mint), canon_solver. Form:
composition_model/canon_engine_model.py + data/genres/canon_engine.yaml (form:
canon_engine, canon: {preset: octave_below}), a SIBLING of the shipped canon Form.

canon_engine C seed 1000: 18 bars, 325 notes, 0 errors, strict, ~45s to compose.

A/B DELIVERED to the operator (both C/seed1000/harpsichord, d:\downloads\serenda):
- A canon_C_1000: shipped (subject looped over I-IV-V-I, band-caged octave).
- B canon_engine_C_1000: engine (dux composed cell-by-cell, octave-below strictly derived,
  hands cross freely — Bach-like, not caged).

Key facts: solve deterministic per drawn subject (subject-seed = variety); crossing
warnings are INTRINSIC to an octave canon on one keyboard (not a bug — the shipped canon
only avoids them via the CI-5 band cage); 2-bar lookback needed for check_piece's
consecutive-pair parallel detection across a cell seam. Deferred: span-schedule RNG,
per-voice register frame, inferred grid, hand-forward solve optimization.

STOP: awaiting the operator's A/B verdict. If B wins -> fold the engine into canon_model +
delete the old treatment (R-1, needs approval) -> integrate; then Stage 3.
