"""The sixth surface family `grip` in the recipe (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S6.7): the block
requires it, the dispatch binds it, the shipped essercizio genre declares a bound key (`lockstep` since B9 passed)."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from surface.surface_grip import GRIP, no_grips
from surface.surface_recipe import surface_recipe_from_block
from surface.surface_render import _select

_BLOCK: dict = {"register": "two_voice", "rhythm": "figure_cells", "deployment": "sequence_head",
                "accompaniment": "beat_bass", "voicing": "voice_led_veto", "grip": "none"}
_ROOT: Path = Path(__file__).resolve().parents[1]


def check_a_block_with_grip_loads() -> None:
    recipe = surface_recipe_from_block(block=_BLOCK, source="fixture")
    assert recipe is not None and recipe.grip == "none"


def check_a_block_without_grip_is_refused() -> None:
    """REJECT: all six families are required."""
    block = {k: v for k, v in _BLOCK.items() if k != "grip"}
    with pytest.raises(AssertionError, match=r"missing \['grip'\]"):
        surface_recipe_from_block(block=block, source="fixture")


def check_an_empty_grip_is_refused() -> None:
    """REJECT: a family key is a non-empty string."""
    with pytest.raises(AssertionError):
        surface_recipe_from_block(block={**_BLOCK, "grip": ""}, source="fixture")


def check_an_unknown_grip_key_is_refused_at_dispatch() -> None:
    """REJECT: the name is bound at dispatch, naming the bound keys."""
    with pytest.raises(AssertionError, match="surface grip 'chordal' has no primitive"):
        _select(table=GRIP, key="chordal", family="grip")
    assert _select(table=GRIP, key="none", family="grip") is no_grips
    assert set(GRIP) == {"none", "lockstep"}


def check_none_strikes_nothing() -> None:
    assert no_grips(lead=[], lower={}, span=None, frame=None, grid=None, scoring=None, departure=None) == {}


def check_the_scarlatti_genre_declares_grip() -> None:
    surface = yaml.safe_load((_ROOT / "data" / "genres" / "essercizio.yaml").read_text(encoding="utf-8"))["surface"]
    assert surface["grip"] in GRIP
