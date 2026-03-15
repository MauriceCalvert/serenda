"""Motifs package: subject generation, selection, and thematic material.

Public API (formerly exported from motifs.subject_gen):
- select_subject(): Generate a single subject by seed index
- select_diverse_subjects(): Generate N maximally diverse subjects
- GeneratedSubject: Output dataclass
"""

from motifs.models import GeneratedSubject
from motifs.selector import select_diverse_subjects, select_subject

__all__ = [
    "select_subject",
    "select_diverse_subjects",
    "GeneratedSubject",
]
