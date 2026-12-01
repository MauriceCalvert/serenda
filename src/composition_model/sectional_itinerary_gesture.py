"""Seat sectional gestures against the incoming line and the planned register crest."""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import SCORE_GRID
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


def addressed_rungs(gesture: Gesture, *, inversion: bool) -> tuple[int, ...]:
    return tuple(_LADDER_SIZE - 1 - rung for rung in gesture.contour) if inversion else gesture.contour


def ladder_for(slot: HarmonicSlot, *, minimum: int, maximum: int, target: int, scalar: bool, previous: int, choices: tuple[Gesture, ...], inversion: bool) -> tuple[Gesture, dict[int, int]]:
    scale = set(natural_scale_pcs(key=slot.local_key)) - slot.raised_natural_pcs
    pcs = slot.chord_pcs | scale if scalar else slot.chord_pcs
    candidates = [p for p in range(minimum, maximum + 1) if p % PITCH_CLASSES in pcs]  # lawcheck: L028 -- chord-tone lattice
    allowed = ((gesture, addressed_rungs(gesture, inversion=inversion)) for gesture in choices)
    selected = next(((gesture, used) for gesture, used in allowed if max(used) - min(used) < len(candidates)), None)
    assert selected is not None, f"{slot.local_key} {slot.numeral}: no declared gesture fits {minimum}..{maximum}"
    gesture, used = selected
    rungs = range(_LADDER_SIZE) if len(candidates) >= _LADDER_SIZE else range(min(used), max(used) + 1)
    ladders = [tuple(candidates[i:i + len(rungs)]) for i in range(len(candidates) - len(rungs) + 1)]
    seat = min(ladders, key=lambda line: abs(line[len(line) // 2] - target)
               + 3 * abs(line[used[0] - rungs.start] - previous))
    return gesture, dict(zip(rungs, seat, strict=True))


def realise_gesture(*, slot: HarmonicSlot, gesture: Gesture, ladder: dict[int, int], inversion: bool) -> Line:
    length = slot.end - slot.start
    ticks = length / SCORE_GRID
    total_weight = sum(map(abs, gesture.weights))
    assert ticks.denominator == 1 and ticks >= total_weight, (
        f"{slot.local_key} {slot.numeral}: gesture {gesture.weights} cannot fit the grid in {length}")
    unit = ticks / total_weight
    weight_used = 0
    clock = slot.start
    contour = iter(addressed_rungs(gesture, inversion=inversion))
    line: list[tuple[Fraction, Fraction, int]] = []
    for weight in gesture.weights:
        weight_used += abs(weight)
        end = slot.start + round(weight_used * unit) * SCORE_GRID
        span = end - clock
        if weight > 0:
            line.append((clock, span, ladder[next(contour)]))
        clock = end
    return tuple(line)


def phrase_height(bar: int, *, crest: int, total: int) -> Fraction:
    """Reserve the apex before the remote area's final hinge and release into the close."""
    return Fraction(bar, crest) if bar <= crest else Fraction(total - bar, total - crest)


def gesture_options(texture: str, *, rank: int, bars: int, motif: int) -> tuple[Gesture, ...]:
    """The form's preferred gesture first, then the rest of the same declared texture."""
    gestures = _GESTURES[texture]
    preferred = (int(rank >= bars // 2) if texture == "cascade"
                 else (motif + rank // 2 + int(rank == bars - 1)) % len(gestures))  # lawcheck: L028 -- paired gestures and their answer
    return (gestures[preferred], *(gesture for index, gesture in enumerate(gestures) if index != preferred))
