"""Proto slots -- the construction intermediate of the harmonic grid.

A _Proto records one bar (or half-bar) owner's harmonic intent before the
resolve pass turns it into a HarmonicSlot with pcs, raised pcs and numerals.
Hoisted out of harmonic_planner (M008); the per-owner proto builders
(harmonic_planner_cadence, harmonic_planner_lines) and the dominant-prep and
resolve passes all share this type and the bar-window helper.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class _Proto:
    start:            Fraction
    end:              Fraction
    local_key:        str
    root_degree:      int          # diatonic root in local_key
    force_dominant:   bool         # chord = true dominant triad of local_key
    secondary_target: str | None   # key whose dominant this slot is (V/x)
    numeral_override: str | None   # e.g. "V/V"
    is_dominant_prep: bool


def _bar_window(bar: int, bl: Fraction) -> tuple[Fraction, Fraction]:
    return ((bar - 1) * bl, bar * bl)
