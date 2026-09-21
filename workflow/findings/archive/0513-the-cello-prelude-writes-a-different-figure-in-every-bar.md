---
id: 513
slug: the-cello-prelude-writes-a-different-figure-in-every-bar
severity: high
disposition: implemented
scope: composition_model.solo_line_cell_grammar / solo_line_cell_chain / solo_line_cell_realise -- the whole cell draw for the `cello_prelude` genre; `data/grammars/cello_prelude/line_cells.yaml` and its four siblings; cello_prelude_rules_layer.md build item S5
rules: []
blocked_by: []
---

# Every bar of a composed cello prelude has a different contour; Bach repeats one in up to 60% of his

## Problem

Blind Bob, on an error-clean 42-bar `cello_prelude` (seed 1006, 0 errors, 0 warnings, 10 pitch
classes), refused it and named one fault above all the others:

> **There is no figure.** Bars 1-41 never restate a shape. The consequence is that the only pattern
> the ear can find is the stasis [...] and the piece has no memory, no argument, and no reason to be
> forty-one bars long rather than ten or a hundred.
>
> Nothing in the piece is memorable, and I mean that literally: no shape is ever heard twice. Bar 1
> does not set up a figure, bar 2 does not answer it.

He is right, and the measurement is categorical rather than a matter of degree. Taking each bar's
sequence of interval SIGNS (`+` up, `-` down, `=` repeat) as its contour:

| | bars | notes/bar (mode) | distinct contours | most common contour's share of bars |
|---|---|---|---|---|
| **ours, seed 1006** | 42 | 16 | **42 / 42** | **0.024** (1 bar) |
| **ours, seed 1001** | 88 | 12 | **87 / 88** | 0.023 (2 bars) |
| BACH BWV 1007 | 42 | 16 | 28 / 42 | **0.238** (10 bars) |
| BACH BWV 1009 | 88 | 12 | 37 / 88 | **0.182** (16 bars) |
| BACH BWV 1010 | 91 | 8 | 25 / 91 | **0.604** (55 bars) |

**The first two rows are matched to the third and fourth on both bar count and notes per bar**, so
the comparison is not an artefact of contour length: at 42 bars of 16 notes Bach reuses his commonest
contour ten times and we reuse ours never; at 88 bars of 12 notes he reuses his sixteen times and we
reuse ours twice. BWV 1010 writes the SAME seven-note contour in **55 of its 91 bars**.

## Repro

```bash
.venv/Scripts/python.exe tools/compose.py --genre cello_prelude --home-key C --seed 1006 --out output/f0513
```

Then, over the `.note`, group by `bar`, take `tuple(sign(b - a))` over consecutive `midi` values, and
count distinct rows: 42 of 42. Against `canonical.db` movement 368 (BWV 1007) the same reduction
gives 28 of 42 with the commonest appearing 10 times.

## The measure matters, and the OBVIOUS one does not separate us from Bach

Repeating the reduction on **exact semitone intervals** rather than on signs:

| distinct EXACT interval rows | ours 1006 | ours 1001 | BWV 1007 | BWV 1009 | BWV 1010 |
|---|---|---|---|---|---|
| of the bars | **42 / 42** | 88 / 88 | 40 / 42 | 78 / 88 | 65 / 91 |
| commonest appears | 1x | 1x | 2x | 5x | 6x |

**Bach barely repeats a bar exactly either.** By that measure he is 40 of 42 where we are 42 of 42,
which is no separation at all. The whole difference lives in the SIGN contour -- 28 of 42 against our
42 of 42.

So the finding is sharper than "he repeats a bar and we do not":

> **A figure is a CONTOUR that persists while its intervals change.** Bach holds the shape -- which
> way each semiquaver goes -- and lets the chord re-voice the sizes underneath it. We hold neither.

That is also exactly what Bob asked for without having the numbers: *"fix a single semiquaver shape
[...] and hold that shape constant for the whole piece, re-voicing it bar by bar to the changing
harmony, so that what the listener hears changing is the chord and the register, never the pattern."*

A future session must not measure this on exact intervals and conclude there is no case.

## The same thing at the GENERATOR's own unit, which is the actionable number

A `Shape` in this engine is already a contour -- "the ONSETS of a cell [...] and the PROFILE TOKEN of
each interior interval: the sign times (0 repeat, 1 step of at most two semitones, 2 leap)"
(`solo_line_shape.py`). So the question can be asked in the generator's own alphabet, over the
piece's own FIGURE WINDOW, against a Bach prelude matched on both bar count and notes per bar:

| | window | windows | distinct SHAPES | commonest shape's share |
|---|---|---|---|---|
| ours, seed 1006 | 8 notes (half bar) | 82 | **80** | **0.024** |
| BWV 1007 | 8 notes (half bar) | 80 | **38** | **0.200** |
| ours, seed 1001 | 4 notes (beat) | 262 | **90** | **0.061** |
| BWV 1009 | 4 notes (beat) | 256 | **34** | **0.203** |

> **Bach's commonest window shape covers ONE WINDOW IN FIVE -- 0.200 in BWV 1007 and 0.203 in
> BWV 1009, two preludes, two metres, two window grains, the same number. Ours covers one in forty
> and one in sixteen.** And where he uses 34-38 distinct shapes we use 80-90 over the same count of
> windows.

That is the target, and it is a spine rather than a band.

### The grain must be the piece's OWN figure window -- a fixed count destroys the result

Measured instead over an arbitrary 4-note window for every prelude, the separation collapses and in
one place inverts:

| | BWV 1007 | BWV 1008 | BWV 1009 | BWV 1010 | BWV 1011 | BWV 1012 | ours 1006 | ours 1001 |
|---|---|---|---|---|---|---|---|---|
| distinct shapes | 42 | 39 | 35 | 31 | 70 | 64 | 66 | 90 |
| commonest's share | 0.236 | **0.093** | 0.202 | 0.298 | 0.076 | 0.059 | **0.134** | 0.061 |

On that reading our seed 1006 (0.134) is MORE repetitive than BWV 1008 (0.093), which is nonsense --
a four-note window cuts BWV 1007's eight-note figure in half and 1008's 3/4 bar across its beats.
The two rows of the first table are grain-matched AND length-matched; this one is neither, and is
recorded so that a later session does not reach for a fixed window and conclude there is no case.

## Suspected root

**The cell grammar is a per-position MARGINAL and every window draws from it independently.**
`line_cells.yaml` is, by its own loader's docstring, *"per (phase type, bar position), how often the
FAMILY wrote each shape there"*. A piece that draws a fresh shape at every window in proportion to
that histogram reproduces the family's average bar and destroys the one thing that made each source a
piece: that Bach picked a figure and held it.

This is the **same fault class as `bars_per_phase`**, which R10's S9 was given to fix -- a band over a
bimodal quantity had the generator drawing from a void, and the answer was *"the genre has N coherent
form-archetypes, draw one and realise it"* (operator, 2026-09-20). One level down, the same thing is
true of the figure: six preludes are six decisions, and a marginal over their bars is not one of them.

It also bears directly on **S5** (*restore the pooled surface*), whose stated synthesis (S21.9) is to
keep the cell as the generator and make the strands weights on it. That synthesis is about the
strands. It does not address this, because a weighted chain over an unheld figure still writes a
different figure in every bar.

## Where the principal shape SITS, which settles how to build the fix

Knowing the share is 0.200 is not enough to build to: a per-window coin flip at p = 0.2 would also
produce 0.200. So where do the principal shape's windows actually fall?

| | window | principal shape's windows | its runs of CONSECUTIVE windows | mean run |
|---|---|---|---|---|
| BWV 1007 | 8 notes (half bar) | 16 / 82 (0.195) | **8, 6, 2** -- windows 0-7 are bars 1-4 | 5.33 |
| BWV 1009 | 4 notes (beat) | 52 / 258 (0.202) | **23, 6, 5, 5, 5, 2, 2, 2, 2** | 5.78 |
| BWV 1010 | 8 notes (whole bar) | 44 / 107 (0.411) | **22, 8, 6, 4, 2, 1** | 6.29 |

> **The principal shape is never scattered. It runs in STRETCHES -- mean 5.3 to 6.3 windows in all
> three, longest 8, 23 and 22. BWV 1007 holds it over its first four bars unbroken.**

**One correction, because this was first published wrongly.** Read at a four-note window BWV 1010
looks like a different pattern entirely -- sixty-two runs of ONE, alternating windows 1, 3, 5, 7 --
and that was recorded here as a second, slot-filling kind. It is an artefact of the window: 1010
writes eight notes to a bar, so its figure window IS the bar, and a four-note read cuts its figure in
half and makes the halves look like an alternation. At its own grain it clusters like the other two.
**There is one pattern, not two.**

**This refutes the obvious fix.** Boosting one shape's weight so it wins one window in five, or
flipping a p = 0.2 coin per window, reproduces the share and none of the music: it scatters the
figure where Bach holds it. A mean run of 5.3-5.8 windows is roughly half a phase.

So the requirement is Bob's sentence, and the corpus agrees with him:

> hold that shape constant [...] re-voicing it bar by bar to the changing harmony, so that what the
> listener hears changing is the chord and the register, never the pattern

## The design this points at, for whoever takes it

1. A piece draws a PRINCIPAL SHAPE, not a per-window sample -- the archetype ruling one level down.
2. It is held over a STRETCH of windows -- mean 5.3 to 6.3 in all three preludes, longest 8, 23 and
   22, and BWV 1007's first stretch is its opening four bars entire. There is ONE pattern, so
   nothing has to decide between two.
3. Between stretches the existing grammar draws as it does now. Nothing needs restricting, so no
   window becomes unfillable -- which is the failure mode S19.6 hit and must not be re-invited.
4. The gate is this finding's own table: the commonest window shape's share, at the piece's own
   figure window, must land near 0.200 with runs of about five, not 0.024 with runs of one.

## What else it touches

Bob's other complaints follow from it mechanically and should NOT be chased separately:

- the oscillating bars (5, 12, 20-22, 31-33 -- *"three bars of nothing"*) are what a free per-window
  draw is allowed to produce; a held figure cannot rock on two notes;
- *"no reason to be forty-one bars long rather than ten"* is the absence of restatement, not a length
  fault;
- the repeated notes (bars 11, 22 -- four in a row) are the same freedom.

## One of Bob's observations was checked against the corpus and does NOT survive

He also reports, at high confidence on the geometry, that **bars 15 and 38-41 are unplayable** on a
bowed instrument -- A2 at bar 40 beat 4 and D2/E2 in bar 15 alternating with C5/D4/E4 in adjacent
semiquavers, *"the hand cannot be in two positions at once"*. This looked like the ear-check the
`max_leap` excision (operator ruling 2026-08-31, *"max_leap was a mistake. excise it"*) explicitly
left owed, so it was measured before being filed. **Bach writes the same geometry.**

| adjacent semitone interval | ours, seed 1006 (n=658) | BWV 1007 (660) | BWV 1009 (1032) | BWV 1010 (859) | BWV 1012 (1426) |
|---|---|---|---|---|---|
| largest | **29** | 22 | 26 | **27** | 19 |
| share over an octave | 0.105 | 0.026 | 0.046 | 0.077 | 0.009 |
| share over a twelfth | 0.029 | 0.002 | 0.005 | **0.034** | 0.000 |

Our over-a-twelfth rate sits INSIDE the family's range and below BWV 1010's; our maximum exceeds
Bach's worst by two semitones. **So the leaps are not a playability fault and chasing them would be
whack-a-mole.** What Bob is most likely reacting to is where ours fall -- clustered at the climax,
which he separately says *"is simply abandoned"* -- and not how far they go. Recorded here so the
next reader does not re-open it, and so the `max_leap` excision's owed ear-check reads: asked,
answered, no case to reinstate a physical ceiling on this evidence.

## Operator ruling 2026-09-21

**BUILD THE STRETCH VERSION, AND LEAVE THE HOLD LENGTH AS A DIAL.**

One figure is drawn per piece and HELD for several bars at a stretch, with free writing between
stretches -- which is what all three measured Bach preludes do (his commonest window shape covers
about one window in five and runs in stretches of mean 5.3-6.3 windows; 1007's first stretch is its
opening four bars entire). Ours covers 0.024 and runs in stretches of ONE.

How long the figure is held is a DIAL the operator can lengthen after hearing it, not a constant
baked in from the corpus. That costs one extra ear round and is worth it: if the piece still sounds
forgetful, the lever exists.

REFUSED, so it is not re-proposed: one shape held for the WHOLE piece. It is literally what Bob
asked for, but it risks a monotone forty-bar piece AND the grammar can reach bars it cannot fill
with the one shape -- a starvation failure this project has already hit.

Already recorded in this finding and still binding -- three things the measurement killed, do not
re-propose: (a) a fixed-size window (the grain must be the piece's own, or the result inverts);
(b) exact intervals as the measure (Bach is 40/42 distinct too -- the difference is the CONTOUR);
(c) boosting one shape to win one window in five (reproduces the share and scatters what he holds).

This is the blocker on the live cello session. Note its own text: S5 is NECESSARY AND NOT
SUFFICIENT without this half.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Resolution

**Implemented 2026-09-21, on the WEAVE rather than on the cell grammar. It did not need S5 and does
not supply it.** The design above was taken as ruled: one principal figure per piece, held over
stretches, the hold length a dial. `src/composition_model/solo_line_weave_figure.py` owns it with
`solo_line_weave_seats.py` as its M007 companion; the dial is the genre file's
`figure_hold_windows:`, defaulted to 6 (the family's own mean run). The COVERAGE is not a dial --
the spine 0.200 spaces the stretches, so a longer hold means fewer of them and the family's share
holds at any setting.

**Bob, blind, on seed 1006 -- the very piece this finding was filed against -- answers the named
fault.** Asked whether there is a figure:

> **Yes** -- and it is the best thing here. [...] **Stated**: bar 6 beat 3, running through bars 7, 8
> and the first half of 9. A low-note/high-pedal alternation [...] **Returns**: bar 25, near-verbatim,
> with the *same* G2 in the *same* four slots and the same eight-note pattern twice over [...]
> Fifteen bars apart. A listener will catch it. That is a genuine ritornello, and the piece is
> entitled to it.

He still refuses the piece, and the refusal is **fault-scoped to something else**: *"The line stops
moving while the note-stream doesn't -- bars 12, 31 and 33"*, three pitches to a bar while the
sixteenths grind on. That is **#0491** -- our repeat-link rate 0.166 against Bach's 0.0110 -- in the
FREE windows, which this change deliberately leaves drawing as they did. It is now the top fault on
this genre and it has its own finding, already carrying the mined rate.

### The numbers, against this finding's own gate

Measured with `tools/probe_figure_hold.py`, which reproduces this finding's published reading of the
surface before the change (0.024 in runs of one on seed 1006) -- which is what makes it an instrument
rather than an opinion.

| | pieces | commonest shape's share | mean run | longest | distinct shapes |
|---|---|---|---|---|---|
| before | 5 seeds | 0.012 - 0.111 (mean 0.049) | 1.00 - 1.16 | 1 - 3 | 78 - 90 |
| **after** | 12 seeds | **0.024 - 0.232 (mean 0.151)** | **1.00 - 6.00** | **1 - 7** | 61 - 80 |
| Bach | 1007 / 1009 / 1010 | 0.195 / 0.202 / 0.411 | 5.33 / 5.78 / 6.29 | 8 / 23 / 22 | 34 - 38 |

Nine of the twelve hold a figure. **Three hold none at all**, and the cause is measured and is NOT
the surface's: a held window seats its interior within one seat of the figure's, so a stretch needs
`hold` consecutive windows of comparable register, and this Form's roof plan swings wider than the
family's own 11-17 semitone strand gap (`surface.yaml` `gap_spread_semitones`) -- realised window
spans run p10 4 / p50 12 / p90 24 on seed 1006, a spread of 20, swinging window to window. That is
`solo_line_top`'s, the same shape of fault as the inventions' `gap_q` (#0521): a joint quantity
rebuilt from two marginals. `cello_prelude_rules_layer.md` S11.6 carries it.

### Three readings of "hold the figure" were built and measured; two are DEAD

Recorded so they are not re-proposed, beside the three this finding already killed.

1. **Hold the PROFILE alone**, each held window redrawing its leap sizes inside it. It reads BEST on
   this finding's own metric -- 0.208 mean share -- and blind Bob refused it on the same fault:
   *"bar 1 does not even hold its own anchor -- its low C falls at sixteenths 1, 6, 11, 16 [...] and
   bars 2 and 3 do not keep it. A bass is built from metrical regularity."* **A profile of all leaps
   is nearly contentless**; the metric rises and nothing is heard. The measure is not the mechanism.
2. **Hold the SEAT PATH exactly.** Over a pedal the seats do not move, so consecutive held windows
   are pitch-identical and the checker refuses the piece as a `literal_repeat` -- correctly, since
   Bach is 40 of 42 bars distinct on exact intervals.
3. **Hold the seat path within ONE seat, the strands held as STRANDS** -- floor at the floor, roof at
   the ceiling, everything between within one seat of the figure's own. This is
   `solo_line_tiles.refits`' own measurement of Bach's re-voicing (moved notes go by step, 39 of 43;
   the bass, when it holds, holds), and it is what is built. Holding a strand by its SEAT NUMBER
   instead halves the coverage: a figure whose top slot is seat 9 can only be stated nine seats up.

And one that reads as a detail and is not: the figure is drawn over the piece's MEDIAN window, not
its opening one. Over the opening window -- the musically obvious choice -- **four pieces in twelve
held no figure anywhere and coverage fell to 0.108**; over the median it is three in twelve and
0.151. One window's width is an accident of the roof plan.

### A gate was re-scoped deliberately

`tests/solo_line_weave_test.py`'s two per-slot gates asserted that the realised surface reproduces
the model's per-slot bass/top shares and chord-tone rate over EVERY window -- which is precisely the
property this finding measured as the defect. They now read the FREE windows, the ones still drawn
from that table; `draw_weave` returns a `WovenSurface` carrying the hold mask so the gate and the
trace can both see the stretches. The arithmetic that made it necessary, measured on BWV 1007 in C
over 40 draws: the figure pins its slot 0 to the bass, so a held window's slot 0 can never be the
window's highest note, and at a held share of 0.137 the pooled slot-0 top rate is
0.863 x 0.169 = 0.146 against a band of [0.162, 0.349] -- pure dilution, 1.6 points, with the free
population at 0.169 and inside. What the held windows must do instead is asserted slot by slot in
`tests/solo_line_weave_figure_test.py` (13 checks, five refusals).

`tests/solo_line_line_test.py` was re-checked and is **unchanged at 11 failures**: it gates the CELL
path, which this change does not touch and which still does not compose. #0492 stands as written.
