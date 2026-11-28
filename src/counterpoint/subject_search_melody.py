"""Spelling and spelled-interval legality for unmetered subjects."""
from collections.abc import Sequence
from dataclasses import dataclass

from common.constants import DIATONIC_DEGREE_COUNT, SUBJECT_LEAP_RECOVERY_STEPS
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import MAJOR_SCALE_ST, degrees_to_midi_with_octave
from theory.leading_tone import leading_tone_alterations

OPENING_DEGREES: tuple[int, ...] = (1, 5)
_DIMINISHED_STEPS: frozenset[int] = frozenset({3, 6})
_PERFECT_STEPS: frozenset[int] = frozenset({0, 3, 4, DIATONIC_DEGREE_COUNT})


@dataclass(frozen=True)
class SubjectMelody:
    degrees: tuple[int, ...]
    levels: tuple[int, ...]
    alterations: tuple[int, ...]
    pitches: tuple[int, ...]


def _degree_at(level: int, opening_degree: int) -> int:
    return (opening_degree - 1 + level) % DIATONIC_DEGREE_COUNT + 1


def spell_melody(*, levels: tuple[int, ...], opening_degree: int, key: str) -> SubjectMelody:
    """Spell the relative contour in the key by the melodic rule: in minor a seventh not left by a descending step
    is the raised leading tone, and a sixth stepping up into it is raised too (`theory.leading_tone`)."""
    return _spell_degrees(levels=levels, degrees=[_degree_at(level, opening_degree) for level in levels],
                          opening_degree=opening_degree, key=key)


def _spell_degrees(*, levels: tuple[int, ...], degrees: list[int],
                   opening_degree: int, key: str) -> SubjectMelody:
    alterations = leading_tone_alterations(degrees, list(levels), key)
    pitches = degrees_to_midi_with_octave(degrees=degrees, pitch_levels=list(levels), home_key=key,
                                          opening_degree=opening_degree, opening_octave=4, alterations=alterations)
    return SubjectMelody(tuple(degrees), levels, tuple(alterations), tuple(pitches))


def _recovers(leap: int, step: int) -> bool:
    return abs(step) == 1 and leap * step < 0


def spelled_intervals_legal(*, levels: Sequence[int], pitches: Sequence[int], recover_leaps: bool = False) -> bool:
    """Judge spelled intervals and their immediate recovery, including the last leap."""
    staff = [b - a for a, b in zip(levels, levels[1:])]
    chromatic = [b - a for a, b in zip(pitches, pitches[1:])]
    for steps, semitones, recovery, chromatic_recovery in zip(staff, chromatic, staff[1:] + [0], chromatic[1:] + [0]):
        degree_steps = abs(steps)
        size = abs(semitones)
        if degree_steps > DIATONIC_DEGREE_COUNT:
            return False
        upper = (*MAJOR_SCALE_ST, PITCH_CLASSES)[degree_steps]
        if size > upper or (degree_steps == DIATONIC_DEGREE_COUNT - 1 and size == upper):
            return False
        if recover_leaps and degree_steps >= SUBJECT_LEAP_RECOVERY_STEPS and not _recovers(steps, recovery):
            return False
        diminished = size < upper - int(degree_steps not in _PERFECT_STEPS)
        if diminished and (degree_steps not in _DIMINISHED_STEPS
                           or abs(chromatic_recovery) != 1 or not _recovers(steps, recovery)):
            return False
    return True
