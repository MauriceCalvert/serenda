---
id: 0319
slug: cadence-octaves-test-stale-vs-retrieved-final
severity: low
disposition: implemented
scope: tests/formal_planner_test.py, src/planner/cadence_planner.py
rules: [E008]
blocked_by: []
---

# `check_plan_octaves_present_for_active_voices` is stale vs the retrieved final cadence

## Repro

On `master` (and every branch off it):

```
.venv/Scripts/python.exe -m pytest tests/formal_planner_test.py::check_plan_octaves_present_for_active_voices -q
```

fails at `tests/formal_planner_test.py:632`:

```python
for c in plan.cadences:
    assert sorted(c.octaves) == [0, 1]
```

`AssertionError` — one cadence's `octaves` is empty (`sorted(c.octaves) == []`, so the RHS
`[0, 1]` "contains 2 more items").

## Root cause — the test predates cadence retrieval, not a planner bug

The failing cadence is the **retrieved final**. `cadence_planner.py:136` constructs it with
`octaves={}` **by design**:

```python
bars=retrieved.bars, octaves={}, template=None, slot=slot,
```

and `domain_cadence.CadenceSpec` documents (line ~50) that the retrieval path "ignores
template/octaves/soprano_close above" — a retrieved final draws its register from the mined
Bach gesture, not from a per-voice octave template. This is the CADENCE-RETRIEVAL landing
(`ffc2cbe4`, "running final = a REAL Bach gesture"): the running default genre now closes on a
retrieved final, whose `octaves` is legitimately empty.

`check_plan_octaves_present_for_active_voices` was written for the template-cadence era, when
every cadence carried `octaves` for both voices. It was **not updated in `ffc2cbe4`** — stale-test
drift (a green gate never ran it, or ran a subset). The assertion is now false for any plan whose
final is retrieved (i.e. the default genre).

## Fix (its own session)

Exempt the retrieved cadence from the octaves assertion — a retrieved cadence is identified by
`template is None`. Assert `sorted(c.octaves) == [0, 1]` only for TEMPLATE cadences; for a
retrieved cadence assert instead that it carries the retrieval fields it actually uses (so the
test still has teeth on the retrieval path). Confirm against `cadence_planner` for the exact
retrieved-cadence discriminator before writing the guard; do not merely delete the assertion.

## Scope note

Pre-existing on `master`; unrelated to the #0318 voice-crossing law or the #0314 episode work.
Surfaced while running the episode/planner test subset at the #0314 gate. Filed, not fixed inline
(separate concern, would bloat an unrelated change).

## Resolution

`check_plan_octaves_present_for_active_voices` now discriminates on `template is None`
(the retrieved-cadence marker confirmed in `cadence_planner._retrieved_final_spec`, which
builds the retrieved final with `octaves={}, template=None, retrieved=<gesture>`). Template
cadences keep the `sorted(c.octaves) == [0, 1]` assertion; retrieved cadences assert
`octaves == {}` **and** `retrieved is not None`, so the test still has teeth on the
retrieval path rather than merely dropping the check. Test passes.
