---
id: 389
slug: gait-bass-ranked-beat-by-beat-not-as-a-line
severity: low
disposition: open
scope: gait.gait_bass
rules: [D013]
blocked_by: []
---

## Problem

The periodic dances' gait bass chooses among the legal chord tones on each strong beat by a per-beat
preference: root first, then nearest the previous bass, then an imperfect interval
(`gait.gait_bass._gait_bass_candidates`). Nothing weighs the line as a whole: no leap size and no
register. #0362 made the search complete, so a legal line is always found when one exists. The line it
finds is still the first by that per-beat ranking, and the ranking produces these audible habits:

- the same pitch re-struck on beats 1 and 3 of almost every bar (a minim bass hammering one note);
- a bass that sinks to the bottom of the compass and then has to leap back. Bourrée C/2003 bars 15-16,
  after #0362, goes G1 (a whole bar), then C3, then E2 into the close: an 11th up, then down again.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre bourree --home-key C --seed 2003 --out <dir>
```

Read bars 13-16 of the bass in `<dir>\bourree_C_2003.note`. The beats-1-and-3 re-strike is on nearly
every seed in 2000-2029.

## Fix sketch

A line cost over each span's bass: leap size, register drift away from the bass's corpus band, and
repeated attacks on one pitch. It would choose among the complete legal lines that `_gait_bass_line`
already enumerates, not add a knob. Ground the weights in the Bach bourrée corpus (read `data/mined`
first). The #0362 session measured 14 two-voice Bach bourrées: bass median MIDI 53, 1.6% of notes below
C2; the seed baseline is median 48, 1.7%. So pooled register already matches, and the defect is in the
line's shape, not its average height.

## Why its own session

It changes the bass of pieces that compose today, so it needs a prediction and a verdict. The operator
finds dances too simple to judge by a blind A/B (2026-09-15, the #0361 A/B). Verify with a corpus
measurement of the realised bass lines (leap distribution, re-strike rate) against Bach's, not with an
A/B on bourrées.

Related, not this finding: the gait seam rules forbid a perfect interval or a fourth at a span's last weak
attack over a held bass. Bach's bourrées use a perfect interval there 38.8% of the time and a fourth 10.2%.
The rule stands in for a parallel check against the cadence that follows. Also measured in the #0362
session.
