---
id: 385
slug: prelude-length-window-is-provisional
severity: low
disposition: open
scope: planner.journey_planner
rules: [D018]
blocked_by: []
---

## Problem

The prelude's harmonic journey takes its length budget from an authored window, not the corpus.
`src/planner/journey_planner.py:30-33` sets `_TOTAL_BARS_MIN = 16` and `_TOTAL_BARS_MAX = 32`, and
marks both PROVISIONAL (T3): "replace with a mined prelude-length distribution -- the mine has size
stats but not a per-piece bar-count population yet (S6)". The module docstring says the same at
`:16-17`.

The journey does not set the piece's length either (`:8-10`). The spine rescales the journey's phase
boundaries onto `piece_total_bars`, which is decided elsewhere. `harmonic_journey_spine.md:3-9`
records two parts as not landed:

- S4 wiring item 3, where the journey's phase spans set `total_bars`;
- the device-tiling / phase alignment named at the end of §4.

A length taken from a fixed uniform window is a musical decision from fixed numbers (D018).

## Order

1. **The S6 mine.** Build a per-movement bar-count population for the prelude slice. Read
   `data/mined` first and the corpus DB only as fallback.
2. **S4 wiring item 3.** The journey draws its length from that population, and the draw sets
   `total_bars`.
3. **The device-tiling / phase alignment** waits for item 3: it cannot align to a length the
   journey does not own.

## Repro

```
git grep -n "_TOTAL_BARS_M" -- src/planner/journey_planner.py
```

## Why its own session

It is a corpus mine followed by a planner wiring change that moves every prelude's length. It needs
its own prediction, a distribution test (D018's falsifiable half) and an ear check. The survey
close-out that surfaced it only filed it.
