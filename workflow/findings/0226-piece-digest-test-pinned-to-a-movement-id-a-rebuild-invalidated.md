---
id: 0226
slug: piece-digest-test-pinned-to-a-movement-id-a-rebuild-invalidated
severity: high
disposition: open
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
