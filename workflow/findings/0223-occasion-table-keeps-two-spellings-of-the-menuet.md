---
id: 0223
slug: occasion-table-keeps-two-spellings-of-the-menuet
severity: low
disposition: open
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
