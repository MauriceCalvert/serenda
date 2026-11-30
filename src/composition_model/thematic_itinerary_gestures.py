"""Original chord-member gestures and their beat-relative transformations."""
from collections.abc import Iterable
from fractions import Fraction

from common.domain_thematic_itinerary import GestureTone
from common.domain_model_parts import PITCH_CLASSES
from rng import RngSource
from theory.grid_harmony import triad_pcs
from theory.harmony_scale import parse_key

Weights = tuple[tuple[Fraction, Fraction, int], ...]


def chord_intervals(key: str) -> tuple[int, ...]:
    root, _ = parse_key(key)
    return tuple(sorted((pc - root) % PITCH_CLASSES for pc in triad_pcs(key, 1)))  # lawcheck: L028 pitch-class fold


def _partitions(total: int, count: int, rng: RngSource) -> tuple[Fraction, ...]:
    inside = list(range(1, total))
    rng.shuffle(inside)
    cuts = [0, *sorted(inside[:count - 1]), total]
    return tuple(Fraction(b - a, total) for a, b in zip(cuts, cuts[1:]))


def _cell(*, rng: RngSource, rule: dict, divisions: int, first: int, last: int) -> Weights:
    clock = Fraction(0)
    member = first
    result: list[tuple[Fraction, Fraction, int]] = []
    for counts in rule["attacks_per_beat"]:
        for length in _partitions(divisions, rng.choice(counts), rng):
            result.append((clock, length, member))
            clock += length
            member = (member + rng.choice(rule["moves"])) % divisions
    # The held member has its own approach rather than a re-struck final pitch.
    if result[-1][2] == last:
        onset, length, _ = result[-1]
        candidates = sorted(set(range(divisions)) - {last, result[-2][2]})
        result[-1] = onset, length, rng.choice(candidates)
    return (*result, (clock, Fraction(1), last))


def material(rule: dict, rng: RngSource, divisions: int) -> tuple[Weights, Weights, Weights]:
    first, last = rule["first_member"], rule["last_member"]
    others = sorted(set(range(divisions)) - {first})
    return (_cell(rng=rng, rule=rule, divisions=divisions, first=first, last=last),
            *(_cell(rng=rng, rule=rule, divisions=divisions, first=m, last=first) for m in others))


def head(cell: Weights, beats: Fraction) -> Weights:
    return tuple((at, min(length, beats - at), member) for at, length, member in cell if at < beats)


def voice(cell: Weights, chord: tuple[int, ...]) -> tuple[GestureTone, ...]:
    return tuple(GestureTone(at, length, chord[member]) for at, length, member in cell)


def tones(events: Iterable[tuple[Fraction, Fraction, int]]) -> tuple[GestureTone, ...]:
    return tuple(GestureTone(at, length, interval) for at, length, interval in events)
