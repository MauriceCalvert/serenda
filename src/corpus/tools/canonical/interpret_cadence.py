"""Cadence classification from bass+soprano scale degree at a metric arrival (Tier 2, T4).

Ported unchanged from the retired `analysis/interpret/cadence.py` -- it works from scale
degrees, which the re-keying does not touch.

Working from the flicker-immune SCALE DEGREES of the bass approach + arrival and the
soprano arrival -- not the note-derived tHarmony grid, which flickers many chords per bar
over 2-voice slices -- classify the close: PAC / IAC / plagal / HC / Phrygian / deceptive.
Pure + deterministic. Strength 1-5 mirrors the generation-side final-cadence weight
(D017): a PAC closes hardest; ``unknown`` (strength 0) marks an arrival that is not a
cadential goal, so the faithfulness gate can flag a piece with no recognised final close.
"""
from __future__ import annotations

from dataclasses import dataclass

UNKNOWN = "unknown"
# `evaded` -- an authentic close that sets up its arrival and withholds it (DCML's EC) -- is
# never CLASSIFIED here: only an expert score's labels name it (interpret_score_labels,
# dcml_programme.md S2). Its strength is the deceptive close's, the other interrupted authentic.
_STRENGTH = {"PAC": 5, "IAC": 4, "plagal": 3, "deceptive": 3, "evaded": 3, "HC": 2,
             "Phrygian": 2, UNKNOWN: 0}
TYPES: frozenset[str] = frozenset(_STRENGTH)   # the vocabulary, from the strength table
_CONF = {"PAC": 0.9, "IAC": 0.75, "plagal": 0.6, "deceptive": 0.55, "evaded": 0.55, "HC": 0.6,
         "Phrygian": 0.6, UNKNOWN: 0.0}


@dataclass(frozen=True)
class Cadence:
    bar: int
    onset: float
    ctype: str
    strength: int
    confidence: float
    is_final: bool


def classify(approach_deg: int | None, arrival_deg: int | None, soprano_deg: int | None,
             mode: str) -> str:
    """Cadence type from the bass approach->arrival degrees + soprano arrival degree.
    ``unknown`` when the arrival is not a cadential goal (scale degree 1/5/6)."""
    if arrival_deg == 1:
        if approach_deg == 5 and soprano_deg == 1:
            return "PAC"                              # V->I, root, soprano on the tonic
        if approach_deg == 4:
            return "plagal"                          # IV->I
        return "IAC"                                 # V->I imperfect, or vii6/ii->I
    if arrival_deg == 5:
        return "Phrygian" if mode == "minor" and approach_deg == 6 else "HC"
    if arrival_deg == 6 and approach_deg == 5:
        return "deceptive"                           # V->vi
    return UNKNOWN


def make(bar: int, onset: float, ctype: str, is_final: bool) -> Cadence:
    return Cadence(bar, onset, ctype, _STRENGTH[ctype], _CONF[ctype], is_final)
