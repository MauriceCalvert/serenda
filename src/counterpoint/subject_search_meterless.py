"""The unmetered line Stage 1 hands to Stage 2 of the offline subject sweep."""
from dataclasses import dataclass
from fractions import Fraction

from counterpoint.subject_search_melody import SubjectMelody

UNMETERED_GESTURE: str = "meterless_search"


@dataclass(frozen=True)
class UnmeteredSubject:
    melody: SubjectMelody
    durations: tuple[Fraction, ...]
    key: str
    # A composer that zones its subjects hands the head and spin boundaries on; None leaves the heuristic.
    head_notes: int | None = None
    spin_notes: int | None = None
