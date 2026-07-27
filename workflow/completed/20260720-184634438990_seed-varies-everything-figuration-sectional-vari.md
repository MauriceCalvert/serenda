## 2026-07-20 (18:46) — Seed varies everything: figuration/sectional/variation/arioso

Operator ruling 2026-07-20: every seed must recompose ALL musical content; a
seed-invariant melody is a defect. Merged @dc53987 (branch s/prelude-seed-key, pruned).

Audit (22-agent workflow) found the seed-BLIND models: Figuration(+line_engine),
Sectional, Variation, and the arioso idiom; plus crashes (chaconne/partite seed-2000
in major; arioso D006 palindrome on some seeds). periodic/device_schedule/prelude_arch/
fortspinnung/ritornello/imitative/pedal already varied.

Fixes (all in the PLANNER, A005 -- renderers stay deterministic):
- Figuration (prelude + every idiom): build_sections draws a harmony cycle,
  figure-shape variant and register contour from content_rng, per span. Contour rides
  GaitVariant.register_targets (A007, no new spec field) via fig_register_target;
  arpeggio PEAK-biases it (base-octave shift stalled the walking bass -- #0073).
  Per-family shape tables; figure_variant 0 == today. Sweep 6 keys x 4 seeds clean.
- Sectional: seed cycle + key-role section-family layout (frame+return) + figure
  variant. ROOT-FIXED the pre-existing section-seam physical_leap -- chordal blocks now
  seat voice 0 in the running families' HIGH register; overture/rondeau 1-2 -> 0 errors.
- Variation: per-cycle seed-drawn melodic arch over the FIXED ground; final cadence
  pinned to cadenza_finale (major-key seed crash).
- Arioso: seed harmonic cycle + directional contour; the melisma now deploys the
  per-seed HEAD cell and the landing moves a third (D006 palindrome + static-line fix).

Falsifiable guards (E007) + tests/seed_variance_test.py (12 checks); sectional_test
updated to the frame+return contract.

KNOWN-REMAINING (pre-existing, deferred): fantasia one parallel_perfect at a seam;
siciliano kopfmotiv-reach; arioso/continuo default length needs --bars;
walking_bass/suspension/dialogue vary via harmony only. NOT auditioned -- ear-gate pending.
