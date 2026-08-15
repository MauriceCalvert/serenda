---
id: 0249
slug: passacaglia-ground-degrees-test-red-on-master
severity: medium
disposition: superseded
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

## Resolution — SUPERSEDED by M010 (2026-08-15)

Every object this finding names is gone. `tests/variation_ground_test.py` was **deleted**
at `ca21c0b0` ("law(M010): no code hard-codes a genre — the roster culls to 7, tests
follow"), which is M010 working as written: *"a test that cannot be written without naming
a particular genre is testing the genre, not the engine, and is deleted rather than
repointed."* `data/genres/passacaglia.yaml` went with the cull — the roster is now
bourree, canon, hornpipe, invention, minuet, prelude, sarabande. The repro cannot be run
and the red test no longer exists.

The surviving `GROUND_DEGREES` is `(1, 4, 5, 1)` in `constants_figuration.py` — neither
sequence this finding argues between — reachable only as the default for a brief's
`ground` override (`brief_resolver.py:199`). `passacaglia` now survives solely as a
**corpus genre label** (`genre_vocabulary.yaml`, `interpret_class.py`, `genre_length.yaml`),
which M010 names as a different namespace entirely.

**The one thing worth keeping**, if a ground genre ever returns to the roster: the strong
prior is that a passacaglia carries the **descending tetrachord** `(1, 7, 6, 5)` — the
lament bass — and that it must differ from the chaconne's ground. That is a corpus
question to settle at the time, not a test to retype. Closed as superseded rather than
wontfix: the defect was real, the ground under it moved.
