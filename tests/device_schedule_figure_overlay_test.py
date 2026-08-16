"""Per-slice mined figure overlay: WHICH slice's measurement conditions a piece's figures.

The shared `figure_recipes.yaml` is not an authored default -- it is the wtc_prelude workset's
mine -- so a slice that has been figure-mined must read its OWN numbers, and a slice that has not
must be unchanged. These check the resolution seam
(`composition_model.device_schedule_vm_route._overlay_path`) and that both ends actually load,
plus the one property that makes the whole thing worth doing: the two slices disagree.
"""
from pathlib import Path

import pytest
import yaml

from composition_model.device_schedule_vm_route import (
    _FIGURE_RECIPES_PATH,
    _GRAMMARS_DIR,
    _mined_recipes,
    _overlay_path,
)

_INVENTIONS: Path = _GRAMMARS_DIR / "inventions.yaml"
_PRELUDES: Path = _GRAMMARS_DIR / "preludes.yaml"


def check_figure_mined_slice_reads_its_own_overlay():
    """`inventions` states a `figures:` span, so it conditions from its own mine, not the shared
    file. Falsifiable: the assert names the file, so a silent fallback fails here."""
    assert _overlay_path(schedule_type="inventions") == _INVENTIONS
    data = yaml.safe_load(_INVENTIONS.read_text(encoding="utf-8"))
    assert "figures" in data, "this check is vacuous unless the slice really carries the overlay"


def check_unmined_slice_and_inert_genre_keep_the_shared_file():
    """A slice with no `figures:` span composes exactly as before -- the shared overlay. Same for
    a genre that names no slice at all (every non-device_schedule model)."""
    assert "figures" not in yaml.safe_load(_PRELUDES.read_text(encoding="utf-8"))
    assert _overlay_path(schedule_type="preludes") == _FIGURE_RECIPES_PATH
    assert _overlay_path(schedule_type="") == _FIGURE_RECIPES_PATH


def check_unknown_slice_is_rejected():
    """A schedule_type with no grammar file must fail loud, never silently take the shared file:
    that would compose a typo'd genre with another slice's figures and no complaint."""
    with pytest.raises(AssertionError) as excinfo:
        _overlay_path(schedule_type="nosuchslice")
    assert "grammar not found" in str(excinfo.value)


def check_both_overlays_load_and_disagree():
    """Both ends merge with base_recipes into real recipes, and the inventions mine differs from
    the shared prelude mine -- if these ever agreed, the per-slice split would be measuring
    nothing. After #0293 `currency` is the ONLY per-slice field, so it is the ONLY place a
    disagreement can live: 16ths dominate an invention's running line far harder (84) than the
    prelude workset's (66), and the inventions mine saw no 32nds."""
    inventions = _mined_recipes(schedule_type="inventions", occasion="invention", borrowed=False)
    preludes = _mined_recipes(schedule_type="preludes", occasion="prelude", borrowed=False)
    assert dict(inventions["F.scale"].currency.pairs) == {8: 16, 16: 84}
    assert dict(preludes["F.scale"].currency.pairs) == {8: 23, 16: 66, 32: 11}
    assert inventions["F.scale"].realize == preludes["F.scale"].realize == "scale", (
        "the figure -> primitive binding is base_recipes', shared; only the mined "
        "DISTRIBUTIONS are per slice")
    # The SHAPE is authored in base_recipes (#0293), so it must be IDENTICAL across slices --
    # the inverse guard: if it ever diverged, an overlay would have re-shipped a shape field.
    assert inventions["F.scale"].notes_per_run == preludes["F.scale"].notes_per_run == (3, 5)
    assert (dict(inventions["F.arpeggio"].contour.pairs)
            == dict(preludes["F.arpeggio"].contour.pairs))


def check_promoted_overlays_ship_currency_only():
    """The #0293 honest-signal invariant on the PROMOTED data: an overlay ships `currency` (and its
    restated `currency_censored`) but NEVER a top-level shape field. Shape is authored in
    base_recipes.yaml, shared; a shape key re-appearing in an overlay is the classifier artefact
    creeping back in dressed as a mined distribution. Must-reject fixtures inline below."""
    shape_keys: frozenset[str] = frozenset(
        {"notes_per_run", "contour", "direction", "axis_interval"})
    for path in (_FIGURE_RECIPES_PATH, _INVENTIONS):
        figures = yaml.safe_load(path.read_text(encoding="utf-8"))["figures"]
        for name, raw in figures.items():
            leaked = shape_keys & set(raw)
            assert not leaked, f"{path.name}: figure {name} re-ships shape {sorted(leaked)} (#0293)"
    # Falsification: a figure carrying a top-level shape key MUST trip the guard.
    assert shape_keys & set({"realize": "scale", "notes_per_run": [3, 5]})


def check_every_mined_weight_is_selectable():
    """Every weight a recipe carries must be a weight the realizer can pick. A zero-weight currency
    bin is dropped at source in `analysis.device.figure_measure.pct`; Dist asserts 1..100, so a
    stale zero would fail the load rather than sit dead in the vocabulary. Currency comes from the
    overlay, the shape dists (contour/direction/axis_interval) from base_recipes -- both are
    guarded here. Guards the promoted data, not the code."""
    for slice_name, occasion in (("inventions", "invention"), ("preludes", "prelude")):
        recipes = _mined_recipes(schedule_type=slice_name, occasion=occasion, borrowed=False)
        for name, recipe in recipes.items():
            for field in ("currency", "currency_censored", "contour", "direction", "axis_interval"):
                dist = getattr(recipe, field)
                if dist is None:
                    continue
                assert all(w >= 1 for _k, w in dist.pairs), f"{slice_name}/{name}.{field}"
