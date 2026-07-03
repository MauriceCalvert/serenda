---
id: 122
slug: seam-parallel-perfects-unvetoed-seats
severity: low
scope: src/figuration/fortspinnung/answer.py, bass_engines.py, period.py (PeriodThreads)
rules: [D013, D012]
blocked_by: []
disposition: open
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
