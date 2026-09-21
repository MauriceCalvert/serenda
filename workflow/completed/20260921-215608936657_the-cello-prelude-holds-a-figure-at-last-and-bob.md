## 2026-09-21 (21:56) — The cello prelude holds a figure at last, and Bob hears it return

#0513 is CLOSED. The cello prelude now draws ONE principal figure and holds it over stretches; the
hold length is the genre file's `figure_hold_windows:` dial (operator ruling 2026-09-21), the
coverage is the family's own 0.200 spine and is not a dial. Branch `s/f0513-figure`, built on the
WEAVE rather than on the cell grammar -- it is NOT S5 and does not supply it.

MEASURED, with `tools/probe_figure_hold.py`, which reproduces #0513's own published reading of the
old surface (0.024 in runs of one, seed 1006) and is therefore an instrument and not an opinion:
  before   5 seeds   commonest window shape 0.012-0.111 (mean 0.049)   mean run 1.00-1.16
  after   12 seeds   commonest window shape 0.024-0.232 (mean 0.151)   mean run 1.00-6.00
  Bach     1007/1009/1010          0.195 / 0.202 / 0.411               5.33 / 5.78 / 6.29
Nine of twelve pieces hold a figure; three hold none.

BOB, blind, on the very seed the finding was filed against, answers the named fault -- "Is there a
FIGURE? Yes -- and it is the best thing here", stated bars 6-9, returning near-verbatim at 25-27,
"fifteen bars apart. A listener will catch it. That is a genuine ritornello." He REFUSES the piece on
a different fault: bars 12, 31 and 33 stall on three pitches while the sixteenths grind on. That is
#0491, whose Bach rate (0.0110 repeat links against our 0.166) was already mined; it is now the top
fault on this genre and the finding carries his words.

THREE THINGS THE MEASUREMENT KILLED, all built before the one that works, all recorded in S11.5:
(1) holding the PROFILE alone reads BEST on the metric (0.208) and Bob refused it again -- "a bass is
built from metrical regularity, it cannot be built from notes that turn up when they please"; a
profile of all leaps is nearly contentless, so the measure is not the mechanism. (2) holding the seat
path EXACTLY makes consecutive windows over a pedal pitch-identical and the checker refuses a
literal_repeat. (3) holding a STRAND by its seat number halves the coverage. What works is
`solo_line_tiles.refits`' own measurement of Bach: strands held as strands, everything between within
ONE seat, his moved notes going by step 39 times in 43.

WHAT NOW BINDS IS THE REGISTER, and it is not the surface's. A stretch needs consecutive windows of
comparable register; realised window spans run p10 4 / p50 12 / p90 24 on seed 1006 -- a spread of 20
against the family's own 11-17 -- and they swing window to window. That is `solo_line_top`'s roof
plan, the same shape of fault as the inventions' `gap_q` (#0521): a joint quantity rebuilt from two
marginals. S11.6 measures it. Nothing was widened to work around it.

A GATE WAS RE-SCOPED DELIBERATELY. `solo_line_weave_test`'s two per-slot gates asserted that every
window reproduces the model's per-slot marginal -- the property #0513 measured as the defect. They
now read the FREE windows; the held ones get their own laws in `solo_line_weave_figure_test` (13
checks, five refusals). The arithmetic that forced it: the figure pins slot 0 to the bass, so at a
held share of 0.137 the pooled slot-0 top rate is 0.863 x 0.169 = 0.146 against a band of
[0.162, 0.349] -- pure dilution, with the free population inside at 0.169.
