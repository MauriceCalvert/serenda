# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Functional-harmony grid dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class HarmonicSlot:
    """One cell of the HarmonicGrid (v1_2_plan Phase H item 1).

    Chord content is chromatic pitch classes, not degrees, so consumers
    in any degree frame (episode from_key, cadence local_key) read the
    same harmony. raised_natural_pcs lists NATURAL scale pcs of
    local_key that sound one semitone higher in this slot (the OD-1/B2
    chromatic warrant: leading tones under dominant function, including
    tonicised degrees of secondary dominants)."""
    start:              Fraction        # absolute onset, whole-note units
    end:                Fraction        # exclusive
    local_key:          str             # journey key active in the slot
    function:           str             # "T" | "PD" | "D"
    numeral:            str             # Roman numeral in local_key; "V/V" = secondary dominant
    root_pc:            int             # chromatic pitch class of the chord root
    chord_pcs:          frozenset[int]  # chromatic pitch classes of the slot chord
    raised_natural_pcs: frozenset[int]  # natural pcs sounding raised (+1 semitone)
    is_dominant_prep:   bool            # pre-cadential dominant prolongation

@dataclass(frozen=True)
class HarmonicGrid:
    """Contiguous functional-harmony slots covering the whole piece."""
    slots: tuple[HarmonicSlot, ...]     # ascending, contiguous, cover [0, piece_end)
