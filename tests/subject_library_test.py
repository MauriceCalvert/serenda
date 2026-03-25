import pytest
from fractions import Fraction
from pathlib import Path

from src.common.domain import SubjectPair, CellStretchMap, EntryValidityMap
from src.subject_generator.subject_library import (
    consonance_set,
    inversion_check,
    validate_pair,
    SubjectLibrary,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_valid_pair(**overrides) -> SubjectPair:
    """Build a minimal valid SubjectPair with optional overrides."""
    defaults = dict(
        subject_degrees=[1, 3, 5, 3],
        subject_durations=[Fraction(1, 4)] * 4,
        cs_degrees=[5, 3, 1, 5],
        cs_durations=[Fraction(1, 4)] * 4,
        bar_length=Fraction(1, 1),
        inversion_interval=7,
        skeleton=[(Fraction(0), 2), (Fraction(1, 2), 5)],
        harmonic_annotation=["I"],
        tonal_answer_mutations=[],
        answer_type="tonal",
        stretto_offsets=[(Fraction(1, 4), 0.7)],
        cs2_degrees=None,
        cs2_durations=None,
        cs2_inversion_interval=None,
        cs2_skeleton=None,
    )
    defaults.update(overrides)
    return SubjectPair(**defaults)


@pytest.fixture
def valid_pair() -> SubjectPair:
    return _make_valid_pair()


@pytest.fixture
def subject09_pair() -> SubjectPair:
    """Load subject09 from YAML."""
    from src.subject_generator.subject_library import _load_subject_pair_from_yaml
    path = Path("data/subjects/subject09.yaml")
    return _load_subject_pair_from_yaml(path=path)


# ---------------------------------------------------------------------------
# consonance_set
# ---------------------------------------------------------------------------

def check_consonance_set_octave() -> None:
    assert consonance_set(inversion_interval=7) == frozenset({0, 2, 4, 5})


def check_consonance_set_tenth() -> None:
    assert consonance_set(inversion_interval=9) == frozenset({0, 2, 4, 5})


def check_consonance_set_twelfth() -> None:
    assert consonance_set(inversion_interval=11) == frozenset({0, 2, 4})


def check_consonance_set_bad_interval() -> None:
    with pytest.raises(AssertionError):
        consonance_set(inversion_interval=8)


# ---------------------------------------------------------------------------
# inversion_check
# ---------------------------------------------------------------------------

def check_inversion_check_valid_third() -> None:
    # vertical 2 = third; flipped = (7-2)%7 = 5 = sixth; both in {0,2,4,5}
    assert inversion_check(vertical=2, inversion_distance=7) is True


def check_inversion_check_invalid_fourth() -> None:
    # vertical 3 = fourth; 3 not in {0,2,4,5}
    assert inversion_check(vertical=3, inversion_distance=7) is False


# ---------------------------------------------------------------------------
# validate_pair
# ---------------------------------------------------------------------------

def check_validate_pair_good(valid_pair: SubjectPair) -> None:
    validate_pair(pair=valid_pair)


def check_validate_pair_bad_inversion_interval() -> None:
    pair = _make_valid_pair(inversion_interval=8)
    with pytest.raises(ValueError, match="inversion_interval"):
        validate_pair(pair=pair)


def check_validate_pair_mismatched_lengths() -> None:
    pair = _make_valid_pair(
        subject_degrees=[1, 3, 5],
        subject_durations=[Fraction(1, 4)] * 4,
    )
    with pytest.raises(ValueError, match="subject_degrees length"):
        validate_pair(pair=pair)


def check_validate_pair_degree_out_of_range() -> None:
    pair = _make_valid_pair(subject_degrees=[0, 3, 5, 3])
    with pytest.raises(ValueError, match="out of range"):
        validate_pair(pair=pair)


def check_validate_pair_degree_eight() -> None:
    pair = _make_valid_pair(subject_degrees=[8, 3, 5, 3])
    with pytest.raises(ValueError, match="out of range"):
        validate_pair(pair=pair)


def check_validate_pair_skeleton_fourth() -> None:
    pair = _make_valid_pair(
        skeleton=[(Fraction(0), 3), (Fraction(1, 2), 2)],
    )
    with pytest.raises(ValueError, match="skeleton"):
        validate_pair(pair=pair)


def check_validate_pair_inversion_breaks_consonance() -> None:
    # vertical 5 is a sixth; inverted = (7-5)%7 = 2 (third) -> both in set for 7.
    # vertical 1 is a second; 1 not in {0,2,4,5} -> should fail.
    pair = _make_valid_pair(
        skeleton=[(Fraction(0), 1), (Fraction(1, 2), 2)],
    )
    with pytest.raises(ValueError, match="skeleton"):
        validate_pair(pair=pair)


def check_validate_pair_stretto_quality_out_of_range() -> None:
    pair = _make_valid_pair(
        stretto_offsets=[(Fraction(1, 4), 1.5)],
    )
    with pytest.raises(ValueError, match="quality"):
        validate_pair(pair=pair)


def check_validate_pair_stretto_offset_zero() -> None:
    pair = _make_valid_pair(
        stretto_offsets=[(Fraction(0), 0.7)],
    )
    with pytest.raises(ValueError, match="offset.*must be > 0"):
        validate_pair(pair=pair)


def check_validate_pair_cs2_partial_none() -> None:
    pair = _make_valid_pair(
        cs2_degrees=[1, 3, 5, 3],
        cs2_durations=None,
        cs2_inversion_interval=None,
        cs2_skeleton=None,
    )
    with pytest.raises(ValueError, match="cs2 fields"):
        validate_pair(pair=pair)


def check_validate_pair_cs2_all_none() -> None:
    pair = _make_valid_pair()
    validate_pair(pair=pair)


def check_validate_pair_cs2_full() -> None:
    pair = _make_valid_pair(
        cs2_degrees=[5, 3, 1, 5],
        cs2_durations=[Fraction(1, 4)] * 4,
        cs2_inversion_interval=9,
        cs2_skeleton=[(Fraction(0), 4), (Fraction(1, 2), 2)],
    )
    validate_pair(pair=pair)


# ---------------------------------------------------------------------------
# SubjectLibrary
# ---------------------------------------------------------------------------

def check_library_load_and_get() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    names = lib.all_names()
    assert len(names) > 0
    assert "subject09" in names
    pair = lib.get(name="subject09")
    assert isinstance(pair, SubjectPair)


def check_library_get_unknown() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    with pytest.raises(KeyError):
        lib.get(name="nonexistent")


def check_library_get_validity() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    v1 = lib.get_validity(name="subject09")
    assert isinstance(v1, EntryValidityMap)
    v2 = lib.get_validity(name="subject09")
    assert v1 is v2


def check_library_get_validity_unknown() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    with pytest.raises(KeyError):
        lib.get_validity(name="nonexistent")


def check_library_get_cell_stretch_map() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    csm = lib.get_cell_stretch_map(name="subject09")
    assert isinstance(csm, CellStretchMap)


def check_library_get_cell_stretch_map_unknown() -> None:
    lib = SubjectLibrary.load(path=Path("data/subjects"))
    with pytest.raises(KeyError):
        lib.get_cell_stretch_map(name="nonexistent")
