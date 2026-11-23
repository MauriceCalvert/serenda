"""Seeded automatic variant selection for Composer briefs."""

from pathlib import Path
from random import Random

from brief.brief_genre_variants import genre_variants, read_genre

_VARIANT_SALT = 0x5631


def variant_names(genre: str, genres_dir: Path) -> tuple[str, ...]:
    return tuple(genre_variants(preset=genre, data=read_genre(preset=genre, genres_dir=genres_dir)))


def seeded_variant(*, genre: str, genres_dir: Path, seed: int) -> str:
    names = variant_names(genre, genres_dir)
    return Random(seed + _VARIANT_SALT).choice(sorted(names))
