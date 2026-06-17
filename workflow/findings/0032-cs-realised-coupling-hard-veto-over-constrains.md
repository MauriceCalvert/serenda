---
id: 32
slug: cs-realised-coupling-hard-veto-over-constrains
severity: medium
scope: subject_generator/solver, subject_generator/countersubject, subject_generator/harmony
rules: [D008, D013]
disposition: implemented
blocked_by: []
---

# The #0028 realised-pitch coupling, encoded as a hard CP-SAT veto (Step 8c), over-constrains the CS solve to infeasibility for gesture subjects that have abundant clean CS

## Repro

Master (#0028 closed by 40c3681, the Step-8c hard forbidden-set):

```
# seed 2026, Freude C, gesture triadic_ascending_3 (km 1,3,5)
python tools/lab/_falsify_cs.py 2026        # widened-cap reproducer
#   -> 34 CS sampled, 21 realised-clean, 7 clean within the first 10 feasible
# yet a production generate() drops the gesture:
#   DEBUG: "CS1 infeasible for subject (1, 3, 5), skipping"  (repeated)
#   RESULT gesture=None
```

The pre-8c code (no veto) had this same CS *feasible* (dropped only later at
the statement walk). So Step 8c turned feasible-with-21-clean-options into
*no feasible CS at all*. Raising the rhythm cap (40 -> 400) does not recover
it: the hard veto, jointly with the solve's other hard constraints
(tessitura, line-span, junction, consonance), leaves the model empty.

## Cause

#0028's fix (`solver._add_realised_parallel_constraints`, "Step 8c") enforced
D013 over the realised pitch surface as **hard ForbiddenAssignments** inside
the CS CP-SAT model. A hard veto can eliminate the *entire* feasible region —
including the many realised-clean CS that exist — when it interacts with the
other hard constraints. It recovered seeds 44/99 but regressed seed 2026 from
feasible to infeasible. (It was also incomplete in the other direction: the
widened-cap reproducer on master still observed realised-dirty solutions
slipping through for some rhythms.) This is the #0023/#0028 "naive solver-side
patch regresses other cases" risk, realised.

## Resolution

Moved the realised-pitch D013 enforcement from a SOLVE-time hard veto to a
SELECTION-time filter — generate-and-test, the operator's design:

1. **Removed** Step 8c and `_add_realised_parallel_constraints` from
   `solver.py`. `FixedVoice.pitch_levels` is retained (the filter reads it).
2. **Added** `harmony.realise_statement_voices` — the single realisation both
   the pair gate (`generate._pair_statement_faults`, refactored to call it,
   byte-identical) and the CS filter now share, so no rule/realisation
   duplication.
3. **Added** `countersubject._cs_realised_clean` and wired it into
   `_solve_best_cs_safe`: for a gesture-led solve (every fixed voice carries a
   `pitch_levels` contour) solve freely, DECLINE any CS whose realised
   statement walk (the `check_piece` authority, filtered to `parallel_perfect`
   / `unprepared_dissonance`) has a fault, and pick best-by-score among the
   clean survivors. Early-exit on the CLEAN count; drop the rhythm-candidate
   cap for this path (a wide head's clean CS can sit past the
   complementarity-preferred rhythms, and measured end-to-end, searching wider
   is FASTER overall because a CS that succeeds spares the 30-attempt
   subject-regeneration retry loop). Drop the gesture (existing L021 warning)
   only when no clean CS exists.

A selection filter can never make a clean-feasible CS disappear; a hard veto
can. That is the whole fix.

### Verification

- `python -m pytest -q`: **475 passed, 1 xfailed**. Replaced the 8c solver
  test with a falsifiable filter test
  (`check_cs_realised_clean_declines_parallel_keeps_clean`: declines a
  parallel-fifth CS, keeps an oblique one).
- **Byte-identical for non-gesture pieces** by construction: enumerated
  subjects carry no `pitch_levels` -> `coupled` is False -> cap kept, filter
  skipped; the removed Step 8c was already a no-op for them
  (`if not fv.pitch_levels: continue`). The baseline tests in the suite pass.
- Gesture rendering at generate() (Freude): seed 44 `triadic_ascending_3`
  (master: dropped via 8c-infeasibility -> now renders), seed 99 (parity),
  seed 42 `dance_bourree_upbeat` (master: enumerated -> now a gesture that
  also COMPOSES). seed 2026's CS is no longer infeasible (regression fixed);
  it still drops the gesture downstream for a non-#0028 reason.
- Compose parity/better: seed 42 newly composes as a gesture piece; seeds
  7/13/2026 compose (enumerated); seed 44 fails compose on BOTH master and
  this branch (a pre-existing episode-planner issue -> [[0033-episode-planner-kopfmotiv-skeleton-unviable-for-gesture-pairs]]).

Reproducer kept: `tools/lab/_falsify_cs.py`. Supersedes the Step-8c
implementation of [[0028-allowlisted-gestures-hit-d013-in-statement-walk]].
