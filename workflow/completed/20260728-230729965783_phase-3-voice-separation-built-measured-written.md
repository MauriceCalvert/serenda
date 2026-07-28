## 2026-07-28 (23:07) — Phase 3 voice separation: built, measured, written off

Built phase 3 (`voice_separate` over the ruled `track_mono` method) to the
population design, ran it over the whole corpus, measured it against the axes it
was meant to unblock, and **discarded it** on the operator's ruling. What landed
is the measurement record and the `axes.md` correction it forced.

## What was built and thrown away

`voice_track_mono.py` + `voice_separate.py`, five ruled reject fixtures, certify
coverage for invariants 5/6/8, wired into the build chain. Full build + certify:
GREEN, 0 violations. 5,298 lines from 6,451 streams (82.1%), 1,435 of 1,642
encodings separated, 2,053,283 of 2,701,114 in-window non-junk notes assigned,
confidence mean 0.9966. Canonical selection unchanged -- 1,226 winners, zero
moved, `most_voices` decided none of them.

All of that code is gone. `tVoice` stays defined and empty.

## Why -- three measurements, one result

The acceptance test was axes.md S3a's gait probe: does a sarabande's beat-2
weight appear on separated lines? It does not. Chasing that produced two
corrections, both to claims of mine, and then a third measurement that settled it.

1. **Gait was never blocked on voice separation.** S3a blamed the empty `tVoice`.
   The real blockers were the statistic (pooled raw means across pieces) and not
   filtering `durationDoubt = 0` -- which matters because `Duration` comes from the
   IOI along a `(track, channel)` stream, so a held note under a moving line gets a
   truncated value, and a sarabande's beat-2 weight IS a held note under moving
   parts. Corrected: sarabande 0.360/**0.391**/0.249 against menuet
   0.406/0.290/0.304, doubt-free, normalised per encoding. The raw gate agrees to
   three decimals. Grid-aligned score-derived files carry it fine -- "agogic" here
   is the notated length, a half against a quarter.

2. **`track_mono` degrades it.** Beat-2 votes fall 4/12 -> 1/8 -> 0/8 as the
   reading narrows from all notes to claimed lines. The filter refuses on SUSTAIN,
   and sustain is where the tell lives. The four clearest sarabandes show the tell
   in streams refused at s = 0.39-0.62.

3. **The other axes do not need it either.** Predicted refused streams would zigzag
   between interleaved lines: false -- across all 5,049 streams, step share 0.56-0.60
   and zigzag 0.56-0.58 in every overlap bucket, so contour / archetype-bias /
   surface-rhythm read fine off unseparated streams. Predicted imitation would need
   lines: false -- shared interval 6-grams separate fugues from dances 84% vs 35% at
   stream level, and the line reading is worse on both sides while losing 35 of 91
   dance encodings.

A populated `tVoice` would have been a trap: it invites filtering on "proper
lines", which measurably makes the answer worse and biases the sample.

## Landed

`axes.md` S3a and S9 corrected (the recipe now works and is stated), finding 0209,
and a de-prioritisation note on todo.md item 1 with the entry condition for ever
reopening it: a measurement showing lines beat streams for some axis that wants
them. Not the fact that spec S15 lists it as open.

Still unmeasured, and deliberately not asserted either way: `idiom`, per-voice
`density`, `lead`, `pitch-offset`.
