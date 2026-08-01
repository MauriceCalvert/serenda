---
id: 0234
slug: miner-compound-metre-test-wrongly-rejects-simple-triple-3-8
severity: medium
disposition: open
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
