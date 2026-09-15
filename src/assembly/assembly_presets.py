"""The assembly movement gate: a suite composes only when every movement names a live genre preset.

Every shipped suite names dance presets culled at ca21c0b0, so all three are PARKED (operator ruling
2026-09-15, finding #0375). `suite_composer.compose_suite` calls this before composing any movement,
so a parked suite refuses with its missing presets named instead of composing half a suite and dying
in the brief resolver. A movement name becomes a path component, so a separator or a dot component
is refused outright rather than resolved.
"""
from pathlib import Path

_PATH_SEPARATORS: frozenset[str] = frozenset({"/", "\\"})
_DOT_COMPONENTS: frozenset[str] = frozenset({".", ".."})


def assert_movements_composable(*, genres: tuple[str, ...], occasion: str, genres_dir: Path) -> None:
    """Refuse an assembly naming a movement genre that is not a bare, existing preset stem."""
    for genre in genres:
        assert genre and genre not in _DOT_COMPONENTS and not set(genre) & _PATH_SEPARATORS, (
            f"assembly occasion {occasion!r}: movement genre {genre!r} is not a bare preset name; "
            f"a genre is one file stem in {genres_dir.name}/")
    missing: list[str] = [g for g in genres if not (genres_dir / f"{g}.yaml").is_file()]
    assert not missing, (
        f"assembly occasion {occasion!r} is PARKED: its movements name genre preset(s) {missing} "
        f"that do not exist in {genres_dir}. The shipped suites were parked by operator ruling "
        f"2026-09-15 (finding #0375) because their dances were culled at ca21c0b0; rebuild the "
        f"movement list on live presets to un-park it.")
