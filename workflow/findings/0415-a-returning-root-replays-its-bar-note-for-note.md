---
id: 415
slug: a-returning-root-replays-its-bar-note-for-note
severity: medium
disposition: open
scope: realizer.spun_bar, realizer.spun_cell, planner.figure_register_trajectory, planner.harmonic_grammar
rules: [D019, D010]
blocked_by: []
---

# A returning root replays its bar note for note, and the pedal-prelude opening puts the replay in bars 1–3

Filed 2026-09-16 from the Bob checkpoint of prelude break plan step B1b (the pedal-prelude line,
`docs/Tier3_Design/prelude_break_plan.md` §5.3 B1). Separate from that step because the cause is the
spun engine's, present in every device-schedule prelude, and the step's own lever cannot fix it.

## Problem

Blind, fed only the `.note`, Bob called the same thing on three of the five `pedal_prelude` seeds
(1, 3 and 5; master `da1806fe` + B1b): *"the opening stands still for three bars ... bar 3 is a copy
of bar 1"* (high confidence). Measured on the same files (upper voice, exact onset/pitch/duration):

| piece | literal non-adjacent upper-voice bar repeats |
|---|---|
| `pedal_prelude` Bb/1 | (1, 3), (16, 22) |
| `pedal_prelude` Bb/3 | (1, 3), (1, 5), (1, 8), (3, 5), (3, 8), (5, 8), (16, 18), (19, 21) |
| `pedal_prelude` Eb/5 | (1, 3) |
| `pedal_prelude` Bb/4, F/2 | (2, 10) / (5, 20) — none in the opening |
| `prelude` Bb/1, F/2, Bb/3, Bb/4, Eb/5 | (1,5) (1,24) (5,24) / (1,5) / (1,7) / (8,16) (11,19) / (1,19) |

So it is not the pedal's: the accepted `prelude` replays whole bars 1–3 times a piece, bar 1 most
often. The pedal opening makes it the most exposed instance — the replay lands two bars in, over a
bass that is identical too, so the whole two-voice bar repeats.

## Mechanism (read from source)

- The body harmony forbids only ADJACENT identical roots (`body_max_root_run: 1`, operator ruling
  2026-08-16, whose stated reason is exactly this: "a repeated root renders as a literally identical
  bar"). A root that RETURNS after one or more bars is legal, and the spun figure re-seats to the
  chord root with its rotation reset each bar, so the returning bar is the earlier bar again.
- A develop rosalia does not prevent it: `spun_rosalia` steps statements WITHIN a bar and
  `spun_bar` re-opens each bar on the same chord tone the state rotation uses, so a one-statement
  cell on a returning chord repeats even while "ascending".
- Over the B1b tonic pedal the walk admits only I, IV and vi (the chords that keep the tonic), so a
  three-bar pedal returns to I at bar 3 on two of the four legal paths — three seeds of five.

## Why the step's own lever is not the fix

- **Distinct chords inside the pedal** (withhold a root already sounded in the held run) removes the
  three observed cases but is infeasible past three bars: the tiling can round the opening to four,
  and three admissible roots cannot fill four bars without a return. It can also empty the walk's
  last free bar against the phrase-close lookahead.
- **The corpus's own answer is that the FIGURE travels**, not that the chord never returns. In the
  five tonic-pedal openings of the motion slice the bar-level chord returns in three (861, 872, 865)
  and no bar is replayed: 846 steps the figure up, 865 rises a third over a repeated iv, 860 and 861
  fall (861 an octave), 872 varies by neighbour motion and its inner voice. The engine has no
  cross-bar figure motion over a returning chord to reach for.

## What a fix must address

A bar-identity rule the body obeys — no two bars sound the same notes in both voices unless a
repeat is planned — enforced where the notes are chosen (the per-bar seat / register trajectory,
or the develop schedule across bars), not a checker repair. The operator's 2026-08-16 ruling chose
"make the harmony move" over "re-voice a held chord in the figure"; over a pedal (and on any
returning root) harmony alone cannot guarantee it, so which mechanism is his call. Byte-identity of
`prelude` is not expected to survive a fix; re-delivery to his ear is.

## Repro

```
compose.cmd --genre pedal_prelude --seed 1 --seed 3 --seed 5 --out output\f0415
```

Upper voice, bars 1 and 3 of each: identical onsets, pitches and durations; bass bars 1–3 one
pitch struck on the strong beats.
