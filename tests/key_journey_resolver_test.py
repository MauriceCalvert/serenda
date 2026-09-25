"""Tests for key_journey_resolver."""
import pytest

from planner.key_journey_resolver import resolve_journey, truncate_journey


# Infrastructure tests (L018 src/__init__ empty, M006 basename uniqueness) live
# once in workflow/tools/lawcheck/lawcheck_test.py, beside the checkers they call.


# ---------------------------------------------------------------------------
# resolve_journey tests
# ---------------------------------------------------------------------------

def check_resolve_major_canonical() -> None:
    result = resolve_journey(home_key="C", journey=["I", "V", "vi", "ii", "I"])
    assert result == ["C", "G", "Am", "Dm", "C"]


def check_resolve_minor_canonical() -> None:
    result = resolve_journey(home_key="Am", journey=["i", "III", "v", "iv", "i"])
    assert result == ["Am", "C", "Em", "Dm", "Am"]


def check_resolve_sharp_home() -> None:
    result = resolve_journey(home_key="G", journey=["I", "V", "vi"])
    assert result == ["G", "D", "Em"]


def check_resolve_flat_home() -> None:
    result = resolve_journey(home_key="Bb", journey=["I", "IV", "V"])
    assert result == ["Bb", "Eb", "F"]


def check_resolve_minor_home_sharp() -> None:
    result = resolve_journey(home_key="Em", journey=["i", "III", "v"])
    assert result == ["Em", "G", "Bm"]


def check_resolve_flat_submediant() -> None:
    """`bVI` is the major key a minor sixth above the home tonic (the cello prelude's third middle key in minor):
    F minor to D-flat, F-sharp minor to D, E minor to C, each home spelling its own way."""
    assert resolve_journey(home_key="Fm", journey=["bVI"]) == ["Db"]
    assert resolve_journey(home_key="F#m", journey=["bVI"]) == ["D"]
    assert resolve_journey(home_key="Em", journey=["bVI"]) == ["C"]


def check_the_table_s_twelve_labels_resolve_by_their_offsets() -> None:
    """The labels `bVI` joined keep their keys: from C (a sharp home) and from F minor (a flat one), each label is its
    offset's tonic in its mode -- `VI` the MAJOR key +9, not the flat submediant."""
    labels = ["I", "ii", "iii", "IV", "V", "vi", "VII", "i", "III", "iv", "v", "VI"]
    assert resolve_journey(home_key="C", journey=labels) == [
        "C", "Dm", "Em", "F", "G", "Am", "A#", "Cm", "D#", "Fm", "Gm", "A"]
    assert resolve_journey(home_key="Fm", journey=labels) == [
        "F", "Gm", "Am", "Bb", "C", "Dm", "Eb", "Fm", "Ab", "Bbm", "Cm", "D"]


def check_resolve_unknown_label() -> None:
    with pytest.raises(ValueError):
        resolve_journey(home_key="C", journey=["I", "X"])


def check_resolve_invalid_home_key() -> None:
    with pytest.raises(ValueError):
        resolve_journey(home_key="H", journey=["I"])


# ---------------------------------------------------------------------------
# truncate_journey tests
# ---------------------------------------------------------------------------

def check_truncate_short() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="short")
    assert result == ["I", "V", "vi"]


def check_truncate_medium() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="medium")
    assert result == ["I", "V", "vi", "ii"]


def check_truncate_extended() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="extended")
    assert result == ["I", "V", "vi", "ii", "I"]


def check_truncate_short_journey() -> None:
    result = truncate_journey(journey=["I", "V"], scope="medium")
    assert result == ["I", "V"]


def check_truncate_bad_scope() -> None:
    with pytest.raises(ValueError):
        truncate_journey(journey=["I", "V"], scope="huge")
