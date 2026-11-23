"""The metres a mined cell pool ATTESTS -- the raw material of a genre's metre palette.

Split from ``device_schedule_cells`` (M008): the cell DRAW and the metre PALETTE are two ideas,
and the draw module sat at its statement cap. This reads the pool a ``schedule_type`` names and
reports the distinct metres it states, kept to those a cell can be drawn in. ``brief_resolver_metre``
then intersects that with the corpus peer-rhythm profile and any operator exclusion to get the
palette the seed draws from.
"""
from __future__ import annotations

from composition_model.device_schedule_cell_metre import SourcedCell, cell_fits_metre
from composition_model.device_schedule_cells import _interesting, _load_vocab
from composition_model.device_schedule_geometry import GRAMMARS_DIR


def mined_metres(schedule_type: str) -> tuple[tuple[int, int], ...]:
    """The distinct metres a *schedule_type*'s mined cell pool ATTESTS, kept to those a cell can
    actually be DRAWN in, plus profiled 12/16 when the same figure gate passes. Empty when the schedule_type names no pool -- a genre with no
    metre-carrying mine, whose caller then keeps its declared metre.

    A prelude's metre is not a hard-coded genre constant but one of the metres Bach wrote these
    figures in: the seed picks among these (HARD-CODED MUSICAL PARAMETERS FORBIDDEN, operator).
    A metre is admitted only when some pool cell passes ``cell_fits_metre`` + ``_interesting`` in
    it (the draw's own seed-independent gates), so the draw a seed later makes in the picked metre
    cannot assert-empty -- the palette is exactly the set of metres ``draw_cell`` can satisfy.
    Deterministic: no RNG, sorted output.

    **It used to discard the very fact it was iterating** (#0507): the drawable test read
    ``any(... for _m, c in pool)``, dropping each candidate cell's own source metre, so a metre was
    offered because SOME cell fitted its bar length rather than because a figure could legally be
    drawn in it. It now applies the draw's gate whole, cell by cell with its source metre, and the
    palette and the draw can no longer disagree."""
    if not schedule_type:
        return ()
    path = GRAMMARS_DIR / f"{schedule_type}_cells.yaml"
    if not path.exists():
        return ()
    pool: tuple[SourcedCell, ...] = _load_vocab(path)
    # 12/16 has its own measured articulation and native finals. A genre can
    # use them only if its figure pool can already tile the dotted-eighth beat.
    candidates: set[tuple[int, int]] = {(12, 16), *(m for m, _c in pool)}
    drawable: set[tuple[int, int]] = {
        m for m in candidates
        if any(cell_fits_metre(source_metre=sm, cell=c, metre=m) and _interesting(c)
               for sm, c in pool)}
    return tuple(sorted(drawable))
