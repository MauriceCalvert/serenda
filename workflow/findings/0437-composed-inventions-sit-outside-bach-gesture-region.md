---
id: 437
slug: composed-inventions-sit-outside-bach-gesture-region
severity: medium
disposition: wontfix
scope: imitative invention texture (exordium, episodes, figuration), measured by analysis.gesture.gesture_floor
rules: []
blocked_by: []
---

## Problem

The gesture floor (`docs/Tier3_Design/gesture_floor.md`, SG Session 4) FAILS the invention set composed from the
committed complex 1-bar frame, on both of its conditions. 18 inventions (24 seeds, 6 refused, #0438), 12 major and
minor keys, seeds `1000 + 21 i`:

```
GESTURE FLOOR: FAIL  (18 composed pieces; dropped: none)
  NEAREST NO   telemann 2.58 | handel 2.64 | bach 2.67 | pachelbel 4.07 | vivaldi 4.45 | rameau 5.16
  INSIDE  NO   centre shift 2.43 against Bach's farthest genre 2.27
  carriers (set minus Bach, pooled z): mT_leap +1.09, mT_turn -0.93, mT_descent -0.86, mT_neighbour -0.85,
           mSeq -0.64, bT_repeat +0.61, mT_ascent -0.53, bR_syncope +0.49
```

The 12 pieces with no checker error fail the same way (Telemann 2.61, Handel 2.72, Bach 2.79; shift 2.54). The set
sits about equally near Telemann, Handel and Bach, and farther from Bach's centre than any of his catalogued genres.
For comparison, Bach's own inventions, judged the same way, sit 1.77 from the rest of his music.

## Analysis (per piece; the floor judges sets, this is diagnosis)

The deviation is SYSTEMIC, not a few outliers. Against Bach's 15 inventions (ornaments signed):

| feature | composed (18) | Bach's inventions |
|---|---|---|
| melody: four-note spans holding a leap of a minor third or more | 0.75 to 0.95, mean 0.86 | mean 0.68 |
| melody: turn spans | mean 0.03 | mean 0.10 |
| melody: immediate sequential repetition | at most 0.03 | mean 0.04, up to 0.16 |
| bass: repeated-note spans | mean 0.05; 9 of 18 above Bach's highest | at most 0.024 |
| bass: long notes starting off the beat | 0.014 to 0.107; all 18 above Bach's highest | at most 0.007 |
| bass: sixteenths and eighths | 0.74 to 0.88 | 0.87 to 1.00 |

In words: the composed upper voice leaps inside almost every four-note span and rarely turns, steps through a
scale fragment or repeats a figure a step away. The composed lower voice holds and re-strikes notes, often from off
the beat, where Bach's invention basses run.

Not yet known: WHICH layer carries it. The complex subjects are one bar of a 37-bar piece. The exposition, the
episodes (#0413 names transform-realised reps), the figuration and the close each shape the texture, and the floor
reads the whole piece.

## Repro

Compose the 24 pieces (`--genre invention --home-key K --seed S --no-pdf --mechanical`, each into its own `--out`;
the plan is in `gesture_floor.md` §8.1), gather every `.note` and `.brief` into one directory, then run from the
worktree:

```
.venv\Scripts\python.exe tools\analysis\gesture_floor_cli.py --corpus D:\projects\Barok\barok\source\serenda\corpus --composed <dir> --against telemann,handel,pachelbel,vivaldi,rameau
```

The measured set is preserved at `serenda-wt\sg-ruler-floor\output\gesture_floor\` (pruning the worktree moves it
under the main checkout's `output\pruned_worktrees\sg-ruler-floor\`).

## Impact

The floor is a provenance floor, never a taste score (ruling 2026-07-11). This FAIL does not say the inventions
sound bad; the ear rules that. It says their two-voice texture is not Bach's by the one order-borne measure the
project keeps: they read as leap-saturated and pedal-bassed rather than figural and running.

## Ear verdict (operator, 2026-09-16)

He listened to the three pieces chosen at the carriers' extremes: Eb/1084 (both traits strongest), F/1168 (the most
re-struck bass) and C/1336 (the upper voice nearest Bach). His verdict: "they are all very pleasant". He named four
local faults, and none is the texture this finding measures. Eb/1084 bar 2 is #0408's exposition plunge, which
master had already fixed (`d2e9e51d`) after this set was composed on `e038dd8e`; the other three are #0439. So the
leap-saturated melody and the held, re-struck bass are not heard as a fault on these three.

## Fix sketch

Not a fix, an analysis, and no generation knob may be aimed at the floor (it is never an objective).

1. Attribute the carriers to layers: the trace names each bar's source (exposition entry, episode rep and path,
   close), so compute the per-span feature shares by source and find the one or two layers that carry them.
2. Measure the same spans in Bach's inventions (exposition, episode, close), so each layer is compared with its own
   corpus counterpart.
3. The operator rules whether the floor's verdict is acted on, before any layer changes.

## Resolution

WONTFIX by operator ruling, 2026-09-16: close it, because the ear says pleasant. The floor keeps its verdict as a
provenance note (`gesture_floor.md` §8.2): the composed inventions' texture is measurably unlike Bach's two-voice
region, and heard as pleasant. No layer is to be changed to move it.
