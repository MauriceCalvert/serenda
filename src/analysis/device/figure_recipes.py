"""Assemble + emit the reduced figure recipes (grammar_yaml_schema.md figure-recipe).

REDUCE TO HONEST SIGNAL (#0293): the ONLY corpus-carrying mined field is `currency` (the rhy_denom
mix), emitted for the figuration figures whose classifier gates only `denom >= 8`. Every SHAPE field
(contour, direction, axis_interval, notes_per_run) is pinned by `classify`'s own constants (RUN_MIN,
LEAP_SEMITONES, _TURN_MAX, _NEIGHBOUR_MAX) and carries no slice signal -- measured 10x apart in size,
two repertoires return the same numbers. Those ship as `evidence.classifier_diagnostics`, clearly
labelled, NEVER as a mined distribution the realizer picks from. A predicate-restated currency ships
as `evidence.currency_censored`. A figure below `min_cells` is withheld (`provenance:
insufficient_n`). Hand-rolled flow YAML (exact, no dependency), like extract_type_grammars.emit.
"""
from __future__ import annotations

from analysis.device import figure_measure as vm

PRIMITIVE: dict[str, str] = {
    "F.arpeggio": "broken_chord", "F.scale": "scale", "F.trill": "oscillate",
    "F.osc_axis": "oscillate", "V.turn": "oscillate", "V.neighbour": "oscillate",
    "F.hold": "hold", "F.suspension": "suspend", "F.subject": "state_subject",
}
# The figures whose currency is genuinely FREE of the shape predicate (classify gates only
# denom >= 8): currency is the one field that separates repertoires, so it is the mined signal.
MINED_CURRENCY: frozenset = frozenset({"F.arpeggio", "F.scale", "F.osc_axis"})
# Shape fields, per figure -- classifier-DIAGNOSTICS, reported under evidence, never mined (#0293).
DIAGNOSTIC: dict[str, tuple[str, ...]] = {
    "F.arpeggio": ("contour", "notes_per_run"),
    "F.scale": ("direction", "notes_per_run"),
    "F.trill": ("axis_interval", "notes_per_run"),
    "F.osc_axis": ("axis_interval", "notes_per_run"),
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
    """The recipe dict for one figure: realize + the one mined field (currency) + evidence + n.

    Only `currency` is a mined distribution (#0293); the shape fields are classifier-diagnostics
    under `evidence.classifier_diagnostics`, and a restated currency under `evidence.currency_censored`."""
    rec: dict = {"realize": PRIMITIVE.get(figure, "state_subject"), "n": n_info}
    if n_info["cells"] < min_cells:
        rec["provenance"] = "insufficient_n"
        return rec
    if figure in MINED_CURRENCY:
        rec["currency"] = _measure("currency", runs)                 # the one corpus-carrying field
    diagnostics = {field: _measure(field, runs) for field in DIAGNOSTIC.get(figure, ())}
    evidence: dict = {"chordtone_pct": vm.chordtone_pct(runs), "classifier_diagnostics": diagnostics}
    if figure not in MINED_CURRENCY:
        evidence["currency_censored"] = _measure("currency", runs)   # restated, not mined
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
    lines = ["# Mined figure recipes (item 1). Regenerable: python tools/analysis/mine_figure_recipes.py.",
             "# Only `currency` is a mined distribution (#0293); the shape fields (contour/direction/",
             "# axis_interval/notes_per_run) are classifier-DIAGNOSTICS under evidence, never picked from.",
             "# See analysis/docs/figure_recipe_mining.md. NOT the live base_recipes.yaml.",
             "figures:"]
    for figure in sorted(recipes):
        lines.append(f"  {figure}:")
        for key, val in recipes[figure].items():
            lines.append(f"    {key}: {_flow(val)}")
    return "\n".join(lines) + "\n"
