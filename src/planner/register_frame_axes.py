"""Adapt the register hull artefact into a PlannerAxes so the register frame draws its OWN hull
point through the (extended) blend_vectors (register_authority_specs.md S12.2 B.2).

The density/rhythm hull point the spec S4.2 names never existed (refused and deleted
2026-09-15, planner_authority_rejected.md S9), so S1 draws the register frame's own hull point here. Each
movement becomes a MovementRow whose vector carries the numeric register fields in _COLUMNS
order; `apex_h` is stored as its length-DETRENDED residual (apex_h - slope*ln(bars), S11.8
guard) so the blend blends residuals and draw_frame adds the piece's own trend back. The four
contracted axes are declared `draw: quantile` (draw_frame overrides them band-conditioned after
the blend); the rest `draw: blend`. metre is a placeholder -- the register axes never condition
on metre.
"""
import math

from axis_draw.axis_artefact import AxisDecl, MovementRow, PlannerAxes
from common.constants_rank import RANK_BASS, RANK_TOP
from planner.register_frame_load import RegisterArtefact
from planner.register_rank_rows import RegisterMovement

# (field, rank, draw) over the two OUTER ranks (an inner rank's frame is S2's, RegisterFrame.inner). The four
# contracted axes (home per rank, apex_h and opening from the top rank -- S0 dispersion 0.583-0.612x, operator
# ruling Q1) are 'quantile'; the rest reuse the hull point. The order is the S1 column order (S1.0 C9 renamed
# the roles upper/lower to the ranks top/bass and moved nothing).
_COLUMNS: tuple[tuple[str, str, str], ...] = (
    ("home", RANK_TOP, "quantile"), ("home", RANK_BASS, "quantile"),
    ("home_sd", RANK_TOP, "blend"), ("home_sd", RANK_BASS, "blend"),
    ("apex_h_res", RANK_TOP, "quantile"), ("apex_h_res", RANK_BASS, "blend"),
    ("apex_frac", RANK_TOP, "blend"), ("apex_frac", RANK_BASS, "blend"),
    ("opening", RANK_TOP, "quantile"), ("opening", RANK_BASS, "blend"),
    ("gather", RANK_TOP, "blend"), ("gather", RANK_BASS, "blend"),
)
COLUMN_NAMES: tuple[str, ...] = tuple(f"{f}_{r}" for f, r, _ in _COLUMNS)


def _cell(*, movement: RegisterMovement, field: str, rank: str, slope: float) -> float:
    params = movement.params[rank]
    if field == "apex_h_res":
        return params.apex_h - slope * math.log(movement.bars)
    return float(getattr(params, field))


def marginal(*, artefact: RegisterArtefact, field: str, rank: str) -> list[float]:
    """The per-movement values of one (field, rank) column -- the empirical sample the frame's
    quantile draws read (apex_h_res already de-trended)."""
    return [_cell(movement=m, field=field, rank=rank, slope=artefact.apex_h_log_slope)
            for m in artefact.movements]


def register_axes(*, artefact: RegisterArtefact) -> PlannerAxes:
    """The artefact as a PlannerAxes: one MovementRow per movement over _COLUMNS. A row is keyed by its id: a
    triple-keyed (re-mined, #0484) artefact is drawn from S2, where its rows gain their key."""
    assert all(m.movement_id is not None for m in artefact.movements), (
        f"{artefact.slice_name}: a row without an id cannot key the hull blend yet -- the triple-keyed rank "
        f"artefacts are drawn from S2 (prelude_voices.md S10)")
    columns = [marginal(artefact=artefact, field=f, rank=r) for f, r, _ in _COLUMNS]
    decls = tuple(AxisDecl(name=name, kind="scalar", draw=draw, condition="",
                           lo=min(col), hi=max(col))
                  for (_, _, draw), name, col in zip(_COLUMNS, COLUMN_NAMES, columns))
    rows = tuple(MovementRow(
                    movement_id=m.movement_id, work=m.work, metre=(4, 4),
                    vector=tuple(col[i] for col in columns))
                 for i, m in enumerate(artefact.movements))
    return PlannerAxes(slice_name=artefact.slice_name, population=artefact.population,
                       corpus=artefact.corpus, axes=decls, movements=rows)
