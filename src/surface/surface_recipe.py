"""Load a SurfaceRecipe from a genre YAML `surface:` block (surface_algebra.md S2, A003).

A new sub-genre declares its surface as a `surface:` mapping in its genre YAML (rules are data, A003);
this loader turns that mapping into a validated `SurfaceRecipe`. Defensive by contract (CLAUDE.md:
external YAML is assumed faulty) -- a non-mapping, an undeclared key, a missing family key, or a
non-string value throws with a message that makes the fix obvious, never a silent default (obvious
defaults are good, doubt throws). The primitive names are bound at dispatch (render_surface `_select`),
not here (A009).
"""
from __future__ import annotations

from dataclasses import fields

from surface.surface_types import SurfaceRecipe

# The six families, and the block's CLOSED key set (#0397): read off the SurfaceRecipe this loader
# builds, so the legal keys cannot drift from the type.
_FAMILIES: tuple[str, ...] = tuple(field.name for field in fields(SurfaceRecipe))


def surface_recipe_from_block(*, block: object, source: str) -> "SurfaceRecipe | None":
    """Parse a genre YAML `surface:` block into a SurfaceRecipe; None passes through (a genre without a
    surface block keeps its bespoke render_body -- the strangler-fig default, S7.3). `source` names the
    genre file (and its brief) for the undeclared-key refusal."""
    if block is None:
        return None
    assert isinstance(block, dict), (
        f"a genre `surface:` block must be a mapping of the six families {list(_FAMILIES)}; got "
        f"{type(block).__name__} {block!r} -- fix the genre YAML"
    )
    undeclared: list[str] = sorted(str(k) for k in set(block) - set(_FAMILIES))
    assert not undeclared, (
        f"{source}: the `surface:` block sets undeclared key(s) {undeclared} -- a misspelling, or a family "
        f"the surface algebra does not have. The keys it may carry: the six families {list(_FAMILIES)} "
        f"(surface_algebra.md S4); fix the genre YAML"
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
        accompaniment=block["accompaniment"], voicing=block["voicing"], grip=block["grip"],
    )
