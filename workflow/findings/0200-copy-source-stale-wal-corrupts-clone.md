---
id: 0200
slug: copy-source-stale-wal-corrupts-clone
severity: high
disposition: implemented
scope: gestures/tools/bach_clean
rules: [D006]
blocked_by: []
---

# Phase 0's clone leaves the target's `-wal` behind, so a rebuild can silently produce a hybrid corpus

*Filed as #0199, renumbered to #0200 at integration: a parallel branch landed its own #0199
(`specified-constraints-never-enforced`) on `master` first. Expected under the project's id
rules — the integrator renumbers the colliding finding.*

## Repro

Observed 2026-07-27 on the operator's first run of the full rebuild:

```
=== tools.bach_clean.build
  File "gestures\tools\bach_clean\p1_identity.py", line 27, in run
    facts = {p: (nt, lo, hi) for p, nt, lo, hi in conn.execute(_FACTS_SQL)}
sqlite3.DatabaseError: database disk image is malformed
```

The error names `p1_identity`, but nothing is wrong there and nothing was wrong with the
source. `bach.db` passes `integrity_check` with its full 1,883 pieces and 3,833,224 notes.

The fault is in Phase 0. `dbio.copy_source` was:

```python
if os.path.exists(dst_path):
    os.remove(dst_path)
shutil.copyfile(src_path, dst_path)
```

Both `bach.db` and anything cloned from it are `journal_mode=wal`. **A WAL database is the
main file PLUS its `-wal`.** `os.remove` deletes only the main file, so a `bach_clean.db-wal`
left by an earlier run survives, and SQLite then applies that WAL — which belongs to the OLD
database — to the freshly-copied file.

### The evidence is in the artefact, not just in theory

After the failed run, `gestures/corpus/bach_clean.db` contained **1282 pieces**: neither the
clean build's 882 nor `bach.db`'s 1,883. It carried `tTimeSignature`, which `bach.db` does not
have (Phase 6 creates it), alongside a piece count belonging to neither database. A torn
hybrid of the two, exactly as the mechanism predicts.

Reproduced deterministically in `gestures/tests/bach_clean_dbio_test.py`: crash a writer so
its `-wal` survives uncheckpointed, then run the old copy. The previous target's table
reappears inside what is supposed to be a clone of the source.

### Where the stale WAL comes from

A clean close checkpoints the WAL and deletes it. A **killed process does not** — and a
351 MB, multi-minute build is exactly the thing that gets interrupted. This is the same
hazard already recorded for scratch DB copies in the project's working notes.

## Impact

**High, and the severity is about silence rather than the crash.** The operator's run failed
loudly, which was luck: it happened that the hybrid's pages were inconsistent enough for
SQLite to notice. Because `bach_clean.db` is a *copy of* `bach.db`, the two share a schema, so
a stale WAL can just as easily produce a file that opens cleanly, passes `integrity_check`,
and holds the wrong corpus. The whole 7-phase build plus the Tier-1/Tier-2 decoration stack
would then run to completion over it and certify green, because every one of those checks
validates internal consistency, not provenance.

Nothing irreplaceable was lost — `bach_clean.db` is a derived artefact and `bach.db` is
intact — but the 2026-07-23 build was destroyed by the Phase 0 that failed, and a rebuild is
the only way back. That is inherent to copy-then-transform, not a second defect.

D006 (never mutate in place) was honoured in intent and defeated in practice: the source was
indeed never written, but the *target* was assembled from two different databases.

## Resolution

`copy_source` now clears the target's `-wal` and `-shm` alongside the main file, and clones
through **SQLite's own backup API** rather than `shutil.copyfile`. The file copy was wrong in
both directions: it never read the source's WAL either, so committed pages sitting in
`bach.db-wal` would have been missed.

The source is opened `mode=ro` deliberately. Opening it read-write would checkpoint its WAL,
and that is a mutation of the pristine corpus this function exists to protect. Verified: the
real `bach.db` has the same **sha256** before and after a clone.

A new `_assert_clone_sane` runs at the end of Phase 0 — `integrity_check` on the clone plus a
piece-count match against the source. The corruption surfaced three call levels from its cause,
inside `p1_identity`, with a message that pointed at the wrong file; the gate now fails where
the fault is and says what to delete.

### Tests

`gestures/tests/bach_clean_dbio_test.py`, four checks, and the reject fixture is the previous
implementation itself:

- `check_clone_ignores_a_stale_target_wal` — the crash-writer scenario; the clone must hold the
  source's rows and none of the old target's.
- `check_legacy_file_copy_is_corrupted_by_the_stale_wal` — `_legacy_copy` reproduces the old
  `shutil.copyfile` and must still be corrupted. Without it the suite proves nothing, since a
  clone that never meets a stale WAL passes either way. It asserts a failure message telling a
  future reader to rewrite rather than delete the test if SQLite's behaviour ever changes.
- `check_clone_does_not_mutate_the_source` — byte-identity of the source across a clone.
- `check_clone_sanity_rejects_an_unfaithful_copy` — the new Phase-0 gate is itself falsifiable.

The fixture asserts that the crash-writer actually left a `-wal` behind, so the test cannot
silently degrade into one that exercises nothing.

## Operational note

At the time of writing there are **no stale sidecars** beside `gestures/corpus/bach_clean.db`
— the failed run's connection cleaned them up on close. So the rebuild would have succeeded on
a bare re-run even without this fix, which is precisely what makes the bug dangerous: it is
intermittent, it depends on how the previous run ended, and its quiet failure mode is a corpus
that looks fine.
