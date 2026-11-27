"""Tonal and melodic legality for the unmetered subject search."""
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from random import Random

from common.constants import DIATONIC_DEGREE_COUNT, LIBRARY_LINE_RESTRIKE_MAX, SUBJECT_LEAP_RECOVERY_STEPS, SUBJECT_SWEEP_MIN_PITCH_CLASSES
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import MAJOR_SCALE_ST, degrees_to_midi_with_octave, parse_key
from theory.leading_tone import LEADING_TONE_DEGREE, RAISED, leading_tone_alterations

from theory.subject_minor_inflection import minor_inflections_legal

OPENING_DEGREES: tuple[int, ...] = (1, 5)
_CLOSING_DEGREES: frozenset[int] = frozenset({1, 3, 5})
_DIMINISHED_STEPS: frozenset[int] = frozenset({3, 6})
_PERFECT_STEPS: frozenset[int] = frozenset({0, 3, 4, DIATONIC_DEGREE_COUNT})
_TONIC: frozenset[int] = _CLOSING_DEGREES
_DOMINANT: frozenset[int] = frozenset({2, 5, LEADING_TONE_DEGREE})


@dataclass(frozen=True)
class SubjectMelody:
    degrees: tuple[int, ...]
    levels: tuple[int, ...]
    alterations: tuple[int, ...]
    pitches: tuple[int, ...]


def _degree_at(level: int, opening_degree: int) -> int:
    return (opening_degree - 1 + level) % DIATONIC_DEGREE_COUNT + 1


def spell_melody(*, levels: tuple[int, ...], opening_degree: int, key: str) -> SubjectMelody:
    """Spell the relative contour using the same minor inflection as the solver."""
    return _spell_degrees(levels=levels, degrees=[_degree_at(level, opening_degree) for level in levels],
                          opening_degree=opening_degree, key=key)


def _spell_degrees(*, levels: tuple[int, ...], degrees: list[int],
                   opening_degree: int, key: str) -> SubjectMelody:
    alterations = leading_tone_alterations(degrees, list(levels), key)
    pitches = degrees_to_midi_with_octave(degrees=degrees, pitch_levels=list(levels), home_key=key,
                                          opening_degree=opening_degree, opening_octave=4, alterations=alterations)
    return SubjectMelody(tuple(degrees), levels, tuple(alterations), tuple(pitches))


def _outlines_tonic(degrees: Sequence[int]) -> bool:
    return any(a in _TONIC and b in _TONIC and a != b and 3 in (a, b)
               for a, b in zip(degrees, degrees[1:]))


def outlines_harmony(melody: SubjectMelody, *, minor: bool) -> bool:
    """Each triad needs a local pair of distinct chord tones including its third."""
    return _outlines_tonic(melody.degrees) and _outlines_dominant(melody, minor=minor)


def _outlines_dominant(melody: SubjectMelody, *, minor: bool) -> bool:
    pairs = zip(melody.degrees, melody.degrees[1:])
    return any(a != b and {a, b} <= _DOMINANT
                   and ((a == LEADING_TONE_DEGREE and (not minor or melody.alterations[i] == RAISED))
                        or (b == LEADING_TONE_DEGREE and (not minor or melody.alterations[i + 1] == RAISED)))
                   for i, (a, b) in enumerate(pairs))


def _recovers(leap: int, step: int) -> bool:
    return abs(step) == 1 and leap * step < 0


def intervals_legal(melody: SubjectMelody) -> bool:
    return spelled_intervals_legal(levels=melody.levels, pitches=melody.pitches, recover_leaps=True)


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


def _contours(levels: tuple[int, ...], remaining: int, repeats: int, rng: Random) -> Iterator[tuple[int, ...]]:
    if remaining == 0:
        yield levels
        return
    prior = levels[-1] - levels[-2] if len(levels) > 1 else 0
    octave = DIATONIC_DEGREE_COUNT
    available = range(max(levels) - octave, min(levels) + octave + 1)
    order = list(available)
    rng.shuffle(order)
    for level in order:
        motion = level - levels[-1]
        if abs(prior) >= SUBJECT_LEAP_RECOVERY_STEPS and not _recovers(prior, motion):
            continue
        if motion == 0 and repeats == LIBRARY_LINE_RESTRIKE_MAX:
            continue
        yield from _contours((*levels, level), remaining - 1, repeats + int(motion == 0), rng)


def search_melody(*, count: int, opening_degree: int, key: str, rng: Random) -> SubjectMelody:
    """Search one count, taking the first complete contour that satisfies the rules."""
    minor = parse_key(key)[1] == "minor"
    for levels in _contours((0,), count - 1, 0, rng):
        if _degree_at(levels[-1], opening_degree) not in _CLOSING_DEGREES:
            continue
        degrees = [_degree_at(level, opening_degree) for level in levels]
        if not _outlines_tonic(degrees):
            continue
        melody = _spell_degrees(levels=levels, degrees=degrees, opening_degree=opening_degree, key=key)
        if (max(melody.pitches) - min(melody.pitches) <= PITCH_CLASSES
                and len({p % PITCH_CLASSES for p in melody.pitches}) >= SUBJECT_SWEEP_MIN_PITCH_CLASSES
                and _outlines_dominant(melody, minor=minor)
                and intervals_legal(melody)
                and (not minor or minor_inflections_legal(melody.degrees, melody.pitches, melody.alterations))):
            return melody
    raise AssertionError(f"no legal {count}-note subject opens on {opening_degree} in {key}")
