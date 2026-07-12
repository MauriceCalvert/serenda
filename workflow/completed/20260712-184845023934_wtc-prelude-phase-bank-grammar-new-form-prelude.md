## 2026-07-12 (18:48) — WTC prelude phase-bank grammar (new Form prelude_arch)

Built the WTC 846-family prelude as a PHASE-BANK grammar -- a new Form `prelude_arch`
(composition_model), from the verified catalogue (docs/Tier3_Design/wtc_prelude_analysis).
The prelude is no longer one arpeggio spun over a loop; it deploys one figure through a
directed tonal arch of contrasting phases:

  HEAD (tonic prolongation) -> SPIN (descending fifths, tonic withheld) -> SPIN (bass-led:
  carrier-swap) -> GATHER (dominant pedal, the tension arrival) -> PEDAL (tonic pedal) ->
  one terminal cadence.

The phase CONTRAST is the variety (the anti-loop the catalogue prescribes, form_dossier
S3/S4). Built as the phase-bank on the PROVEN figuration renderers (A007), NOT the
src/grammar engine (which would need its data-loaders generalised first + verbs authored
from scratch -- the operator chose the phase-bank route): PreludeArchModel lays out five
typed FigurationSpec phases (per-phase figure family + harmonic function + register role),
builds the grid via plan_harmonic_grid, and render_body renders each by its family
(mirrors SectionalModel). Reuses the arpeggio renderer (head/spin), the pedal idiom
(gather/pedal), carrier-swap via lead_role, the cadence stamp (rupture).

Changes:
- src/composition_model/prelude_arch.py (new): PreludeArchModel + the _phase_spans layout.
- Pedal idiom generalised to pedal ANY degree (figuration._skeleton.pedal_midi;
  FigurationSpec.pedal_degree): GATHER holds the DOMINANT (deg 5), PEDAL the tonic (deg 1).
- Pedal span-open SEAM GUARD (figuration_pedal._seam_safe_open_peak): a mid-piece pedal
  span (start_bar>1, e.g. GATHER after the bass-led spin) opens on a peak IMPERFECT against
  its drone, so the seam can never be a parallel PERFECT (D013) -- still seed-varied. Fixed
  a real parallel-fifth the 3+2 pedal boundary exposed; the piece-opening pedal (bar 1) is
  unguarded (no seam), keeping its opening variety (pedal test green).
- _render_pedal_span M008-split into _pedal_ctx/_walk_bar/_drone_bar/_drone_peak_off
  (behaviour-preserving; pedal genre unregressed).
- Wiring: registered prelude_arch in composition_model.MODELS; legality.yaml (form +
  prelude legal_forms); formal_planner bar-geometry; data/genres/wtc_prelude.yaml -> form
  prelude_arch + continuous_flow (one terminal cadence, D017).
- Operator ruling 2026-07-12: the two pedals are asymmetric 3 (dominant) then 2 (tonic),
  not equal 4+4 ("3 and then 2 is nicer").

Bob (correctness): composes 0 hard-fault ERRORS across C/G/D x seeds; wholly diatonic (the
earlier chromatic-tonicisation experiment bit as unprepared dissonance in 2 voices and was
dropped -- operator "we had abandoned chromaticism, too difficult"); the SPIN->GATHER seam
is parallel-clean by the new pedal span-open guard; 5 residual soft warnings are mild
diatonic fourths at phase seams. Chaz (architecture): a new Form model mirroring
SectionalModel's typed-phase-span pattern -- the phase-bank rides the figuration machinery,
so note production stays the proven renderers; the pedal-degree generalisation + the
_PedalCtx M008 split are the only shared-code touches, both behaviour-preserving.

Tests: tests/prelude_arch_form_test.py (7 falsifiable: the 5-phase bank, dominant-then-tonic
pedal, 3+2, carrier-swap, tonic-withheld spin, fault-clean across keys, phase-budget assert)
+ regression (figuration/pedal/sectional/vector_resolver/periodic/harmonic_planner/compose),
92 pass. lawcheck clean on all touched src.

Operator ear: "vast improvement." Delivered auditions to D:/Downloads across the iteration.

NEXT (operator directive, not yet built): the prelude's invariant cell should BE a mined
gesture drawn per seed via the subject generator's kopfmotiv pool (theory.gestures /
subject_generator.generate), spun through the arch -- genuinely different Bach openings per
seed. NOT hand-authored degree templates (a template detour was tried and reverted this
session). Keep the phase-bank arch around the drawn gesture. The current model is
seed-near-deterministic (only the cadence varies) -- this closes that gap.
