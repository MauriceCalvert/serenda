---
id: 390
slug: certify-does-not-tie-movement-genre-to-the-build
severity: medium
disposition: open
scope: corpus.tools.canonical
rules: []
blocked_by: []
---

## Problem

`canonical_certify` is the mandatory final gate of `build_canonical`. No invariant of it ties a
movement's `tMovement.genre` to the build's own catalogue join, so a genre written into
`canonical.db` outside the build certifies GREEN. #0383 found 21 of these: the preferred sections of
BWV 910-916, tagged `toccata` against `bach_catalogue.yaml`'s "Empty, whole family" refusal. Invariant
16 checks the genre vocabulary only, and `toccata` is a legal movement form.

The same out-of-band edit may have touched other columns (title, key, metre). Nothing measures that
today, because the #0383 projection only reads the genre.

## Repro

From the main checkout, read-only:

```
tools\corpus\catalogue_agreement.cmd
```

The projection names 21 movements as LOST at the next rebuild although no catalogue edit removed them.
`canonical_certify` on the same DB reports green.

## Fix sketch

- Add a certify invariant that re-derives each movement's genre with `file_plan._catalogue_genre`.
  `tests/corpus/catalogue_coverage_test.py` proves the #0383 projection equals that rule, so it can
  serve. The invariant demands an empty lost / gained / changed set against the catalogue the build read.
- Decide whether the same re-derivation covers title, key and metre.
- Must-reject fixture: a DB with one genre changed after the load.

## Why its own session

It changes the mandatory final gate of the corpus build, so it needs an operator ruling. The live DB
holds the 21 out-of-band values today (operator ruled 2026-09-15 that the refusal stands), so the new
invariant would fail on it until the next rebuild. The session must decide whether it guards only a
fresh build or also audits an existing DB.
