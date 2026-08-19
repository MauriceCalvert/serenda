"""Relocated to ``subject_generator.subject_dcp_stretto`` (retirement Phase 2).

Moved to the keep side so the DCP bridge and the shared subject writer name the
stretto helpers without importing an OLD-bucket module. Retained here only as a
thin re-export for the surviving OLD-internal importer
(``generate_candidate_assembly``) until the OLD bucket is deleted (Phase 5).
"""
from subject_generator.subject_dcp_stretto import (  # noqa: F401
    INVERTIBLE_CONSONANCE_ST,
    STRETTO_MIN_QUALITY,
    WEAK_CONSONANCE_ST,
    OffsetResult,
    evaluate_stretto_offset,
)
from subject_generator.subject_dcp_stretto_offsets import (  # noqa: F401
    select_stretto_offset,
    viable_inversion_stretto_offsets,
    viable_stretto_offsets,
)
