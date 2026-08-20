# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Cadence and dramaturgic-arc dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class CadenceSpec:
    bar:          int        # resolution bar, 1-based
    cadence_type: str        # "PAC" | "HC" | "IAC" | "DC" | "PHRYGIAN"
    local_key:    str
    suspension:   str | None # "4-3" | "7-6" | "9-8" | None
    bars:         int        # bars consumed: 2 for PAC/IAC/DC, 1 or 2 for HC/PHRYGIAN
    octaves:      dict[int, list[int]]  # voice_index -> [octave per note in this voice's template sequence]
    template:     str | None = None     # template name; None = type default (CADENCE_TEMPLATE_FOR_TYPE)
    # Canonical cadence policy provenance (finding #0071). Defaulted so isolated
    # renderer fixtures/tools can build a spec without the policy layer.
    slot:         str | None = None             # structural slot it fills (cadence_policy)
    strength:     int | None = None             # target strength 1-5 (legacy; superseded by weight)
    tells:        tuple[str, ...] = ()           # period ornaments it carries
    # Cadence-redesign family provenance (cadence_redesign.md sec 6-7). The final is a
    # FAMILY drawn by the planner (cadence_select) and recorded here; the renderer is a
    # pure function of these fields (no render-time RNG, A005).
    weight:        str | None = None            # comma | light | full | grand (the GESTURE breadth)
    soprano_close: str | None = None            # neighbour | turn | descent | grand | tenth
    voicing:       str | None = None            # octave | tenth (the 2-voice final sonority)
    third_quality: str | None = None            # major | minor -- the Picardy draw (minor tenths)

@dataclass(frozen=True)
class DramaturgicArc:
    climax_bar:          int
    tension_curve:       list[float]  # one per bar, 0.0-1.0; index 0 = bar 1
    register_apex_upper: int          # MIDI pitch apex for highest voice
    register_apex_lower: int          # MIDI pitch apex for lowest voice
