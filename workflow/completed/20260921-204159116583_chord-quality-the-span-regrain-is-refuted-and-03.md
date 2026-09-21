## 2026-09-21 (20:41) — Chord quality: the span regrain is refuted, and #0384's route draws 10 sevenths in 768 slots

Drain session on s/f0404-quality, tip 09da4ab8. Two findings, no engine change: nothing under
src/ or data/ is touched, so every composed piece is byte-identical to the merge-base.

#0404 LEFT OPEN, root relocated. The 2026-09-21 ruling sent it to code -- condition the mined
chord-quality table on chord length, because "his are brief passing ones while ours last a whole
bar". Measured first over the 96-movement `preludes` slice, 9791 tHarmony spans
(tools/probe_chord_span_quality.py):

  the seventh-quality SHARE by whole-note span band is 1205/2603 0.463, 3243/5083 0.638,
  831/1335 0.622, 218/358 0.609, 152/245 0.620, 106/167 0.635. FLAT. The premise is false as a
  statement about the rate, and the ruled fix inverts: a 3/4 prelude bar would go from 0 drawn
  sevenths today to 0.609.

  What IS length-dependent is PLACEMENT. The seventh sounds AT THE SPAN'S ONSET 0.516, 0.442,
  0.344, 0.225, 0.250, 0.160 down the same bands, while in those same spans the root holds
  0.64-0.82 and the triad third 0.61-0.67. Only the seventh falls. Bach's bar-long seventh chord
  does not state its seventh on the downbeat: 38/152 at a bar, 17/106 beyond one. That is Bob's
  sentence ("a plain tonic triad never falls on a strong beat") with a number on it.

And the sevenths Bob heard were never drawn. On master, toccata_prelude C and G seeds 1-3
(tools/probe_prelude_downbeat_seventh.py): 24 of 162 slots draw a seventh and FOUR OF SIX SEEDS
DRAW ZERO -- in 3/4, 3/8 and 6/8 every slot is at or under MIN_SEVENTH_SPAN. Meanwhile 98 of 162
slots sound a seventh above the slot root in the upper voice and 140 of 162 OPEN ON THE THIRD.
C/2 draws 0 and sounds 20. Root: realizer/spun_cell.py:80 -- the upper figure's rotation base IS
the third, so a broken chord built up from it over a root bass spells 3-5-7 whatever was planned.
G/3's blind read said exactly that. #0404's scope moves to realizer.spun_cell; it stays open.

#0384 CLOSED superseded. With the opt-in forced on over invention C/Am, duetto Am and sinfonia Am:
10 drawn sevenths in 768 slots (0.013), all ten in the sinfonia, and 87 of 768 slots (0.113)
changing at all -- every one a triad swapped for another triad. Every invention and duetto slot is
a half note or shorter, so the 3/4 span gate vetoes the seventh before the draw. Bach at those
lengths: 5279/9021 (0.585). Extending a route that draws 1.3% to five more grid builders is not
the work; the span gate is, and #0404 owns it.

NOT DONE, deliberately. MIN_SEVENTH_SPAN (3/4) is a real defect -- an authored cliff with no corpus
support that makes the quality drawn depend on the METRE, contradicting the 2026-08-24 ruling
quoted in draw_quality's own docstring (rebarring 4/4 -> 3/4 takes a prelude from 12/31 drawn
sevenths to 0/25). Its only live consumer is the prelude family, where removing it ADDS sevenths --
more of exactly what three blind reads refused -- so it is ear-gated behind the figure work, not
ahead of it.
