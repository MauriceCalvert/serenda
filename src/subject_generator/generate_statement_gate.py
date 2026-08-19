"""Relocated to ``subject_generator.subject_dcp_statement_gate`` (retirement Phase 2).

The statement realiser, hard-fault detectors and the ``statement_pair_faults``
authority moved to the keep side so the DCP path names the gate without importing
the OLD generator. Retained here only as a thin re-export for the surviving
OLD-internal importer (``generate``) until the OLD bucket is deleted (Phase 5).
"""
from subject_generator.subject_dcp_statement_gate import (  # noqa: F401
    MAX_LINE_SPAN_DIATONIC,
    _PAIR_GATE_HARD_KINDS,
    _crossed_minor_seconds,
    _pair_gate_keys,
    _pair_statement_faults,
    _realise_pair_statement,
    _realise_statement_notes,
    _statement_hard_faults,
    statement_pair_faults,
)
