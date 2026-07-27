## 2026-07-27 (23:12) — Phase 0 clone corrupted by a stale target WAL (#0200)

The operator's first full rebuild died in Phase 1 with `database disk image is malformed`.
Root cause found, fixed and covered. NOT committed -- awaiting approval.

## The error named the wrong file

The traceback pointed at `p1_identity`. Nothing was wrong there, and nothing was wrong with
the source: `bach.db` passes integrity_check with its full 1,883 pieces and 3,833,224 notes,
verified on scratchpad copies.

Two hypotheses tested and one refuted before the answer. FIRST: bach.db has a stale `-wal`
beside it, so maybe `shutil.copyfile` copied an inconsistent source. PREDICTED malformed,
MEASURED ok -- both a bare copy and a copy taken with its `-wal`/`-shm` read fine and give
identical counts. Refuted; reported rather than quietly dropped. SECOND: re-ran Phase 0 + 1
against the real source into a scratchpad target -- passed, 1883 plans. So the failure was
transient, and the one thing that differed was the TARGET path.

## The actual defect

`dbio.copy_source` did `os.remove(dst)` then `shutil.copyfile(src, dst)`. Both databases are
`journal_mode=wal`, and a WAL database is the main file PLUS its `-wal`. `os.remove` deletes
only the main file, so a `bach_clean.db-wal` left by an earlier run survives -- and SQLite
then applies that WAL, which belongs to the OLD database, to the freshly-copied file.

**The evidence was in the artefact, not just the theory.** After the failed run
`bach_clean.db` held 1282 pieces -- neither the clean build's 882 nor bach.db's 1883 -- and
carried `tTimeSignature`, which bach.db does not have. A torn hybrid of the two databases,
exactly as the mechanism predicts. Reproduced deterministically with a crash-writer.

A clean close checkpoints the WAL and deletes it; a KILLED process does not. A 351 MB
multi-minute build is precisely the thing that gets interrupted.

## Why this is high severity rather than an annoyance

The loud failure was luck. `bach_clean.db` is a COPY of `bach.db`, so the two share a schema
-- a stale WAL can just as easily yield a file that opens cleanly, passes integrity_check and
holds the wrong corpus. The whole 7-phase build and the entire Tier-1/Tier-2 decoration stack
would then run over it and certify GREEN, because every one of those gates checks internal
consistency, not provenance.

D006 (never mutate in place) was honoured in intent and defeated in practice: the source was
never written, but the target was assembled out of two different databases.

## Fix

`copy_source` clears the target's `-wal` and `-shm` alongside the main file, and clones
through SQLite's own backup API instead of `shutil.copyfile`. The file copy was wrong in BOTH
directions -- it never read the source's WAL either, so committed pages sitting in
`bach.db-wal` would have been missed.

The source is opened `mode=ro` deliberately: opening it read-write would checkpoint its WAL,
which is a mutation of the pristine corpus this function exists to protect. Verified -- the
real bach.db has the same sha256 before and after a clone, and the clone reads back 1883
pieces / 3,833,224 notes.

New `_assert_clone_sane` gate at the end of Phase 0: integrity_check on the clone plus a
piece-count match against the source. The corruption surfaced three call levels from its
cause with a message pointing at the wrong file; the gate now fails where the fault is and
says which sidecar files to delete.

## Tests -- the reject fixture is the old implementation

`gestures/tests/bach_clean_dbio_test.py`, four checks. `_legacy_copy` reproduces the previous
`shutil.copyfile` and must STILL be corrupted by the stale WAL; without it the suite proves
nothing, since a clone that never meets a stale WAL passes either way. Its failure message
tells a future reader to rewrite rather than delete the test if SQLite's behaviour changes.
The fixture also asserts the crash-writer actually left a `-wal`, so it cannot silently
degrade into a test that exercises nothing.

## State of the corpus

`bach.db` INTACT -- integrity ok, 1883 pieces, 3,833,224 notes, sha256 unchanged by anything
this session did. `bach_clean.db` is the 1282-piece hybrid and must be rebuilt; the
2026-07-23 build was destroyed by the Phase 0 that failed, which is inherent to
copy-then-transform, not a second defect. Nothing irreplaceable: it is a derived artefact.

There are currently NO stale sidecars beside bach_clean.db -- the failed run cleaned them up
on close. So a bare re-run would have succeeded even without this fix, which is exactly what
makes the bug dangerous: intermittent, dependent on how the previous run ended, and quiet
when it does not crash.

## Checks

gestures 79 passed (4 new); lawcheck clean; validate 192 valid. Probe copies deleted.
