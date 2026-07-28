"""bach_clean interpretation -- Tier 2 (calibrated + verified). INERT since 2026-07-28.

The corpus this reads (``bach_clean.db``) and its design spec were retired with the
fork model; see ``docs/Tier3_Design/canonical_corpus_spec.md``. DEFERRED, not
cancelled: re-keys from piece to MOVEMENT when the canonical corpus lands.

The tonal + form + classification layer over Tier-1's exact substrate (spec
spec deleted 2026-07-28; see canonical_corpus_spec.md). Python proposes with a
CONFIDENCE; the eye is spent on calibration, the low-confidence tail, and agent
verification -- never on every row. Every Tier-2 row carries method + confidence +
run_date; re-running may move labels (E008), the deliberate opposite of Tier-1's
byte-determinism. Parallel tables keyed to tPiece/tNote; tNote is never mutated.

This module builds the tonal SPINE first and hardest: the key-area map, validated
against the catalogue home key (spec S5).
"""
