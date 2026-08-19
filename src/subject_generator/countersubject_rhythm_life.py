"""Relocated to ``subject_generator.subject_dcp_rhythm_life`` (retirement Phase 2).

Moved to the keep side so the DCP search names the rhythm-life scoring without
importing an OLD-bucket module. Retained here only as a thin re-export for the
surviving OLD-internal importer (``countersubject_scoring``) until the OLD bucket
is deleted (Phase 5).
"""
from subject_generator.subject_dcp_rhythm_life import (  # noqa: F401
    DOVETAIL_WEIGHT,
    RHYTHM_VARIETY_WEIGHT,
    count_rhythm_changes,
    dovetail_score,
)
