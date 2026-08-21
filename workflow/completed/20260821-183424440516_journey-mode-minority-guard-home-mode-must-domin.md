## 2026-08-21 (18:34) — Journey mode-minority guard: home mode must dominate

Operator ruling 2026-08-21 (build #3 of the prize_C_7_21 batch): mode excursions
must be a strict MINORITY.

ROOT CAUSE. C-major invention: answer_interval=8 -> exposition [I,I];
development_journey_major=[V,vi,ii]. The seed-variant draw in
imitative.journey_labels picks the full route or any one-shorter
order-preserving subset, and was free to drop V (the ONLY same-mode area),
leaving [vi,ii] -> C-Am-Dm-C. That stranded C major in Am/Dm for the majority
of bars (51% on the offending piece).

FIX (fix-at-source, no fallback). New planner/journey_mode_balance.py computes
the opposite-mode bar fraction from a route's Roman labels, reusing the
executor's own base_journey proportions. Bound MODE_EXCURSION_BAR_FRACTION_MAX
=0.44, cited to canonical.db (15 inventions: non-home-mode bar fraction max
0.44, median 0.238; 0/15 reach 0.50). imitative.journey_labels now filters the
variant pool to routes keeping the home mode dominant, then draws among
survivors; a final assert guarantees the invariant. No admissible route -> the
draw THROWS (no-fallback law), never repaired.

VERIFICATION (predicted then confirmed). Before: 6/24 C-major seeds (25%) drew
C-Am-Dm-C. After: 0. 24-seed sweep non-home-mode fraction median 0.219 max
0.312 (was up to 0.51); matches Bach (median 0.238 max 0.44). Minor unaffected.
Audition invention_C_1000 journey C-G-Dm-C, non-home 0.257.

GATES. Bob: fit to audition, no hard faults, home mode dominant; his blemishes
are pre-existing thin-harmony/figure/cadence loci, not introduced here. Tests
green (falsifiable must-reject fixtures; also fixed a stale composition_model
test that expected the retired 'figuration' model).
