"""The register frame's home clearance PER ADJACENT PAIR (stage KB3.5, `output/nvoice_parts/kb3/design_kb35.md`;
nvoice_parts.md S3.1 "Feasibility": the clearance binds each adjacent pair of one body).

How far apart an adjacent pair's HOMES must sit is `FIGURATION_SUPPORT_CLEARANCE`, or Bach's own tightest home gap
for that pair of rows where it is tighter -- never stricter than Bach's own edge, and never looser either (a floor
rounded down would admit a gap no Bach movement has). Bach's 3-voice preludes put the middle home
6.3 to 14.9 under the upper (median 7.0), so the house 8 would refuse most Bach-like frames; the 2-row artefacts'
tightest gaps (9.0, 15.4) leave their floor at 8. The frame's rung-0 feasibility reads it; the ledger's line_line
`order` rows bind each bar's WINDOW, a different quantity (Bach's per-bar upper-middle gap is p10 3, p50 8), so they
keep the house 8 until the three-row script grounds a per-window floor (KB3.8).
"""
from common.constants import FIGURATION_SUPPORT_CLEARANCE
from planner.register_frame_load import RegisterArtefact


def pair_clearance(*, artefact: RegisterArtefact, upper_row: str, lower_row: str) -> float:
    """The home clearance of an adjacent (upper, lower) pair of rows (module docstring)."""
    assert upper_row in artefact.rows and lower_row in artefact.rows and upper_row != lower_row, (
        f"{artefact.slice_name}: a pair clearance names two distinct rows of {list(artefact.rows)}, got "
        f"({upper_row!r}, {lower_row!r})")
    tightest = min(m.params[upper_row].home - m.params[lower_row].home for m in artefact.movements)
    return min(float(FIGURATION_SUPPORT_CLEARANCE), tightest)
