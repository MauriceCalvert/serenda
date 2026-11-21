"""Seat sectional gestures against the incoming line and the planned register crest."""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import Line
from common.domain_model_parts import PITCH_CLASSES
from theory.grid_harmony import natural_scale_pcs

_LADDER_SIZE = 7

@dataclass(frozen=True)
class Gesture:
    weights: tuple[int, ...]  # negative means a rest
    contour: tuple[int, ...]


# Authored rhythms representing declamation, free runs, broken chords, and answered calls.
_GESTURES = {
    "sweep": (
        Gesture((-4, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (0, 2, 1, 3, 4, 2, 3, 5, 4, 3, 2, 1)),
        Gesture((2, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 2), (4, 5, 6, 4, 3, 4, 2, 3, 1, 2, 0, 1)),
    ),
    "recitative": (
        Gesture((3, 1, 2, -2), (3, 2, 3)),
        Gesture((-1, 2, 1, 1, 3), (1, 3, 2, 1)),
        Gesture((2, 1, 1, -1, 1, 2), (4, 3, 2, 1, 2)),
    ),
    "cascade": (
        Gesture((1,) * 8, (0, 2, 4, 5, 2, 3, 1, 2)),
        Gesture((1,) * 16, (5, 3, 4, 2, 3, 1, 2, 0, 2, 3, 5, 6, 5, 3, 2, 1)),
        Gesture((2, 1, 1, 2, 2), (4, 2, 3, 5, 2)),
    ),
    "reply": (
        Gesture((-2, 1, 1, 2, 2), (2, 4, 3, 2)),
        Gesture((2, 2, -1, 1, 1, 1), (1, 3, 2, 4, 2)),
    ),
}


def ladder_for(slot: HarmonicSlot, *, minimum: int, maximum: int, target: int, scalar: bool, previous: int, attack: int) -> tuple[int, ...]:
    scale = set(natural_scale_pcs(key=slot.local_key)) - slot.raised_natural_pcs
    pcs = slot.chord_pcs | scale if scalar else slot.chord_pcs
    candidates = [p for p in range(minimum, maximum + 1) if p % PITCH_CLASSES in pcs]  # lawcheck: L028 -- chord-tone lattice
    assert len(candidates) >= _LADDER_SIZE, (
        f"{slot.local_key} {slot.numeral}: no seven-tone ladder in {minimum}..{maximum}")
    ladders = [tuple(candidates[i:i + _LADDER_SIZE]) for i in range(len(candidates) - _LADDER_SIZE + 1)]
    return min(ladders, key=lambda line: abs(line[len(line) // 2] - target) + 3 * abs(line[attack] - previous))


def realise_gesture(*, slot: HarmonicSlot, gesture: Gesture, ladder: tuple[int, ...], inversion: bool) -> Line:
    seat = ladder[::-1] if inversion else ladder
    length = slot.end - slot.start
    unit = length / sum(map(abs, gesture.weights))
    clock = slot.start
    contour = iter(gesture.contour)
    line: list[tuple[Fraction, Fraction, int]] = []
    for weight in gesture.weights:
        span = abs(weight) * unit
        if weight > 0:
            line.append((clock, span, seat[next(contour)]))
        clock += span
    return tuple(line)


def phrase_height(bar: int, *, crest: int, total: int) -> Fraction:
    """Reserve the apex before the remote area's final hinge and release into the close."""
    return Fraction(bar, crest) if bar <= crest else Fraction(total - bar, total - crest)


def gesture_for(texture: str, *, rank: int, bars: int, motif: int) -> Gesture:
    gestures = _GESTURES[texture]
    if texture == "cascade":
        return gestures[1] if rank >= bars // 2 else gestures[0]
    return gestures[(motif + rank // 2 + int(rank == bars - 1)) % len(gestures)]  # lawcheck: L028 -- alternate paired gestures and their last-bar answer
