---
id: 0223
slug: occasion-table-keeps-two-spellings-of-the-menuet
severity: low
disposition: implemented
scope: src/corpus/tools/canonical/interpret_occasion.py
rules: [A007]
blocked_by: []
---

# `interpret_occasion` normalises every spelling pair except the menuet, against its own docstring

## Repro

`interpret_occasion._FORMS` states its own contract:

> Form words ... mapped to ONE spelling so the classifier's sets are matched against a
> single vocabulary. Both spellings of the pairs the corpus actually mixes are listed
> (menuet/minuet, duet/duetto, ciacona/chaconne): normalising by guesswork is what a
> table exists to avoid.

Every pair it names obeys that except the first:

```python
"gigue": "gigue",   "giga": "gigue",        # -> one value
"duet": "duetto",   "duetto": "duetto",     # -> one value
"ciacona": "ciacona", "chaconne": "ciacona",# -> one value
"menuet": "menuet", "minuet": "minuet",     # -> TWO values
```

Measured on `canonical.db` 2026-07-31 (3/4 movements only):

| `occasion` | movements |
|---|---|
| `menuet` | 26 |
| `minuet` | 1 |

## Impact

Low but real, and it is a correctness trap rather than untidiness. A consumer following
the docstring selects `occasion = 'menuet'` and silently loses a movement; the loss is
invisible because the query succeeds. `interpret_class._DANCE` happens to list both, so
nothing downstream in Tier 2 breaks today — which is exactly why the split has survived.

It bit the first consumer that trusted the docstring: the gait probe built for #0209 had
to carry `("menuet", "minuet")` and explain why. That probe was excised with the gait
axis the same day, so no live site duplicates the pair today -- which is luck, not a fix.
The next consumer to select on `occasion` meets the same trap.

## Fix

Map `"minuet"` to `"menuet"` in `_FORMS`, as `chaconne -> ciacona` and `giga -> gigue`
already do, and drop the now-redundant `minuet` entry from `interpret_class._DANCE`.

One thing follows and must land with it, not after: **it takes a rebuild to reach the
data.** `occasion` is written by the interpret pass, so the installed `canonical.db`
keeps the old value until `tools\corpus\build_canonical.cmd` runs. Until then the code
and the DB disagree — so this is not a one-word change that can be committed on its own.

Ship the E007 fixture the change demands: a movement titled 'Minuet' and one titled
'Menuet' must land on the same occasion, and a probe asserting the corpus holds no
`minuet` rows must fail against a planted one.

## Provenance

Found 2026-07-31 while selecting the menuet population for finding #0209's gait probe.
The docstring was read first, the query written to it, and the corpus disagreed with the
docstring.

## Resolution (2026-07-31)

`_FORMS["minuet"]` maps to `"menuet"`, as `chaconne -> ciacona` and `giga -> gigue` already
did, and the now-unreachable `"minuet"` member is dropped from `interpret_class._DANCE`.
`INTERPRET_VERSION` 2.1.0 -> **2.2.0**, with the reason in the version log: labels move,
which is what `run_date` exists to mark.

Both comments were rewritten to state the RULE rather than restate the list -- both
spellings are KEYS, exactly one is the VALUE, every value is its own fixed point -- because
the table's comment was already correct and the table simply did not obey it. A comment
that describes the intent is not a guard.

### The compensating duplicate was the real reason this survived

`_DANCE` listing BOTH spellings is why nothing downstream ever broke, and therefore why the
split lasted. That is worth naming as a shape: **a set member that cannot fire is not
harmless -- it silently absorbs a vocabulary split instead of exposing it.**
`check_the_dance_set_holds_no_unreachable_member` now fails if one is reintroduced.

### Falsifiability (E007)

New `tests/corpus/interpret_occasion_test.py`, 5 checks, pure -- no corpus needed.
`check_the_mixed_spelling_pairs_collapse_to_one_value` is the reject fixture and was PROVEN
to reject: replayed against the pre-fix table it fails on the first pair
(`_FORMS['menuet'] == 'menuet'` vs `_FORMS['minuet'] == 'minuet'`), while every other pair
passes. `check_every_canonical_spelling_is_its_own_fixed_point` generalises the contract to
the whole table so the next pair cannot drift the same way.

One honesty note recorded in the test itself: the unreachable-member check is **not** a
reject fixture for the original defect. Pre-fix, `minuet` was itself a `_FORMS` value, so
the set difference was empty and that check passed. It guards reintroduction, and the
docstring says so rather than claiming a falsification it does not have.

### The data reach is a REBUILD, and it cannot be in this commit

The Fix asks for the rebuild to land WITH the change. It cannot, and the reason is
structural rather than a shortcut: `occasion` is written by the interpret pass; the corpus
DBs are **main-checkout only**; and only the `src/corpus/tools/canonical/` pipeline may
write `canonical.db`. Running this branch's interpret over the main checkout's DB would be
a worktree writing the shared corpus -- exactly what that rule forbids -- and running the
MAIN checkout's CLI would execute the old code, which does not contain this fix.

So the order is forced: merge, then rebuild from the main checkout.

```
tools\corpus\build_canonical.cmd
```

(or `canonical_interpret_cli.py --db corpus\canonical.db` followed by
`canonical_certify_cli.py`). Expected delta, measured on the installed corpus 2026-07-31:
`tMovementClass.occasion` **menuet 28 -> 29, minuet 1 -> 0**; no form, texture or idiom
label moves, because both spellings already took the same `_DANCE` branch. Until that runs
the code and the DB disagree, and the version bump is what makes that disagreement legible
rather than silent.
