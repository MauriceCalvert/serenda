---
id: 425
slug: retrieved-final-window-anchored-to-the-final-chord-not-a-barline
severity: medium
disposition: open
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
