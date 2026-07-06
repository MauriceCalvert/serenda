"""Compose a suite / partita: a sequence of movements in a shared home key.

genre_taxonomy.md Phase 5 (ruled S9.4, in scope). An assembly occasion is a
container ABOVE the Form axis: it composes each movement genre in turn (via the
shared compose() driver -- no model surgery), binding them with KEY UNITY (one home
key across the whole set) and INTER-MOVEMENT CONTRAST (the movements are distinct
occasions/forms, so their textures and metres differ). The movement list is data
(data/taxonomy/suites.yaml, A003), so a new assembly ordering is a YAML edit.

Determinism (A005): each movement is composed at ``seed + index * salt`` -- a
distinct, reproducible seed per movement, so the movements differ but the whole
suite re-renders identically.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import HUMANISATION_DEFAULT_PROFILE, TAXONOMY_DIR
from driver import ComposeResult, compose

_SUITES_PATH: Path = TAXONOMY_DIR / "suites.yaml"
# Decorrelates each movement's seed from its neighbours (A005): a distinct,
# reproducible per-movement stream from the one suite seed.
_SEED_MOVEMENT_SALT: int = 1009


@dataclass(frozen=True)
class Movement:
    """One composed movement of an assembly."""

    index: int          # 1-based movement number
    occasion: str       # the movement's genre/occasion (e.g. "allemande")
    result: ComposeResult


@dataclass(frozen=True)
class SuiteResult:
    """A composed suite / partita: its ordered movements in one home key."""

    occasion: str       # "suite" | "partita"
    home_key: str
    movements: list[Movement]


def _movement_genres(occasion: str) -> list[str]:
    """The ordered movement genres for an assembly occasion (data-driven)."""
    assert _SUITES_PATH.exists(), f"suite movement data not found: {_SUITES_PATH}"
    with _SUITES_PATH.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and isinstance(data.get("suites"), dict), (
        f"{_SUITES_PATH.name} must be a mapping with a `suites:` mapping"
    )
    suites: dict = data["suites"]
    assert occasion in suites, (
        f"no movement sequence for assembly occasion {occasion!r}; known: "
        f"{sorted(suites)}. Add it to {_SUITES_PATH.name}."
    )
    movements: object = suites[occasion]
    assert isinstance(movements, list) and movements, (
        f"{_SUITES_PATH.name}: {occasion!r} must list at least one movement genre"
    )
    return [str(m) for m in movements]


def compose_suite(
    *,
    occasion: str,
    home_key: str,
    seed: int = 42,
    output_dir: Path | None = None,
    tempo_bpm: int | None = None,
    humanise_profile: str | None = HUMANISATION_DEFAULT_PROFILE,
    trace: bool = True,
) -> SuiteResult:
    """Compose every movement of *occasion* in the shared *home_key*. Each
    movement is a full compose() in its own subfolder (when output_dir is given),
    at a per-movement seed. Returns the ordered movements."""
    genres: list[str] = _movement_genres(occasion)
    movements: list[Movement] = []
    for i, genre in enumerate(genres):
        mvt_out: Path | None = (
            output_dir / f"{i + 1}_{genre}" if output_dir is not None else None
        )
        result: ComposeResult = compose(
            brief_dict={"genre": genre, "home_key": home_key, "seed": seed + i * _SEED_MOVEMENT_SALT},
            output_dir=mvt_out,
            tempo_bpm=tempo_bpm,
            trace=trace,
            humanise_profile=humanise_profile,
        )
        movements.append(Movement(index=i + 1, occasion=genre, result=result))
    return SuiteResult(occasion=occasion, home_key=home_key, movements=movements)
