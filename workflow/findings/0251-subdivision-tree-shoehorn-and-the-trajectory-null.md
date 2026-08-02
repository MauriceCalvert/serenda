---
id: 0251
slug: subdivision-tree-shoehorn-and-the-trajectory-null
severity: medium
disposition: wontfix
scope: src/analysis/series_null.py, src/analysis/io/note_metre.py, src/analysis/io/note_reader.py
rules: [E004, E007, E008]
blocked_by: []
---

# The BWV 847 subdivision-tree line of enquiry was shoe-horned; what survives is one null and one metre decoder

Investigated 2026-08-01/02 on branch `s/gesture-life`, against `corpus/canonical.db`
(rebuilt 2026-08-01). Opened as "why does BWV 847/1 have life with wall-to-wall
semiquavers and no rhythmic variety". Closed by operator verdict: **the reasoning is
shoe-horned to one piece.** Recorded here so the same trap is not re-entered, and
because two by-products are worth keeping.

## What was measured, and is true

BWV 847/1 bars 1-24 is a subdivision **tree**. In 47 of its 48 (bar, hand) pairs the bar
holds exactly four pitches at multiplicities **8 : 4 : 2 : 2**, sitting on periods 2, 4,
8 and 8 -- one pitch per level of binary subdivision. The slowest level is the bar-head
line, which traces an arch with three direction changes in twenty-four bars: up to an
apex at bar 5, a stepwise octave descent to bar 18, a register break, then a climb onto
a dominant pedal at bars 21-24. That much is a correct description of that piece.

## Why the line of enquiry was refused

**1. A tautology was reported as a measurement.** A multi-resolution digest was built
that asks "is a pitch held at bar rate". A figure was then built that is DEFINED as
"hold a pitch at bar rate", and its good score on that digest was presented as evidence.
It could not have scored otherwise. The measure and the target were co-designed, so the
result carried no information.

**2. The generality test failed and the hypothesis was kept anyway.** Swept over a
30-movement slice chosen by MEASURED surface uniformity (top-duration share >= 0.85,
>= 200 notes, barrable) rather than catalogue genre, median tree depth is **1.0** and
BWV 847/1 is the **only** movement reaching 3. Second is BWV 1005/4 at depth 2. High raw
periodicity elsewhere (BWV 721 at 0.915, BWV 1006/1 at 0.601) is period-1 REPETITION --
repeated notes and bariolage -- not hierarchy. Three sibling claims that failed the same
way were correctly retired; this one was not, because a build already rested on it.

**3. The only non-circular judge rejected it.** Bob, blind on the `.note`: *"not music, a
transposition schedule"*. Genuine faults, all in the demo's harmonic authoring rather
than in the cell -- parallel octaves, no leading tone anywhere in 768 notes so no cadence
was ever available, vertical stacks spelling no triad, and literal bar-pair repetition.
Every other check in the chain was the session grading its own construct.

## Three claims retracted in flight, each killed by a stronger null

- *"the registral aperture is a shaped curve"* (z about -5 on 847, median -2.9 across the
  slice) -- measured against a FULL shuffle, which a random walk also beats. Under the
  difference shuffle nothing in 847 reaches 2 sigma; the best is 2-bar width at -1.70.
- *"Bach built the intervening rate hostile so the ear locks onto the bar"* -- beat-rate
  hostility does not predict a shaped slow band (0.660 against 0.626 across the slice).
- *"premise A front-loads its novelty, so he switches at bar 25 from boredom"* -- a
  bar-order shuffle put the decay inside +/-1.2 of chance (coupon-collector arithmetic).
  Bass and shape novelty are significantly BACK-loaded (z +2.79 / +2.19). Bars 21-24 are
  a **dominant pedal**: the switch at 25 is cadentially prepared, not exhaustion-forced.

## What survives, with no Bach story attached

Our own figuration's bar-rate top line is **more jagged than a random walk with its own
step sizes**. Measured against a null built from our own notes, no corpus involved:

```
.venv\Scripts\python.exe tools\compose.py --genre wtc_prelude --home-key Cm \
    --seed 1000 --bars 40 --out <dir> --no-pdf
```

then, over the emitted `.note`, take the first note of each bar in the higher-median
stream and judge it with the salvaged modules:

```python
from analysis.io.note_reader import load_note
from analysis.series_null import diff_shuffle, full_shuffle, turns, z_against
# heads = first note of each bar in the higher-median stream
z_against(heads, statistic=turns, null=diff_shuffle)   # +2.69
z_against(heads, statistic=turns, null=full_shuffle)   # +0.46
```

`+2.69` against the difference shuffle: the line reverses direction significantly MORE
than chance. The weak null sees nothing (`+0.46`), which is itself the lesson.

**This closed finding does NOT track that defect.** If it is to be worked it needs its
own finding; it is recorded here only so the one durable result is not lost with the
thread that produced it.

## Resolution

Salvaged, with tests:

- **`src/analysis/series_null.py`** -- the difference-shuffle null. Shuffles a series'
  first differences and re-cumulates: same first value, same last value, same multiset of
  moves, only the order they are spent in destroyed. A random walk is its own null under
  it and scores ~0. This is what killed the three claims above, and it applies directly
  to the per-bar **register trajectory** that #0207/#0229/#0244/#0246 all wait on -- a
  thread that already records a route which "measured clean" and was then rejected by
  Bob. `tests/analysis/series_null_test.py` pins both halves: the walk must be rejected,
  and the WEAK null must be shown certifying it.
- **`src/analysis/io/note_metre.py` + `note_reader.py`** -- the engine writes a
  headerless `.note` (no `##` block, so no metre). The metre is recoverable exactly by
  inverting the writer's own `bar = int(onset/bar_length) + 1` out of the redundancy
  across (offset, bar, beat), and is then VERIFIED against every row, including when the
  caller supplies it explicitly. Offsets parse as `Fraction` so the bar arithmetic
  carries no float error.

Binned: the rate-band digest (`rate_bands`, `rate_digest`, `band_reduce`, `band_stats`,
`band_shape`), its CLI, the axis cell (`figuration_axis_cell`) and their tests; the
`analysis_harness.md` section and the package readme edits were reverted.

## Entry condition for reopening

Not another measurement. **An A/B audition**: the same piece, the same seed, a depth-1
figure against a depth-3 one, ranked by ear. Everything computable about this question is
downstream of a definition the session chose, so only the operator's ear can settle it.
"It ought to be measurable" is not the entry condition -- that is what produced this
finding.
