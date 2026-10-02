## 2026-10-02 (04:28) — M1w.3 -- the compound leap: the peer's move beyond an octave priced above sits

M1w.3 -- the compound leap. A new tier, `compound`: the peer's move beyond an octave, charged in moves, closes and span entries (`spun_line_tiers.leap_cost`). It ranks under `class` and over `sits` and `repeat`. Bob named B_006's 20-semitone leap into its cadence (bars 29-30). Under M1w.2 the close already read the cadence's first notes, but the cadence seats its bass at D4, above the span's figure clearance. `tier` priced the leap as a sixth and below a repeated note, so the line still fell to F#2 and leapt up. Now bar 29 ends F#3 -> D4.

Q1 vs M1w.2 (D:\q1\m1w2_after -> D:\q1\m1w3_after, all sets):
- 35 files and 228 of 129,729 note events moved, all spun preludes, arches and B_006.
- R38: 0 introduced, 0 cured.
- E010: only the inherited, unmoved duetto_G_1000.
- Hand-over census: 0 introduced, 3 removed.

Prediction (written before the run): B_006 b29 ends near C#4 instead of F#2; only spans with a compound peer leap move; R38 introduced 0. Outcome: B_006 ends on F#3, not C#4. C#4 fails the figure clearance, which ranks above every melodic tier. The rest held.

Bob, blind before/after excerpts:
- B_006 b26-31: AFTER better. The 20-semitone lurch into the cadence is gone; the repeated F#3 reads as an idiomatic dominant pedal. Neither version NOT FIT.
- prelude_Bb_3 b8-13: AFTER better and fit. BEFORE NOT FIT (a two-octave leap C4 -> C6, b10-11).

Tests: spun_line_tiers_test gains the compound-leap check. Targeted spun_line*/spun_lines tests pass.
