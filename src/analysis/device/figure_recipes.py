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

# The vocabulary safety label (#0268, analysis_harness.md S6): a per-figure distinctiveness class,
# computed by document frequency over the SLICE'S movements -- df = the figure's `n.pieces`, over
# `total` = the movements the slice mined. It is what stands between "this figure recurs" and "this
# figure is Bach's fingerprint in one movement": a `genre-general` figure is safe to reuse, a
# `distinctive-to-one-witness` figure is a plagiarism hazard, and the `dialect` band between them is
# reuse-with-care. (idf, not tf-idf: presence over the family is the safety question; a per-run tf
# weight does not change which of the three a figure is.)
GENRE_GENERAL = "genre-general"
DIALECT = "dialect"                        # the middle band (banalyser SKILL: "dialect")
DISTINCTIVE = "distinctive-to-one-witness"
# The measured genre-general boundary: a figure in >= 3/4 of a family's movements is a general
# property of the family. 0.75 is picked, not arbitrary: across the three mined slices
# (inventions N=15, preludes N=95, motion_preludes N=20) the per-figure df/N values fall in two
# clusters -- a core at >= 0.85 and an occasional group at <= 0.66 -- with the 0.66..0.85 band
# EMPTY, so 0.75 sits in a real gap and no figure lands on the boundary. df == 1 is the one-witness
# plagiarism pole REGARDLESS of N (a single witness cannot evidence spread), which is also what
# makes a one-movement slice label honestly instead of the miner refusing (#0268 reject fixture).
GENRE_GENERAL_MIN_FRACTION: float = 0.75


def distinctiveness(*, df: int, total: int) -> str | None:
    """The safety label for a figure witnessed in `df` of `total` slice movements, or None when
    unwitnessed (df 0 -- an insufficient-n figure carries no spread to label)."""
    assert 0 <= df <= total, f"df {df} out of range for a {total}-movement slice"
    if df == 0:
        return None                        # unwitnessed, or a slice that mined nothing (total 0)
    if df == 1:
        return DISTINCTIVE                 # one witness: a fingerprint, whatever the slice size
    return GENRE_GENERAL if df / total >= GENRE_GENERAL_MIN_FRACTION else DIALECT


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


def build(figure: str, runs: list, n_info: dict, min_cells: int, *, total: int) -> dict:
    """The recipe dict for one figure: realize + distinctiveness + the one mined field (currency)
    + evidence + n.

    Only `currency` is a mined distribution (#0293); the shape fields are classifier-diagnostics
    under `evidence.classifier_diagnostics`, and a restated currency under `evidence.currency_censored`.
    `distinctiveness` (#0268) is the vocabulary safety label, from `n.pieces` (df) over `total`."""
    rec: dict = {"realize": PRIMITIVE.get(figure, "state_subject"), "n": n_info}
    label = distinctiveness(df=n_info["pieces"], total=total)
    if label is not None:
        rec["distinctiveness"] = label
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
