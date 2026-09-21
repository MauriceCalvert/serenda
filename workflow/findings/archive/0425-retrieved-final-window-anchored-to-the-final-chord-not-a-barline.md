---
id: 425
slug: retrieved-final-window-anchored-to-the-final-chord-not-a-barline
severity: medium
disposition: implemented
scope: tools.bach_finals_window, tools.extract_bach_finals, data/cadences/bach_finals.json
rules: [D010, L017]
blocked_by: []
---

## Problem

A retrieved Bach final is stamped with window onset 0 on the downbeat of the close's first bar
(`cadence_gesture_render._render_voice_line`). The stored window does not start on a barline
wherever the movement's last onset is not a downbeat.

- **How the window is cut.** `tools/bach_finals_window.actuated_window` takes `end = max(onset +
  duration)` and `start = end - WINDOW_BARS * bar`.
- **Why the cut lands off the barline.** `sounding_rows` (#0347) restores a doubtful final-chord note to
  `last_onset + bar - offset`, so `end` becomes the last onset plus one bar, not the movement's last
  barline.
- **What it does to the piece.** Bach's whole close shifts against our metre by the window's phase: his
  downbeats land off our beats and his tonic arrival lands off the beat.

Found by #0394's analysis (worktree `f0394-close-strata`, `output\f0394\analysis\`; the worktree is pruned, and
its output is kept in the main checkout at `output\pruned_worktrees\f0394-close-strata\f0394\analysis\`).

## Repro

**Invention C/1000** (`compose --genre invention --home-key C --seed 1000 --mechanical --no-pdf`) draws BWV
990, movement 844, whose last onset is a bass C3 at bar 12 beat 4.5. The stored window starts at offset
10.875, phase 7/8, so:
- Bach's downbeat melody E5 (bar 12 beat 1) sounds on our bar 36 beat 1.5;
- his tonic arrival C5/E4/C3 (beat 3) sounds on our beat 3.5;
- his last C3 restrike sounds alone on our bar 37 downbeat.

An isolated Bob heard exactly this in the #0346 checkpoint: "each note a quaver late, the tonic arrives off
the beat, the last downbeat is the bass alone". That checkpoint put it down to Bach's own timing plus #0352.

**Measured on `corpus\canonical.db`.** The barline origin is taken from each movement's beat-1 notes, and
the window is re-derived exactly as the miner derives it.
- **179 of the 405** stored windows start off the barline. Phases: 1/2 (43), 2/3 (38), 3/4 (25), 1/4
  (15), 7/8 (15), and others.
- **21 of the 47** finals a two-voice genre can draw start off it: BWV 990/844 (7/8), 821/1436 (3/4), 543/1250
  (1/2), 535, 660, 816/508 (1/2), 599, 877 (7/8), 925 (3/4), 949 (3/8), 966 (3/16), and others.
- 24 movements show more than one barline origin (metre changes or an unmodelled anacrusis).

## Coverage

Every retrieved close at every voice count: invention, duetto, prelude, toccata_prelude, sinfonia, and the
canon_engine genres.

**Candidate root of #0406's second half.** BWV 543's window has phase 1/2, so Bach's dominant beat falls in
the planned iv half of bar 35 of invention Am/1003.

## Why its own session

**Per-movement barring has to be checked before any fix.** A nonzero phase can mean two things:
- the window is misanchored; or
- the corpus barring is off (an anacrusis the MIDI does not mark), in which case anchoring on the last
  onset is accidentally right.

**Several anchors are candidates:**
- the movement's last barline;
- the final sonority's arrival (not its last attack: BWV 990's last attack is a restrike after the
  arrival).

**The fix is a re-mine of `bach_finals.json`** from `canonical.db`. It changes every entry's window, so
every retrieved close moves, the three weaver anchors included. That is ear-gated.

**Fold in #0394's reading when re-mining.** The miner's legality gate and `hi_range` still judge the
outer strata; judge them on the landing voices (`finals_geometry.landing_voice_lines`). Measure what that
re-admits.

## Operator ruling 2026-09-21

**RE-CUT ALL 405 STORED ENDINGS ON THE BARLINE, with the anacrusis check folded into the same
session.**

179 of the 405 start mid-bar, and the operator has already heard the result: *"each note a quaver
late, the tonic arrives off the beat"*. The barline is the only anchor that puts Bach's downbeat on
ours.

The anacrusis check is part of THIS work, not a follow-up: without it the re-cut would straighten
endings the corpus already had right. A numerator-1 signature is an anacrusis marker, never a
metre.

Anchoring on the moment the final chord arrives is REFUSED: it is safer where OUR barring is wrong,
which is exactly why it is worse -- it inherits a barring error silently instead of exposing it.

Consequence, accepted: every piece that borrows an ending re-renders; ear check after.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Measured for the re-cut: the stored `movement_id`s no longer name their own music (2026-09-21)

Read read-only against the rebuilt `canonical.db`, so the re-cut session starts from data rather
than from a guess. Of the 405 committed entries in `data/cadences/bach_finals.json`
(sha256 `3526ea1b7eaca74815d36ced391fe577a5ec8f55422fdc34b71c322500c29207`), each entry's stored
`movement_id` was looked up in `vMovement` and its catalogue number compared with the entry's own
`bwv` label:

| | entries |
|---|---|
| `movement_id` resolves to a **different** catalogue number | 229 |
| `movement_id` is **absent** from the live corpus | 112 |
| still agree | 64 |

So **341 of 405 are stale**, and only 64 still name their own music. This is not a live correctness
bug: nothing dereferences the id at compose time. Its one functional use is as the deterministic
SORT KEY of the draw pool (`cadence_retrieval._outer_frame_pool`,
`cadence_retrieval_voices._voice_pool`), and entries are matched to live movements BY CONTENT, never
by the id (`tools/nvoice_finals_census.py` § IDS, #0484).

The consequence for the re-cut, which the staleness understates in one direction: because the id IS
the walk order, a re-cut that renumbers reorders the pool, and `outer_frame_finals` / `voice_finals`
walk `pool[(variant + step) % count]`. **Every retrieved-final piece can draw a different Bach close
from the renumbering alone, even if the entry SET is unchanged.** That is audible and ear-gated, and
it is a cost the re-cut carries whatever it decides about the window anchor.

The 2026-09-21 corpus re-mine did NOT re-cut this file — it is this finding's own work.


## Resolution (2026-09-21) -- all 405 endings re-cut on the barline

Branch `s/f0425-finals`, with #0525 in the same change because both act on the same cut. Read
against the rebuilt and certified `canonical.db`.

**The cut.** `tools/bach_finals_window.closing_window` takes the movement's own bar grid
(`analysis.io.canonical_grid.movement_grid`: `tMovement.origin_tick` plus the metre RELATION) and
returns the WINDOW_BARS bars ending with the bar the movement's LAST ONSET falls in. `start` is a
barline and `end` the barline the last bar closes on, so the span is exactly two bars and a
consumer's window onset 0 lands on Bach's own downbeat. `actuated_window` now clips at BOTH ends
-- the end used to be `max(onset + duration)`, so nothing could exceed it -- and a doubtful final
chord is restored to the window END rather than to one bar past the last onset, which is what
`sounding_rows` always said it was doing.

**Anchoring on the final chord's arrival was not implemented**, per the ruling.

**The anacrusis check, measured rather than assumed.** The grid used is the one that already
treats a numerator-1 signature as an anacrusis marker and not a metre (#0220, filtered out of
`tMovement`/`tMovementMetre` at load and counted as a short bar by `plan_metre.notated_origin`),
so a MARKED anacrusis is already in the barring. The open question was an anacrusis the MIDI never
marks, which would rotate a movement's whole grid and make the old cut accidentally right. It is
falsifiable from the corpus alone: a rotated grid puts the movement's onset PEAK off bar position
0. Over all 1102 candidate final movements the peak IS the derived downbeat in **994**; of the 108
exceptions, 98 are ties in which the downbeat's own count is within 10% of the peak (a running
texture weighting the half-bar equally), and the one real outlier, **BWV 1058/1**, has its onsets
off any bar grid (peak at 0.2208 whole notes, 6 downbeat onsets of 3134) and is already refused by
the dyadic gate. **No movement in this population shows the rotated-grid signature**, so the re-cut
straightens nothing the corpus had right.

**What moved.**

| | before | after |
|---|---|---|
| entries | 405 | 405 (29 out, 29 in -- the equal count is a coincidence) |
| stored gestures unchanged | -- | 221; **184 changed** |
| `movement_id` names its own music | 64 | **405** (was 229 wrong, 112 absent) |
| candidate movements whose window opens off a barline | **584 of 1102** | 0 by construction |
| candidate movements whose window MOVES | -- | **596 of 1102** |
| movements refused for want of one bar length | -- | 7, named (#0525) |

The old cut's phases over the 1102: 1/2 (120), 3/4 (69), 2/3 (67), 1/4 (37), 7/8 (27), 1/3 (26) and
finer. Twelve of the 596 that move opened on a barline but the wrong one -- a final chord held past
the next barline put the old two-bar window a whole bar early.

**Coverage.** Over a 360-cell (mode x metre x surface x voice-count) grid, `final_drawable` admits
**80 requests where it admitted 84** -- 9 lost, 5 gained. `tests/close_coverage_guarantee_test.py`
is green, so no shipped genre, affect or mode lost a metre its close needs; the losses are requests
no genre asks for, and 2/8 disappears entirely because its only entry (BWV 1066/710) was a 3/2
close mislabelled by its head signature.

**Population census** (`--mechanical --no-pdf`, 6 genres x 2 keys x seeds 1000-1003): invention,
duetto, prelude, toccata_prelude, sinfonia and canon, 48 pieces a side. Both sides run on the SAME
code (master `186ce6f3`); the only difference is the library, `4bdcc064`'s against this one.

| | before | after |
|---|---|---|
| error-clean | **42 of 48** | **47 of 48** |
| checker errors, total | 6 | 1 |
| bar counts changed | -- | 0 of 48 |

Five pieces go error-clean: duetto Am/1002, duetto Am/1003, invention Am/1002, invention Am/1003
(#0406's own repro) and toccata_prelude Am/1002. **The one remaining error is PRE-EXISTING**:
`invention C/1001` reports `literal_repeat` at bar 35 -- the last BODY bar, not the close -- and
the fault line is byte-identical on both sides. Nothing regressed: no piece gained an error, and
no `unwarranted_chromatic` of any severity appears in either side's traces.

**The close's register seam (#0417's class) does not worsen**, measured over the same 48 pieces a
side: the leap into the close's first bass note has median -6 -> -4 semitones, worst -29 -> -23,
and octave-or-worse drops 14 -> 11. The close's bass floor still sinks below the body's in 20
pieces (18 before), worst 14 semitones either way -- that is #0417, open, whose partial fix landed
separately at `438fc5ad`, and blind Bob named it on invention Am/1003 ("the bass falls off a cliff
into a register it has never once visited in thirty-four bars"). It is not this cut's.

**BOB (blind, invention Am/1003, error-clean): NOT FIT -- and the target is confirmed fixed.** On
the close he wrote: *"the tonic does not land on a downbeat. Bar 36 opens on the dominant ... and
the tonic A arrives on beat 3 -- on a beat, yes, a secondary accent ... so the ending is CLIPPED
RATHER THAN DISPLACED."* Displacement is what this finding is: #0346's Bob heard "each note a
quaver late, the tonic arrives off the beat". He now hears the arrival ON a beat and says in so
many words that it is not displaced. His refusal is for faults tracked elsewhere: the subject is
"four repeated quavers on one pitch" with five bars literal duplicates of two (#0496, #0497), the
close's bass drops into an unvisited register (#0417), and the lower voice out-chatters the upper
at bars 19-23. None of those is the window's phase.

**#0394's fold-in, measured and NOT taken.** The finding asked that the legality gate and
`hi_range` be judged on the landing voices when re-mining. Judging `_is_legal` on
`finals_geometry.landing_voice_lines` re-admits **ZERO** of the 67 gestures the strata gate drops,
so there is nothing to buy. Read on the landing soprano instead of the strata, `hi_range` would now
exceed its bound for 7 ADMITTED entries (it did for none on the old library) -- but that is a
different filter, not a divergence: `hi_range` exists to catch a strata line PLUNGING onto inner
voices where the soprano rests, which is a property of the strata by construction. Left as it is,
named here so it is not re-raised as a defect.

**#0406 is closed by this**, see its own Resolution: both of its named repros compose error-clean.
