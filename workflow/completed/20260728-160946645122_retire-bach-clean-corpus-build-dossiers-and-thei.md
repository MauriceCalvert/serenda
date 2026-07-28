## 2026-07-28 (16:09) — Retire bach_clean: corpus, build, dossiers and their tests deleted

Executes the retirement ruling. 72 files deleted, 6 touched.

DELETED. gestures/corpus/bach_clean.{db,md,xlsx} plus WAL sidecars; the whole
gestures/tools/bach_clean pipeline (27 modules) except dbio.py; 5 of its 6 tests;
analysis/build_bach_clean.cmd; docs/Tier3_Design/bach_clean_spec.md and both
bach_clean_decoration_* specs; requantisation_spec.md; and all four *_analysis dossier
sets (32 files: bwv1054, rameau_clavecin, telemann_fantaisie, wtc_prelude) -- the operator's
own working-tree deletions on maurice, reproduced on the branch so they land as a commit
rather than as uncommitted state.

KEPT DELIBERATELY. dbio.py and bach_clean_dbio_test.py: they carry the #0200 lesson that a
WAL database is the main file PLUS its -wal, so a clone must clear the target's sidecars and
copy through SQLite's backup API. The test reproduces the previous implementation as a
reject fixture. The canonical loader needs both. The package docstring now says so instead
of describing a pipeline that no longer exists.

TESTS. analysis/tests/dossier_test.py deleted outright (both its checks were fixtured on
deleted dossiers). schema_test.py reduced to check_unknown_kind_throws -- the one check that
needs no fixture. Noted in its docstring: when the canonical corpus lands the round-trip
checks should return on SYNTHETIC fixtures, because a test whose fixture is a build artefact
dies with that artefact. That is the actual lesson of these six failures.

DOC DRIFT FIXED IN THE SAME COMMIT. analysis/decoration and analysis/interpret are marked
INERT -- deferred, not cancelled: they re-key from piece to MOVEMENT when the canonical
corpus lands, which retires #0192 by construction. Their docstrings no longer cite deleted
specs. canonical_corpus_spec.md no longer claims to supersede a file that is gone.

INTEGRATION NOTE. master had advanced 5 commits from another line while this branch was in
flight, so the branch was rebased rather than force-integrated. That surfaced a finding-id
collision: master landed a real #0203 (durationDoubt tri-state), so this branch's #0203
(device-schedule grammars stale metre) was renumbered to #0204, file + id field + all four
references. Expected under the project's id rules; the integrator renumbers.

STILL RED, deliberately, operator deferred: gestures/tests/midi_meter_test.py imports
tools.bach_clean.midi_meter, which is deleted, so the gestures suite does not collect.
Not fixed here -- "gestures later".
