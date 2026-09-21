---
id: 515
slug: the-episode-span-still-claims-a-window-its-material-does-not-occupy
severity: medium
disposition: open
scope: planner.register_script_costs._material_span (the imitative EPISODE span), register_authority.md S3
rules: [L003]
blocked_by: []
---

# The episode half of the register plan is still the placeholder, so every entry/episode seam is measured between two different conventions

## Problem

#0514 replaced the imitative ENTRY span's authored reach with the line's own extent. The EPISODE
span beside it still takes `_DEFAULT_REACH = (2, 2)` through `fig_seat_window` -- a snap cushion for
a tiled figure cell -- so it claims `seat +/- 3` semitones whatever its skeleton actually sounds.

The two spans therefore disagree in two ways at once:

1. **Different candidate sets.** An entry's candidates are the octaves at which its line fits the
   hand; an episode's are the roots surviving the cell budget's doubled floor reserve. On the
   harpsichord's right hand in G major the entry offers `{55, 67, 79}` and the episode `{67, 79}`.
2. **Different home conversions.** The entry converts the frame's sounding-centre home through the
   line's own centre offset (`entry_line_seats.line_home_seat`); the episode uses
   `round(home_centre)` with the cell budget's `_reach_semitones(up - down) // 2`, which is 0 at
   (2, 2). The two homes differ by the line's offset -- 3 semitones for a typical subject.

Three semitones of home disagreement is enough to tip a choice between candidates twelve apart, so
the chain lands an octave apart at the seam and the ledger's reach row reports it.

## Measured

Twelve pieces, `invention` x C, G, Am, Dm x seeds 1000-1002, on the #0514 build:

| | count |
|---|---|
| pieces with at least one unprovable seam | 7 of 12 |
| `reach v? bar N: 12 > 10 (sequence_walk)` rows | **8** |
| `apex_supremacy` rows (#0516) | 6 |

Every reach row is exactly 12 -- one octave -- against the M4-mined bound of 10 for a sequence_walk
seam. They are all at an entry/episode boundary.

That the mismatch and not the entry side is the cause was measured directly: re-running the twelve
with the ENTRY span using the episode's home convention made both classes WORSE (apex 11, reach 10),
so the entry side is the honest one and the episode side is what is owed.

## Repro

```
.venv\Scripts\python.exe tools\compose.py --genre invention --home-key Am --seed 1000 --out output\f0513 --no-pdf --mechanical
```

The `.trace` carries `R4 Ladder entry: 1 violations -- reach v1 bar 30: 12 > 10 (sequence_walk)`.
`G/1001` (bar 15), `Am/1001` (bars 7, 30), `C/1002` (bar 23), `Dm/1000` (bar 17), `Dm/1002` (bar 23)
and `G/1002` (bars 7, 32) are the rest.

## Why its own session

It is `register_authority.md` **S3, the episode path**, which the staging already puts before S4 --
and this measurement is why that order is right. An episode's realised extent is not its skeleton's:
the skeleton is the structural backbone and the certified arpeggios, exchanges and fills reach past
it, so an honest window needs the realiser's own reach, per rep, with the sequence's transposition
drift. `EpisodeSpec` carries what it takes (`skeleton` with per-voice pitch levels,
`repetition_count`, `transposition_interval`, `fragmentation_schedule`, `transform_schedule`), so the
work is well-posed; it is not small.

## Blocks

**S4 -- the entry seat reading the plan (#0466 / fingerprints W5).** Seating entries from a plan
whose neighbouring spans are still fiction would move every entry to a seat the episodes beside it do
not agree with, and the seam it must not lurch across is the one this finding measures. Do S3 first.
