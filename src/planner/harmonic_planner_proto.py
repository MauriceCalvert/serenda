"""Proto slots -- the construction intermediate of the harmonic grid.

A Proto records one bar (or half-bar) owner's harmonic intent before the
resolve pass turns it into a HarmonicSlot with pcs, raised pcs and numerals.
Hoisted out of harmonic_planner (M008); the per-owner proto builders
(harmonic_planner_cadence, harmonic_planner_lines) and the dominant-prep and
resolve passes all share this type and the bar-window helper.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Proto:
    start:            Fraction
    end:              Fraction
    local_key:        str
    root_degree:      int          # diatonic root in local_key
    force_dominant:   bool         # chord = true dominant triad of local_key
    secondary_target: str | None   # key whose dominant this slot is (V/x)
    numeral_override: str | None   # e.g. "V/V"
    is_dominant_prep: bool
    # A minor-key Picardy final: this tonic slot's third is RAISED, so the resolve
    # pass builds a MAJOR tonic triad (I, not i) -- like the forced dominant, a fixed
    # quality that overrides any drawn one, so the raised third is spelled and
    # warranted (cadence_redesign.md sec 7.4). On the driver path this slot is the ONE
    # source of the raise: the cadence renderer spells from it and adds none (#0387).
    # Default False leaves every other slot bit-for-bit unchanged.
    picardy_third:    bool = False
    # The SEAM_GRADES member a W3 seam stamp wrote (harmonic_planner_seam_grade), copied onto the
    # slot by the resolve pass. "" = no seam grade touched this proto, which leaves it unchanged.
    seam_grade:       str = ""
    # The key whose applied dominant the NEXT half sounds, when this half is a W3 approach's first
    # half: the resolve pass declares that chord's raises here too (L010 as amended 2026-09-23,
    # charter S5.1 item 17). None -- every other proto -- declares only its own chord's raises.
    leads_into:       str | None = None
    # The leap ladder can state the root of a triad above a fixed off-root pedal.
    pedal_triad: bool = False


def _bar_window(bar: int, bl: Fraction) -> tuple[Fraction, Fraction]:
    return ((bar - 1) * bl, bar * bl)
