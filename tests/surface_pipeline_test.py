"""End-to-end wiring: a genre YAML `surface:` block -> resolve() -> brief.surface (surface_algebra.md S7.3).

The isolation tests hardcode SurfaceRecipe strings and skip resolve(), so YAML primitive-name drift
(a siciliano.yaml family key that no longer matches a family table, or resolve() ceasing to populate
brief.surface) would fail only at render_surface on the live genre while every other test stayed green.
This closes that seam: it drives the SHIPPED data/genres/siciliano.yaml through the real brief resolver
and asserts the recipe it yields, and asserts a genre WITHOUT a surface block resolves to None (the
strangler-fig default).
"""
from pathlib import Path

from brief.brief_resolver import resolve
from common.domain import SurfaceRecipe

_ROOT = Path(__file__).resolve().parents[1]
_GENRES = _ROOT / "data" / "genres"
_AFFECTS = _ROOT / "data" / "rhetoric" / "affects"


def check_siciliano_yaml_resolves_to_its_surface_recipe() -> None:
    brief = resolve(
        genres_dir=_GENRES, affects_dir=_AFFECTS,
        brief={"genre": "siciliano", "home_key": "Am", "seed": 1000},
    )
    assert isinstance(brief.surface, SurfaceRecipe)
    assert brief.surface.register == "keyboard_4voice"
    assert brief.surface.rhythm == "dotted_compound"
    assert brief.surface.deployment == "voice_led_cantabile"
    assert brief.surface.accompaniment == "pulsing_triad"
    assert brief.surface.voicing == "voice_led_veto"
    assert tuple(brief.metre) == (6, 8), "the siciliano is a 6/8 gait"


def check_a_genre_without_a_surface_block_resolves_to_none() -> None:
    brief = resolve(
        genres_dir=_GENRES, affects_dir=_AFFECTS,
        brief={"genre": "arioso", "home_key": "Am", "seed": 1000},
    )
    assert brief.surface is None, "the arioso keeps its bespoke render_body (no surface block)"
