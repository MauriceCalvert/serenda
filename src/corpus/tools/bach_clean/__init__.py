"""bach_clean -- RETIRED. Only ``dbio`` survives.

The pipeline that cleaned ``bach.db`` into ``bach_clean.db`` was removed on 2026-07-28
(operator ruling), along with the corpus it built and its spec. It is superseded by
``docs/Tier3_Design/canonical_corpus_spec.md``, in which the movement is the fundamental
unit, nothing is ever deleted, and a track is an actuator rather than a voice count.

``dbio`` is kept deliberately: it carries the #0200 lesson that a WAL database is the main
file PLUS its ``-wal``, so a clone must clear the target's sidecars and copy through
SQLite's backup API rather than ``shutil.copyfile``. Its test reproduces the previous
implementation as a reject fixture. The canonical loader needs both.
"""
