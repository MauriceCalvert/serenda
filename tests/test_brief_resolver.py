import logging
import random
from fractions import Fraction
from pathlib import Path

import pytest

from src.brief_resolver import resolve, STRETTO_SEQUENCE_WARNING
from src.domain import ResolvedBrief


@pytest.fixture
def dirs():
    root = Path(__file__).parent.parent
    return {
        "genres_dir": root / "data" / "genres",
        "affects_dir": root / "data" / "rhetoric" / "affects",
    }


def test_resolve_minimal_major(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert isinstance(result, ResolvedBrief)
    assert result.genre == "invention"
    assert result.mode == "major"


def test_resolve_minimal_minor(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "fugue_3", "affect": "Klage"},
    )
    assert result.mode == "minor"


def test_resolve_brief_overrides_genre(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "harmonic_rhythm": "beat"},
    )
    assert result.harmonic_rhythm == "beat"


def test_resolve_affect_override(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "affect": "Klage"},
    )
    assert result.mode == "minor"


def test_resolve_home_key_in_brief(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "home_key": "G"},
    )
    assert result.home_key == "G"


def test_resolve_seed_determinism(dirs):
    result1 = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": 42},
    )
    result2 = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": 42},
    )
    assert result1 == result2


def test_resolve_seed_variation(dirs):
    # Freude key_set is [C, G, D, A, F] (5 elements).
    # Use random.Random to predict which key each seed selects.
    key_set = ["C", "G", "D", "A", "F"]
    seed_a = 0
    seed_b = 4
    key_a = random.Random(seed_a).choice(key_set)
    key_b = random.Random(seed_b).choice(key_set)
    result_a = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": seed_a},
    )
    result_b = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "seed": seed_b},
    )
    assert result_a.home_key == key_a
    assert result_b.home_key == key_b
    assert key_a != key_b


def test_resolve_subject_modulates_builds_answer_path(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "subject_modulates": True, "home_key": "C"},
    )
    assert result.answer_key_path is not None
    assert len(result.answer_key_path) == len(result.subject_key_path)


def test_resolve_no_modulation_answer_path_none(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.answer_key_path is None


def test_resolve_stretto_offset_equals_kopfmotiv_length(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention"},
    )
    assert result.stretto_offset == result.kopfmotiv_length


def test_resolve_unknown_genre(dirs):
    with pytest.raises(FileNotFoundError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "nonexistent"},
        )


def test_resolve_unknown_affect(dirs):
    with pytest.raises(FileNotFoundError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "affect": "Unknown"},
        )


def test_resolve_missing_genre_key(dirs):
    with pytest.raises(ValueError, match="brief must contain genre"):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={},
        )


def test_resolve_bad_harmonic_rhythm(dirs):
    with pytest.raises(ValueError):
        resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "invention", "harmonic_rhythm": "triplet"},
        )


def test_resolve_scope_truncates_journey(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "scope": "short", "home_key": "C"},
    )
    assert len(result.subject_key_path) == 3


def test_resolve_explicit_key_journey_overrides_scope(dirs):
    result = resolve(
        genres_dir=dirs["genres_dir"],
        affects_dir=dirs["affects_dir"],
        brief={"genre": "invention", "key_journey": ["I", "V"], "home_key": "C"},
    )
    assert len(result.subject_key_path) == 2


def test_resolve_l021_warning_stretto_sequence(dirs, caplog):
    with caplog.at_level(logging.WARNING, logger="src.brief_resolver"):
        result = resolve(
            genres_dir=dirs["genres_dir"],
            affects_dir=dirs["affects_dir"],
            brief={"genre": "fugue_3", "archetype": "sequence"},
        )
    assert result is not None
    assert STRETTO_SEQUENCE_WARNING in caplog.text


def test_resolve_instrument_profile_requires_rest_no_breath_unit(dirs, tmp_path):
    genre_yaml = tmp_path / "wind.genre.yaml"
    genre_yaml.write_text(
        "name: wind\n"
        "composition_model: imitative\n"
        "default_affect: Freude\n"
        "metre: [4, 4]\n"
        "voice_count: 2\n"
        "subject_length_bars: [2, 4]\n"
        "inversion_distances: [7]\n"
        "stretto: optional\n"
        "opening_degree: 1\n"
        "harmonic_rhythm: bar\n"
        "scope: medium\n"
        "codetta: optional\n"
        "subject_modulates: false\n"
        "opening_octave: 5\n"
        "key_journey_major: [I, V, vi, ii, I]\n"
        "key_journey_minor: [i, III, v, iv, i]\n"
        "archetype_bias: [scalar]\n"
        "kopfmotiv_length: '1/2'\n"
        "instrument_profile:\n"
        "  name: wind\n"
        "  max_leap: 9\n"
        "  requires_rest: true\n",
        encoding="ascii",
    )
    with pytest.raises(ValueError):
        resolve(
            genres_dir=tmp_path,
            affects_dir=dirs["affects_dir"],
            brief={"genre": "wind"},
        )
