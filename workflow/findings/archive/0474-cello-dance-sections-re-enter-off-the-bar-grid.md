---
id: 474
slug: cello-dance-sections-re-enter-off-the-bar-grid
severity: medium
disposition: implemented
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

## Resolution

Repaired in the split table and its splitter (this commit). The measurement first, because it
killed this finding's own fix sketch.

**The premise was wrong.** The sketch said to find the irregular bar "by comparing each repeated
section with its twin (the first-time or second-time ending)". Comparing the two copies of every
section in all six suites, onset for onset, front-aligned and back-aligned: **16/16 pairs are
identical, with equal onset counts and a single constant delta in both directions.** There is no
first-time or second-time ending anywhere in these seven dances -- the sequencer wrote each
section twice, verbatim. Nor is any bar irregular: **no copy of any section holds an onset past
its own last bar line (0/12)**, and the off-grid onsets a section carries are the same ornament
placements in both copies.

**What the drift actually is.** 11/11 drifts sit wholly in the SILENT GAP between a section's
last onset and the next section's first onset: the source mis-shortens a section's LAST bar
against the upbeat. It is one note value in 10/11 -- +/-96 (a sixteenth) x7, +48 (a
thirty-second, and BWV 1009's Allemande runs thirty-seconds) x2, +192 (an eighth, one beat of
3/8) x1 -- and 336 in the eleventh, BWV 1007's Sarabande, whose upbeat is 0 so there was nothing
to shorten against. Five of the eleven are exactly +/-the upbeat (BWV 1011's Allemande x3, BWV
1008's Allemande, BWV 1011's Gigue): the last bar shortened twice over, or not at all.

**ELEVEN seams -- the table above was right.** *(Corrected 2026-09-23, violin_prelude.md S5 Stage
0, operator ruling.)* This resolution first claimed a twelfth, BWV 1007's Allemande B1, reasoning
that *both* A sections run 16 bars + 96. They do not: A1 runs 16 bars + 96 (A2 enters a sixteenth
late), but B's upbeat is ONE sixteenth (A3), not A's two, so A2's last bar is rightly a sixteenth
short and B1 already enters exactly 16 bars after A2's downbeat. Measured on the re-split: with
both seams the B section's opening D3+A3 lands at bar 33.9375 and 14 bars (2-65) lose their
downbeat attack; with the A2 seam alone it lands at 34.0 and none do. The seam count per dance
is 1007 Allemande 1, 1007 Sarabande 1, 1008 Allemande 1, 1009 Allemande 2, 1009 Bourree II 2,
1011 Allemande 3, 1011 Gigue 1; the B1 seam `[113856, -96]` is removed from
`cello_suite_split.yaml`.

**The repair.** `src/corpus/tools/suite_split_repair.py` (new) gives a movement two named
repairs, both validated in `cello_suite_split.yaml` and both written into the split file's
provenance text:

- `seams: [[source tick of a section's entry, ticks to move it]]` moves that entry and everything
  after it onto the previous section's bar grid. A note still sounding keeps its onset and its
  gate, truncated to the repaired seam -- a gate is a MIDI gate, never notation. Two notes are
  truncated in the whole corpus (three while the wrong 1007 B1 seam stood), each onto the note
  value its own figure implies: 274 -> 192 once (BWV 1007's Allemande, before A2) and 548 -> 384
  once (BWV 1011's Gigue). No seam moves an onset and none vacates one.
- `dropped_metres: [source tick]` drops a time signature the source states and its music never
  takes. BWV 1011's Gavotte II toggles 2/2 -> 4/4 -> 2/2 twice over stretches of exactly three
  bars, and a 2/2 bar and a 4/4 bar are both 1536 ticks, so the four rows said nothing. BWV 1012's
  Gigue toggles 6/8 -> 4/4 -> 6/8 twice over 3456 ticks -- three bars of 6/8 but 2.25 bars of 4/4,
  so the return lands mid-bar and `build_metre_map` refuses the whole movement (`bar` NULL on all
  1,312 notes). Both movements now carry ONE signature, which `build_metre_map` cannot refuse.

**Verified by re-splitting all six suites into a scratch directory and measuring the 42 outputs
against the unrepaired split**: note counts and pitch order identical in 42/42; 33/42 files
byte-identical (only the nine repaired movements move); sections still off the bar grid
**11 -> 0** over the 36 binary movements (the 2026-09-21 count of 12 -> 0 included the wrong 1007
B1 seam, which itself moved B1 OFF the grid); time signatures 5 -> 1 in the two toggling
movements; exactly the two predicted gate truncations and no other.

**Owed, and outside a session's reach:** the split files in `E:\Music\midi\Bach` are the
operator's folder, placed there by hand, and the splitter never overwrites -- so the nine repaired
movements must be re-split and replaced, and `canonical.db` rebuilt, before any of this reaches
the corpus. *(2026-09-23: superseded by violin_prelude.md S5 -- the nine re-splits, from the
corrected table, are written into the committed source folder `corpus/sources/bach/` by
`tools/corpus/solo_strings_commit.py`, which the build reads as the source of truth for BWV
1001-1012; the E: split files leave the roster.)* Nothing generated changes until then: the
preludes, which are what the engine reads today, are among the 33 byte-identical files.
