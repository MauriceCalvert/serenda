"""Recipe load + merge tests (recipe_driven_realizer.md S4.3, E007).

The loader merges base_recipes.yaml (figure->primitive binding) with the mined figure_recipes.yaml
overlay. Positive: the shipped files load and F.arpeggio carries its mined distributions. Must-reject
(E007): a base/mine `realize` disagreement fails loud. And a figure the base declares but the mine
omits gets a param-less recipe (never a silent drop).
"""
from pathlib import Path

import pytest

from realizer.realize_recipe_load import _build, _realize_of, load_recipes

_GRAMMARS = Path(__file__).resolve().parents[1] / "data" / "grammars" / "device_schedule"
_BASE = _GRAMMARS / "base_recipes.yaml"
_MINED = _GRAMMARS / "figure_recipes.yaml"


def check_shipped_recipes_load_and_carry_mined_params():
    """Pinned to the SHIPPED fallback, which is the re-run 96-movement preludes mine promoted
    2026-08-05. The previous pins were the retired wtc_prelude workset's; that promotion also
    carried four `64: 0` currency bins, which `Dist` refuses outright (weights are 1..100), so
    this file could not even load until `figure_measure.pct` stopped emitting a bin whose share
    rounds below one weight."""
    recipes = load_recipes(base_path=_BASE, mined_path=_MINED)
    arp = recipes["F.arpeggio"]
    assert arp.realize == "broken_chord"
    assert arp.notes_per_run == (2, 4)
    assert dict(arp.currency.pairs) == {8: 41, 16: 47, 32: 12}
    assert dict(arp.contour.pairs) == {"arch": 50, "down": 23, "up": 27}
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


def check_param_less_fallback_for_a_mine_omitted_figure():
    recipe = _build("F.arpeggio", "broken_chord", None)     # base declares it, mine omits it
    assert recipe.notes_per_run == (0, 0)
    assert recipe.currency is None and recipe.contour is None
