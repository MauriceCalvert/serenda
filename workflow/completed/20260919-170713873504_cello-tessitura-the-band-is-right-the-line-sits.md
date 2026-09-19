## 2026-09-19 (17:07) — Cello tessitura: the band is right, the line sits low in it -- and the obvious fix is refuted

The operator's *"1002 the tessitura leans heavily to the bottom"*. `register.yaml` says Bach's median
pitch is 53 or 54 in every one of the six preludes, in every key, and nothing reads it. This measures
WHICH LAYER the drift is in. Design: cello_prelude.md S15. No engine change survived.

**The band is right; the line sits LOW INSIDE it.** The scale-free quantity is the bar median's height
in its own bar, (median - lo) / (hi - lo), which separates "the band is seated low" from "the line sits
low inside its band". Bach: 0.653 (1007), 0.562 (1008), 0.600 (1009), 0.571 (1010), 0.707 (1011 intro),
0.500 (1012). Ours: 0.525 (1002), 0.500 (1000), 0.500 (1003), 0.444 (1001), 0.433 (1013), 0.430 (1007).
**Every Bach prelude sits at 0.500 or above; every piece of ours at 0.525 or below.** Our bar lo and hi
are within a semitone or two of his and the span is his, so it is neither the bass band nor the gap band.

**The `opening` table counts DEGREES and is spent per POSITION.** `_opening` prices a cell's first note
as `tables.opening[(position + root_offset) % 7]`; positions run from the bar's ANCHOR to its roof, so a
ten-seat band sounds the low degrees twice (0 and 7 are both the root, 2 and 9 both the third) and each
seat is given the degree's whole share. The weights sum to 1.349 instead of 1. Measured on seed 1002's
168 cells, degree 0 realises 0.363 against the family's 0.271, degree 2 0.226 against 0.311, degree 4
0.226 against 0.164. It is also exactly what the two red opening-table checks report from the free
population's side: a cell that does not sound the anchor opens on the root 0.232 (1007) and 0.183 (1009)
against the family's [0.236, 0.309], because in a ten-seat band the excluded cell has one root seat at
0.271 while the second and third degrees have two each, so 0.271/1.349 = 0.201.

**The identical mistake was found and fixed one layer up.** `solo_line_top._offer`: "The member's weight
is spread over the pitches that sound it, never given to each of them... Measured that way the roof was a
non-chord tone 0.486 of the time against this model's own 0.195."

**The obvious repair is REFUTED by its own measurement.** Built the spread, predicted the free root share
would rise to ~0.271 and the tessitura would barely move, composed once. The middle degrees landed on the
family (degree 4 0.226 to 0.167 against 0.164; degree 5 0.012 to 0.060 against 0.047), but the quantity
the checks measure went the WRONG WAY -- the free population's root share fell 0.169 to 0.103 -- and
degree 0 did not move at all. Reverted.

Why: the spread as written violates the law it was copied from. `solo_line_top` spreads over the LIVE
pitches and keeps the whole share when some are dead; for a floor-excluded cell position 0 IS dead, so
half the root's share was spread onto a seat that cell can never use and was lost -- which is why exactly
the excluded population got worse. And degree 0 did not move because the table does not decide it: 83% of
the cells that sound the anchor open ON it, and those are the clock's PIN, not a draw.

So the repair must happen where LIVENESS is known, and `_opening` sits inside `shape_rows`, whose
lru_cache key is `(shape, height, root_offset)` and carries no floor or pin. **Moving the spread means
moving the cache boundary** -- and that cache is what makes 200 draws of a piece affordable. That trade
is the design question and it is not a one-line change.

**The largest single downward pull is the PEDAL PIN, and it is his own device.** 39.3% of seed 1002's
cells open at position 0, the bar's lowest note, and about 62 of those 66 are the pin. 1002 has 24 pedal
bars of 42, the pedal clock carries every window and pins every one open, so 48 cells of 168 -- 29% of
the piece -- are required to start on the bar's lowest note. That is what he approved by ear at S14.4 and
it is what holds the tessitura down. Either the pin stays and the cells above it must climb further, or
the pin is drawn rather than exact over a pedal. His ruling, not a number to move.

TARGET for whoever builds it: the bar median belongs at 0.56 of its band at the family median, never
below 0.50, and Bach shapes it as an arc -- `register.yaml` `arc.quarters` (1007: 55.0 / 52.0 / 54 / 57)
and `bar_median_trend` +0.87 semitones per 10 bars. Nothing reads either.
