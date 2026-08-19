"""Relocated to ``subject_generator.subject_dcp_stretto_rank`` (retirement Phase 2).

Moved to the keep side so the DCP search names the stretto-richness ranking
without importing an OLD-bucket module. Retained here only as a thin re-export
for the surviving OLD-internal importer (``generate``) until the OLD bucket is
deleted (Phase 5).
"""
from subject_generator.subject_dcp_stretto_rank import (  # noqa: F401
    STRETTO_RANK_BUDGET,
    STRETTO_RANK_STRENGTHS,
    is_stretto_rank_genre,
    subject_stretto_richness,
)
