"""bach_clean interpretation -- Tier 2 (calibrated + verified).

The tonal + form + classification layer over Tier-1's exact substrate (spec
docs/Tier3_Design/bach_clean_decoration_interpretive.md). Python proposes with a
CONFIDENCE; the eye is spent on calibration, the low-confidence tail, and agent
verification -- never on every row. Every Tier-2 row carries method + confidence +
run_date; re-running may move labels (E008), the deliberate opposite of Tier-1's
byte-determinism. Parallel tables keyed to tPiece/tNote; tNote is never mutated.

This module builds the tonal SPINE first and hardest: the key-area map, validated
against the catalogue home key (spec S5).
"""
