"""A figure's GOVERNING currency: its MODAL note value, binned by magnitude to 8th/16th/32nd/other.

One definition, three readers that must agree (L017): the per-piece currency draw
(`composition_model.device_schedule_currency`, which ranks and gates cells by it), the moving peer's
refusal gate (`planner.peer_rhythm_source.serves_figure`, which asks whether a dialogue piece may run
in a figure's currency at all), and the peer-rhythm mine (`analysis.device.peer_currency_profile`,
which classes each Bach bar's figure by the same rule, so a bar it counts as an 8th bar is one the gate
would call an 8th figure). The modal value itself is read raw by `analysis.device.figure_inventory`.
It lives in `common`, below all of them, because the analysis layer never imports the composition
layer (A009).

It is NOT `common.currency`, which answers a different question -- the fastest class carrying a tenth
of a passage's onsets, a SURFACE currency for the break-window and finals mines. This one is the
figure's modal value: what the figure runs in, not the fastest thing it touches.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Sequence

from common.domain import GestureCell

CURR_8TH: str = "8th"
CURR_16TH: str = "16th"
CURR_32ND: str = "32nd"
CURR_OTHER: str = "other"
# Every class the binning can return -- the vocabulary a mined per-currency profile is keyed by.
FIGURE_CURRENCIES: tuple[str, ...] = (CURR_8TH, CURR_16TH, CURR_32ND, CURR_OTHER)


def modal_value(values: Sequence[Fraction]) -> Fraction:
    """The most common value of a run of note values (durations, or inter-onset gaps). A tie goes to
    the value met FIRST, `Counter.most_common`'s own order -- the rule the cell draw has always used,
    kept exactly so no drawn cell changes class."""
    assert values, "modal_value: a figure with no note values has no modal value"
    return Counter(values).most_common(1)[0][0]


def modal_currency(values: Sequence[Fraction]) -> str:
    """The currency of a run of note values: its modal value binned by magnitude."""
    # Bin edges (whole-note units): [3/32, 3/16) -> 8th, [3/64, 3/32) -> 16th, [0, 3/64) -> 32nd,
    # >= 3/16 -> other. 1/8=0.125, 1/16=0.0625, 1/32=0.03125 sit at each bin's centre.
    eighth_ceil: Fraction = Fraction(3, 16)     # 0.1875 -- at/above is a quarter-ish "other"
    eighth_floor: Fraction = Fraction(3, 32)    # 0.09375
    sixteenth_floor: Fraction = Fraction(3, 64)  # 0.046875
    modal: Fraction = modal_value(values)
    if modal >= eighth_ceil:
        return CURR_OTHER
    if modal >= eighth_floor:
        return CURR_8TH
    if modal >= sixteenth_floor:
        return CURR_16TH
    return CURR_32ND


def cell_currency(cell: GestureCell) -> str:
    """A cell's governing currency: the modal value of its durations (`modal_currency`)."""
    return modal_currency(cell.durations)
