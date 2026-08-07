## 2026-08-01 (23:21) — Rate-band digest + axis cell: why BWV 847 lives

WHY BWV 847 HAS LIFE WITH NO RHYTHMIC VARIETY, AND WHAT WE LACK.

Measured on canonical.db (rebuilt 2026-08-01). BWV 847/1 is a subdivision TREE:
47 of 48 (bar, hand) pairs hold four pitches at multiplicities 8:4:2:2 on periods
2, 4, 8, 8 -- one pitch per level of binary subdivision. The slowest level IS the
melody, which is why the ear tracks the first note of each bar. Depth is what
makes rate bands exist: a depth-1 figure has no slow band inside it.

Generality REFUTED as a Bach grammar: over a 30-movement measured slice (surface
uniformity >= 0.85, not catalogue genre), median tree depth is 1.0 and 847 is the
ONLY movement reaching 3. Second is BWV 1005/4 at depth 2. High raw periodicity
in BWV 721 / BWV 1006/1 is period-1 repetition, not hierarchy.

BUILT (branch s/gesture-life, uncommitted):
* src/analysis/piece/rate_bands.py, rate_digest.py, band_reduce.py, band_stats.py,
  band_shape.py -- the multi-resolution digest. Reads a piece at note/beat/bar/
  2-bar/4-bar over six channels and judges each against a null. turns is judged
  against a DIFFERENCE shuffle (same start/end/step multiset, trajectory
  destroyed) because a plain shuffle certifies a random walk.
* src/analysis/io/note_reader.py + note_metre.py -- .note to Piece for BOTH
  dialects; the headerless engine metre is recovered by inverting the writer's own
  bar/beat formula and verified against every row.
* src/figuration/figuration_axis_cell.py -- the axis cell [free, axis, neighbour,
  axis], proven in ISOLATION with reject fixtures per the standing rule.

MEASURED (CARRIES SHAPE = band/channel pairs carrying a trajectory or a line):
  BWV 847 bars 1-24 ......... 6      bar/head SHAPED+LINE, turns_z -2.77
  BWV 847 whole ............. 4
  our wtc_prelude baseline .. 1      bar/head turns_z +2.67 (jagged), depth 1
  axis-cell isolation demo .. 4      bar/head SHAPED+LINE, turns_z -3.16, depth 3

THREE CLAIMS RETRACTED, each killed by a stronger null:
1. "the registral aperture is a shaped curve" (z about -5) -- measured against a
   FULL shuffle. Under the difference shuffle nothing in 847 reaches 2 sigma.
2. "Bach built the intervening rate hostile so the ear locks on the bar" -- beat
   hostility does not predict a shaped slow band (0.660 vs 0.626 across the slice).
3. "premise A front-loads novelty, then he switches at bar 25 from boredom" -- a
   bar-order shuffle put the decay inside +/-1.2 of chance. Bass and shape novelty
   are significantly BACK-loaded. Bars 21-24 are a dominant pedal: the switch is
   cadentially prepared, not exhaustion-forced.

A DEFECT THE FIXTURES FOUND: step_share counted held notes in the denominator only,
so a line that holds its pitches was penalised twice. A stepwise octave descent held
two bars a step scored step_z +1.94 and was REJECTED while its run_z stood at +10.21
-- the statistic was rejecting BWV 847's own construction. Now measured among
MOVING transitions.

BOB (blind, .note only): REJECT. "Not music, a transposition schedule." Genuine
faults, all in the DEMO's harmonic authoring rather than the cell: parallel octaves
at bars 2/3/19/20/24, no B natural anywhere so no leading tone and no cadence was
ever available, vertical stacks spelling no triad where the two hands' neighbours
collide, and literal bar-pair repetition at 6/7, 8/9, 10/11, 12/13, 14/15, 16/17.

CONCLUSION: depth 3 is a NECESSARY condition for a slow band, not a sufficient one
for music. Our figuration lacks it; the demo supplies it and still fails the ear.
The next step is wiring the cell into the engine's real harmonic grid (which has
leading tones, cadences and the voice-leading guards the demo has none of), not
patching the demo.

Tests: 36 passed (axis_cell_test, rate_digest_test). Not committed; awaiting approval.
