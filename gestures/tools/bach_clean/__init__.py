"""bach_clean -- deterministic pipeline that cleans the pristine ``bach.db`` into
``bach_clean.db`` (J.S.-Bach-only, period-instrument, 2-4-voice, one-movement-per-row,
fully SATB-voiced). See ``docs/Tier3_Design/bach_clean_spec.md``.

The package is a functional core (pure passes: identity, classification, voice
ranking, key spelling -- unit-tested against fixtures) plus a thin imperative shell
(``build.py`` and the per-phase DB writers) that reads ``bach.db`` and emits the
clean DB. No RNG anywhere (A005 / reproducibility): every ordering is broken by an
explicit deterministic key.
"""
