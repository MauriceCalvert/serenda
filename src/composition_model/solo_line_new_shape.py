"""The solo line's NEW SHAPES (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): the model's own tiles, seated.

A new shape is one of the model's TEMPLATES at the window's own phase and bar position -- the rows repeat, and
their multiplicity is the model's own count of how often it wrote that tile there -- seated on the window's
chord in its local key. A silent template is never drawn (S8.15: every silence in the three preludes is the
shadow of a struck multi-stop chord, which S6 writes and S4a does not), so a phase whose whole pool is silent
offers nothing and its window rests.

A SEATING is a base diatonic position for the template's root. It must be one the root allows -- the template's
notes are steps above its own root -- and the tile STANDS ON the bar's bass, so it is the lowest such base with
no note under the anchor: the tile's lowest note is the anchor itself where that note takes the anchor's own
diatonic class, and the step above it otherwise. There is no octave to choose (S8.15: choosing one by the seam
let the line float free of its planned bass and walk up to its ceiling by bar 2), so what the seam decides
(`solo_line_seam`) is WHICH TEMPLATE, among the ones the window offers.
"""
from __future__ import annotations

from common.domain import PlanFigure, PlanTemplate
from composition_model.solo_line_tiles import Key, to_midi
from composition_model.solo_line_windows import BarSeat

_STEPS = 7
_OCTAVE = 12
_BAR_LINE = "bar_line"


def pool(*, figure: PlanFigure, phase: str, opens_bar: bool) -> tuple[PlanTemplate, ...]:
    """The model's sounding templates at that phase and bar position, as often as it wrote each."""
    return tuple(t for t in figure.templates if t.phase == phase and t.opens_bar == opens_bar and t.onsets)


def positions(*, key: Key, low: int, high: int) -> tuple[int, ...]:
    """Every diatonic position of `key` whose natural pitch lies in [low, high]."""
    # The octave a position sits in, bounded from the pitch it must reach: its own scale step adds at most an
    # octave, so one octave of slack below and none above covers every position in the band, and the filter
    # below takes the exact ones. Read off the KEY's tonic, never the MIDI octave -- a position's octave counts
    # from the tonic, so `low // 12` misses the position the bass itself sits on in every key but C.
    octaves = range((low - key[0] - _OCTAVE) // _OCTAVE - 1,  # lawcheck: L028 pitch to octave, one unit
                    (high - key[0]) // _OCTAVE)               # lawcheck: L028 pitch to octave, one unit
    found = (octave * _STEPS + step for octave in octaves for step in range(_STEPS))
    return tuple(p for p in found if low <= to_midi(p, key) <= high)


def seatings(*, template: PlanTemplate, seat: BarSeat, seats: tuple[int, ...]) -> tuple[int, ...]:
    """The base position this template takes, or none. A tile stands ON its bar's bass: its base is the LOWEST
    its root allows with no note under the anchor, so its lowest note is the anchor itself where that note takes
    the anchor's own diatonic class and the step above it otherwise (S8.15). A tile too wide to fit under the
    bar's ceiling from there is too wide for the bar, and is not offered."""
    low, high = min(template.offsets), max(template.offsets)
    bases = [p - low for p in seats if (p - low - seat.root_class) % _STEPS == 0]  # lawcheck: L028 diatonic-degree wrap
    return tuple(base for base in bases[:1] if to_midi(base + high, seat.key) <= seat.ceiling)


def offers(*, figure: PlanFigure, seat: BarSeat, place: str) -> tuple[tuple[PlanTemplate, int], ...]:
    """Every (template, base) the window offers, in pool order.

    A bar OPENS ON ITS BASS: at a bar line the templates are those whose lowest note takes the anchor's own
    diatonic class, so the anchor is struck rather than merely cleared (S8.15). Where the model has no such
    tile at that phase, and inside the bar, the whole pool stands."""
    found = pool(figure=figure, phase=seat.phase, opens_bar=place == _BAR_LINE)
    seats = positions(key=seat.key, low=seat.anchor, high=seat.ceiling)
    standing = _offers(found=[t for t in found if min(t.offsets) % _STEPS == seat.anchor_class],  # lawcheck: L028 diatonic-degree wrap
                       seat=seat, seats=seats)
    return standing if place == _BAR_LINE and standing else _offers(found=found, seat=seat, seats=seats)


def _offers(*, found: list[PlanTemplate], seat: BarSeat,
            seats: tuple[int, ...]) -> tuple[tuple[PlanTemplate, int], ...]:
    return tuple((template, base) for template in found
                 for base in seatings(template=template, seat=seat, seats=seats))
