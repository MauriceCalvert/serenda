"""Relocated to ``subject_generator.subject_dcp_harmony`` (retirement Phase 2).

This module moved to the keep side so the DCP bridge names the harmonic-skeleton
builders without importing the OLD generator. It is retained here only as a thin
re-export for the surviving OLD-internal importers (``generate_seed_setup``,
``spun_cell``) and their external users until the OLD bucket is deleted (Phase 5).
"""
from subject_generator.subject_dcp_harmony import (  # noqa: F401
    build_harmonic_skeleton,
    enumerate_harmonic_skeletons,
)
