## 2026-07-11 (21:57) — WTC prelude harmony arc (hybrid c, step 2)

Hybrid (c) step 2: the shared-planner harmony arc, opt-in for the WTC prelude.

Operator verdict on the arpeggio texture (step 1, prelude_arpeggio_C_1001):
"not bach, a little naive, but definitely baroque" -- texture floor achieved;
the residual naivety is the harmony (per-bar root churn, no prolongation/pedals).

Added an opt-in `harmonic_shape: wtc_arc` flag (default `cycle` = byte-identical
old behaviour):
- progression_planner.plan_prelude_arc: the whole-body 846 arc -- a tonic-
  prolongation head (I-ii-V-I cadential cell), ONE directed descending-fifths
  excursion (each degree doubled -> slow harmonic rhythm), a dominant PEDAL
  (held V), a tonic-pedal close. Varied harmonic rhythm with repose, vs the
  cycle's one-root-per-bar churn.
- figuration.journey_labels: wtc_arc keeps the WHOLE body in the home key (the
  dominant is a V pedal in the grid, not a key area) -> one span the arc spans.
- Plumbed harmonic_shape through domain_brief + brief_resolver(_genre) +
  VALID_HARMONIC_SHAPES; new genre data/genres/wtc_prelude.yaml (same arpeggio
  surface as prelude, harmonic_shape: wtc_arc).

compose --genre wtc_prelude --home-key C --seed 1001 -> 35 bars, 0 errors.
Verified realised arc from the roots: prolongation head (b1-8), directed descent
F-B-E-A-D each doubled (b9-22), dominant pedal G (b23-27), tonic close.
Falsifiable tests (figuration_test): prolongs-tonic-head, directed-descending-
fifths, pedal-repose-the-cycle-lacks, short-span-falls-back. 88 tests pass
(figuration+resolver+periodic); plain prelude byte-unchanged (default cycle).
Rendered D:\Downloads\wtc_prelude_arc_C_1001.flac. AWAITING AUDITION.
Pedals are harmonic (held ROOT); literal held-bass pedals are a later refinement.
