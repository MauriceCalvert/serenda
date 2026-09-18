"""The HOUSE balance numbers, read from ``data/humanisation/balance.yaml``.

Operator ruling 2026-09-18 -- *"ducking must be data in a yaml, adjustable for each
instrument and voice, not hard-coded"*. Before it, the duck depth was a per-consort
``balance.duck.level_db`` every descriptor had copied from an example, and the two
global seats were module-private floats in ``mix.consort_keyboard_seat`` and
``mix.consort_accompaniment``. All three are one data file now; this module is its
only reader. docs/Tier4_Specs/render_mix.md sections 4.3 and 5.3.

``duck_depth_for`` is the RESOLUTION ORDER of the duck depth, most specific first:

1. the consort VOICE's ``duck_depth_db`` (this hand, this line);
2. the CONSORT's ``balance.duck.depth_db`` (this body of players);
3. the INSTRUMENT mix's ``duck_depth_db`` (every consort that binds it);
4. the house ``duck_depth_db`` above.

Each level is optional; an absent one defers to the next. The house value always
exists, so the resolution is total and never falls back to a literal.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from common.constants import DUCK_DB_MIN, _ROOT

_PATH: Path = _ROOT / "data" / "humanisation" / "balance.yaml"


@dataclass(frozen=True)
class HouseBalance:
    """The house dB numbers the global render-mix rules apply to every consort."""

    duck_depth_db: float
    keyboard_bass_seat_db: float
    accompanying_keyboard_db: float

    def __post_init__(self) -> None:
        assert_duck_depth(self.duck_depth_db, f"{_PATH} duck_depth_db")
        for label, seat in (("keyboard_bass_seat_db", self.keyboard_bass_seat_db),
                            ("accompanying_keyboard_db", self.accompanying_keyboard_db)):
            assert isinstance(seat, float) and DUCK_DB_MIN <= seat <= 0.0, (
                f"{_PATH} {label} {seat!r} must be a number in [{DUCK_DB_MIN}, 0] -- a seat "
                f"pulls a voice DOWN in the mix; a positive value would push it up")


def assert_duck_depth(depth: Any, where: str) -> None:
    """Refuse a duck depth outside ``[0, -DUCK_DB_MIN]``. A DEPTH is how far below the
    leader a following voice sits, so it is POSITIVE (0 = no duck at all, the solo
    consorts); the ceiling is the mix floor read as a distance."""
    assert isinstance(depth, (int, float)) and not isinstance(depth, bool), (
        f"{where} must be a number, got {depth!r}")
    assert 0.0 <= depth <= -DUCK_DB_MIN, (
        f"{where} {depth} is outside [0, {-DUCK_DB_MIN}] -- it is a DEPTH below the leading "
        f"voice, not a level: 3.0 puts a following voice 3 dB under, 0 never ducks it")


def load_house_balance() -> HouseBalance:
    """Load and validate the house balance data. Defensive against a faulty file
    (CLAUDE.md Coding): a missing or misspelled key throws naming the file."""
    assert _PATH.exists(), (
        f"the house balance data is missing at {_PATH}; it carries the duck depth and the "
        f"two global keyboard seats that every consort reads (render_mix.md section 5.3)")
    with _PATH.open(encoding="utf-8") as handle:
        loaded: Any = yaml.safe_load(handle)
    assert isinstance(loaded, dict), (
        f"{_PATH}: expected a YAML mapping at the top level, got {type(loaded).__name__}")
    keys: tuple[str, ...] = ("duck_depth_db", "keyboard_bass_seat_db", "accompanying_keyboard_db")
    missing: list[str] = [key for key in keys if key not in loaded]
    assert not missing, f"{_PATH} is missing {missing}; every house balance number is required"
    unknown: set[str] = set(loaded) - set(keys)
    assert not unknown, (
        f"{_PATH} carries unknown key(s) {sorted(unknown)}; the house balance is exactly "
        f"{list(keys)} -- a per-instrument or per-voice duck depth is authored where it applies")
    return HouseBalance(**{key: float(loaded[key]) for key in keys})


def duck_depth_for(voice: float | None, consort: float | None, instrument: float | None) -> float:
    """The duck depth one voice takes, most specific authored level first (module
    docstring). Each argument is that level's authored depth, or None where it authored
    none."""
    for depth in (voice, consort, instrument):
        if depth is not None:
            return depth
    return load_house_balance().duck_depth_db
