"""Public genre names retain their existing musical settings."""

from dataclasses import replace

import pytest

from brief.brief_genre_names import public_genre_name
from brief.brief_resolver import resolve
from brief.brief_scoring_compatibility import IncompatibleScoring, assert_scoring_compatible
from composition_model.sectional_arrangement import native_sectional_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR, scoring_from_formation
from mix.consort_loader import load_consort_binding


@pytest.mark.parametrize("previous,public", (
    ("capriccio", "fantasia"), ("violin_prelude", "sonata_solo"),
    ("cello_prelude", "suite_solo"),
))
def check_new_name_preserves_the_musical_brief(previous: str, public: str) -> None:
    assert public_genre_name(previous) == public
    settings = {"seed": 1002, "home_key": "Dm"}
    assert resolve(GENRES_DIR, AFFECTS_DIR, {**settings, "genre": previous}) == resolve(
        GENRES_DIR, AFFECTS_DIR, {**settings, "genre": public})


def check_original_fantasia_scoring_keeps_its_four_part_path() -> None:
    brief = resolve(GENRES_DIR, AFFECTS_DIR, {"genre": "fantasia", "seed": 1002, "home_key": "Dm"})
    assert brief.voice_count == 4
    assert native_sectional_scoring(scoring_from_formation(load_consort_binding(
        brief.consort, voice_count=brief.voice_count, layout=brief.consort_layout)))


def check_solo_sonata_refuses_harp() -> None:
    brief = resolve(GENRES_DIR, AFFECTS_DIR, {"genre": "sonata_solo", "seed": 1002, "home_key": "G"})
    violin = load_consort_binding("violin", voice_count=1)
    solo_harp = replace(violin, rows=(replace(violin.rows[0], instrument="harp"),))
    with pytest.raises(IncompatibleScoring, match="other than keyboard or harp"):
        assert_scoring_compatible(brief=brief, binding=solo_harp)
