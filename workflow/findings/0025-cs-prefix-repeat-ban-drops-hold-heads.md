---
id: 0025
slug: cs-prefix-repeat-ban-drops-hold-heads
severity: medium
disposition: implemented
scope: subject_generator/solver.py, subject_generator/countersubject.py
rules: [D010, D015]
blocked_by: []
---

# CS solver's repeated-degree ban fights a hold-based fixed prefix

## Context (Phase S Step 2 downstream no-repeat audit)

The Phase S no_repeat interest-gate waiver (v1_5 OD-A) admits head
gestures whose opening repeats a degree -- holds (`rhythmic_dotted_4`,
`rhythmic_repeated_accel`) and double-holds (`rhythmic_hammer`-class).
Before enabling that waiver, every consumer reachable from a selected
KopfmotivCandidate was audited for an assumption that adjacent degrees
differ. The audit below records each assumption and whether a
repeated-note head breaks it.

## Audit: consumers of kopfmotiv degrees vs. a hold-based head

| site | assumption | breaks on a hold? |
|---|---|---|
| `kopfmotiv._passes_degree_filters` gate 1 | adjacent degrees differ | this IS the waived interest gate (intended) |
| `continuation._extract_km_intervals` | none -- emits interval 0 for a hold | no |
| `continuation` cross-zone check `d[k]==d[k+2]` | bans oscillation, not adjacency | no (a hold is `d[k]==d[k+1]`) |
| `solver` figure matching (km intervals) | `_VALID_PAIRS_BY_INTERVAL.get(0, [])` -> figure unplaced | no (graceful: term simply unrewarded) |
| `solver` fort/kad repeat ban (497-500) | newly generated zone notes differ | no (km is fixed data, not solved here) |
| `solver` CS ADJACENT repeat ban on the FIXED prefix (500) | adjacent prefix degrees differ | YES -- contradicts the fixed hold -> CS infeasible |
| `solver` CS k+2 OSCILLATION ban on the FIXED prefix (498) | prefix degrees k, k+2 differ | retained by design (see Resolution) -- a double-hold / oscillating head still dies here |
| `transform.apply_transform` (inversion) | none -- a hold inverts to a hold | no |
| `transform._adjust_for_consonance` / `_preserves_contour` | `degree_distance==0` handled | no |
| `objective.score_kopfmotiv` / `_score_melodic_quality` | `min(raw, 7-raw)` etc. handle 0 | no |
| `objective.compute_fragmentation_score` | step-distance maths handle 0 | no |
| `cells` / `cell_tables` | length asserts only | no |
| `metre.degree_sounding_at`, `harmony.degree_distance` | index/0-safe | no |
| `answer_generator` (mutation point, transposition) | per-degree, repeat-agnostic | no |
| `exordium_recipe._answer_pitch_levels`, `subject_writer.degrees_to_midi_with_octave` | degree/pl consistency (L025) | no (verified by the #0021 regression) |
| `checker.piece_checker` | repeated pitch is oblique motion (explicit) | no |
| `episode_solver` HC1 anti-stasis | newly generated episode notes only | no (subject material flows as pitches/cells) |

NO site ASSERTS or aborts on a hold head: every consumer either treats a
repeated degree gracefully or only length-asserts. The single breaking
site is the CS solver's generative ADJACENT repeated-degree ban
(`solver.py` 500) applied to the fixed prefix.

## Repro

The transformed CS kopfmotiv (an inversion of the subject kopfmotiv)
preserves a hold: a hold-based head's inverted prefix still has
`prefix[k] == prefix[k+1]`. The solve fixes `d[k] == prefix[k]`, then the
generative ban adds `d[k] != d[k+1]` over the same indices -- a direct
contradiction:

```
SolverContext(zone_tag="cs", prefix_degrees=[1, 1], ...)
-> solve_pitch_sequence(...) == None   # infeasible, pre-fix
```

A hold-based head therefore never completes a pair: its CS is always
infeasible, so it is silently dropped. That is a D015 violation in spirit
-- a repeated-note head is legal music, not an instability -- and it
would make the no_repeat waiver deliver nothing (every hold head dies at
the pair stage rather than reaching audition).

## Resolution

Implemented (Phase S Step 2). `solver.py` 500 now exempts a prefix-internal
ADJACENT pair from the repeated-degree ban ONLY when that pair actually
repeats in the fixed prefix data:

```
if k + 1 < prefix_len and ctx.prefix_degrees[k] == ctx.prefix_degrees[k + 1]:
    continue
```

The prefix is given data -- the transformed CS kopfmotiv -- so the
generative ADJACENT ban must not contradict it, exactly as the #0021
span-table carve-out treats prefix-internal transitions as facts. This
matches the no_repeat interest gate, which is itself adjacent-only.

The k+2 OSCILLATION ban (`solver.py` 498) is NOT carved out. It is
load-bearing for byte-identity: `transform._adjust_for_consonance` can
shift a CS-kopfmotiv degree by a step and leave a k+2 oscillation
(`prefix[k] == prefix[k+2]`, e.g. `[1, 3, 1]`) in a perfectly ordinary v8
prefix; the solver's rejection of such a prefix is part of v8 behaviour
(klage_am seed 2026 at gesture_pool_bias 0 selects a different subject
because of it). Relaxing it changed that seed's output, so it stays. A
double-hold / oscillating head therefore still dies at the CS oscillation
ban -- a documented, reportable funnel outcome, distinct from the
adjacent-only no_repeat waiver.

Byte-identity safety: the adjacent exemption fires only on an ACTUAL fixed
adjacent repeat. The v8 path's prefix never has an adjacent repeat
(no_repeat gate active; inversion preserves distinctness;
`_adjust_for_consonance`'s contour guard never creates one), so no
constraint is skipped and the model is built identically. Formally
re-verified at Step 3: all of seeds 42/7/13/99/2026 byte-identical to v8
master at gesture_pool_bias 0 AND 1.0. With the fix, `prefix_degrees=[1, 1]`
solves to `[1, 1, 3, 5]` (hold preserved, pitch levels degree-consistent)
while `[1, 3, 1]` stays infeasible. Unit tests in
`tests/cs_prefix_hold_test.py`.

GATE clean: the no_repeat (adjacent) waiver may be enabled at Step 5.
