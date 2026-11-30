"""Harmonic slots and their chromatic warrants for thematic stations."""
from collections.abc import Iterable
from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_windows import DOMINANT, TONIC, cadence_bounds, chord_pcs, chord_root, display_windows
from planner.key_journey_resolver import resolve_journey
from theory.grid_harmony import alterations_from_chord, dominant_triad_pcs
from theory.harmony_scale import parse_key

_FLAT_SEVENTH = 10
_MAJOR_THIRD = 4
_NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII")
_FUNCTIONS = ("T", "PD", "T", "PD", "D", "T", "D")


def fifth(key: str) -> str:
    return resolve_journey(key, ["V"])[0]


def _slot(start: Fraction, end: Fraction, key: str, degree: int,
          *, seventh_of: str | None = None, label: str = "") -> HarmonicSlot:
    function = _FUNCTIONS[degree - 1]
    chord = chord_pcs(key, degree)
    root = chord_root(key, degree)
    if seventh_of is not None:
        function = "D"
        root = parse_key(fifth(seventh_of))[0]
        chord = dominant_triad_pcs(seventh_of) | {(root + _FLAT_SEVENTH) % PITCH_CLASSES}  # lawcheck: L028 pitch-class fold
    major = (root + _MAJOR_THIRD) % PITCH_CLASSES in chord  # lawcheck: L028 pitch-class fold
    numeral = _NUMERALS[degree - 1] if major else _NUMERALS[degree - 1].lower()
    return HarmonicSlot(start, end, key, function, label or numeral, root, chord,
                        alterations_from_chord(chord_pcs=chord, local_key=key), degree == DOMINANT)


def slots(*, stop: Stop, local_key: str, start: Fraction, end: Fraction, beat: Fraction,
          motif: dict, display_policy: dict, seed: int) -> Iterable[HarmonicSlot]:
    key = stop.key
    if stop.station.kind == "applied":
        yield _slot(start, end, local_key, DOMINANT, label=f"V7/{stop.station.area}", seventh_of=key)
        return
    preparation, release = (cadence_bounds(end, beat, motif["close"]) if stop.station.kind == "recall"
                            else (end, end))
    windows = display_windows(stop=stop, start=start / beat, end=preparation / beat,
                              policy=display_policy, seed=seed)
    if stop.station.kind == "exposition":
        opening = motif["opening"]
        answer = start + opening["answer"] * beat
        main = start + opening["four_parts"] * beat
        yield _slot(start, answer, key, TONIC)
        if opening.get("exact_answer"):
            yield _slot(answer, main, fifth(key), TONIC, label="I")
        else:
            yield _slot(answer, main, key, DOMINANT)
        start = main
    for window in windows:
        low, high = window.start * beat, window.end * beat
        if start < low:
            yield _slot(start, low, key, TONIC)
        yield _slot(low, high, key, window.degree)
        start = high
    if start < preparation:
        yield _slot(start, preparation, key, TONIC)
    if preparation < end:
        yield _slot(preparation, release, key, DOMINANT)
        yield _slot(release, end, key, TONIC)
