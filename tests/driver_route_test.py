"""driver_route: the woven development's route length as a condition of its draw (data/mined/_readme.md, 2026-10-09)."""
from dataclasses import replace

import pytest

from brief.brief_resolver_episode import resolve_development_keys
from common.domain_woven_idioms import WovenIdioms
from common.testing.dto_builders import a_brief
from driver_route import drawn_development_keys, shorter_route

_DICT: dict = {"genre": "fugue4", "seed": 2}


def _brief(path: list[str], pinned: int = 0):
    return replace(a_brief(), subject_key_path=path, woven_idioms=WovenIdioms(development_keys=pinned))


def check_a_drawn_three_key_route_is_drawn_again_one_key_shorter() -> None:
    brief = _brief(["C", "G", "G", "Am", "Em", "C"])
    assert drawn_development_keys(brief) == 3
    assert shorter_route(brief_dict=_DICT, brief=brief) == {**_DICT, "development_keys": 2}


def check_a_drawn_two_key_route_is_not_redrawn() -> None:
    """MUST REJECT: a two-key route the development cannot seat stays refused -- never re-rolled into another route."""
    assert shorter_route(brief_dict=_DICT, brief=_brief(["C", "G", "G", "Dm", "C"])) is None


@pytest.mark.parametrize("pinned", [1, 2])
def check_a_pinned_route_is_the_briefs_own(pinned: int) -> None:
    """MUST REJECT: a route the brief pins (`development_keys:`) is never redrawn."""
    assert shorter_route(brief_dict=_DICT, brief=_brief(["C", "G", "G", "Am", "Em", "C"], pinned=pinned)) is None


def check_a_journey_with_no_development_is_refused() -> None:
    with pytest.raises(AssertionError, match="holds no development key"):
        drawn_development_keys(_brief(["C", "G", "C"]))


def check_development_keys_accepts_the_shorter_route_and_refuses_more() -> None:
    assert resolve_development_keys({"development_keys": 2}) == 2
    with pytest.raises(AssertionError, match="development_keys is 0"):
        resolve_development_keys({"development_keys": 3})
