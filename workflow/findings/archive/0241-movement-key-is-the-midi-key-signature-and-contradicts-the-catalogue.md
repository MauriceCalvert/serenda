---
id: 0241
slug: movement-key-is-the-midi-key-signature-and-contradicts-the-catalogue
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/plan_metre.py, src/corpus/tools/canonical/file_plan.py, src/corpus/tools/canonical/canonical_schema.py, src/corpus/tools/canonical/canonical_views.py
rules: [L017, L021]
blocked_by: []
---

# `tMovement.key_sig` is the MIDI key-signature byte and contradicts the catalogue in 40% of works

## Repro

BWV 775 is the Invention No. 4 **in D minor** (Wikipedia,
*Inventions and Sinfonias*; and the project catalogue agrees). The corpus labels
it C:

```
sqlite3 corpus/canonical.db "SELECT ID, catalog_number, movement_title, title_authority,
                                    key_sig, sourceFile FROM vMovement WHERE catalog_number='775'"
```

```
ID              13
catalog_number  775
movement_title  No.4 in D, BWV775            <- filename, mode dropped
title_authority filename
key_sig         C                            <- should be D minor
sourceFile      E:\Music\midi\Bach\2_Part Inventions, BWV772-786 - No.4 in D, BWV775.mid
```

The truth is one join away and already correct: `tWork.work_key` reads
`'D minor'`. Both movement-level surfaces a reader would reach for --
`key_sig` and `movement_title` -- are wrong, and neither carries anything that
says so.

## Root cause

`catalogue_parse.py` parses the catalogue's key into
`CatalogueMovement.movement_key` and `CatalogueWork.work_key`. `file_plan.py:142`
then calls `plan_metre` with **only** `record.time_sig`:

```python
metre=plan_metre(time_sigs=time_sigs, key_sigs=key_sigs, tick_lo=tick_lo,
                 tick_hi=tick_hi, ppq=parse.ppq,
                 from_catalogue=catalogue_metre(
                     None if record is None else record.time_sig)),
```

`record.movement_key` is parsed and then dropped on the floor. So `plan_metre`
has nothing but the MIDI key-signature meta event, and returns it raw in all
three of its return branches:

```python
key_sig=None if key_row is None else key_row.key,
```

Metre, in the same function, gets the opposite treatment: catalogue first, MIDI
second, `authority` recorded so no consumer has to guess. The key gets neither
the catalogue nor an authority. `tMovement` carries `ordinal_authority`,
`title_authority` and `metre_authority` -- three fields whose whole purpose is
to name a fact's provenance -- and the key, the most consequential classifying
fact a movement has, is stored bare.

That asymmetry is the defect. The wrong `C` on BWV 775 is one symptom of it.

The MIDI byte cannot carry the fact even in principle:

- **It is a signature, not a key.** E-flat major and C minor are both "3 flats".
  Where the sequencer left the mode flag at zero the two are indistinguishable --
  measured: BWV 526, 528, 537 and 538 each have two source files that disagree
  exactly this way (`Eb` vs `Cm`, `C` vs `Am`).
- **Its absence is indistinguishable from C major.** A file that states no key
  signature yields the sequencer's zero-accidental default. 223 of 1322
  preferred movements are labelled exactly `C`.

## Measurement (built corpus, 2026-08-01)

Restricted to the 184 single-movement works where the catalogue states one clean
major/minor key, so a work/movement comparison is sound:

| | count |
|---|---|
| `key_sig` agrees with the catalogue | 110 |
| **`key_sig` contradicts the catalogue** | **74 (40%)** |
| `key_sig` NULL | 29 |
| catalogue key modal or ambiguous | 1 |

Independently of the catalogue, **352** (work, ordinal) pairs have two source
files that disagree with each other on `key_sig` -- an internal contradiction
that needs no external authority to demonstrate.

Sample contradictions: BWV 775 `D minor`→`C`, BWV 578 `G minor`→`Bb`,
BWV 1043 `D minor`→`F`, BWV 1058 `G minor`→`C`, BWV 106 `E♭ major`→`C`,
BWV 170 `D major`→`A`, BWV 201 `D major`→`Bb`.

## What is NOT wrong

- `docs/Tier6_Reference/bach_catalogue.yaml` is **correct** for all 30 Inventions
  and Sinfonias (BWV 772-801), verified line by line against Wikipedia.
- `tWork.work_key` is **correct** for all 30.
- The degree/harmony layer is **not** affected: `decorate_key.py` already refuses
  `key_sig` in terms, and reads `tWork.work_key` instead. Its docstring records
  the same measurement from 2026-07-30. That refusal is currently the only thing
  standing between this field and the analysis.

So there is nothing to correct in the catalogue, and no Wikipedia edit reaches
this defect.

## Resolution

Operator ruling 2026-08-01: give the key the metre's treatment, and leave
`key_sig` where it is. Implemented as such.

**`plan_key.py`** (new, pure) returns `KeyPlan(key, authority)`, ranked exactly as
`plan_metre` ranks the metre: catalogue first, MIDI second, withheld third.
`key_from_signature` converts a mido key-signature name into the catalogue's
engraved spelling so `decorate_key.parse_key` reads one dialect and not two
(L017), and throws on a byte it does not understand rather than defaulting
(L021) -- defaulting is what put `C` on BWV 775.

**`file_plan._catalogue_key`** resolves which catalogue key applies. A movement
record's own key is the direct answer; failing that the WORK's key is used only
where the work IS that movement -- the catalogue divides it into no movements
AND the file plans exactly one. Both halves are load-bearing: handing a work key
to every movement of a divided work would give a cantata's inner aria the
opening chorus's key.

**`tMovement`** gains `key` and `key_authority IN ('catalogue','midi','none')`,
surfaced on `vMovement`, registered in `certify_fields`, with a schema CHECK
tying them: `(key IS NULL) = (key_authority = 'none')`. `work_identify.WorkRef`
carries `work_key` so the load pass hands it over without a second query.

Verified end-to-end on a scoped build of the 30 invention/sinfonia sources
(full chain through decorate + interpret, `canonical_certify` **GREEN**, 0
violations). All 30 now carry the catalogue key with
`key_authority = 'catalogue'`, matching Wikipedia exactly. BWV 775 reads
`D minor` with the byte `C` still recorded beside it.

`tests/corpus/canonical_plan_key_test.py` -- 8 checks, including the BWV 775
repro, the divided-work reject fixture, and a malformed-byte reject fixture.
Mutation-checked (E005): removing the divided-work guard, removing catalogue
precedence, and defaulting an absent signature to C major each fail the suite.

`tests/corpus/schema_fixture.py` gained `_assert_no_comment_among_the_constraints`.
The constraint stripper is line-based, and a comment parked in a table's
constraint block survives the strip and blocks the dangling-comma repair,
surfacing as `near ")": syntax error` in whatever fixture happened to build a
database -- nowhere near the schema that caused it. Found by hitting it.

**The shared `corpus/canonical.db` still holds the old values**: it is
main-checkout only and gitignored, so a full `tools\corpus\build_canonical.cmd`
is required after this merges.

## Not taken

The operator declined the other three options offered: moving the byte to a
`tMovementKeySig` relation, dropping `key_sig` from `vMovement`, and correcting
the filename-derived titles (`No.4 in D` for a D minor invention -- the
catalogue record is None for a single-movement work, so `plan_title` falls
through to the filename, which drops the mode).

## Adjacent, not fixed here

`plan_metre`'s reset filter is `k.key.startswith("C")`, which also swallows a
genuine `Cm`, `C#` or `C#m` key event, not just the intended reset to `C`. Inert
today because key changes are not modelled, live the moment they are.

`decorate_key.home_key` takes `tWork.work_key` as the home key of **every**
movement of a work, regardless of ordinal. Sound for the single-movement works
this finding measures; for a cantata it gives an inner aria the opening chorus's
key. Worth its own finding if the degree layer is extended past single-movement
works.
