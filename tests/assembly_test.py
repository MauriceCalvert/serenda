"""Falsifiable tests for the assembly container (genre_taxonomy.md Phase 5).

Every shipped suite names dance presets culled at ca21c0b0, so all three are PARKED (operator
ruling 2026-09-15, finding #0375): `compose_suite` refuses them before composing, naming what is
missing. These pin that refusal, the gate behind it (it must accept a suite of live presets and
reject a missing or path-shaped movement), and the hard error for an unknown assembly. The
key-unity, movement-order, fault-clean and contrast checks come back when a suite is rebuilt on
live presets.
"""

import pytest

from assembly.assembly_presets import assert_movements_composable
from assembly.suite_composer import _movement_genres, compose_suite
from driver_scoring import GENRES_DIR

_SHIPPED_SUITES: tuple[str, ...] = ("suite", "partita", "florence")


def check_every_shipped_suite_is_parked_naming_its_missing_presets() -> None:
    for occasion in _SHIPPED_SUITES:
        missing = [g for g in _movement_genres(occasion)
                   if not (GENRES_DIR / f"{g}.yaml").is_file()]
        assert missing, f"{occasion} names no missing preset: un-park it and restore its checks"
        with pytest.raises(AssertionError, match="is PARKED") as refused:
            compose_suite(occasion=occasion, home_key="C", seed=42, output_dir=None,
                          trace=False, humanise_profile=None)
        for genre in missing:
            assert repr(genre) in str(refused.value), (genre, str(refused.value))


def check_the_gate_accepts_a_suite_of_live_presets() -> None:
    assert_movements_composable(genres=("prelude", "sarabande", "minuet"), occasion="fixture",
                                genres_dir=GENRES_DIR)


def check_the_gate_rejects_a_missing_preset() -> None:
    with pytest.raises(AssertionError, match="'gigue'"):
        assert_movements_composable(genres=("sarabande", "gigue"), occasion="fixture",
                                    genres_dir=GENRES_DIR)


@pytest.mark.parametrize("genre", ["../genres/minuet", "genres\\minuet", "..", ".", ""])
def check_the_gate_rejects_a_path_shaped_movement_name(genre: str) -> None:
    with pytest.raises(AssertionError, match="not a bare preset name"):
        assert_movements_composable(genres=(genre,), occasion="fixture", genres_dir=GENRES_DIR)


def check_unknown_assembly_rejected() -> None:
    with pytest.raises(AssertionError, match="no movement sequence"):
        _movement_genres("nonesuch")
