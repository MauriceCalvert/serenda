"""Load + merge the figure recipes (recipe_driven_realizer.md S4.3).

`base_recipes.yaml` owns the figure->primitive binding (and the device/rule vocabulary the
realizer does not read); `figure_recipes.yaml` is the mined OVERLAY (currency / contour /
direction / axis_interval / notes_per_run). This loader merges them into
`dict[str, MinedFigureRecipe]`: for each figure the mine overlays the base by name, and `realize`
MUST agree between base and mine (assert). A figure the base declares but the mine omits gets a
param-less recipe (never a silent drop). Defensive throughout: faulty YAML fails loud (L021).
Keys are canonicalised sorted at load (make_dist), so YAML order never reaches the selector.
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


def _build(name: str, realize: str, raw: "dict | None") -> MinedFigureRecipe:
    """One MinedFigureRecipe: a param-less carrier when the mine omits the figure, else the full
    overlay (censored durations read from the nested `evidence.currency_censored`, S4.2)."""
    if raw is None:
        return MinedFigureRecipe(
            name=name, realize=realize, notes_per_run=(0, 0), currency=None,
            currency_censored=None, contour=None, direction=None, axis_interval=None,
            evidence=_ZERO_EVIDENCE,
        )
    npr = raw.get("notes_per_run", [0, 0])
    censored = raw.get("evidence", {}).get("currency_censored")
    return MinedFigureRecipe(
        name=name, realize=realize, notes_per_run=(int(npr[0]), int(npr[1])),
        currency=_dist(raw.get("currency")), currency_censored=_dist(censored),
        contour=_dist(raw.get("contour")), direction=_dist(raw.get("direction")),
        axis_interval=_dist(raw.get("axis_interval")), evidence=_evidence(raw),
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
    return {n: _build(n, _realize_of(n, base, mined), mined.get(n)) for n in names}
