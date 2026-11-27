"""Stage 1 of the offline subject sweep: one shared pool of unmetered lines."""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from common.hashdraw import stream_rng
from counterpoint.subject_search_melody import OPENING_DEGREES, SubjectMelody, search_melody
from counterpoint.subject_search_rhythm import NOTE_COUNTS, QUARTER, QUARTER_COUNTS, SUBJECT_NOTE_UNIT, draw_rhythm

UNMETERED_GESTURE: str = "meterless_search"


@dataclass(frozen=True)
class UnmeteredSubject:
    melody: SubjectMelody
    durations: tuple[Fraction, ...]
    key: str


@lru_cache(maxsize=128)
def search_subjects(*, key: str, opening_degree: int, seed: int,
                    min_notes: int = NOTE_COUNTS.start) -> tuple[UnmeteredSubject, ...]:
    """Search (N, L), sampling each feasible final length on its rhythm grid.

    The seed changes the contour and rhythm without taking a time signature,
    frame, harmonic skeleton or countersubject as input.
    """
    assert opening_degree in OPENING_DEGREES, f"subject opening must be tonic or dominant, got {opening_degree}"
    assert min_notes in NOTE_COUNTS, f"minimum notes must be {NOTE_COUNTS.start} through {NOTE_COUNTS[-1]}"
    subjects: list[UnmeteredSubject] = []
    for count in range(min_notes, NOTE_COUNTS.stop):
        for quarters in QUARTER_COUNTS:
            span = quarters * QUARTER
            cells = int(span / SUBJECT_NOTE_UNIT)
            if count > cells:
                continue
            for final in range(1, cells - count + 2):
                rng = stream_rng(key, opening_degree, seed, count, quarters, final)
                melody = search_melody(count=count, opening_degree=opening_degree, key=key, rng=rng)
                durations = draw_rhythm(count=count, cells=cells, final=final, unit=SUBJECT_NOTE_UNIT, rng=rng)
                subjects.append(UnmeteredSubject(melody, durations, key))
    return tuple(dict.fromkeys(subjects))
