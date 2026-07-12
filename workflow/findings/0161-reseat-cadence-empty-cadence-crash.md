---
id: 0161
slug: reseat-cadence-empty-cadence-crash
severity: high
disposition: implemented
scope: src/driver_cadence_reseat.py, src/driver.py
rules: [D002]
blocked_by: []
---

# reseat_cadence_seams crashes every zero-shared-cadence genre (compose_fortspinnung down)

The #0150 final-cadence octave reseat (`reseat_cadence_seams`, added in
`60b2478`) is called UNCONDITIONALLY from the driver (`driver.py:254`) and its
first act is `final = max(plan.cadences, key=...)` (`driver_cadence_reseat.py:122`).
A through-composed genre whose only close is INTERNAL to its own body takes ZERO
shared cadences — `FortspinnungModel.plan_spine` returns `[]` (the tour's own PAC
is the single close, not a shared `CadenceSpec`) — so `plan.cadences` is empty and
`max()` raises `ValueError: max() iterable argument is empty`. The whole
`compose_fortspinnung` entry point (and any zero-shared-cadence compose) is down on
`master`/`maurice` @ `60b2478`.

This slipped through because #0150 touched the imitative cadence seam and its
targeted tests were imitative (fughetta/ricercar) — genres that DO carry shared
cadences. The fortspinnung path was never exercised for the new unconditional call.

## Repro

`master` @ `60b2478` (or later, before this fix):

```
compose_fortspinnung(home_key="C", seed=42)
# ValueError: max() iterable argument is empty
#   driver_cadence_reseat.py:122  final = max(plan.cadences, key=lambda c: c.bar)
```

`tests/fortspinnung_model_test.py::check_fortspinnung_plan_has_no_shared_cadence_and_tiles_the_bars`
(which calls `compose_fortspinnung`) errors on the same line.

## Resolution

`reseat_cadence_seams` early-returns when `plan.cadences` is empty — there is no
final cadence stamp to finalise, so the reseat is a no-op (matching its existing
"no-op on a reachable cadence" contract). Canonical defensive early-return, before
the empty `max()`. Byte-identical for every genre that DOES carry a shared cadence
(the guard is False there).

Falsifiable fixture: `tests/driver_cadence_reseat_test.py::check_reseat_is_a_noop_when_there_is_no_shared_cadence`
— an empty-cadence plan makes the function a no-op (revert the guard and it raises
the empty-`max()` ValueError). Verified: `compose_fortspinnung(C, 42)` composes
again (537 notes / 27 bars / 0 cadences); the reseat-with-cadence paths
(`imitative_seam_leap_test`, fughetta/ricercar) stay green.

Filed and fixed on `s/fs-reseat-guard` (off `master` @ `60b2478`), SEPARATE from the
#0152 fortspinnung convergence (which is off the older `8024c34`, where this bug does
not exist). Not merged — left for the operator to integrate alongside #0152.
