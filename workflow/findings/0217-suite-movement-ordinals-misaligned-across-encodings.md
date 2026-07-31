---
id: 217
slug: suite-movement-ordinals-misaligned-across-encodings
severity: medium
disposition: open
scope: corpus/tools/canonical/movement_segment
rules: []
blocked_by: []
---

# Two encodings of one suite are merged by ordinal, so four movements carry the wrong title

## What

`canonical.db` holds two independent MIDI collections of the English Suites: a
per-movement letter series (`bwv807a.mid` … `bwv807h.mid`) and a named series
(`English Suite No.2 in A_BWV807 - 6.Gigue.mid`). The two disagree on how many movements
a suite has -- the letter series encodes the written-out ornamented sarabande and both
gavottes/bourrées separately, the named series does not -- and the build attaches both to
`tMovement` **by ordinal**. Where the counts differ the join is off by one or more, and
`tMovement.title` (taken from the named encoding's filename) then describes a different
piece of music from the encoding actually selected as canonical.

Four movements are wrong today:

| movement | `movement_title` now | what the canonical encoding actually is |
| --- | --- | --- |
| BWV 807/6 | `6.Gigue` | Bourrée I (`bwv807f.mid`) |
| BWV 808/5 | `5.Gavotte 1 and 2 ('La musette')` | Les agréments de la même Sarabande (`bwv808e.mid`) |
| BWV 808/6 | `6.Gigue` | Gavotte I (`bwv808f.mid`) |
| BWV 810/6 | `6.Gigue` | Passepied II (`bwv810f.mid`) |

## Repro

```sql
SELECT m.ordinal, m.title, s.path, e.notes, e.tick_hi - e.tick_lo AS ticks
FROM tMovement m JOIN tWork w ON w.ID = m.work
JOIN tEncoding e ON e.movement = m.ID JOIN tSource s ON s.ID = e.source
WHERE w.catalog_number = '807' ORDER BY m.ordinal, s.path;
```

Ordinal 6 returns two encodings titled `6.Gigue`: `bwv807f.mid` (1443 notes, 447.8
quarters) and the named Gigue (1574 notes, 443.8 quarters). Ordinal 8, untitled, is
`bwv807h.mid` -- 1574 notes, 443.8 quarters, byte-for-byte the same music as the named
Gigue. The Gigue is at ordinal 8, not 6.

The 808 case is confirmable arithmetically: the named
`5.Gavotte 1 and 2 ('La musette').mid` spans 404 quarters, and `bwv808f.mid` (271.6) plus
`bwv808g.mid` (128.0) spans 399.6 -- the named file is the two gavottes that the letter
series encodes as two movements, so everything after ordinal 4 in the letter series is
shifted.

## Why it matters

`movement_title` reads as evidence. A movement labelled Gigue that is a Bourrée poisons
any genre-keyed selection ("give me the gigues") and any gait statistic drawn from it.

## Fix direction (not applied)

Ordinal is not a safe join key across collections that disagree on movement count. The
segmenter should attach a second encoding to an existing movement only on musical
agreement (span in quarters plus note count, both already stored on `tEncoding`), and
open a new movement otherwise. Correct titles for all four works now exist as
`kind: movement` records in `docs/Tier6_Reference/bach_catalogue.yaml`; the build does not
read them yet (`catalogue_parse.parse_catalogue` skips every non-`work` record), so a
title pass over the catalogue would fix the symptom independently of the join.
