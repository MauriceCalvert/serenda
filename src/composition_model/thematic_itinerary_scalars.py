"""Scale and broken-chord runs that depart and land on chord members."""
from collections.abc import Iterator
from fractions import Fraction

from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import GestureTone
from composition_model.thematic_itinerary_gestures import tones
from composition_model.thematic_itinerary_windows import chord_offsets, chord_pcs, chord_root
from theory.grid_harmony import natural_scale_pcs


def _relative_scale(key: str, degree: int) -> tuple[int, ...]:
    root = chord_root(key, degree)
    chord = chord_pcs(key, degree)
    letters = natural_scale_pcs(key)
    ordered = (*letters[degree - 1:], *letters[:degree - 1])
    pcs = tuple((pc + 1) % PITCH_CLASSES if pc not in chord and (pc + 1) % PITCH_CLASSES in chord
                and (pc + 1) % PITCH_CLASSES not in letters else pc for pc in ordered)  # lawcheck: L028 pitch-class fold
    return tuple((pc - root) % PITCH_CLASSES for pc in pcs)  # lawcheck: L028 pitch-class fold


def _pitch(scale: tuple[int, ...], position: int) -> int:
    octave, degree = divmod(position, len(scale))
    return scale[degree] + octave * PITCH_CLASSES  # lawcheck: L028 convert octave count into semitones


def _turn(*, seat: int, direction: int, pivot: int, steps: int) -> tuple[int, ...]:
    return tuple(seat + direction * (i if i <= pivot else 2 * pivot - i) for i in range(steps + 1))


def _shapes(scale: tuple[int, ...], allowed: tuple[int, ...], subdivisions: int, member: int,
            direction: int, policy: dict) -> Iterator[tuple[int, ...]]:
    for sign in dict.fromkeys((direction, *policy["scalar_directions"])):
        for bias in dict.fromkeys((member, *policy["start_members"])):
            for pivot in (subdivisions, *policy["turn_positions"]):
                start = scale.index(allowed[bias])
                moves = _turn(seat=start, direction=sign, pivot=pivot, steps=subdivisions - 1)
                pitches = tuple(_pitch(scale, move) for move in moves)
                if pitches[-1] % PITCH_CLASSES in allowed:  # lawcheck: L028 pitch-class fold
                    yield pitches


def contours(*, key: str, degree: int, subdivisions: int, member: int,
             direction: int, policy: dict, broken_first: bool,
             pickup: int = 0) -> Iterator[tuple[GestureTone, ...]]:
    """Generate bounded scale turns and arpeggios ending on the local chord."""
    scale = _relative_scale(key, degree)
    chord = chord_offsets(key, degree)
    step = Fraction(1, subdivisions)
    scales = (chord, scale) if broken_first else (scale, chord)
    seen: set[tuple[int, ...]] = set()
    for palette in scales:
        for notes in _shapes(palette, chord, subdivisions - pickup, member, direction, policy):
            if notes in seen:
                continue
            seen.add(notes)
            yield tones((i * step, step, pitch) for i, pitch in enumerate(notes, start=pickup))
