---
id: 0249
slug: passacaglia-ground-degrees-test-red-on-master
severity: medium
disposition: open
scope: tests/variation_ground_test.py, data/genres/passacaglia.yaml, src/brief
rules: [E008]
blocked_by: []
---

# `check_passacaglia_uses_a_distinct_bass_ground` is RED on master, and has been silently

## Repro

```bash
python -m pytest tests/variation_ground_test.py -q
```

```
check_passacaglia_uses_a_distinct_bass_ground
    assert passacaglia == (1, 4, 7, 5)
E   assert (1, 7, 6, 5) == (1, 4, 7, 5)
E     At index 1 diff: 7 != 4
```

Confirmed pre-existing: it fails with the working tree at `master` and with every change of
the 2026-08-01 drain session stashed out. It is not something a recent commit introduced in
that session, and nothing in the session's scope touches ground degrees.

## Why it matters more than one red test

The test asserts TWO things and only the second fails:

```python
assert passacaglia != GROUND_DEGREES, "passacaglia must differ from the chaconne ground"
assert passacaglia == (1, 4, 7, 5)
```

The first still passes -- the passacaglia's ground IS distinct from the chaconne's -- so the
BEHAVIOUR the test's name claims to protect is intact. What has drifted is the exact
degree sequence: `(1, 7, 6, 5)` where the test expects `(1, 4, 7, 5)`.

`(1, 7, 6, 5)` is the descending tetrachord -- the passacaglia's own textbook lament bass --
and `(1, 4, 7, 5)` is not. So the likelier reading is that the DATA was corrected and the
test was not, rather than that the ground regressed. That is a doc/test-drift defect either
way (E008), and it needs the operator's ear or the corpus to say which sequence is wanted
before the assertion is simply retyped to match whatever the code emits -- retyping it is how
a test stops proving anything.

## What this finding must NOT do

Change the assertion to `(1, 7, 6, 5)` without establishing which ground is correct. A test
edited to agree with the code is not a test.

## Fix

1. Read the two grounds off the corpus (`corpus/*.db`) or the genre data and decide which
   sequence the passacaglia should carry -- the descending tetrachord is the strong prior.
2. Correct whichever of the two is wrong, in the same commit.
3. Keep the first assertion (chaconne != passacaglia); it is the invariant with content.

## Provenance

Found 2026-08-01 during the findings drain, by a targeted run over the
figuration/prelude/ground subset. Filed rather than fixed in-session because the correct
ground is a data question the drain had no ruling on, and CLAUDE.md forbids leaving a
code/test disagreement silent.
