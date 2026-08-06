## 2026-08-06 (18:45) — BASELINE before S5.1b: prelude and sarabande cadences at seed 1000

Recorded BEFORE S5.1b takes the final cadence off the planner, so the comparison
afterwards is against a measurement rather than a memory. Both composed at
`--home-key C --seed 1000` on 821c5f94, immediately after close_shape.yaml was
promoted. These are the FIRST runs of either genre since the #0283 block lifted.

PRELUDE -- 29 bars, 4/4, tempo 89, journey C@1 G@11 C@24, 343 notes, 0 errors,
3 warnings. THREE cadences:

  bar 10  C  PAC  [span-end   s4  cadenza_doppia  tells=suspension-4-3]
  bar 23  G  PAC  [span-end   s4  cadenza_doppia  tells=suspension-4-3]
  bar 29  C  PAC  [final      s5  cadenza_piana   tells=suspension-4-3+cadential-trill]

SARABANDE -- 27 bars, 3/4, tempo 80, journey C@1 G@12 C@14, 154 notes, 0 errors,
0 warnings. TWO cadences:

  bar 13  G  IAC  [double-bar s4  cadenza_doppia  tells=suspension-4-3]
  bar 27  C  PAC  [final      s5  cadenza_piana   tells=suspension-4-3+cadential-trill+hemiola]

WHAT S5.1B SHOULD DO TO THIS, STATED AS A FALSIFIABLE PREDICTION

S5.1b deletes only the FINAL from cadence_planner and hands it to the close engine,
keeping the interior-arrival loop under D017. So after that edit:

* prelude bar 29 and sarabande bar 27 leave the planner's list and are re-emitted by
  the close engine at the piece's NEW last bar.
* prelude bars 10 and 23, and sarabande bar 13, must SURVIVE UNCHANGED -- same bars,
  same keys, same types. An interior cadence that moves or vanishes is a regression,
  not a consequence.
* The close drawn at seed 1000 is bars=1, lead_in=3, span_bars=5 -- the modal
  one-bar departure, which is now the 62.4% common case. So the piece totals should
  become 29+5=34 and 27+5=32, and the current 29 and 27 are BODY bars.

AN OPEN QUESTION, NOT A CLAIM

The standing ruling is "no interior cadences -- only the FINAL". prelude plans two
interior PACs here and sarabande one interior IAC. D017 does let a genre mark a
modulation with a light interior cadence, and both of prelude's sit at span ends
while sarabande's sits at the double bar, so this may be exactly the sanctioned
case. But two interior PACs in a 29-bar prelude is worth an ear before it is called
correct, and it is not something S5.1b changes either way. Flagged, not diagnosed.

NOT AUDITIONED. Neither piece has been through Bob -> Chaz. This entry records what
the machine emits, not whether it is any good.
