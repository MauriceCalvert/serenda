---
id: 474
slug: cello-dance-sections-re-enter-off-the-bar-grid
severity: medium
disposition: open
scope: E:\Music\midi\Bach (the split cello-suite sources), src/corpus/tools/cello_suite_split.yaml
rules: [L021]
blocked_by: []
---

# Eleven repeated sections in seven cello dances re-enter off the bar grid, so every later bar is misnumbered

## Problem

The split cello-suite sources (#0461) copy each dance as the sequencer played it. In seven dances a
section starts a few ticks early or late against the previous section's bar grid. The previous section
ran long or short, which is typically a first-time or second-time ending of the wrong length. The
canonical build bars a movement from its one metre and origin, so after each such seam every note's
`bar` and `beat` is shifted by the accumulated drift. The shift is a fraction of a beat, so the bars
still look plausible, and no certify invariant catches it.

The operator ruled 2026-09-17 to carry these verbatim and measure them in their own session, because
the first engine target (the cello preludes) has no repeats.

Seams, measured by the 2026-09-16 extraction (`output\solo_strings_extraction\extraction.txt`, main
checkout). Drift is the preceding section's excess against its whole bars, in ticks at ppq 384:

| Movement | Seam (the .note's re-anchored bar) | Drift |
|---|---|---|
| 1007 Allemande | A2, bar 18 | +96 |
| 1007 Sarabande | B2, bar 25 | -336 |
| 1008 Allemande | B2, bar 38 | -96 |
| 1009 Allemande | A2, bar 14; B1, bar 26 | +48, +48 |
| 1009 Bourree II | B1, bar 18; B2, bar 34 | +96, +96 |
| 1011 Allemande | A2, bar 20; B1, bar 38; B2, bar 56 | -96 each |
| 1011 Gigue | B2, bar 98 | +192 |

Two dances also carry time-signature toggles inside the movement:

- **1011 Gavotte II**: 4/4 at source ticks 611328 and 638976, back to 2/2 at 615936 and 643584. The
  toggles are bar-aligned once the pickup is encoded, so this adds four `tMovementMetre` rows that say
  nothing musical.
- **1012 Gigue**: 4/4 at 821952 and 854208, back to 6/8 at 825408 and 857664. Each 4/4 stretch lasts
  3456 ticks, which is three bars of 6/8 but 2.25 bars of 4/4, so the return lands mid-bar. The build
  then leaves the WHOLE movement unbarred (`quantise_rebar`: a change that is not a whole number of
  bars).

## Repro

After the rebuild that loads the split sources, run this for each movement above: compare the bar of
the section's first downbeat with the .note's anchored bar. They differ once the drift has
accumulated to a beat or more. For the 1012 Gigue, `bar` is NULL on every note.

```
SELECT m.ID, w.catalog_number, m.ordinal, COUNT(*), SUM(n.bar IS NULL)
FROM tNote n JOIN tActuator a ON a.ID = n.actuator JOIN tMovement m ON m.ID = a.movement
JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE w.catalog_number = '1012' AND m.ordinal = 7 GROUP BY m.ID
```

**Confirmed on the 2026-09-17 corpus (worktree build, certify GREEN).** The 1012 Gigue loads with `time_num` 6/8,
four `tMovementMetre` rows and `bar` NULL on all 1,312 notes. The 1011 Gavotte II loads barred with four
metre rows. Every seam movement's bar COUNT equals the `.note` extraction's, since each drift is under a bar,
so the error hides inside the bars (beat positions after a seam), not in their number.

## Fix sketch

Measure first: find the exact irregular bar in each section (the first-time or second-time ending) by
comparing each repeated section with its twin. Then decide with the operator whether the split repairs
it: shorten or pad the ending to whole bars in the table, recorded as a repair the way the five
playback errors are, or remove the redundant signature toggles. A repair edits what the source says,
so each one must be named in `cello_suite_split.yaml` and in the file's provenance text.
