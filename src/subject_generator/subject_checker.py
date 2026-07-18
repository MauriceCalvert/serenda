"""Parallel-fault checker for subject/counter-subject pairs (public facade).

The implementation is split across sibling modules for M008 size compliance;
this module re-exports the stable public surface so external callers resolve
`subject_generator.subject_checker.<name>` unchanged:

- subject_checker_pitch    -- key parsing and (degree, octave, key) -> MIDI
- subject_checker_voices   -- voice events, common offsets, intervals, faults
- subject_checker_treatments -- treatment dispatch and check_pair
- subject_checker_cells    -- cell-stretch map
"""
import logging

from subject_generator.subject_checker_cells import compute_cell_stretch_map
from subject_generator.subject_checker_treatments import check_pair, check_treatment
from subject_generator.subject_checker_voices import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
    pair_has_parallel_fault,
)

__all__ = [
    "CHECKER_CS_REGISTER",
    "CHECKER_LEAD_REGISTER",
    "build_voice_events",
    "check_pair",
    "check_treatment",
    "compute_cell_stretch_map",
    "compute_interval_sequence",
    "detect_parallel_faults",
    "find_common_offsets",
    "pair_has_parallel_fault",
]


_logger: logging.Logger = logging.getLogger(__name__)
