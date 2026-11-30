"""The meter-relative harmonic windows of a thematic display."""
from dataclasses import dataclass
from fractions import Fraction
from random import Random

from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_rules import Stop
from theory.grid_harmony import dominant_triad_pcs, natural_scale_pcs, triad_pcs
from theory.harmony_scale import parse_key

TONIC = 1
DOMINANT = 5


@dataclass(frozen=True)
class DisplayWindow:
    start: Fraction
    end: Fraction
    degree: int
    subdivisions: int
    stretto: bool
    scale: Fraction
    right: tuple[int, ...]
    left: tuple[int, ...]
    support: Fraction


def chord_root(key: str, degree: int) -> int:
    return natural_scale_pcs(key)[degree - 1]


def chord_pcs(key: str, degree: int) -> frozenset[int]:
    return dominant_triad_pcs(key) if degree == DOMINANT else triad_pcs(key, degree)


def chord_offsets(key: str, degree: int) -> tuple[int, ...]:
    root = chord_root(key, degree)
    return tuple(sorted((pc - root) % PITCH_CLASSES for pc in chord_pcs(key, degree)))  # lawcheck: L028 pitch-class fold


def cadence_bounds(end: Fraction, beat: Fraction, close: dict) -> tuple[Fraction, Fraction]:
    release = end - close["tonic"] * beat
    return release - close["dominant"] * beat, release


def display_windows(*, stop: Stop, start: Fraction, end: Fraction,
                    policy: dict, seed: int) -> tuple[DisplayWindow, ...]:
    config = policy.get("stages", {}).get(stop.station.display)
    if not config:
        return ()
    first = start + config["lead_in"]
    last = end
    size = config["window"]
    interval = config.get("stretto_every", 0)
    rng = Random(seed + stop.start)
    mode = parse_key(stop.key)[1]
    progression = config.get("harmonies") or rng.choice(policy[mode])
    shapes = config["figures"]
    assert shapes, f"The {stop.station.display} display needs a figure schedule"
    windows: list[DisplayWindow] = []
    while first < last:
        index = len(windows)
        degree = progression[index % len(progression)]  # lawcheck: L028 index into a repeating harmonic cycle
        right = last if last - first <= size + 1 else first + size
        assert right > first, f"Display window must advance from {first}"
        stretto = bool(interval and index % interval == 0 and right - first >= size)  # lawcheck: L028 window index and length in felt beats
        shape = shapes[min(index, len(shapes) - 1)]
        windows.append(DisplayWindow(first, right, degree, config["subdivisions"], stretto,
                                     Fraction(shape.get("scale", stop.station.speed)),
                                     tuple(shape["right"]), tuple(shape["left"]),
                                     Fraction(config.get("support", 0))))
        first = right
    return tuple(windows)
