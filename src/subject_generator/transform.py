"""Transformation catalogue for CS derivation from subject material.

Facade: the public surface is re-exported from cohesive sibling modules
(transform_result, transform_catalogue, transform_cs_kopfmotiv). External
callers import these names from subject_generator.transform unchanged.
"""

from subject_generator.transform_result import TransformResult
from subject_generator.transform_catalogue import (
    apply_compound_transform,
    apply_transform,
)
from subject_generator.transform_cs_kopfmotiv import (
    check_metric_accent,
    generate_cs_kopfmotiv_candidates,
)

__all__ = [
    "TransformResult",
    "apply_compound_transform",
    "apply_transform",
    "check_metric_accent",
    "generate_cs_kopfmotiv_candidates",
]
