"""Load + merge the figure recipes (recipe_driven_realizer.md S4.3).

`base_recipes.yaml` owns the figure->primitive binding AND the authored SHAPE params (notes_per_run,
contour, direction, axis_interval) -- pinned by the classifier's constants, they carry no slice
signal, so they are authored once and shared, not mined (#0293). `figure_recipes.yaml` (per slice)
is the mined OVERLAY, and after #0293 it ships `currency` ALONE (the one field that separates
slices) plus the restated `evidence.currency_censored`. This loader merges them into
`dict[str, MinedFigureRecipe]`: SHAPE + realize come from base, the currency distributions and the
provenance counts come from the mine, and `realize` MUST agree wherever both declare it (assert). A
figure the base declares but the mine omits gets its authored shape with no currency (never a silent
drop). Defensive throughout: faulty YAML fails loud (L021). Keys are canonicalised sorted at load
(make_dist), so YAML order never reaches the selector.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from realizer.realize_dist import Dist, make_dist
from realizer.realize_recipe import MinedFigureRecipe, RecipeEvidence

_ZERO_EVIDENCE: RecipeEvidence = RecipeEvidence(
    cells=0, pieces=0, runs=0, notes=0, maj=0, min=0, chordtone_pct=0,
)


def _load_figures(path: Path) -> dict:
    """Parse a device-schedule grammar YAML and return its `figures:` span (a non-empty dict)."""
    assert path.exists(), f"recipe file not found: {path} -- did the grammar tree move?"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("figures"), dict) and data["figures"], (
        f"{path} must be a mapping with a non-empty `figures:` span; got {type(data).__name__}"
    )
    return data["figures"]


def _dist(raw: object) -> "Dist | None":
    """A mined `{key: weight}` map -> a canonicalised `Dist`, or None when absent/empty."""
    if not raw:
        return None
    assert isinstance(raw, dict), f"a distribution must be a mapping; got {raw!r}"
    return make_dist(weights=dict(raw))


def _evidence(raw: dict) -> RecipeEvidence:
    """Build RecipeEvidence from the mined `n:` counts + `evidence.chordtone_pct`."""
    n = raw.get("n", {})
    ev = raw.get("evidence", {})
    assert isinstance(n, dict) and isinstance(ev, dict), f"malformed evidence in {raw!r}"
    return RecipeEvidence(
        cells=int(n.get("cells", 0)), pieces=int(n.get("pieces", 0)),
        runs=int(n.get("runs", 0)), notes=int(n.get("notes", 0)),
        maj=int(n.get("maj", 0)), min=int(n.get("min", 0)),
        chordtone_pct=int(ev.get("chordtone_pct", 0)),
    )


def _shape(base_raw: "dict | None") -> "tuple[tuple[int, int], Dist | None, Dist | None, Dist | None]":
    """The AUTHORED shape from base_recipes: (notes_per_run, contour, direction, axis_interval).

    A figure with no authored shape (state_subject / suspend, or a figure base does not declare)
    gets (0, 0) / None -- legitimate: those primitives never reach a run-length or axis resolver
    (resolve_run_len / resolve_axis assert loud if one ever does)."""
    if base_raw is None:
        return (0, 0), None, None, None
    npr = base_raw.get("notes_per_run", [0, 0])
    return ((int(npr[0]), int(npr[1])), _dist(base_raw.get("contour")),
            _dist(base_raw.get("direction")), _dist(base_raw.get("axis_interval")))


def _build(name: str, realize: str, base_raw: "dict | None",
           mined_raw: "dict | None") -> MinedFigureRecipe:
    """One MinedFigureRecipe: authored SHAPE from base, mined CURRENCY + provenance from the mine.

    A figure the mine omits keeps its authored shape with no currency (never a silent drop); the
    censored durations read from the nested `evidence.currency_censored` (S4.2, #0293)."""
    notes_per_run, contour, direction, axis_interval = _shape(base_raw)
    if mined_raw is None:
        return MinedFigureRecipe(
            name=name, realize=realize, notes_per_run=notes_per_run, currency=None,
            currency_censored=None, contour=contour, direction=direction,
            axis_interval=axis_interval, evidence=_ZERO_EVIDENCE,
        )
    censored = mined_raw.get("evidence", {}).get("currency_censored")
    return MinedFigureRecipe(
        name=name, realize=realize, notes_per_run=notes_per_run,
        currency=_dist(mined_raw.get("currency")), currency_censored=_dist(censored),
        contour=contour, direction=direction, axis_interval=axis_interval,
        evidence=_evidence(mined_raw),
    )


def _realize_of(name: str, base: dict, mined: dict) -> str:
    """The figure's realize primitive: base is authoritative; if the mine also carries one it MUST
    agree (assert with a fix message). At least one source must declare it (L021)."""
    b = base.get(name, {}).get("realize")
    m = mined.get(name, {}).get("realize")
    assert b is None or m is None or b == m, (
        f"figure {name!r} realize disagrees: base_recipes says {b!r}, mine says {m!r}. "
        f"Re-mine or fix base_recipes.yaml so the primitive binding is single-sourced."
    )
    realize = b if b is not None else m
    assert realize, f"figure {name!r} declares no realize primitive in base or mine"
    return str(realize)


def load_recipes(*, base_path: Path, mined_path: Path) -> dict[str, MinedFigureRecipe]:
    """Merge base + mined into `{figure_name: MinedFigureRecipe}` (S4.3)."""
    base = _load_figures(base_path)
    mined = _load_figures(mined_path)
    names = sorted(set(base) | set(mined))
    return {n: _build(n, _realize_of(n, base, mined), base.get(n), mined.get(n)) for n in names}
