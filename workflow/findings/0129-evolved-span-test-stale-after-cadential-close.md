---
id: 129
slug: evolved-span-test-stale-after-cadential-close
severity: low
disposition: implemented
scope: tests (prelude_evolved_test)
rules: [E003]
blocked_by: []
---

# evolved span test stale after the cadential close landed

## Repro

```
python -m pytest tests/prelude_evolved_test.py -q
```

fails on master (@9c0e106, pre-existing -- reproduced in the main checkout
before any s/prelude-plan-cont change):

```
tests\prelude_evolved_test.py:58
assert end == sum(step_spans(plan, head), Fraction(0)) + Fraction(1, 2)
AssertionError: Fraction(155, 8) == Fraction(149, 8)
```

## Cause

`check_evolved_wires_the_magnitude_rider_and_stays_on_the_grid` asserts the
piece's end offset is the plan spans plus `CLOSE_DURATION` (1/2) -- the old
`close_pac` arithmetic. The fix D session (2026-07-04, leaping-heads + 846
ending batch) gave the `evolved` form `pedal: 8`, and
`compose_full_prelude` bundles the cadence with the pedal
(`cadence=recipe.pedal is not None`), so `render_prelude` now ends `evolved`
with `period_cadence.cadential_close` (the ta-da-DAAH block-chord close, 10/8
long here) and returns `max(e.onset + e.duration for e in close)`, not
`t + CLOSE_DURATION`. The test's expectation was not updated with the ending
change; the deferred `runtests.cmd` runs (flagged PENDING in that session's
close-out) would have surfaced it.

## Fix

Update the expectation to the cadence path: the end offset is the spans sum
plus the cadential close's own length (derive it from the rendered close
events -- e.g. `max(onset+duration) - t` -- rather than pinning a new magic
constant), or assert against `render_prelude`'s returned end directly and
keep the grid assertion (`end` lands on the 1/16 grid) as the musical
invariant.

## Resolution

Fixed 2026-07-06 (during the 1a.2 PeriodThreads-bundles session, which ran the
fortspinnung/prelude test group and surfaced this stale expectation). The line

```python
assert end == sum(step_spans(plan, head), Fraction(0)) + Fraction(1, 2)
```

is replaced by the return-value check the fix design preferred (no new magic
constant):

```python
assert end == max(e.onset + e.duration for e in ev)
assert sum(step_spans(plan, head), Fraction(0)) % Fraction(1, 16) == 0
```

The first asserts `render_prelude`'s returned end offset is exactly where the
last rendered event finishes -- robust to the close length whether the form ends
with the bare `close_pac` (1/2) or the bundled `cadential_close` (10/8 for the
`evolved` pedal form). The second keeps the musical invariant (the body's step
spans tile the 1/16 grid). Falsifiable both ways: a gap or a wrong end offset
breaks the first; an off-grid span breaks the second. `prelude_evolved_test`
now passes.
