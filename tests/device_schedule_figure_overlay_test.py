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
    nothing. F.scale currency is the cleanest divergence: 16ths dominate an invention's running
    line far harder (84) than the prelude workset's (73), and the inventions mine saw no 32nds."""
    inventions = _mined_recipes(schedule_type="inventions", genre="invention", borrowed=False)
    preludes = _mined_recipes(schedule_type="preludes", genre="prelude", borrowed=False)
    assert dict(inventions["F.scale"].currency.pairs) == {8: 16, 16: 84}
    assert dict(preludes["F.scale"].currency.pairs) == {8: 23, 16: 66, 32: 11}
    assert inventions["F.scale"].realize == preludes["F.scale"].realize == "scale", (
        "the figure -> primitive binding is base_recipes', shared; only the mined "
        "DISTRIBUTIONS are per slice")


def check_every_mined_weight_is_selectable():
    """Every weight the mine emits must be a weight the realizer can pick. A zero-weight bin
    (a category observed but under the 100-slot spread's resolution) is dropped at source in
    `analysis.device.figure_measure.pct`; Dist asserts 1..100, so a stale zero would fail the
    load above rather than sit dead in the vocabulary. Guards the promoted data, not the code."""
    for slice_name, genre in (("inventions", "invention"), ("preludes", "prelude")):
        recipes = _mined_recipes(schedule_type=slice_name, genre=genre, borrowed=False)
        for name, recipe in recipes.items():
            for field in ("currency", "currency_censored", "contour", "direction", "axis_interval"):
                dist = getattr(recipe, field)
                if dist is None:
                    continue
                assert all(w >= 1 for _k, w in dist.pairs), f"{slice_name}/{name}.{field}"
