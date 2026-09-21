---
id: 415
slug: a-returning-root-replays-its-bar-note-for-note
severity: medium
disposition: open
scope: realizer.spun_bar, realizer.spun_cell, planner.figure_register_trajectory, planner.harmonic_grammar
rules: [D019, D010]
blocked_by: []
---

# A returning root replays its bar note for note in the device-schedule prelude

Filed 2026-09-16 from the Bob checkpoint of prelude break plan step B1b (the pedal-prelude line,
`docs/Tier3_Design/prelude_break_plan.md` §5.3 B1). That line was retired the same day by the
operator's ear and reverted; the defect is the spun engine's and stays in `prelude`.

## Problem

Blind, fed only the `.note`, Bob called the same thing on three of the five `pedal_prelude` seeds:
*"the opening stands still for three bars ... bar 3 is a copy of bar 1"* (high confidence). The
pedal walk went I–x–I and bar 3 replayed bar 1. Measured on the accepted line itself, `prelude`
seeds 1–5 at master `da1806fe` (upper voice, exact onset/pitch/duration, bars at least two apart):

| piece | literal upper-voice bar repeats |
|---|---|
| `prelude` Bb/1 | (1, 5), (1, 24), (5, 24) |
| `prelude` F/2 | (1, 5) |
| `prelude` Bb/3 | (1, 7) |
| `prelude` Bb/4 | (8, 16), (11, 19) |
| `prelude` Eb/5 | (1, 19) |

Bar 1 is the most-replayed bar. The retired pedal line exposed it worst — the replay two bars in,
over an identical bass (`pedal_prelude` Bb/3 carried eight replayed pairs, bars 1/3/5/8 all alike).

## Mechanism (read from source)

- The body harmony forbids only ADJACENT identical roots (`body_max_root_run: 1`, operator ruling
  2026-08-16, whose stated reason is exactly this: "a repeated root renders as a literally identical
  bar"). A root that RETURNS after one or more bars is legal, and the spun figure re-seats to the
  chord root with its rotation reset each bar, so the returning bar is the earlier bar again.
- A develop rosalia does not prevent it: `spun_rosalia` steps statements WITHIN a bar and
  `spun_bar` re-opens each bar on the same chord tone the state rotation uses, so a one-statement
  cell on a returning chord repeats even while "ascending".

## What the corpus says

In the five tonic-pedal openings of the motion slice (BWV 846, 860, 861, 872, 865) the bar-level
chord returns in three (861, 872, 865) and no bar is replayed: 846 steps the figure up, 865 rises a
third over a repeated iv, 860 and 861 fall (861 an octave), 872 varies by neighbour motion and its
inner voice. Bach's answer to a returning chord is a figure that travels across bars; the spun engine
has no cross-bar figure motion to reach for. Forbidding every return instead (distinct roots) cannot
fill a span longer than the admissible chord set.

## What a fix must address

A bar-identity rule the body obeys — no two bars sound the same notes unless a repeat is planned —
enforced where the notes are chosen (the per-bar seat / register trajectory, or the develop schedule
across bars), not a checker repair. The operator's 2026-08-16 ruling chose "make the harmony move"
over "re-voice a held chord in the figure"; harmony alone cannot guarantee it on a returning root, so
which mechanism is his call. `prelude` byte-identity will not survive a fix; re-delivery to his ear
(against `d:\downloads\serenda\preludes2`, which he rated "quite good") is the gate.

## Repro

```
compose.cmd --genre prelude --seed 1 --seed 5 --out output\f0415
```

Upper voice of `prelude_Bb_1`: bars 1, 5 and 24 identical in onset, pitch and duration; of
`prelude_Eb_5`: bars 1 and 19.

## Operator ruling 2026-09-21

**MAKE THE FIGURE TRAVEL.** On a chord that comes back, the figure moves ON across bars instead of
resetting to where it began -- which is what Bach does in all five of his tonic-pedal openings.

A bare ban on repeating an earlier bar is REFUSED: it only scrambles the offending bar, and
scrambling is not the same as going somewhere. Leaving it is also refused -- the operator approved
the five preludes of 2026-09-19 WITH these repeats in them, but Bob's "the opening stands still"
stays true of everything else this engine writes, and the approval was of those pieces, not of the
mechanism.

Consequence, accepted: every prelude re-renders and comes back to his ear. Deliver B alone, never
an A/B.

Repro for the session: `prelude_Bb_1` bars 1, 5 and 24 are identical in onset, pitch and duration;
`prelude_Eb_5` bars 1 and 19.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.
