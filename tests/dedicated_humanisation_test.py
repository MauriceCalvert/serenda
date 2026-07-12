"""Every registered instrument must own its DEDICATED humanisation profile
(data/humanisation/instruments/<name>.yaml). Sharing one keyboard profile across
strings/winds is what made the players "doze" -- a dedicated humanisation per
instrument is the contract (operator ruling 2026-07-12).

Falsifiable: `_missing` flags an instrument with no profile (the fixture below),
and the live check fails the moment a registered instrument lacks its file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from common.constants import _ROOT  # noqa: E402

_INSTRUMENTS_DIR: Path = _ROOT / "data" / "instruments"
_PROFILES_DIR: Path = _ROOT / "data" / "humanisation" / "instruments"


def _missing(instruments: set[str], profiles: set[str]) -> list[str]:
    """Registered instruments with no dedicated humanisation profile."""
    return sorted(instruments - profiles)


def check_every_instrument_has_a_dedicated_humanisation_profile() -> None:
    instruments: set[str] = {p.stem for p in _INSTRUMENTS_DIR.glob("*.yaml")}
    profiles: set[str] = {p.stem for p in _PROFILES_DIR.glob("*.yaml")}
    missing: list[str] = _missing(instruments, profiles)
    assert not missing, (
        f"instruments without a dedicated humanisation profile: {missing}; every "
        f"instrument must own its humanisation "
        f"(add data/humanisation/instruments/<name>.yaml) -- a shared keyboard "
        f"profile is what made the strings and winds doze"
    )


def check_a_missing_profile_is_flagged() -> None:
    # Falsifiable fixture: an instrument present in the registry but absent from the
    # profiles is caught; full coverage returns nothing.
    assert _missing({"violin", "ghost"}, {"violin"}) == ["ghost"]
    assert _missing({"violin"}, {"violin", "extra"}) == []
