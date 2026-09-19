---
id: 494
slug: a-development-at-the-length-floor-is-a-clock
severity: medium
disposition: open
scope: planner/formal_planner
rules: [L021, D008]
blocked_by: []
---

# A development at exactly the length floor has room for no panel, so it comes out a clock

`ImitativeModel.minimum_body_bars` (2026-09-19) floors the drawn body by the bars the key journey
must hold, which is what lets a 4-bar imported subject compose at all. The floor is TIGHT by
construction: solving the arrival clamp for `total_bars` gives a development span of exactly
`min_area_bars * (arrivals + 1)`, so every arrival segment is exactly one `min_area_bars` block,
and `development_tiler` can lay out nothing but a single ground block in each.

`_resolve_body_length` then takes `max(drawn, floor)`, which PINS the body to the floor for every
seed whose draw falls under it. For a 4-bar subject over three arrivals the floor is 38 body bars
against an invention CDF that drew 35, so the pin binds.

## The repro

```
.venv\Scripts\python.exe tools\compose.py output\scarborough\scarborough4.yaml --out output\check
```

Composes, 40 bars, **0 errors**, 15 warnings. Its plan:

```
L1 Development blocks=[D.trade:6@9, D.imitate:6@15, D.trade:6@21, D.trade:6@27]
L2 Entry   bar  1 Dm statement   | L2 Entry   bar  5 Am statement   (exposition, 4 bars each)
L2 Entry   bar  9 Dm statement   | L2 Episode bars 13-14 link
L2 Entry   bar 15 Am inversion   | L2 Episode bars 19-20 link
L2 Entry   bar 21 F  statement   | L2 Episode bars 25-26 link
L2 Entry   bar 27 Dm statement   | L2 Episode bars 31-32 link
L2 Entry   bar 33 Dm peroration  | L2 Episode bars 37-38 dominant_prep
```

Four bars of subject, two bars of episode, six times over, for forty bars, with no phrase of any
other length anywhere in the piece. **That is the entry GRID fingerprints W1 deleted**
(`entry_planner_grid`: "a statement every `subject + MIN_EPISODE_BARS` bars ... a clock, and a
clock that moved the journey to suit itself"), reconstructed by arithmetic. W1 replaced it with
causes; at the floor the causes have exactly one placement each and reproduce it note for note.

## Root

Two separable things, and only the second is a defect in the floor:

1. **The tiler charges a panel a full `min_area_bars`.** A panel block holds the statement it
   departs from plus its sequence, so with a 4-bar subject every panel costs 6 bars while the
   inventions grammar's mined panel spans are 1-4 (`D.sequence.down` 3, `D.modulate` 2,
   `D.solo` 1). A 6-bar segment can hold its ground block or a panel, never both -- so the
   conditioned draw is left with walks of ground-class devices only (the accepted walk here is
   `[D.trade, D.imitate]`, on attempt 6). This is the draw's condition working as designed.
2. **`max(drawn, floor)` pins rather than redraws.** The canonical form is to draw from the
   length distribution already restricted to `[floor, inf)` -- `inverse_cdf` over the conditional
   CDF for a mined genre, `randint(max(lo, floor), hi)` for the authored range -- so the length
   still varies with the seed and some seeds get headroom above the floor. One `u` either way, so
   every piece the floor does not bind stays byte-identical.

## What needs a ruling before this is built

Redrawing alone does not guarantee panels: it hands the length to the CDF's upper tail, which may
or may not clear `floor + min_area_bars`. Reserving panel room explicitly (a floor of
`min_area_bars * (arrivals + 2)` in the development) lengthens every long-subject piece further,
and whether a 4-bar subject should compose a ~44 bar invention rather than a 40 bar one is a
musical question, not an arithmetic one. The alternative reading is that a long subject SHOULD
walk an all-ground development -- a subject that occupies four bars may not want sequence panels
between its statements at all.

So: is the uniform 6-bar clock above acceptable for a 4-bar subject, or does the development owe
a panel? The ear decides, and the answer picks between the two fixes.
