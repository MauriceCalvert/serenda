---
id: 495
slug: the-inventions-grammar-cannot-house-a-4-bar-subject
severity: high
disposition: implemented
scope: planner/development_walk
rules: [L021, D008]
blocked_by: []
---

<!-- filed as #0494 on s/mid-subject-import (as "a development at the length floor is a clock");
renumbered to #0495 and re-diagnosed on the 2026-09-20 rebase, master having taken 0492. -->

# The inventions grammar cannot house a 4-bar subject: its device spans are bar-absolute, the
# tiler's block floor is subject-relative, and at 4 bars they disagree by two to one

A 4-bar imported subject composes only when the tileable development span is **exactly 24 bars**.
That is not a bound, it is a coincidence: `D.trade`'s mined ground residual is 20 and
`D.imitate`'s authored span is 4, and `[D.trade, D.imitate]` is the only walk of the grammar whose
devices are all ground-class and whose spans sum to a reachable target. One bar either way and
every one of the 64 draws is refused.

## The arithmetic

With `entry_bars = 4`, `minimum = entry_bars + MIN_EPISODE_BARS = 6`. `development_tiler` charges
**every** device `max(minimum, bars_of(d))`, and every device in the inventions grammar has a
mined span at or under 6 (`D.sequence.down` 3, `D.sequence.up` 3, `D.modulate` 2, `D.solo` 1,
`D.pedal` 4, `D.imitate` 4, `D.trade` 20-as-residual). So every block costs 6, and a segment that
opens on a panel pays 6 more for the ground block in front of it. With `S` arrival segments:

    tiler cost = 6 x blocks,  blocks >= max(devices, S)   ->  need 6 x blocks <= T

`draw_walk` meanwhile fills `T` in MINED spans, starting on `D.trade` (20) nine times in ten and
adding ~3 bars per device after it. So the device count grows at one per 3 bars while the tiler
charges 6 per device -- the walk over-populates by two to one, at every length:

| tileable `T` | walk | blocks | tiler cost | fits |
|---|---|---|---|---|
| <= 23 | `[D.trade, X]`, X 3 bars -> 23 | 5 | 30 | no |
| **24** | **`[D.trade, D.imitate]` = 24** | **4** | **24** | **yes** |
| 25 | `[D.trade, D.imitate, panel]` | 5 | 30 | no |
| 30 | 4-5 devices | 7-8 | 42-48 | no |

It diverges: more bars draw more devices, and each new device costs double what it contributes.

## The repro

```
.venv\Scripts\python.exe tools\compose.py output\scarborough\scarborough4.yaml --out output\check
```

Refuses at every seed 1000-1005, identically -- the floor pins the body to 41 for all of them, so
the span is 27, the budget grants 2 interior cadences, and the tileable count is 25. One bar over.

## Why it surfaced now

Nothing here is new; #0490 only exposed it. Before it, every imitative genre was continuous-flow,
no interior cadence owned any bars, and the tileable count equalled the span. The 4-bar subject
then landed on `T = 24` by luck and composed. #0490 took the invention out of the continuous class,
each interior arrival now costs a carried-comma bar, and `T` moved to 25.

Two real defects were found and FIXED on the way, and both stand on their own (regression:
invention/sinfonia/duetto/minuet/sarabande/hornpipe and the imported 1-bar subject all compose
0-error and unchanged):

- the length draw knew neither the subject's length nor the arrival count
  (`ImitativeModel.minimum_body_bars`);
- the walk was drawn against the raw span rather than the bars the blocks actually get
  (`development_walk.tileable_bars`).

Neither rescues this piece, because neither is the disagreement above.

## What was BUILT, and what is left to rule

Reading (3) is built, because the operator's standing ruling is that an imported subject composes
whatever its length: `development_walk.affordable_devices` caps the DRAW at the number of devices
the span can lay out as blocks (`tileable // minimum`, less the ground each unreached arrival
segment keeps for itself), and `device_schedule_walk.walk_schedule` takes that cap. The walk stops
early; nothing is trimmed, so L021 holds, and the GROUND takes the bars the un-drawn devices would
have filled -- which is what a ground IS. It binds only where `minimum` outgrows the mined spans:
every genre in the roster is byte-identical (invention, sinfonia, duetto, minuet, sarabande,
hornpipe and the imported 1-bar subject, all 0-error and note-for-note unchanged).

The 4-bar Scarborough subject now composes on the FIRST draw: 43 bars, 0 errors, development
`[D.trade:7@9, D.trade:6@16, D.trade:6@23, D.trade:6@30]`.

**That is an ALL-GROUND development, and it is the open question, not the answer.** Four bars of
subject and two of episode, over and over: the entry GRID fingerprints W1 deleted (`a statement
every subject + MIN_EPISODE_BARS bars ... a clock, and a clock that moved the journey to suit
itself`), rebuilt by arithmetic. W1 replaced it with causes; at this subject length the causes have
one placement each and reproduce it. Blind Bob would call it a metronome. The ear decides whether
that is what a 4-bar subject should sound like, and the answer picks between the readings below.

## The readings, for the ruling

The mined spans were measured on fifteen Bach inventions whose subjects are one or two bars, so a
3-bar `D.sequence.down` is *three statements' worth* of sequence. Three readings, musical rather
than arithmetic:

1. **The spans are subject-RELATIVE.** Scale each mined span by `entry_bars`, so a 4-bar subject
   gets a 12-bar sequence panel and a development of sixty-odd bars. The most defensible reading
   of what the mine measured, and it makes a 4-bar-subject invention a fugue-scale piece.
2. **A panel need not restate the subject.** Drop `blocks_fit`'s statement requirement for panels,
   so a panel costs its mined span alone. Cheapest, and it changes what a panel IS.
3. **A long subject walks an all-ground development** -- BUILT, above. Trade cells only, no
   sequence panels between statements.

A separate measurement worth recording either way: neither accounting matches the mine. Today the
panels take about 20% of the development (6 bars of 30 at a 1-bar subject); sizing the walk in the
tiler's currency instead would give them 57%; the mine's own figure is about 33% (the ground's
median residual is 20 of a ~30-bar development). Both are wrong, in opposite directions.

## Resolution

**Operator ruling 2026-09-20, by ear on the published piece: "excellent, approved."** Reading (3)
stands -- a long subject walks an ALL-GROUND development, trade cells only, no sequence panels
between its statements -- and it is now the built behaviour rather than a stopgap. Readings (1)
and (2) are REFUSED for this purpose: neither is to be re-proposed as a fix for a long subject
failing to compose, because nothing is failing to compose.

What his ear approved, so that it is on the record and not re-litigated as a defect: six
statements of the 4-bar subject (bars 1, 5, 9, 16, 23, 30, 36), each followed by a 2-3 bar link,
with carried commas at bars 22 and 29. I flagged that shape as the entry GRID fingerprints W1
deleted -- a clock -- and predicted blind Bob would call it a metronome. **He heard it and
approved it.** A regular statement-and-episode period is what a four-bar subject wants; the
"clock" objection was mine, from the page, and the ear overruled it. `way_of_working.md` is
explicit that the ear is the oracle and Claude cannot perceive the objective, so this is recorded
as a CORRECTION of my own reading, not as a compromise.

The three mechanisms that got here all stand and all remain load-bearing:
`ImitativeModel.minimum_body_bars` (the length draw knows the subject and the key path),
`cadence_interior_span.interior_arrival_bars` (an area pays for the carried cadence bar the next
arrival takes), and `development_walk.affordable_devices` (the walk carries no more devices than
the span can lay out as blocks). Every other genre is byte-identical.

Published as slot `003` at 126 bpm (93 x 1.35, his revised figure); `--tempo` is a playback
override applied after the brief resolves and cannot reach the plan, so the published notes are
the ones he approved.
