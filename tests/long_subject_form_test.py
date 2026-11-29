"""The LONG-subject invention (long_subject_invention_form.md S7; operator rulings 2026-10-05).

A subject longer than every subject its genre draws for itself (an imported song phrase) owes no grail
device -- no exchange, no mirror stretto, no stretto -- and walks ONE development key. Every short subject
keeps its devices and its two-or-three-key route. Each property ships with the case it must REJECT.
"""
from __future__ import annotations

import pytest

from brief.brief_resolver import resolve
from brief.brief_resolver_subject_length import is_long_subject
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from imitative.imitative_journey import LONG_SUBJECT_ROUTE_LENGTHS, draw_route
from planner.journey_mode_balance import keeps_home_mode_dominant
from planner.key_journey_resolver import ROMAN_OFFSETS

_DWELL: dict[str, dict[str, float]] = {
    "major": {"V": 0.245, "vi": 0.119, "ii": 0.070, "iii": 0.056, "IV": 0.043},
    "minor": {"v": 0.238, "VII": 0.150, "III": 0.107, "iv": 0.015},
}
_INVENTIONS: dict = {"subject_length_source": "inventions", "metre": [4, 4]}


def _invention(**brief: object):
    return resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief={"genre": "invention", **brief})


def _scarborough(bars: int):
    return _invention(home_key="Dm", affect="Freude", seed=1000, metre=[3, 4], subject_length_bars=bars,
                      subject_library="imported", subject_stem=f"import_scarborough{bars}_00")


@pytest.mark.parametrize("bars, long", [(1, False), (2, False), (3, True), (4, True), (8, True)])
def check_long_is_past_the_genres_own_longest_subject(bars: int, long: bool) -> None:
    """The invention's mined population is {1, 2} bars: 3 is already long, 2 never is."""
    assert is_long_subject(merged={**_INVENTIONS, "subject_length_bars": bars}) is long


@pytest.mark.parametrize("bars, metre, long", [
    (8, [3, 4], True),    # 6 whole notes: the 3/4 Scarborough
    (4, [6, 8], True),    # 3 whole notes: the halved 6/8 Scarborough
    (2, [6, 8], False),   # 1.5 whole notes: a quartered one
    (2, [3, 4], False),   # 1.5
    (5, [3, 8], False),   # 1.875
    (6, [3, 8], True),    # 2.25
])
def check_long_is_read_in_whole_notes_not_bars(bars: int, metre: list[int], long: bool) -> None:
    """The mine counts 4/4 bars; a brief counts bars of its own metre. Bar counts alone would call a
    6-bar 3/8 subject (2.25 whole notes) short and a 3-bar 3/8 one (1.125) long."""
    assert is_long_subject(merged={**_INVENTIONS, "metre": metre, "subject_length_bars": bars}) is long


@pytest.mark.parametrize("metre", [None, [6], [6, 0], ["6", 8], [True, 8]])
def check_a_malformed_metre_is_refused(metre: object) -> None:
    with pytest.raises(AssertionError, match="numerator, denominator"):
        is_long_subject(merged={**_INVENTIONS, "metre": metre, "subject_length_bars": 4})


def check_a_genre_that_draws_no_length_has_no_long_subject() -> None:
    assert is_long_subject(merged={"subject_length_bars": 8}) is False
    assert is_long_subject(merged={"subject_length_source": "", "subject_length_bars": 8}) is False


@pytest.mark.parametrize("stated", [0, -1, True, "8", None])
def check_a_malformed_length_is_refused(stated: object) -> None:
    with pytest.raises(AssertionError, match="positive whole bar count"):
        is_long_subject(merged={**_INVENTIONS, "subject_length_bars": stated})


@pytest.mark.parametrize("bars", [4, 8])
def check_a_long_invention_owes_no_device_and_walks_one_key(bars: int) -> None:
    resolved = _scarborough(bars)
    assert (resolved.deploy_exchange, resolved.deploy_mirror_stretto, resolved.stretto) == ((), False, "none")
    path: list[str] = list(resolved.subject_key_path)
    assert len(path) == 4 and path[:2] == ["Dm", "Dm"] and path[-1] == "Dm", path
    assert path[2] in {"Am", "Gm"}, f"a D-minor long subject's one key is v or iv under the mode guard: {path}"


def check_a_short_invention_keeps_its_devices_and_route() -> None:
    """The must-NOT-move: every subject the invention draws itself keeps its exchanges (@8, @10, @12 since 3bf51f8ae,
    2026-11-24: one reserved panel per certified exchange, replacing the single @8), the mirror stretto and
    `optional`, and a route of two or three development keys."""
    lengths: set[int] = set()
    for seed in range(1000, 1012):
        resolved = _invention(seed=seed)
        assert (resolved.deploy_exchange, resolved.deploy_mirror_stretto, resolved.stretto) == (
            (8, 10, 12), True, "optional"), seed
        lengths.add(len(resolved.subject_key_path) - 3)
    assert lengths <= {2, 3} and lengths, lengths


@pytest.mark.parametrize("home_mode, tonic", [("minor", "i"), ("major", "I")])
def check_the_long_route_is_one_home_mode_key(home_mode: str, tonic: str) -> None:
    for seed in range(200):
        route: list[str] = draw_route(
            dwell=_DWELL, home_mode=home_mode, exposition_labels=[tonic, tonic], tonic=tonic, seed=seed,
            salt=2, route_lengths=LONG_SUBJECT_ROUTE_LENGTHS)
        assert len(route) == 4 and route[-1] == tonic, route
        assert ROMAN_OFFSETS[route[2]][1] == home_mode, route
        assert keeps_home_mode_dominant(journey_labels=route, home_mode=home_mode), route


def check_a_route_length_without_a_prior_is_refused() -> None:
    with pytest.raises(AssertionError, match="length prior"):
        draw_route(dwell=_DWELL, home_mode="minor", exposition_labels=["i", "i"], tonic="i", seed=1, salt=2,
                   route_lengths=(4,))
