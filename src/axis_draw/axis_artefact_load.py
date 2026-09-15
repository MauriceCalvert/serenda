"""The filesystem half: load a promoted artefact, and resolve one for a brief (S6.2b).

Designed so composition reads `data/grammars/planner_axes/` and the mine writes
`data/mined/<slice>/`, promotion between them a deliberate manual act (S10.3). As of
2026-09-15 there is no `data/grammars/planner_axes/` and no `tools/mine_planner_axes.py`,
and nothing imports this module: planner_authority.md step 4 still waits on that mining run.
"""
from pathlib import Path

import yaml

from axis_draw.axis_artefact import PlannerAxes
from axis_draw.axis_artefact_parse import parse_planner_axes
from common.domain import ResolvedBrief

PLANNER_AXES_DIR: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "planner_axes"
)
_CACHE: dict[str, PlannerAxes] = {}


def load_planner_axes(*, path: "str | Path") -> PlannerAxes:
    """Parse one promoted planner-axes file. Cached one entry per path per process."""
    p: Path = Path(path)
    key: str = str(p)
    if key in _CACHE:
        return _CACHE[key]
    assert p.is_file(), (
        f"planner axes not found: {p}. Mine the slice with "
        f"`python tools/mine_planner_axes.py --slice <slice>`, then PROMOTE "
        f"data/mined/<slice>/planner_axes.yaml into {PLANNER_AXES_DIR} -- promotion is a "
        f"separate, deliberate act and a mining run never writes there")
    _CACHE[key] = parse_planner_axes(data=yaml.safe_load(p.read_text(encoding="utf-8")),
                                     source=str(p))
    return _CACHE[key]


def axes_for(*, brief: ResolvedBrief) -> PlannerAxes:
    """The promoted artefact for this brief's slice.

    The slice is `brief.schedule_type` -- the existing one-line declaration in the genre
    YAML that already names a slice. No new brief field: adding one where a declaration
    already exists would create two ways to say the same thing.
    """
    slice_name: str = brief.schedule_type
    if not slice_name:
        available = sorted(p.stem for p in PLANNER_AXES_DIR.glob("*.yaml")) \
            if PLANNER_AXES_DIR.is_dir() else []
        raise ValueError(
            f"{brief.genre} asks for a mined planner axis but declares no slice. Add "
            f"`schedule_type: <slice>` to data/genres/{brief.genre}.yaml naming a "
            f"promoted slice in {PLANNER_AXES_DIR} (available: {available}), or compose "
            f"a genre that does")
    return load_planner_axes(path=PLANNER_AXES_DIR / f"{slice_name}.yaml")
