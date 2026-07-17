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


def check_siciliano_yaml_resolves_to_its_2voice_surface_recipe() -> None:
    brief = resolve(
        genres_dir=_GENRES, affects_dir=_AFFECTS,
        brief={"genre": "siciliano", "home_key": "Gm", "seed": 1000},
    )
    assert isinstance(brief.surface, SurfaceRecipe)
    assert brief.surface.register == "two_voice", "the siciliano is STRICTLY 2-voice (operator 2026-07-17)"
    assert brief.surface.rhythm == "dotted_compound"
    assert brief.surface.deployment == "voice_led_cantabile"
    assert brief.surface.accompaniment == "bass_line", "a single bass line, not a chordal triad"
    assert brief.surface.voicing == "voice_led_veto"
    assert tuple(brief.metre) == (6, 8), "the siciliano is a 6/8 gait"
    assert brief.voice_count == 2, "strictly 2-voice"


def check_arioso_yaml_resolves_to_its_2voice_surface_recipe() -> None:
    # The arioso now carries a surface block too (formerly it used the bespoke render_arioso): the same
    # cantabile melody, but a single bass line in the strict 2-voice register.
    brief = resolve(
        genres_dir=_GENRES, affects_dir=_AFFECTS,
        brief={"genre": "arioso", "home_key": "Am", "seed": 1000},
    )
    assert isinstance(brief.surface, SurfaceRecipe)
    assert brief.surface.register == "two_voice"
    assert brief.surface.rhythm == "cantabile"
    assert brief.surface.accompaniment == "bass_line"
    assert brief.voice_count == 2


def check_a_genre_without_a_surface_block_resolves_to_none() -> None:
    # The minuet is a 2-voice periodic GAIT (render_melody_core), not a surface recipe -- no surface block.
    brief = resolve(
        genres_dir=_GENRES, affects_dir=_AFFECTS,
        brief={"genre": "minuet", "home_key": "G", "seed": 1000},
    )
    assert brief.surface is None, "the minuet is a periodic gait, not a surface recipe (no surface block)"
