"""The metres a mined cell pool ATTESTS -- the raw material of a genre's metre palette.

Split from ``device_schedule_cells`` (M008): the cell DRAW and the metre PALETTE are two ideas,
and the draw module sat at its statement cap. This reads the pool a ``schedule_type`` names and
reports the distinct metres it states, kept to those a cell can be drawn in. ``brief_resolver_metre``
then intersects that with the corpus peer-rhythm profile and any operator exclusion to get the
palette the seed draws from.
"""
from __future__ import annotations

from fractions import Fraction

import yaml

from common.constants import PIECE_VALID_METRE_DENOMINATORS
from common.domain import GestureCell
from composition_model.device_schedule_cells import _fits_metre, _interesting
from composition_model.device_schedule_geometry import GRAMMARS_DIR
from theory.metre import bar_length


def mined_metres(schedule_type: str) -> tuple[tuple[int, int], ...]:
    """The distinct metres a *schedule_type*'s mined cell pool ATTESTS, kept to those a cell can
    actually be DRAWN in. Empty when the schedule_type names no pool -- a genre with no
    metre-carrying mine, whose caller then keeps its declared metre.

    A prelude's metre is not a hard-coded genre constant but one of the metres Bach wrote these
    figures in: the seed picks among these (HARD-CODED MUSICAL PARAMETERS FORBIDDEN, operator).
    A metre is admitted only when some pool cell passes ``_fits_metre`` + ``_interesting`` in it
    (the draw's own metre-independent gates), so the draw a seed later makes in the picked metre
    cannot assert-empty -- the palette is exactly the set of metres ``draw_cell`` can satisfy.
    Deterministic: no RNG, sorted output."""
    if not schedule_type:
        return ()
    path = GRAMMARS_DIR / f"{schedule_type}_cells.yaml"
    if not path.exists():
        return ()
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("cells"), list) and data["cells"], (
        f"{path} must be a mapping with a non-empty `cells:` list; got {type(data).__name__}")
    pool: list[tuple[tuple[int, int], GestureCell]] = []
    for raw in data["cells"]:
        src = raw.get("source")
        assert isinstance(src, dict) and "metre" in src, (
            f"{path}: a cell carries no source.metre; the pool must record each cell's source "
            f"metre for the metre palette")
        num, den = (int(x) for x in str(src["metre"]).split("/"))
        assert den in PIECE_VALID_METRE_DENOMINATORS, (
            f"{path}: cell {src} attests metre {num}/{den}, whose denominator is not one a piece "
            f"can carry ({sorted(PIECE_VALID_METRE_DENOMINATORS)}); the source metre is corrupt "
            f"or the mine emitted a metre no engraver can set")
        cell = GestureCell(
            intervals=tuple(int(i) for i in raw["intervals"]),
            durations=tuple(Fraction(str(d)) for d in raw["durations"]))
        pool.append(((num, den), cell))
    attested: set[tuple[int, int]] = {m for m, _c in pool}
    drawable: set[tuple[int, int]] = {
        m for m in attested
        if any(_fits_metre(c, bar_length(metre=m)) and _interesting(c) for _m, c in pool)}
    return tuple(sorted(drawable))
