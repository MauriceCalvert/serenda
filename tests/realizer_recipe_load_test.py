"""Recipe load + merge tests (recipe_driven_realizer.md S4.3, E007).

The loader merges base_recipes.yaml (figure->primitive binding + authored SHAPE, #0293) with the
mined figure_recipes.yaml overlay (currency only). Positive: the shipped files load, F.arpeggio's
shape comes from base and its currency from the mine. Must-reject (E007): a base/mine `realize`
disagreement fails loud. And a figure the base declares but the mine omits keeps its authored shape
with no currency (never a silent drop).
"""
from pathlib import Path

import pytest

from realizer.realize_recipe_load import _build, _realize_of, load_recipes

_GRAMMARS = Path(__file__).resolve().parents[1] / "data" / "grammars" / "device_schedule"
_BASE = _GRAMMARS / "base_recipes.yaml"
_MINED = _GRAMMARS / "figure_recipes.yaml"


def check_shipped_recipes_load_shape_from_base_currency_from_mine():
    """The #0293 split, pinned to the SHIPPED files: F.arpeggio's SHAPE (notes_per_run, contour) is
    authored in base_recipes.yaml and its CURRENCY is the preludes mine's. The shape values are the
    run-grouping-corrected classifier characteristics (notes_per_run [3, 4], not the old fragment-
    biased [2, 4]); the currency is the one field the overlay still ships."""
    recipes = load_recipes(base_path=_BASE, mined_path=_MINED)
    arp = recipes["F.arpeggio"]
    assert arp.realize == "broken_chord"
    assert arp.notes_per_run == (3, 4)                      # AUTHORED (base), corrected run-grouping
    assert dict(arp.contour.pairs) == {"arch": 62, "down": 16, "up": 22}   # AUTHORED (base)
    assert dict(arp.currency.pairs) == {8: 41, 16: 47, 32: 12}             # MINED (overlay)
    assert arp.note_denoms() is arp.currency                # free currency preferred over censored


def check_hold_reads_censored_currency_from_evidence():
    recipes = load_recipes(base_path=_BASE, mined_path=_MINED)
    hold = recipes["F.hold"]
    assert hold.currency is None                            # hold has no FREE currency
    assert dict(hold.currency_censored.pairs) == {1: 3, 2: 19, 4: 78}
    assert hold.note_denoms() is hold.currency_censored     # falls back to the restated durations


def check_subject_is_param_less_but_present():
    recipes = load_recipes(base_path=_BASE, mined_path=_MINED)
    subj = recipes["F.subject"]
    assert subj.realize == "state_subject"
    assert subj.notes_per_run == (0, 0)
    assert subj.currency is None and subj.currency_censored is None


def check_realize_disagreement_is_rejected():
    base = {"F.arpeggio": {"realize": "broken_chord"}}
    mine = {"F.arpeggio": {"realize": "scale"}}             # the mine disagrees with the base binding
    with pytest.raises(AssertionError):
        _realize_of("F.arpeggio", base, mine)


def check_mine_omitted_figure_keeps_authored_shape():
    """Base declares the figure (with shape); the mine omits it -> the recipe keeps its AUTHORED
    shape and carries no currency. Never a silent drop, and never a (0, 0) shape a note-maker would
    trip on."""
    base_raw = {"realize": "broken_chord", "notes_per_run": [3, 4],
                "contour": {"arch": 62, "up": 22, "down": 16}}
    recipe = _build("F.arpeggio", "broken_chord", base_raw, None)
    assert recipe.notes_per_run == (3, 4)
    assert dict(recipe.contour.pairs) == {"arch": 62, "down": 16, "up": 22}
    assert recipe.currency is None and recipe.currency_censored is None


def check_figure_absent_from_base_gets_empty_shape():
    """A figure neither base nor mine shapes (base_raw None) gets (0, 0) / None -- legitimate only
    for a primitive that never reaches a run-length/axis resolver (state_subject/suspend)."""
    recipe = _build("F.subject", "state_subject", None, None)
    assert recipe.notes_per_run == (0, 0)
    assert recipe.currency is None and recipe.contour is None and recipe.axis_interval is None
