"""Assemble + emit the enriched figure recipes (grammar_yaml_schema.md figure-recipe).

Per figure, emit ONLY the params genuinely free of its shape-predicate (S2 of figure_recipe_mining.md);
a predicate-restated value (pitch_source, censored currency) ships under `evidence`, never as a
mined distribution. A figure with fewer than `min_cells` cells is withheld (`provenance:
insufficient_n`). Hand-rolled flow YAML (exact, no dependency), like extract_type_grammars.emit.
"""
from __future__ import annotations

from analysis.device import figure_measure as vm

PRIMITIVE: dict[str, str] = {
    "F.arpeggio": "broken_chord", "F.scale": "scale", "F.trill": "oscillate",
    "F.osc_axis": "oscillate", "V.turn": "oscillate", "V.neighbour": "oscillate",
    "F.hold": "hold", "F.suspension": "suspend", "F.subject": "state_subject",
}
MINED: dict[str, tuple[str, ...]] = {
    "F.arpeggio": ("currency", "contour", "notes_per_run"),
    "F.scale": ("currency", "direction", "notes_per_run"),
    "F.trill": ("axis_interval", "notes_per_run"),
    "F.osc_axis": ("axis_interval", "currency", "notes_per_run"),
    "V.turn": ("axis_interval", "notes_per_run"),
    "V.neighbour": ("axis_interval", "notes_per_run"),
    "F.hold": ("notes_per_run",),
    "F.suspension": (),
    "F.subject": (),
}


def _measure(field: str, runs: list) -> object:
    if field == "currency":
        return vm.pct(vm.currency(runs))
    if field == "contour":
        return vm.pct(vm.contours(runs))
    if field == "direction":
        return vm.pct(vm.directions(runs))
    if field == "axis_interval":
        return vm.pct(vm.axis_intervals(runs))
    return vm.band(runs)                                   # notes_per_run


def build(figure: str, runs: list, n_info: dict, min_cells: int) -> dict:
    """The recipe dict for one figure: realize + mined fields + evidence + n (or withheld)."""
    rec: dict = {"realize": PRIMITIVE.get(figure, "state_subject"), "n": n_info}
    if n_info["cells"] < min_cells:
        rec["provenance"] = "insufficient_n"
        return rec
    for field in MINED[figure] if figure in MINED else ():
        rec[field] = _measure(field, runs)
    evidence: dict = {"chordtone_pct": vm.chordtone_pct(runs)}
    if figure not in MINED or "currency" not in MINED[figure]:
        evidence["currency_censored"] = vm.pct(vm.currency(runs))    # restated, not mined
    rec["evidence"] = evidence
    return rec


def _flow(v: object) -> str:
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}: {v[k]}" for k in v) + "}"
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    return str(v)


def emit_yaml(recipes: dict) -> str:
    """Serialise {figure: recipe-dict} to flow YAML (deterministic key order)."""
    lines = ["# Mined figure recipes (item 1). Regenerable: python -m analysis.device.mine_figure_recipes.",
             "# Only params FREE of each figure's shape-predicate are mined; restated values are under",
             "# 'evidence'. See analysis/docs/figure_recipe_mining.md. NOT the live base_recipes.yaml.",
             "figures:"]
    for figure in sorted(recipes):
        lines.append(f"  {figure}:")
        for key, val in recipes[figure].items():
            lines.append(f"    {key}: {_flow(val)}")
    return "\n".join(lines) + "\n"
