"""Genre variants select complete settings without changing legacy replay."""

from pathlib import Path
import sys

import pytest
import yaml

from brief.brief_dump import brief_mapping
from brief.brief_genre_variants import describe_genre_variants, genre_variants, read_genre, select_genre_variant
from brief.brief_resolver import resolve
from driver_scoring import AFFECTS_DIR, GENRES_DIR

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose import _build_parser
from compose_brief_args import brief_dict_from_args


def _variants() -> list[tuple[str, str, str]]:
    choices: list[tuple[str, str, str]] = []
    for path in sorted(GENRES_DIR.glob("*.yaml")):
        data = read_genre(preset=path.stem, genres_dir=GENRES_DIR)
        if "variants" in data:
            choices.extend(
                (path.stem, name, preset)
                for name, preset in genre_variants(preset=path.stem, data=data).items()
            )
    assert choices
    return choices


@pytest.mark.parametrize("genre, name, preset", _variants())
def check_variant_resolves_and_replays(genre: str, name: str, preset: str) -> None:
    args = _build_parser().parse_args(["--genre", genre, "--variant", name])
    selected = resolve(GENRES_DIR, AFFECTS_DIR, brief_dict_from_args(args))
    assert selected.genre == preset
    if selected.variant is None:
        assert selected == resolve(GENRES_DIR, AFFECTS_DIR, {"genre": preset})
    else:
        assert selected.variant == name and selected.genre == genre
        assert selected.canon_spec is not None
        assert selected.voice_count == len(selected.canon_spec.voices)
    recorded = brief_mapping(selected)
    assert resolve(GENRES_DIR, AFFECTS_DIR, recorded) == selected
    if selected.canon is None and selected.canon_spec is not None:
        assert resolve(GENRES_DIR, AFFECTS_DIR, {**recorded, "canon": None}) == selected
    assert any(row.startswith(name + ":") for row in describe_genre_variants(
        preset=genre, genres_dir=GENRES_DIR))


def check_bad_variant_names_are_refused(tmp_path: Path) -> None:
    (tmp_path / "fixture.yaml").write_text(yaml.safe_dump({"occasion": "fixture"}), encoding="utf-8")
    with pytest.raises(AssertionError, match="unknown variant .* choose from standard"):
        resolve(tmp_path, AFFECTS_DIR, {"genre": "fixture", "variant": "../alternate"})


def check_variant_rejects_a_consort_with_the_wrong_part_count() -> None:
    for genre, name, _preset in _variants():
        if name == "standard":
            continue
        base = read_genre(preset=genre, genres_dir=GENRES_DIR)
        _, target, _ = select_genre_variant(
            preset=genre, data=base, requested=name, genres_dir=GENRES_DIR)
        if "voice_count" in base and "voice_count" in target and base["voice_count"] != target["voice_count"]:
            with pytest.raises(AssertionError):
                resolve(GENRES_DIR, AFFECTS_DIR, {"genre": genre, "variant": name, "consort": base["consort"]})
            return
    pytest.fail("expected a variant with a different fixed part count")


def check_standard_toccata_draws_and_replays_its_opening_idiom() -> None:
    brief = {"genre": "toccata", "home_key": "Dm"}
    resolved = [resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "seed": seed}) for seed in (1000, 1001)]
    assert {piece.idiom for piece in resolved} == {"call", "sweep"}
    for piece in resolved:
        assert resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "seed": piece.seed}) == piece
        assert resolve(GENRES_DIR, AFFECTS_DIR, brief_mapping(piece)) == piece
        named = resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "seed": piece.seed, "variant": "parallel_flourish"})
        assert named.idiom == "parallel_flourish"


def check_capriccio_seed_selects_a_body_process() -> None:
    brief = {"genre": "capriccio", "home_key": "C"}
    pieces = [resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "seed": seed}) for seed in range(1000, 1003)]
    assert {piece.idiom for piece in pieces} == {"chordal", "arioso", "fast_arioso"}
    for piece in pieces:
        assert resolve(GENRES_DIR, AFFECTS_DIR, brief_mapping(piece)) == piece
        pinned = resolve(GENRES_DIR, AFFECTS_DIR, {**brief, "seed": piece.seed, "idiom": "chordal"})
        assert pinned.idiom == "chordal"
