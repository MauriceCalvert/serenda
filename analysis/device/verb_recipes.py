"""Assemble + emit the enriched verb recipes (grammar_yaml_schema.md verb-recipe).

Per verb, emit ONLY the params genuinely free of its shape-predicate (S2 of verb_recipe_mining.md);
a predicate-restated value (pitch_source, censored currency) ships under `evidence`, never as a
mined distribution. A verb with fewer than `min_cells` cells is withheld (`provenance:
insufficient_n`). Hand-rolled flow YAML (exact, no dependency), like extract_type_grammars.emit.
"""
from __future__ import annotations

from analysis.device import verb_measure as vm

PRIMITIVE: dict[str, str] = {
    "V.arpeggio": "broken_chord", "V.scale": "scale", "V.trill": "oscillate",
    "V.osc_axis": "oscillate", "V.turn": "oscillate", "V.neighbour": "oscillate",
    "V.hold": "hold", "V.suspension": "suspend", "V.subject": "state_subject",
}
MINED: dict[str, tuple[str, ...]] = {
    "V.arpeggio": ("currency", "contour", "notes_per_run"),
    "V.scale": ("currency", "direction", "notes_per_run"),
    "V.trill": ("axis_interval", "notes_per_run"),
    "V.osc_axis": ("axis_interval", "currency", "notes_per_run"),
    "V.turn": ("axis_interval", "notes_per_run"),
    "V.neighbour": ("axis_interval", "notes_per_run"),
    "V.hold": ("notes_per_run",),
    "V.suspension": (),
    "V.subject": (),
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


def build(verb: str, runs: list, n_info: dict, min_cells: int) -> dict:
    """The recipe dict for one verb: realize + mined fields + evidence + n (or withheld)."""
    rec: dict = {"realize": PRIMITIVE.get(verb, "state_subject"), "n": n_info}
    if n_info["cells"] < min_cells:
        rec["provenance"] = "insufficient_n"
        return rec
    for field in MINED[verb] if verb in MINED else ():
        rec[field] = _measure(field, runs)
    evidence: dict = {"chordtone_pct": vm.chordtone_pct(runs)}
    if verb not in MINED or "currency" not in MINED[verb]:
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
    """Serialise {verb: recipe-dict} to flow YAML (deterministic key order)."""
    lines = ["# Mined verb recipes (item 1). Regenerable: python -m analysis.device.mine_verb_recipes.",
             "# Only params FREE of each verb's shape-predicate are mined; restated values are under",
             "# 'evidence'. See analysis/docs/verb_recipe_mining.md. NOT the live base_recipes.yaml.",
             "verbs:"]
    for verb in sorted(recipes):
        lines.append(f"  {verb}:")
        for key, val in recipes[verb].items():
            lines.append(f"    {key}: {_flow(val)}")
    return "\n".join(lines) + "\n"
