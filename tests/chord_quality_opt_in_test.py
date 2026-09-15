"""Fixtures for the `draw_chord_quality` genre opt-in (#0384, planner_authority.md S11.7e).

The mined chord-quality draw reached only the prelude. The operator ruled it extended genre by genre, each as an
ear A/B, the invention in a minor key first: so the imitative model draws only when the genre (or a brief) opts
in, and no shipped genre opts in until its A/B is heard. These falsify the opt-in's plumbing: its default, the
brief overlay that turns it on for an A/B, and the refusal of a value that is not a boolean.
"""
from pathlib import Path

import pytest

from brief.brief_resolver import _resolve_draw_chord_quality, resolve
from brief.brief_resolver_genre import _load_and_overlay

_ROOT: Path = Path(__file__).parent.parent
_GENRES: Path = _ROOT / "data" / "genres"
_AFFECTS: Path = _ROOT / "data" / "rhetoric" / "affects"


def check_no_shipped_genre_draws_until_its_ab_is_heard() -> None:
    """CONTROL (operator ruling 2026-09-15): every shipped genre file leaves the draw off."""
    for path in sorted(_GENRES.glob("*.yaml")):
        merged: dict = _load_and_overlay(genres_dir=_GENRES, brief={"genre": path.stem})
        assert _resolve_draw_chord_quality(merged) is False, path.stem


def check_a_brief_overlay_turns_the_draw_on_for_one_run() -> None:
    """The A/B's lever: the invention resolves false, and the same brief with `draw_chord_quality: true` true."""
    base: dict = {"genre": "invention", "affect": "Freude", "home_key": "Am"}
    assert resolve(genres_dir=_GENRES, affects_dir=_AFFECTS, brief=base).draw_chord_quality is False
    assert resolve(genres_dir=_GENRES, affects_dir=_AFFECTS,
                   brief={**base, "draw_chord_quality": True}).draw_chord_quality is True


def check_a_non_boolean_opt_in_is_refused() -> None:
    """REJECT: external data -- the string "yes" is not a flag, and neither is 1."""
    for value in ("yes", 1):
        with pytest.raises(AssertionError, match="true or false"):
            _resolve_draw_chord_quality({"draw_chord_quality": value})
