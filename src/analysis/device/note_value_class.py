# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The NOTE-VALUE CLASSES a measured corpus duration snaps to (the one definition).

A duration read from the corpus is a measured interval, so it is named by the note value it lies
nearest to in LOG space: the binary values, their dots and the triplet family, each within
_SNAP_TOLERANCE (a ratio). A duration no class lies that close to is NOTE_VALUE_IRREGULAR, kept as its
own bucket so a table's counts stay whole, and dropped by every draw.

Two mines read this one table: the subject-geometry report (tools/corpus/analyse_subject_geometry.py,
whose head_source the canons draw) and the voice-faithful heads mine
(analysis.device.subject_heads_table, subject_quality_first.md P2). It lived privately in the geometry
tool until the second reader arrived; the values and the rule moved here unchanged, so that report is
byte-identical.
"""
from fractions import Fraction

from common.constants import NOTE_VALUE_IRREGULAR

# Note-value classes on the whole-note lattice: binary values, their dots, and the triplet family.
_NOTE_VALUE_CLASSES: dict[str, Fraction] = {
    "1/64": Fraction(1, 64), "1/32": Fraction(1, 32), "3/64": Fraction(3, 64),
    "1/16": Fraction(1, 16), "3/32": Fraction(3, 32), "1/8": Fraction(1, 8),
    "3/16": Fraction(3, 16), "1/4": Fraction(1, 4), "3/8": Fraction(3, 8),
    "1/2": Fraction(1, 2), "3/4": Fraction(3, 4), "1": Fraction(1),
    "1/24": Fraction(1, 24), "1/12": Fraction(1, 12), "1/6": Fraction(1, 6),
    "1/3": Fraction(1, 3),
}
_SNAP_TOLERANCE: float = 1.06   # accept a class within 6% of the measured value


def snap_duration(dur: Fraction) -> str:
    """The note-value class nearest *dur* in log space, or NOTE_VALUE_IRREGULAR if none is within
    tolerance -- so triplet and dotted values land on their own class, not a wrong binary one."""
    x = float(dur)
    best_name, best_ratio = NOTE_VALUE_IRREGULAR, _SNAP_TOLERANCE
    for name, val in _NOTE_VALUE_CLASSES.items():
        ratio = max(x, float(val)) / min(x, float(val))
        if ratio < best_ratio:
            best_name, best_ratio = name, ratio
    return best_name
