---
id: 8
slug: piece-hard-faults-episode-exordium-seams
severity: high
disposition: implemented
scope: episode, exordium, driver
rules: [D013, R015, D008]
blocked_by: []
---

# 12 residual piece-level hard faults: episode internals, exordium CS, section seams

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --out output/v1
# seed 42: 34 bars, 303 notes, 12 hard fault(s)
```

Fault taxonomy (offsets in whole notes; see the .trace for the section
map):

1. **Exordium CS placement (3):** spacing 36/32 at offsets 5/2-21/8 and
   range 91 at 15/4 — `_find_safe_octave` weights collision avoidance
   (1000) far above ceiling excess (50/semitone) and gap excess
   (100/semitone), so the CS jumps high over the answer.
2. **Entry->episode seam + episode interior parallels (3):** parallel
   octaves at offsets 14-29/2, walking across the boundary between the
   entry ending at bar 14 and the episode at bar 15. Nothing makes
   section boundaries voice-lead: each renderer is locally clean but
   the checker (correctly) walks common offsets across seams.
3. **Episode solver (5):** strong-beat fourth (class 5) at 37/2 — the
   solver's chord-tone logic admits the fourth, the piece gate
   (generator standard) does not; spacing 31-33 inside episodes — the
   solver's HC2 spacing ceiling compares pitch levels across
   different anchor frames, so it under-constrains true distance.
4. **Final seam (1):** parallel octaves into the final cadence at
   offset 32 — the peroration ends on an octave-class sonority and
   cadenza_composta opens degree 4 over degree 4 (octave class by
   construction); similar downward motion across the seam completes
   the parallel.

5. **HC cadence-bar spacing cluster (batch-wide):** spacing 31-33 at
   bars 16.3-16.4 and 21.3-21.4 in four of five batch pieces. The
   cadence register/octave coupling (bass first, soprano anchored a
   tenth-plus above, floor widened when the target sits below the
   register) lands the DOWNBEAT coupled, but the suspension-split
   soprano tail at beats 3-4 still rides an octave above the planned
   line while the bass descends to the dominant. Suspect the
   interaction between assign_octaves' nearest-previous walk and the
   suspension insertion's pos+1 preparation; diagnose with the bar-16
   octave lists in the seed-13 trace.

## Why open, not fixed in v1

Each class needs surgery inside as-built machinery (episode solver
costs/frames, exordium picker, a seam voice-leading mechanism that
does not exist yet) — exactly the calibration the v1_plan reserves for
the post-listening session (ruling 6: criteria 1-4 exist to make the
listening cheap). The structural levers landed in v1 item 5 already
cut 95 -> 12: per-mode pair gating in the driver, PL-anchored entry
octaves, register coupling, the exordium answer-contour fix, and the
instrument-span range scope.

## Resolution path

Per class: (1) rebalance the exordium picker weights or replace it
with the PL-anchored scheme; (2) a seam contract — each renderer
receives the previous section's closing sonority and avoids
similar-motion perfects at its first common offset; (3) add the
fourth to the episode solver's strong-beat dissonance set and give
HC2 a shared anchor frame; (4) follows from (2), or stagger the
cadence template's opening (bass anticipates by an eighth).

## Resolution

Closed across v1.2-v1.5; the final act is the v1.5 N6 seam contract
(OD-E, all seams), landed 2026-06-12. Classes 1 and 3 were retired
earlier (PL-anchored exordium octaves + M3 tessitura, the soft
leader-aware fallback and shared anchor frames); classes 2 and 4 —
the seam parallels — are now prevented at generation time (D010):

- The driver renders every deterministic stamp (exordium, entries,
  cadences) FIRST, then episodes in time order, threading each
  episode the previous music's closing vertical (prev_seam) and the
  adjacent next stamp's opening vertical (next_seam, render-ahead).
- Episode start: the #0017 follower re-derivation excludes
  first-knot candidates completing a D013 parallel from prev_seam
  (StartSeam).
- Episode end: the free-tail targets re-snap across the end slot's
  chord tiers, the leader's tail knot moves when the lower pitch is
  a fixed pedal, and otherwise the last follower knot moves
  (_seam_safe_final_pl / _end_seam_follower_knots); every veto is
  traced, unresolvable seams are left to the checker (D015).
- Entry starts/ends: the #0009 gate renders adjoining stamps ahead
  (_adjacent_context_notes) and judges candidates by the faults they
  ADD (_new_faults), so cadence->entry and entry->cadence seam
  parallels are rejected at selection time (the C_13 18.4 class).
- The D013 pair predicate is now a single source of truth
  (checker.piece_checker.is_parallel_perfect_pair) shared by the
  walk and every veto (L017).

With #0022 (the trillata template defect found while verifying this
finding's error map), the 5-seed batch composes with ZERO
criterion-2 errors per piece (output/n6_check, deterministic,
suite 431 green) — the first zero-error batch.
