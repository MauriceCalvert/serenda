"""Build-wide constants for the bach_clean pipeline (minimal-scope per CLAUDE.md:
these carry normative force / are shared across phase modules)."""
from __future__ import annotations

import os

# physical compass: a kept note must lie in [21, 108] (spec S1 junk-note filter / S6).
COMPASS_MIN: int = 21
COMPASS_MAX: int = 108

# tracks kept: 2, 3 or 4 non-blank tracks (spec S1 actuator filter).
MIN_TRACKS: int = 2
MAX_TRACKS: int = 4

# a file with this many internal >=1-whole-note seams is a whole-book collection,
# deleted not split (spec S1). Data-grounded: the corpus monsters carry 8/10/27/34
# seams; a Prelude & Fugue carries 1, a 3-movement work 2 -- so 6 clears every real
# multi-movement work and catches only the books.
COLLECTION_SEAM_MIN: int = 6

# dedup note-count tolerance: +-2% anchored to (BWV, occasion) (spec S5).
DEDUP_TOL: float = 0.02

# repo-relative reference paths (the pipeline runs from the repo root).
CATALOGUE_MD: str = os.path.join("docs", "Tier6_Reference", "bach_catalogue.md")
GENRES_DIR: str = os.path.join("data", "genres")
