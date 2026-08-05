## 2026-08-05 (14:21) — Terminal liquidation EAR-APPROVED; the climax gets a closing bound; R015 measured against Bach

Operator ear on the diminution wave at C/1000 b25-26: "i get the idea but it's too rushed,
it needs to slow down into the cadence." The mine agrees on both counts and I had it wrong
twice over.

THE CLIMAX HAD A CLOSING BOUND I NEVER APPLIED. Across the dossier's grounded instances the
climax ENDS by 0.750 of the span at the latest (1357 b24/32), then 0.727, 0.696, 0.615,
0.516, 0.478, 0.471 -- and it says so in words: "maximum imitative compression at the tonal
far point, not at the exposition or the close". My wave sat at 0.857-0.929, inside the
liquidation zone, whose earliest measured start is 0.778 and whose median is ~0.91.
CLIMAX_LATEST_END = 0.75 now declines it there.

AND WHAT BELONGS THERE IS A DENSITY COLLAPSE, universal 15/15: "CLOSE with a written-out
ritard of 1-3 bars: density collapses 2-5x to the piece minimum, register drops to the piece
floor". The dossier names my exact error -- the mined signature is "the faster-but-THINNER
pairing at the close ... a contract our terminal bars should honour rather than the intuitive
fast-and-dense". My wave was faster AND denser (14 -> 19 notes). That is the rush the ear
heard. augment_cell on the last block before the cadence is the thinner half: the same figure
at twice the note length, so half as many notes fill the bar. It is a DENSITY ritard, not a
slower prevailing currency, which is what the dossier insists on.

MEASURED: C/1000 b25-26 go 14 -> 10 notes (against 19 with the wave), 476 -> 458 total. Fires
in C/1000, Am/1001 (606 -> 578), D/1003; correctly DECLINES in G/1002, whose last block is the
19-bar ground device -- collapsing that would restate the prevailing density, not close with
it. LIQUIDATION_MAX_BARS = 4 is what declines it.

EAR VERDICT: approved. "invention_schedule_C_1000_LIQUIDATION_slow_close is better."

THE ONE WARNING, AND WHY IT STAYS. Augmentation lengthens notes past R015's 1/8 vertical
gate, so figure notes that were exempt as fast passing 16ths now get checked, exposing a
strong-beat compound fourth (C/1000 b25, G4 over D3). 1 warning, 0 errors, in 2 of the 3
pieces where the liquidation fires. A cheap read of the offset-free decorated files suggested
R015 was over-applying to COMPOUND FOURTHS specifically, which would have justified a
carve-out. Redone properly -- R015's own predicates imported and run over all 15 Inventions
from canonical.db with true onsets -- that hypothesis is REFUTED:

  bare IOI:         1051 verticals, 35 flagged (3.33%), ic5 15 of them, 11 compound
  sounding length:   940 verticals, 17 flagged (1.81%), ic5  5 of them,  4 compound

(The bare IOI inflates any note followed by a rest past the 1/8 gate, so the truth is between
the rows; I caught that flaw in my own first pass.) Both rows say the same two things: R015
DOES flag real Bach, 1-2 per piece -- it is not a rule real counterpoint satisfies -- and the
fourth is NOT the cause. Excluding compound fourths moves 35->24 or 17->13; excluding ALL
fourths still leaves 20 or 12 standing. On the corrected row the largest class is the TRITONE
(7 of 17). So no carve-out: cutting one would be whack-a-mole with a checker instead of a
knob, and the liquidation's single warning sits inside the rate at which R015 flags Bach
himself. Left standing and documented.

The generator-side gap is real on its own merits -- five sites decide a strong-beat vertical
differently, none has a floor, _consonance_rank discards the sign so it cannot be bass-aware,
and consonance is judged at the attack instant while D013 is sustain-aware -- but it is NOT
what this warning demands and must not be justified by it.

Tests at the gate: 84 passed, 2 failed -- the deliberately red prelude_arch spin test, and
cell_transforms' check_diminish_refuses_sub_grid, red since ef95fa76 (2026-08-03) reinstated
the demisemiquaver into VALID_DURATIONS, which is what can_diminish delegates to. Confirmed
independent of this diff. Both recorded in campaign 8.
