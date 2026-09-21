"""The per-piece FIGURE SHAPE draw: which KIND of running figure a prelude spins -- a broken chord,
a stepwise wave, an alternation (the bariolage pedal-oscillation) -- drawn from the pool's own
shares, never left to a ranking.

The operator's audition of 2026-09-16 (prelude break plan, A1 + events + B2 landed): "they are
still all cut from the same cloth, alternating notes". Measured: the promoted pool is balanced --
arpeggio 12, alternation 11, scale 11, mixed 3 of 37 -- but every alternation cell is "interesting"
(a leap on every other note) and most are sixteenth-currency, so under the variety-first and
currency-first ordering the seed's first admissible candidate is an alternation cell far more often
than the pool says: 45-65 % in the triple metres over forty seeds, four of the five delivered
pieces. The seat refused nothing. The shape was a musical decision the piece never made (D018): it
fell out of an ordering. So it is drawn here, the way the currency already is (finding 0330 Stage
2): among the shapes FEASIBLE for this piece (a cell of that shape at the drawn currency that
divides the bar, is interesting and seats), at the pool's own counts, on the shape's own stream;
`draw_cell` then ranks the target shape first, the currency next, variety within.

The shape classes are measurement bins over a cell's signed diatonic intervals (the mine's idiom:
documented thresholds, not authored musical numbers): ALTERNATION when the sign alternates on at
least 80 % of adjacent intervals and half of them span a fourth or more (the bariolage: a moving
note against a re-struck one); SCALE when 60 % of the intervals are steps; ARPEGGIO when 60 % are
thirds or wider; MIXED otherwise.
"""
from __future__ import annotations

import random
from collections import Counter
from typing import Callable

from common.domain import GestureCell, ResolvedBrief
from composition_model.device_schedule_cell_metre import SourcedCell, cell_fits_metre
from composition_model.device_schedule_cells import _interesting, _load_vocab
from composition_model.device_schedule_currency import cell_currency
from composition_model.device_schedule_geometry import GRAMMARS_DIR

SHAPE_ALTERNATION: str = "alternation"
SHAPE_SCALE: str = "scale"
SHAPE_ARPEGGIO: str = "arpeggio"
SHAPE_MIXED: str = "mixed"
_ALTERNATION_SIGN_SHARE: float = 0.8
_ALTERNATION_WIDE_SHARE: float = 0.5
_WIDE_STEPS: int = 3               # a fourth or wider, in diatonic steps
_SCALE_STEP_SHARE: float = 0.6
_ARPEGGIO_LEAP_SHARE: float = 0.6
_SHAPE_RNG_SALT: int = 0x5A4E     # distinct from the cell, companion, currency, develop, walk salts


def cell_shape(cell: GestureCell) -> str:
    """The shape class of a cell (see the module docstring)."""
    iv = cell.intervals
    assert iv, "cell_shape: a one-note cell has no shape"
    n: int = len(iv)
    alternates: float = sum(1 for a, b in zip(iv, iv[1:]) if a * b < 0) / max(1, n - 1)
    wide: float = sum(1 for i in iv if abs(i) >= _WIDE_STEPS) / n
    steps: float = sum(1 for i in iv if abs(i) == 1) / n
    if alternates >= _ALTERNATION_SIGN_SHARE and wide >= _ALTERNATION_WIDE_SHARE:
        return SHAPE_ALTERNATION
    if steps >= _SCALE_STEP_SHARE:
        return SHAPE_SCALE
    if 1.0 - steps >= _ARPEGGIO_LEAP_SHARE:
        return SHAPE_ARPEGGIO
    return SHAPE_MIXED


def shape_first(pool: list[SourcedCell], target: str) -> list[SourcedCell]:
    """*pool* reordered so cells of the target shape sort first -- a STABLE preference, applied as
    the most significant key by sorting last (the currency_first idiom). It ranks pool ROWS (cell +
    its mined metre, #0507), the shape the pool is carried in everywhere since the metre gate."""
    return sorted(pool, key=lambda row: cell_shape(row[1]) != target)


def feasible_shapes(
    *, brief: ResolvedBrief, seats: Callable[[GestureCell], bool], metre: tuple[int, int],
    currency: str,
) -> Counter:
    """How many admissible cells of each shape THIS piece has at its drawn currency: the pool's
    own shares restricted to what the metre gate admits in *metre*, is interesting and seats. The
    shape draw's population, so it never falls back. It takes the METRE rather than a bar length
    (#0507), for the reason `feasible_currencies` does."""
    path = GRAMMARS_DIR / f"{brief.schedule_type}_cells.yaml"
    counts: Counter = Counter()
    for source_metre, cell in _load_vocab(path):
        if (cell_currency(cell) == currency
                and cell_fits_metre(source_metre=source_metre, cell=cell, metre=metre)
                and _interesting(cell) and seats(cell)):
            counts[cell_shape(cell)] += 1
    return counts


def piece_shape(*, brief: ResolvedBrief, feasible: Counter) -> str:
    """The piece's figure shape, drawn at the feasible shapes' own counts on the shape's stream."""
    assert feasible, (
        f"seed {brief.seed}: no admissible cell of any shape at the piece's currency in "
        f"{brief.schedule_type}_cells.yaml; the currency draw promised one -- the two gates disagree")
    shapes = sorted(feasible)
    return random.Random(brief.seed + _SHAPE_RNG_SALT).choices(
        shapes, weights=[feasible[s] for s in shapes])[0]
