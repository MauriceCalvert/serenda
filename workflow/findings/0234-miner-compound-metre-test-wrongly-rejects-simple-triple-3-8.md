---
id: 0234
slug: miner-compound-metre-test-wrongly-rejects-simple-triple-3-8
severity: medium
disposition: implemented
scope: src/subject_mining/mine.py, src/theory/metre.py
rules: [A007, L017, A001]
blocked_by: []
---

# `mine_pair` rolls its own compound-metre test and it contradicts `is_compound_metre`

`src/subject_mining/mine.py:68-70` decides compound metre inline:

```python
metre: tuple[int, int] = (header_int(header, "timenum", 4), header_int(header, "timeden", 4))
if metre[1] == 8 and metre[0] % 3 == 0:
    return None  # compound metre: the cadence engine has no realisation
```

`3 % 3 == 0`, so **3/8 is rejected as compound**. The project's single source of truth
says the opposite, in its docstring and in its guard
(`src/theory/metre.py:38-44`):

```python
def is_compound_metre(metre: tuple[int, int]) -> bool:
    """True for a compound metre, whose beat is a dotted note spanning THREE
    sub-units (6/8, 9/8, 12/8, 6/16 ...). Simple triple 3/8 (a single beat,
    numerator 3) is NOT compound. ..."""
    num, den = metre
    return den in (8, 16) and num % 3 == 0 and num > 3
```

The miner's copy drops `num > 3` and the `den in (8, 16)` widening. Two predicates for one
concept, disagreeing (A007/L017), with the wrong one deciding what the engine may compose.

## Repro

`corpus/canonical.db`, the 15 two-part Inventions:

```sql
SELECT w.catalog_number, m.time_num || '/' || m.time_den, m.key_sig
FROM tWork w JOIN tFile f ON f.work = w.ID JOIN tMovement m ON m.file = f.ID
WHERE w.catalog = 'BWV' AND CAST(w.catalog_number AS INTEGER) BETWEEN 772 AND 786
  AND m.preferred = 1 ORDER BY CAST(w.catalog_number AS INTEGER);
-- 774 | 3/8 | D      <- rejected as "compound"
-- 777 | 3/8 | E      <- rejected as "compound"
-- 781 | 9/8 | G      <- correctly rejected
-- 783 | 12/8| A      <- correctly rejected
```

BWV 774 and 777 are simple triple. `is_compound_metre((3, 8))` returns `False`;
`mine_pair` rejects them anyway. Of the eight major-key Inventions, this halves the
minable set from six to four.

## Fix

Import and call the canonical predicate; delete the inline copy.

```python
from theory.metre import is_compound_metre
...
if is_compound_metre(metre=metre):
    return None  # compound metre: the cadence engine has no realisation
```

Ship it with a fixture the old predicate rejects and the new one accepts -- a 3/8
exposition -- and one both reject (9/8), so the checker can fail (E007).

## Not fixed by this

The stated reason for the exclusion ("the cadence engine has no realisation" for compound
metre) is untouched and still correct for 6/8, 9/8, 12/8. This finding only stops 3/8
being caught by a test that was never meant to catch it.

## Notes

Found while scoping the Bach-vs-engine divergence experiment on the 2-part Inventions
(rung R1, subject injection), where the minable slice is the experiment's population.

## Resolution (2026-08-01)

`mine_pair` calls `theory.metre.is_compound_metre`; the local copy is deleted. The
stated reason for the exclusion -- the cadence engine has no compound realisation -- is
untouched and still refuses 6/8, 9/8 and 12/8.

### Falsifiability (E007)

A synthetic 2-voice exposition is built once and re-metred per check: a rising hexachord
answered an octave below against a descending countersubject, so the pair is D013
parallel-clean by CONTRARY MOTION rather than by luck, and diatonic in C so no chromatic cap
is in play. Five checks:

- a **control** in 4/4, so a `None` from a metre check below is refusing the METRE and not
  some other flaw in the fixture;
- 3/8 mines (it did not before);
- 6/8, 9/8, 12/8 are still refused -- the reject fixtures, so the fix cannot have widened
  the gate to everything;
- the two predicates are asserted to have DISAGREED on 3/8, kept as the record of the
  divergence now that the copy is gone;
- `check_the_fixture_flips_under_the_deleted_predicate` restores the deleted copy by
  monkeypatch and asserts the fixture flips with it -- 3/8 `True -> False`, 9/8 `False ->
  False`, 4/4 `True -> True`. Measured: exactly that. This is the check that proves the
  fixture DISCRIMINATES rather than passing because `mine_pair` accepts nearly anything, and
  a fixture that stopped separating the two predicates fails it instead of passing quietly.

### What this does NOT do -- BWV 774 and 777 still cannot be mined

The finding claims the fix "buys back BWV 774 and 777", and that is true only of this gate.
Two further blockers stand between a canonical movement and `mine_pair`, both recorded on
**#0235**:

- there is no `canonical.db` -> `.note` writer, so no fixture for either invention exists
  (`data/mined_subjects/` holds three files, none of them an invention);
- `canonical_reader._read_header` emits no `inferpitch`/`infermode`, and `_major_root`
  returns None unless `infermode == 'major'`, so a canonical-derived header is refused
  before the metre is ever read.

So the honest statement is that 3/8 is no longer refused *for being compound*. Whether those
two inventions mine is a separate question and is not answered here.
