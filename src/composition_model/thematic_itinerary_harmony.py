"""Harmonic slots and their chromatic warrants for thematic stations."""
from collections.abc import Iterable
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_rules import Stop
from planner.key_journey_resolver import resolve_journey
from theory.grid_harmony import alterations_from_chord, dominant_triad_pcs, triad_pcs
from theory.harmony_scale import parse_key

_TONIC = 1
_DOMINANT = 5
_FLAT_SEVENTH = 10


def fifth(key: str) -> str:
    return resolve_journey(key, ["V"])[0]


def _slot(start: Fraction, end: Fraction, key: str, degree: int, numeral: str,
          *, seventh_of: str | None = None) -> HarmonicSlot:
    function = "T" if degree == _TONIC else "D"
    chord = triad_pcs(key, degree) if degree == _TONIC else dominant_triad_pcs(key)
    root = parse_key(key if degree == _TONIC else fifth(key))[0]
    if seventh_of is not None:
        function = "D"
        root = parse_key(fifth(seventh_of))[0]
        chord = dominant_triad_pcs(seventh_of) | {(root + _FLAT_SEVENTH) % PITCH_CLASSES}  # lawcheck: L028 pitch-class fold
    return HarmonicSlot(start, end, key, function, numeral, root, chord,
                        alterations_from_chord(chord_pcs=chord, local_key=key), degree == _DOMINANT)


def slots(*, stop: Stop, local_key: str, start: Fraction, end: Fraction, beat: Fraction,
          opening: dict) -> Iterable[HarmonicSlot]:
    key = stop.key
    local_i = "i" if key.endswith("m") else "I"
    if stop.station.kind == "applied":
        yield _slot(start, end, local_key, _DOMINANT, f"V7/{stop.station.area}", seventh_of=key)
    elif stop.station.kind == "exposition":
        answer = start + opening["answer"] * beat
        main = start + opening["four_parts"] * beat
        yield _slot(start, answer, key, _TONIC, local_i)
        yield _slot(answer, main, key, _DOMINANT, "V")
        yield _slot(main, end, key, _TONIC, local_i)
    elif stop.station.kind == "recall":
        preparation = end - 2 * beat
        release = end - beat
        yield _slot(start, preparation, key, _TONIC, local_i)
        yield _slot(preparation, release, key, _DOMINANT, "V")
        yield _slot(release, end, key, _TONIC, local_i)
    else:
        yield _slot(start, end, key, _TONIC, local_i)
