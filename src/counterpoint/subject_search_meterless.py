"""Stage 1 of the offline subject sweep: one shared pool of unmetered lines."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from common.hashdraw import stream_rng
from counterpoint.subject_search_melody import OPENING_DEGREES, SubjectMelody, search_melody
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, QUARTER_COUNTS, draw_rhythm, search_grid

UNMETERED_GESTURE: str = "meterless_search"


@dataclass(frozen=True)
class UnmeteredSubject:
    melody: SubjectMelody
    durations: tuple[Fraction, ...]
    key: str


@lru_cache(maxsize=128)
def search_subjects(*, key: str, opening_degree: int, seed: int) -> tuple[UnmeteredSubject, ...]:
    """Search (N, L), sampling each feasible final length on its rhythm grid.

    The seed changes the contour and rhythm without taking a time signature,
    frame, harmonic skeleton or countersubject as input.
    """
    assert opening_degree in OPENING_DEGREES, f"subject opening must be tonic or dominant, got {opening_degree}"
    subjects: list[UnmeteredSubject] = []
    for count in NOTE_COUNTS:
        for quarters in QUARTER_COUNTS:
            span = quarters * QUARTER
            unit = search_grid(count=count, span=span)
            cells = int(span / unit)
            for final in range(1, cells - count + 2):
                rng = stream_rng(key, opening_degree, seed, count, quarters, final)
                melody = search_melody(count=count, opening_degree=opening_degree, key=key, rng=rng)
                durations = draw_rhythm(count=count, cells=cells, final=final, unit=unit, rng=rng)
                subjects.append(UnmeteredSubject(melody, durations, key))
    return tuple(dict.fromkeys(subjects))
