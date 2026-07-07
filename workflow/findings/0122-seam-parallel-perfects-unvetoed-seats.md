---
id: 122
slug: seam-parallel-perfects-unvetoed-seats
severity: low
scope: src/figuration/fortspinnung/answer.py, bass_engines.py, dialogue.py, period.py
rules: [D013, D012]
blocked_by: []
disposition: implemented
---

# Parallel perfects at seams: seat choices are not D013-vetoed

Every WITHIN-unit voice-leading choice in the package carries the D013
parallel-perfect veto (the dialogue answer's `_choose_rung`, the walking
bass's move and last-note choices). Every SEAT does not: the answer's first
note of a lead-stretch (prev threading reset at the swap), the walking
bass's first note of each chord, and cross-texture boundaries all pick their
pitch by nearest-to-target with no look at the lead's simultaneous motion.
When the lead's own chord-to-chord re-seat leaps to an octave-equivalent of
the new bass note, the pair of common offsets across the seam forms parallel
octaves/fifths.

## Repro

`compose_full_prelude(home, notes=7, repeats=3)` scanned at common onsets
with `checker.piece_checker.is_parallel_perfect_pair` (2026-07-03):

- approved held map: C=1, Am=4, G=2 -- all at sparse-answer stretch seats
  (this class is ALREADY in the operator-approved renders);
- #0121 engine map: C=3, Am=4, G=5 -- the additions all at walking-bass
  chord seams (e.g. C at offset 22.3125: lead 57->71 over bass 45->47,
  interval 12 -> 24).

## Why not fixed in the #0121 build

The seat's only alternative rung is usually the other octave of the SAME
pitch class (the register window holds 1-2 rungs per pc), so dodging the
parallel means an octave-displaced bass leap -- a worse fault than the one
avoided. The clean fix needs the PREVIOUS chord's final lead pitch threaded
through `PeriodThreads` so seats can be vetoed with the true common-offset
pair (and a fallback preference order when every rung parallels, D012). That
is a coherent one-shot change across answer.py stretch starts and
bass_engines.py seats -- this finding tracks it.

## Falsifiable (E004, when built)

The seam scan counts drop to ~0 on the shipped maps; reject fixture = a
crafted lead whose re-seat leaps an octave-equivalent of the next bass note
(today's repro offsets), which the vetoed seat must dodge or the un-vetoed
seat reproduces.

## Resolution

Both named seats now carry the D013 veto, with the D012 nearest-target fallback
(byte-identical to the former seat when the seam is unknown or every rung
parallels):

- **Walking-bass seat** (`bass_engines._seat` gained a `veto` predicate; the
  walking branch of `render_accompaniment` vetoes `i0` against the previous
  chord's vertical `prev_lead`/`prev_bass` moving into `(lead_mids[0], seat)`).
- **Dialogue-answer stretch-opening seat** (`answer._seat_answer`, new): the
  stretch's first follower note is vetoed against the real seam vertical even
  though the dialogue thread restarts melodically at a swap. The seam vertical is
  threaded `period.render_chord` -> `dialogue.render_dialogue_chord` (mapped to
  the follower/lead registers by voice) -> `render_answer(seam_foll, seam_lead)`.
  The prelude planner already threads the previous chord's `(prev_lead, prev_bass)`
  via `_boundary_pitches`, so no new PeriodThreads field was needed.

Falsifiable fixtures shipped in `tests/fortspinnung_seat_veto_test.py` (5): each
seat DODGES a crafted seam parallel (nearest rung parallels, a farther legal rung
does not) and falls back to the bare nearest seat with no seam / when all rungs
parallel. Reverting either veto re-fails its dodge test.

Verified: the dialogue-answer shipped config (`prelude` + `figure_trading`) is
parallel-clean across 32 renders (8 keys x 4 seeds); the 36 in-scope
fortspinnung/dialogue/walking tests stay green; lawcheck clean on all touched
files.

**Out of scope (new finding #0141).** The default `--genre fortspinnung` still
throws `parallel_perfect` errors, but from a THIRD source #0122 does not cover:
the classic broken/sparse STATIC bass in `bass.py` (`render_bass` /
`_broken_pitches`), whose descending arpeggio parallels the lead figure at
interior steps (not a seat). Filed as #0141 with the repro; the same select-among-
legal veto applies there, ear-gated on the "great, intense" broken texture.
