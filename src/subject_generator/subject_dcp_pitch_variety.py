"""The countersubject needs three distinct sounding pitch classes."""
from collections.abc import Sequence

from common.constants import SUBJECT_SWEEP_MIN_PITCH_CLASSES
from common.domain_model_parts import PITCH_CLASSES
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key


MIN_COUNTERSUBJECT_NOTES: int = 4


def varied_pitches(*, degrees: Sequence[int], key: str, alterations: list[int] | None) -> bool:
    """Count chromatically spelled pitch classes independently of octave."""
    scale = MINOR_SCALE_ST if parse_key(key)[1] == "minor" else MAJOR_SCALE_ST
    deltas = alterations if alterations is not None else [0] * len(degrees)
    pitches = {(scale[degree - 1] + delta) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
               for degree, delta in zip(degrees, deltas, strict=True)}
    return len(pitches) >= SUBJECT_SWEEP_MIN_PITCH_CLASSES
