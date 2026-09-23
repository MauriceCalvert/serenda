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

In a piece carrying a moving-peer DIALOGUE span, a cell also "seats" only where no operator ruling
refuses its currency in this metre (`planner.peer_rhythm_source.serves_figure`, the caller's `seats`;
peer_rhythm_grammar.md S6). A gate shaped like the metre palette's, but its entries are operator
rulings, not the profiling floor: 8ths in 3/8 hold exactly 100 two-voice bars and are refused because
the ear refused prelude 15's lockstep (2026-09-23), so a 3/8 dialogue piece never draws an 8th
currency.
"""
from __future__ import annotations

import random
from typing import Callable

from common.domain import GestureCell, ResolvedBrief
# A cell's governing currency -- its MODAL note value binned by magnitude, a quarter or slower being
# "other" (a real prelude figure but never a draw target) -- is defined ONCE in `common.figure_currency`,
# because the peer-rhythm mine and the peer refusal gate (`serves_figure`) must class a figure exactly
# as this draw does (L017). Every reader imports it from there.
from common.figure_currency import CURR_8TH, CURR_16TH, cell_currency
from composition_model.device_schedule_cell_metre import SourcedCell
from composition_model.device_schedule_geometry import GRAMMARS_DIR

# The compose grid is 1/16 (operator ruling 2026-08-25), so the currency axis is {8th, 16th}.
_GRID_CURRENCIES: frozenset = frozenset({CURR_8TH, CURR_16TH})
# The mined governing-currency rate across Bach's preludes (finding 0330): ~24% eighth (the 8th-to-16th
# split of Bach's governing currency, 21 to 65) when BOTH are feasible; the 16th remainder otherwise.
_EIGHTH_RATE: float = 0.24
_CURRENCY_RNG_SALT: int = 0xC0DA11  # distinct from the cell/develop/companion/walk salts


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
    Both feasible -> ~24% eighth off the seed (A005, deterministic); one feasible -> that one. The
    empty set is a THROW here, naming every gate a cell passes: no interesting cell fits the metre,
    seats in compass and, in a dialogue piece, is in a currency no operator ruling refuses."""
    assert feasible, (
        f"seed {brief.seed}: no grid currency ({sorted(_GRID_CURRENCIES)}) has a cell that fits the "
        f"metre, is interesting, seats in the figure compass and -- in a moving-peer dialogue piece -- "
        f"runs in a currency no operator ruling refuses (data/grammars/peer_rhythm_refusals.yaml; "
        f"never 8ths in 3/8). Widen the cell vocabulary or the compass, or compose in another metre.")
    if CURR_8TH in feasible and CURR_16TH in feasible:
        return CURR_8TH if random.Random(brief.seed + _CURRENCY_RNG_SALT).random() < _EIGHTH_RATE \
            else CURR_16TH
    return CURR_8TH if CURR_8TH in feasible else CURR_16TH
