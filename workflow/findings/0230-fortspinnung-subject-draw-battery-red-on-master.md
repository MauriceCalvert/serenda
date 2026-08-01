---
id: 0230
slug: fortspinnung-subject-draw-battery-red-on-master
severity: medium
disposition: implemented
scope: tests/fortspinnung_subject_draw_test.py
rules: [E007, E003]
blocked_by: []
---

# All four checks of `fortspinnung_subject_draw_test` have been red on `master`, undocumented

## Repro

From the MAIN checkout, on pristine `master`:

```bash
.venv\Scripts\python.exe -m pytest tests/fortspinnung_subject_draw_test.py -q
```

```
4 failed in 1.61s
TypeError: draw_seatable_subject() missing 2 required keyword-only arguments: 'seats' and 'what'
```

Every failure is that one line, at the first call of each check. It fails in 1.6 seconds, so
this is not a slow test nobody runs -- it is a fast one nobody runs.

## Root cause: the gate grew two required arguments and its battery did not

`composition_model/fortspinnung_subject_draw.draw_seatable_subject` takes five keyword-only
arguments today:

```python
def draw_seatable_subject(*, brief, subject_source, tracer,
                          seats: Callable[[GeneratedSubjectPair], bool], what: str)
```

`seats` is the caller's re-draw predicate and `what` names the requirement in the trace and in
the exhaustion assert. Both are REQUIRED and neither existed when the battery was written, so
all four calls are three-argument.

## Why it matters more than four red checks

This is the falsifiable guard on the **re-draw budget** -- the mechanism that keeps a genre
composing when its natural subject does not seat. Its own check names say what is unguarded:

- `check_seating_seed_is_drawn_once_and_unchanged` -- the byte-identity of the natural draw;
- `check_spin_model_over_reaching_seed_is_redrawn` -- that an over-reaching cell IS redrawn;
- `check_exhausting_the_redraw_budget_asserts_with_a_fix_message` -- that exhaustion fails
  loudly rather than silently composing something else.

That third one matters right now: [#0229](0229-drawn-cell-reach-leaves-no-octave-headroom-in-the-figure-compass.md)
proposes scoring cells on reach, and the enumeration behind it found 14 of 60 seed/key
combinations with no seatable cell under a stricter gate. The behaviour those checks guard is
exactly what a reach rule would lean on, and it is currently unguarded.

## Fix

Repoint the four calls to pass `seats` and `what`. The predicate each check needs is already
implied by its own name -- an always-true `seats` for the byte-identity check, a reach-rejecting
one for the redraw check, an always-false one for the exhaustion check -- so this is a test
repair, not a redesign.

Then check the same drift elsewhere: `git grep -n draw_seatable_subject` to confirm no other
caller is stale.

## Provenance

Found 2026-08-01 while running the figuration batteries as the gate for the #0177 seam veto.
Not caused by that work -- verified by running this module against pristine `master` in the main
checkout, where it fails identically. It has simply never been in anyone's targeted run.

## Resolution (2026-08-01)

The four calls now pass `seats` and `what`. **4 passed** (was 4 failed).

Each check got the predicate its own name implies, rather than one blanket lambda:
`check_seating_seed_is_drawn_once_and_unchanged` and the kopfmotiv re-draw check take
`kopfmotiv_seats`; the spin-model re-draw check takes both gates, matching what it asserts on
the result; the exhaustion check takes both.

The exhaustion check earned its keep on the way past: it asserts the failure message NAMES the
requirement, so a `what` of `"test: kopfmotiv seats"` made it fail with

> Expected regex: 'both seat' -- Actual: "no subject satisfying [test: kopfmotiv seats] in 12
> deterministic re-draws from seed 7 ..."

That is the check working. `what` is not decoration -- it is the sentence that tells whoever
hits the re-draw budget what was being asked for -- so it now reads "kopfmotiv and spin model
both seat".

`git grep draw_seatable_subject` finds TWO other callers, not one, and both already pass
`seats` and `what`: `composition_model/fortspinnung.py:138` and
`composition_model/prelude_derivation.py:191`. This battery was the sole stale site -- which is
the shape of the defect: production followed the signature change, its test did not, and
nothing ran the test to notice.
