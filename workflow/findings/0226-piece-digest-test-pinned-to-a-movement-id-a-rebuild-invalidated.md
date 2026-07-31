---
id: 0226
slug: piece-digest-test-pinned-to-a-movement-id-a-rebuild-invalidated
severity: high
disposition: implemented
scope: tests/analysis/piece_digest_test.py
rules: [E007, E003]
blocked_by: []
---

# 9 of 11 `piece_digest_test` checks are red: the test pins BWV 855 to movement id 500

## Repro

```bash
set SERENDA_CORPUS=<main checkout>\corpus
.venv\Scripts\python.exe -m pytest tests\analysis\piece_digest_test.py -q
```

```
9 failed, 2 passed in 0.49s
```

Every failure is the same one, at the first line of each check:

```
AssertionError: movement 500: no vMovement row. There is deliberately NO vPiece view
in canonical.db -- if you meant a legacy corpus, use corpus_reader.
```

`_BWV855_FUGUE = 500` is a literal in the test. The assertion is doing its job -- it
names exactly what is wrong -- but nothing above it noticed that the oracle had moved.

## Root cause: a row id is not a stable name for a piece of music

The digest and its test were built 2026-07-30 against movement 500. The entity-model
repoint (`c0eee989`) re-keyed the corpus, and 500 is no longer the preferred reading of
its `(work, ordinal)` set -- so `vMovement`, which serves preferred movements only,
has no row for it.

This is the hazard #0201 already documents at the workset layer -- "`canonical.db`
re-keys to MOVEMENTS: fresh ids ... the id portability measured above explicitly does
NOT carry over" -- landing in a test instead of a discovery file. The log shows the same
id drifting once before: an entry from 2026-07-30 records `piece_digest` reading movement
**480**, another movement **500**, for what reads as the same work.

The two passing checks are the ones that never touch the DB.

## Impact

High. This is not one broken assertion: it is the entire falsifiable guard for
`analysis/piece/piece_digest.py` -- perpetual motion, voice crossing, octave passages,
countersubject dovetailing, recurrence, hygiene and the rendered digest, nine checks,
all dark. The digest is one of the harness's Tier-2 consumers and currently has no
working test at all, on a corpus that is still being rebuilt.

Worse, it fails the same way for any rebuild, so it will not self-heal and it teaches
whoever next runs the suite that these failures are normal.

## Fix

Address the pinning, not the number. Replacing `500` with today's id re-arms the same
trap for the next rebuild.

Select the oracle by what identifies the MUSIC, which the corpus already states:

```sql
SELECT ID FROM vMovement
WHERE catalog = 'BWV' AND catalog_number = '855' AND <the fugue's ordinal or title>
```

`analysis.io.selection` already resolves a `--catalog BWV --numbers 846` slice, so the
lookup exists and this is a call, not new machinery. Have the fixture skip with a named
reason if the corpus holds no such movement -- distinct from the conftest's "no DB"
skip, and never a silent pass.

Ship the E007 fixture this demands: a lookup for a catalogue number the corpus does not
hold must FAIL loudly (or skip with that reason), not select an arbitrary movement.

Then check the same pinning elsewhere -- the log records `--id 500` and `--id 480`
invocations, so the literal is likely not confined to this test.

## Provenance

Found 2026-07-31 in the gate run for the gait excision. Pre-existing on `master` at
`c0eee989`; unrelated to that change, which touches no selection code.

## Resolution (2026-07-31)

The oracle is now NAMED, not numbered. `_BWV855_FUGUE = 500` is gone; a `bwv855_fugue`
fixture resolves `catalog = 'BWV', catalog_number = '855', ordinal = 2` through
`analysis.io.selection.select_movements` -- the existing machinery, as the Fix said, so
this is a call and not a new lookup. It resolves to movement **1111** in the corpus built
2026-07-31, and to whatever the next rebuild assigns, without further edit.

**13 checks pass** (was 9 failed / 2 passed), including two new reject fixtures E007
demands: a catalogue number the corpus does not hold, and a real work with an ordinal it
has no movement for, must each THROW naming the filters. The second matters on its own --
a lookup that quietly fell back to "any movement of BWV 855" would satisfy the first and
then silently analyse the *prelude*.

The fixture SKIPS with its own named reason when the corpus holds no such movement, and
that skip is deliberately distinct from the conftest's "no DB" skip: one means "you are in
a worktree", the other means "the corpus is here and does not contain the oracle".

### A stale bar convention fell out with it

With the right movement selected, three checks still failed -- consistently, by exactly one
bar. Cause, measured rather than adjusted around: the entity model numbers bars from the
MOVEMENT's start (E2), and this movement's first onset is `rawOffset` 0.0 with no anacrusis
and no leading rest, so the combined prelude-and-fugue FILE's empty leading bar is no longer
in front of it. `tNote.bar` runs **1-42**, not 2-43, and the digest's bars now EQUAL the
score's. Every affected number moved by 0.75 whole notes -- one 3/4 bar, that leading bar and
nothing else. The hand-measured oracle values are untouched; only the `_SCORE_TO_DIGEST = 1`
compensation is gone, and it is not applied anywhere now.

### The pinning was not confined to the test, exactly as this finding predicted

Three further sites carried `500` or the stale convention, all repointed and all now
addressing the music by CATALOGUE:

| site | was |
|---|---|
| `docs/Tier6_Reference/bwv855_analysis.md` | "movement 500"; "`tNote.bar` runs 2-43, score bar = `bar` - 1" |
| `docs/Tier3_Design/analysis_harness.md` | `--id 500`; and "`pythonpath = src`", which pytest.ini deliberately no longer sets |
| `src/analysis/piece/piece_digest.py` | `--id 500`, invoked as `PYTHONPATH=src python -m ...`, which A010 forbids and which no longer works |

Each now says that `--id` takes a build-assigned movement id, that the number shown is an
example and not a name for the music, and how to address the music by catalogue instead.
