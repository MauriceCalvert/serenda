## 2026-08-16 (08:18) — 846 difference study RUN -- literal-repeat verdict refuted, bass inversion is the real gap

Ran the 846 difference study the arch was restored for (vm_migration.md S5.6e). Both sides
through ONE extractor: `note_reader.load_note` (engine .note) and
`canonical_reader.load_movement` (Bach) both return the harness `Piece`, so
`piece_boredom.profile` runs unchanged over each. Both 35 bars, 4/4, grid 0.0625.

## Source adjudication (#0243), settled empirically

BWV 846 ordinal 1 has three readings; vMovement is preferred-only so the harness can read
only mov 1525 (bwv0846_01.mid). Its TITLE is misleading -- the identifier stamped the
"Notebook A. M. Bach ... short version" string onto all three files -- so the title cannot
adjudicate. The notes can: 1525 and the long-name WTC file (1070) agree on 531 of 549
notes EXACTLY, and the fused file (1072) opens identically. Three independent
transcriptions at the same pitch. `certify_register.displaced_readings` reports ten
displaced works and 846 is NOT among them (1048, 526x3, 530x2, 572, 588, 847, 981).
1525 is sound. The standing caution against vMovement for 846 is over-broad.

## Result

                        BACH 846     ENGINE
  distinct_pcs                12          7
  chromatic notes      38 (6.9%)   0 (0.0%)
  harmonic_change         1.0000     0.9118
  bass_change             0.4706     0.7353
  harmonic_vocabulary     0.5143     0.3143
  ambitus_spread          6.4979     2.1082
  notes_per_bar_var       3.3584    14.8163
  recurrent_bars          0.6857     0.8857
  recalled pairs      8 lit/31 tr  21 lit/23 tr

## Two conclusions, one of which REFUTES my own earlier diagnosis

1. **The literal-repeat verdict was overstated.** Bach's own bar 1 recurs LITERALLY at bar
   4 -- the identical pair Bob condemned in our piece -- plus adjacent literal repeats at
   (8,9) and (16,17). 69% of his bars recur. "A literal repeat is a hard fault" is not what
   separates this engine from 846. What separates them is PERIODICITY: Bach's 8 literal
   pairs sit at irregular distances (3,1,1,9,13,6,4,4); ours form a grid, every distance
   exactly 5 -- the period of STATIONS_SPIN. The fault is repeating on a clock, not
   repeating. Narrower and more tractable than S5.6d assumed; D4 should not be redesigned
   on the premise I gave.

2. **The bass inversion is the real gap, and `bass_change` was built to catch exactly it.**
   Bach moves harmony at 100% of barlines while moving his bass at only 47% -- the harmony
   turns over ABOVE a slower bass. We invert it: bass 74%, harmony 91%. We get motion by
   walking the bass where Bach gets it by changing what sits over a held one. With 6.9%
   chromaticism against our 0.0%, that names the lever: TONICISATION over a slower bass --
   S5.6d option 3 (`applied_dominants`/`quality`/`pivot_seams`, which device_schedule
   passes to plan_harmonic_grid and this model does not), NOT option 1 (spun_develop).

Not a distance-to-Bach score and must not become one; these are named separable measures
that say WHICH mechanism differs.

Nothing committed.
