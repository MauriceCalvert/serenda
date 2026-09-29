"""Adapt the register hull artefact into a PlannerAxes so the register frame draws its OWN hull
point through the (extended) blend_vectors (register_authority_specs.md S12.2 B.2).

The density/rhythm hull point the spec S4.2 names never existed (refused and deleted
2026-09-15, planner_authority_rejected.md S9), so S1 draws the register frame's own hull point here. Each
movement becomes a MovementRow whose vector carries the numeric register fields of every artefact row, in
`columns` order, each column named `<field>_<row>` (`home_upper`, ...); `apex_h` is stored as its length-DETRENDED
residual (apex_h - slope*ln(bars), S11.8 guard) so the blend blends residuals and draw_frame adds the piece's own
trend back. The four contracted axes are declared `draw: quantile` (draw_frame overrides them band-conditioned
after the blend); the rest `draw: blend`. metre is a placeholder -- the register axes never condition on metre.
"""
import math

from axis_draw.axis_artefact import AxisDecl, MovementRow, PlannerAxes
from planner.register_frame_load import RegisterArtefact
from planner.register_rank_rows import RegisterMovement

# (field, draw of the artefact's FIRST row, draw of every other row), in the S1 column order: field-major, the rows
# in the artefact's order within a field. The four contracted axes (home per row, apex_h and opening from the first
# row -- S0 dispersion 0.583-0.612x, operator ruling Q1) are 'quantile'; the rest reuse the hull point. S1.0 C9
# renamed the roles upper/lower to the ranks top/bass and the parts core's K7 the ranks to the artefact's own row
# names (upper/lower); neither moved a column.
_FIELDS: tuple[tuple[str, str, str], ...] = (
    ("home", "quantile", "quantile"), ("home_sd", "blend", "blend"), ("apex_h_res", "quantile", "blend"),
    ("apex_frac", "blend", "blend"), ("opening", "quantile", "blend"), ("gather", "blend", "blend"),
)


def columns(rows: tuple[str, ...]) -> tuple[tuple[str, str, str], ...]:
    """(field, row, draw) for every column over *rows*, the first row taking its field's first-row draw."""
    return tuple((field, row, first if i == 0 else rest)
                 for field, first, rest in _FIELDS for i, row in enumerate(rows))


def _cell(*, movement: RegisterMovement, field: str, row: str, slope: float) -> float:
    params = movement.params[row]
    if field == "apex_h_res":
        return params.apex_h - slope * math.log(movement.bars)
    return float(getattr(params, field))


def marginal(*, artefact: RegisterArtefact, field: str, row: str) -> list[float]:
    """The per-movement values of one (field, row) column -- the empirical sample the frame's
    quantile draws read (apex_h_res already de-trended)."""
    return [_cell(movement=m, field=field, row=row, slope=artefact.apex_h_log_slope)
            for m in artefact.movements]


def register_axes(*, artefact: RegisterArtefact) -> PlannerAxes:
    """The artefact as a PlannerAxes: one MovementRow per movement over `columns(artefact.rows)`. A movement is keyed
    by its id: a triple-keyed artefact (#0484; the 3-row preludes_3v) keys no hull blend yet, its draw built with
    the stage that first reads one (preludes_3v's middle row: KB3, nvoice_parts.md S6.2)."""
    assert all(m.movement_id is not None for m in artefact.movements), (
        f"{artefact.slice_name}: a movement without an id cannot key the hull blend yet -- a triple-keyed artefact "
        f"(#0484; preludes_3v) is drawn from the stage that first reads it (KB3, nvoice_parts.md S6.2)")
    spec = columns(artefact.rows)
    cols = [marginal(artefact=artefact, field=f, row=r) for f, r, _ in spec]
    decls = tuple(AxisDecl(name=f"{f}_{r}", kind="scalar", draw=draw, condition="", lo=min(col), hi=max(col))
                  for (f, r, draw), col in zip(spec, cols))
    rows = tuple(MovementRow(
                    movement_id=m.movement_id, work=m.work, metre=(4, 4),
                    vector=tuple(col[i] for col in cols))
                 for i, m in enumerate(artefact.movements))
    return PlannerAxes(slice_name=artefact.slice_name, population=artefact.population,
                       corpus=artefact.corpus, axes=decls, movements=rows)
