"""Adapt the register hull artefact into a PlannerAxes so the register frame draws its OWN hull
point through the (extended) blend_vectors (register_authority_specs.md S12.2 B.2).

The density/rhythm hull point the spec S4.2 names is DARK (no production caller, no data), so
S1 draws the register frame's own hull point here rather than reusing a non-existent one. Each
movement becomes a MovementRow whose vector carries the numeric register fields in _COLUMNS
order; `apex_h` is stored as its length-DETRENDED residual (apex_h - slope*ln(bars), S11.8
guard) so the blend blends residuals and draw_frame adds the piece's own trend back. The four
contracted axes are declared `draw: quantile` (draw_frame overrides them band-conditioned after
the blend); the rest `draw: blend`. metre is a placeholder -- the register axes never condition
on metre (only blend_conditioned filters on it, and the frame never calls it).
"""
import math

from axis_draw.axis_artefact import AxisDecl, MovementRow, PlannerAxes
from planner.register_frame_load import RegisterArtefact, RegisterMovement

# (field, role, draw). The four contracted axes (home both voices, apex_h upper, opening upper --
# S0 dispersion 0.583-0.612x, operator ruling Q1) are 'quantile'; the rest reuse the hull point.
_COLUMNS: tuple[tuple[str, str, str], ...] = (
    ("home", "upper", "quantile"), ("home", "lower", "quantile"),
    ("home_sd", "upper", "blend"), ("home_sd", "lower", "blend"),
    ("apex_h_res", "upper", "quantile"), ("apex_h_res", "lower", "blend"),
    ("apex_frac", "upper", "blend"), ("apex_frac", "lower", "blend"),
    ("opening", "upper", "quantile"), ("opening", "lower", "blend"),
    ("gather", "upper", "blend"), ("gather", "lower", "blend"),
)
COLUMN_NAMES: tuple[str, ...] = tuple(f"{f}_{r}" for f, r, _ in _COLUMNS)


def _cell(*, movement: RegisterMovement, field: str, role: str, slope: float) -> float:
    params = movement.upper if role == "upper" else movement.lower
    if field == "apex_h_res":
        return params.apex_h - slope * math.log(movement.bars)
    return float(getattr(params, field))


def marginal(*, artefact: RegisterArtefact, field: str, role: str) -> list[float]:
    """The per-movement values of one (field, role) column -- the empirical sample the frame's
    quantile draws read (apex_h_res already de-trended)."""
    return [_cell(movement=m, field=field, role=role, slope=artefact.apex_h_log_slope)
            for m in artefact.movements]


def register_axes(*, artefact: RegisterArtefact) -> PlannerAxes:
    """The artefact as a PlannerAxes: one MovementRow per movement over _COLUMNS."""
    columns = [marginal(artefact=artefact, field=f, role=r) for f, r, _ in _COLUMNS]
    decls = tuple(AxisDecl(name=name, kind="scalar", draw=draw, condition="",
                           lo=min(col), hi=max(col))
                  for (_, _, draw), name, col in zip(_COLUMNS, COLUMN_NAMES, columns))
    rows = tuple(MovementRow(
                    movement_id=m.movement_id, work=m.work, metre=(4, 4),
                    vector=tuple(col[i] for col in columns))
                 for i, m in enumerate(artefact.movements))
    return PlannerAxes(slice_name=artefact.slice_name, population=artefact.population,
                       corpus=artefact.corpus, axes=decls, movements=rows,
                       context_multipliers={}, autocorrelation={}, within_sd={})
