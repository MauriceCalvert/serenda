"""Per-piece governing CURRENCY for a device-schedule prelude (finding 0330 Stage 2, Lever 1).

Every device-schedule prelude used to hold ONE rhythmic currency -- always sixteenths -- because the
figure pool held only 16th figures. With the pool corpus-grounded (real 8th/16th figures,
`prelude_suitability`) a piece now DRAWS a governing currency per seed and prefers a cell of that
grain, so seeds inhabit different rhythmic worlds.

Kept apart from `device_schedule_cells` (which draws the cell) because currency SELECTION is a
distinct idea from cell drawing (L002/M008). `feasible_currencies` imports the pool helpers from
`device_schedule_cells` locally, at call time, to keep the module dependency one-way (the cell module
imports `currency_first` from here).

FALLBACK IS ILLEGAL (operator 2026-08-25): the per-piece currency is drawn from the FEASIBLE set --
the currencies that actually have a seatable cell for this piece -- exactly as the metre is drawn from
the mined-and-profiled metres. So an 8th target is only ever chosen when an 8th cell seats, never a
silent 16th.
"""
from __future__ import annotations

import random
from collections import Counter
from fractions import Fraction
from typing import Callable

from common.domain import GestureCell, ResolvedBrief
from composition_model.device_schedule_cell_metre import SourcedCell
from composition_model.device_schedule_geometry import GRAMMARS_DIR

# A cell's governing currency, binned by its MODAL note-value's magnitude (dotted values fall to the
# nearest bin). A value at a quarter or slower is "other" -- a real prelude figure but not a currency
# this axis targets, so it is never a draw target.
CURR_8TH: str = "8th"
CURR_16TH: str = "16th"
_CURR_32ND: str = "32nd"
_CURR_OTHER: str = "other"
# Magnitude bin edges (whole-note units): [3/32, 3/16) -> 8th, [3/64, 3/32) -> 16th,
# [0, 3/64) -> 32nd, >= 3/16 -> other. 1/8=0.125, 1/16=0.0625, 1/32=0.03125 sit at each bin's centre.
_CURR_8TH_FLOOR: Fraction = Fraction(3, 32)   # 0.09375
_CURR_16TH_FLOOR: Fraction = Fraction(3, 64)  # 0.046875
_CURR_8TH_CEIL: Fraction = Fraction(3, 16)    # 0.1875 -- at/above is a quarter-ish "other"

# The compose grid is 1/16 (operator ruling 2026-08-25), so the currency axis is {8th, 16th}.
_GRID_CURRENCIES: frozenset = frozenset({CURR_8TH, CURR_16TH})
# The mined governing-currency rate across Bach's preludes (finding 0330): ~24% eighth (the 8th-to-16th
# split of Bach's governing currency, 21 to 65) when BOTH are feasible; the 16th remainder otherwise.
_EIGHTH_RATE: float = 0.24
_CURRENCY_RNG_SALT: int = 0xC0DA11  # distinct from the cell/develop/companion/walk salts


def cell_currency(cell: GestureCell) -> str:
    """A cell's governing currency: its MODAL note-value, binned by magnitude to 8th/16th/32nd, else
    'other' (a quarter or slower). Used to rank the draw toward the piece's target currency."""
    modal: Fraction = Counter(cell.durations).most_common(1)[0][0]
    if modal >= _CURR_8TH_CEIL:
        return _CURR_OTHER
    if modal >= _CURR_8TH_FLOOR:
        return CURR_8TH
    if modal >= _CURR_16TH_FLOOR:
        return CURR_16TH
    return _CURR_32ND


def currency_first(pool: list[SourcedCell], target: str) -> list[SourcedCell]:
    """*pool* reordered so cells of the target governing currency sort first -- a STABLE preference
    over whatever order the caller already imposed (variety- or contour-first), so within the target
    currency the prior ranking is preserved. Applied as the MOST significant key by sorting last
    (stable-sort layering); the target is always feasible, so this brings a target cell to the front.

    It ranks pool ROWS (cell + its mined metre, #0507), because the metre gate downstream needs the
    source metre and a ranking that dropped it would hand the draw a cell it could not judge."""
    return sorted(pool, key=lambda row: cell_currency(row[1]) != target)


def feasible_currencies(
    *, brief: ResolvedBrief, seats: "Callable[[GestureCell], bool]", metre: tuple[int, int],
) -> frozenset:
    """The grid currencies ({8th, 16th}) that have a cell fit to carry THIS piece -- one the metre
    gate admits in *metre*, that is interesting, AND seats in compass. The per-piece currency is
    drawn only from this set, so the draw never falls back (FALLBACK IS ILLEGAL): the metre pattern,
    applied to currency.

    It takes the METRE rather than a bar length (#0507): the gate now reads each candidate's own
    mined metre against the destination's beat, which a bar length alone cannot express -- 6/8 and
    3/4 share one."""
    from composition_model.device_schedule_cell_metre import cell_fits_metre
    from composition_model.device_schedule_cells import _interesting, _load_vocab
    path = GRAMMARS_DIR / f"{brief.schedule_type}_cells.yaml"
    got: set = set()
    for source_metre, cell in _load_vocab(path):
        cur = cell_currency(cell)
        if (cur in _GRID_CURRENCIES and cur not in got
                and cell_fits_metre(source_metre=source_metre, cell=cell, metre=metre)
                and _interesting(cell) and seats(cell)):
            got.add(cur)
        if got == _GRID_CURRENCIES:
            break
    return frozenset(got)


def piece_currency(*, brief: ResolvedBrief, feasible: frozenset) -> str:
    """The piece's governing currency, drawn from the FEASIBLE set at Bach's rate -- never a fallback.
    Both feasible -> ~24% eighth off the seed (A005, deterministic); one feasible -> that one; the
    empty set (no interesting seatable cell at all) -> 16th nominally, and `draw_cell` then throws
    loudly on the empty pool rather than degrading here."""
    if CURR_8TH in feasible and CURR_16TH in feasible:
        return CURR_8TH if random.Random(brief.seed + _CURRENCY_RNG_SALT).random() < _EIGHTH_RATE \
            else CURR_16TH
    return CURR_8TH if CURR_8TH in feasible else CURR_16TH
