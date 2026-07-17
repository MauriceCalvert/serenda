"""Load a SurfaceRecipe from a genre YAML `surface:` block (surface_algebra.md S2, A003).

A new sub-genre declares its surface as a `surface:` mapping in its genre YAML (rules are data, A003);
this loader turns that mapping into a validated `SurfaceRecipe`. Defensive by contract (CLAUDE.md:
external YAML is assumed faulty) -- a non-mapping, a missing family key, or a non-string value throws
with a message that makes the fix obvious, never a silent default (obvious defaults are good, doubt
throws). The primitive names are bound at dispatch (render_surface `_select`), not here (A009).
"""
from __future__ import annotations

from surface.surface_types import SurfaceRecipe

_FAMILIES: tuple[str, ...] = ("register", "rhythm", "deployment", "accompaniment", "voicing")


def surface_recipe_from_block(block) -> "SurfaceRecipe | None":
    """Parse a genre YAML `surface:` block into a SurfaceRecipe; None passes through (a genre without a
    surface block keeps its bespoke render_body -- the strangler-fig default, S7.3)."""
    if block is None:
        return None
    assert isinstance(block, dict), (
        f"a genre `surface:` block must be a mapping of the five families {list(_FAMILIES)}; got "
        f"{type(block).__name__} {block!r} -- fix the genre YAML"
    )
    missing: list[str] = [f for f in _FAMILIES if f not in block]
    assert not missing, (
        f"genre `surface:` block is missing {missing}; a surface declaration picks one primitive from "
        f"each of {list(_FAMILIES)} (surface_algebra.md S4)"
    )
    for family in _FAMILIES:
        assert isinstance(block[family], str) and block[family], (
            f"genre `surface:` {family} must be a non-empty string (a family key); got {block[family]!r}"
        )
    return SurfaceRecipe(
        register=block["register"], rhythm=block["rhythm"], deployment=block["deployment"],
        accompaniment=block["accompaniment"], voicing=block["voicing"],
    )
