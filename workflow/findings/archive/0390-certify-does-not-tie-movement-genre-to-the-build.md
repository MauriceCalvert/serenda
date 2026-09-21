---
id: 390
slug: certify-does-not-tie-movement-genre-to-the-build
severity: medium
disposition: implemented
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

## Resolution

Implemented on `s/f0473-corpus2` as **certify invariant 18**, in `certify_genre.py` beside
invariant 16. One module for "is `tMovement.genre` what it should be", two questions: 16 asks
whether the VALUE is a declared genre, 18 whether it is the value the build would write. #0383's
21 `toccata` sections pass 16 and fail 18, which is exactly the gap.

**The rule is the build's own, not a second statement of it.** `catalogue_coverage.project`
applies `file_plan._catalogue_genre`'s predicate to the movements in front of it, and
`catalogue_coverage_test` already holds the two equal over every combination of their gates. The
invariant demands the empty set in all three directions — nothing GAINS a genre at the next
rebuild, nothing LOSES one, nothing CHANGES. All three are violations: a corpus stating a genre
its own catalogue contradicts is wrong whichever side moved.

**The dilemma this finding was opened on has dissolved.** "The session must decide whether it
guards only a fresh build or also audits an existing DB" presumed the live corpus still held the
21 out-of-band values. It does not: the 2026-09-21 rebuild was run in band, and the new invariant
measured **GREEN on it — 0 gained, 0 lost, 0 changed over 1,351 preferred movements**
(corroborated independently by `catalogue_agreement.cmd`'s projection, which reports the same
0/0/0). So the invariant guards a fresh build AND passes the existing one, and **no operator
ruling is owed** — the 2026-09-15 ruling that the catalogue's refusal stands is what the rebuild
carried out.

**One reader, two callers.** The DB roster query and the catalogue-genre map moved out of
`tools/corpus/catalogue_agreement_cli.py`'s private helpers into a new
`src/corpus/tools/canonical/catalogue_read.py`. A second copy of the roster query would have
gated the corpus against a roster the authoring tool does not use — the drift on the DB side that
`catalogue_coverage_test` rules out on the rule side. The CLI now imports it.

**Scoped to genre, deliberately.** The finding's second bullet asks whether the same
re-derivation should cover title, key and metre. It should not be bolted on without the
measurement: each of those carries an authority column (`title_authority`, `key_authority`,
`metre_authority`) recording which of several sources won, so a projection ignoring them would
report every MIDI-derived metre as a disagreement. Stated in `certify_genre.py`'s docstring and
in the spec so the next reader does not re-open it as an oversight.

**Must-reject fixtures** (`canonical_certify_test.py`): a genre written out of band (`toccata`,
with an explicit assertion that invariant 16 stays SILENT on it — otherwise the fixture would not
be testing the join); a movement lacking a genre its catalogue record states, for an attested
ordinal; and the must-NOT-reject half of that pair, the same corpus carrying the genre the join
produces, so the invariant cannot pass by refusing everything the catalogue names.

Docs updated in the same commit: `canonical_corpus_spec.md` §10 (invariant 18),
`canonical_entity_model.md` (beside the invariant-16 paragraph), `canonical_certify.py`,
`certify_genre.py`, `catalogue_agreement_cli.py` and the package `_readme.md`.

**The new invariant immediately earned its keep, on the test fixtures.** `canonical_fixture.load_into`
inserted a `tWork` row carrying a genre and then called `plan_file` WITHOUT `work_genre`, which the
real `load_pass` always passes (`work.work_genre`). So every fixture corpus held a work with a genre
and a movement with none — a state #0252 rule 2 makes unreachable for the real loader, and exactly
what `certify_fixture`'s own docstring says a fixture may never describe. Six certify tests went red
the moment invariant 18 ran. Fixed at source in the same commit: the fixture now hands the genre in
the way the loader does.
