"""Tests for key_journey_resolver, plus mandatory infrastructure tests (L018, M006)."""

import pytest

from src.planner.key_journey_resolver import resolve_journey, truncate_journey


# ---------------------------------------------------------------------------
# Infrastructure tests (mandatory: first test file carries these per todo.md)
# ---------------------------------------------------------------------------

def test_init_empty() -> None:
    import src
    assert not [name for name in dir(src) if not name.startswith("_")]


def test_filenames_unique() -> None:
    from pathlib import Path
    names = [p.name for p in Path("src").rglob("*.py")]
    assert len(names) == len(set(names))


# ---------------------------------------------------------------------------
# resolve_journey tests
# ---------------------------------------------------------------------------

def test_resolve_major_canonical() -> None:
    result = resolve_journey(home_key="C", journey=["I", "V", "vi", "ii", "I"])
    assert result == ["C", "G", "Am", "Dm", "C"]


def test_resolve_minor_canonical() -> None:
    result = resolve_journey(home_key="Am", journey=["i", "III", "v", "iv", "i"])
    assert result == ["Am", "C", "Em", "Dm", "Am"]


def test_resolve_sharp_home() -> None:
    result = resolve_journey(home_key="G", journey=["I", "V", "vi"])
    assert result == ["G", "D", "Em"]


def test_resolve_flat_home() -> None:
    result = resolve_journey(home_key="Bb", journey=["I", "IV", "V"])
    assert result == ["Bb", "Eb", "F"]


def test_resolve_minor_home_sharp() -> None:
    result = resolve_journey(home_key="Em", journey=["i", "III", "v"])
    assert result == ["Em", "G", "Bm"]


def test_resolve_unknown_label() -> None:
    with pytest.raises(ValueError):
        resolve_journey(home_key="C", journey=["I", "X"])


def test_resolve_invalid_home_key() -> None:
    with pytest.raises(ValueError):
        resolve_journey(home_key="H", journey=["I"])


# ---------------------------------------------------------------------------
# truncate_journey tests
# ---------------------------------------------------------------------------

def test_truncate_short() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="short")
    assert result == ["I", "V", "vi"]


def test_truncate_medium() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="medium")
    assert result == ["I", "V", "vi", "ii"]


def test_truncate_extended() -> None:
    result = truncate_journey(journey=["I", "V", "vi", "ii", "I"], scope="extended")
    assert result == ["I", "V", "vi", "ii", "I"]


def test_truncate_short_journey() -> None:
    result = truncate_journey(journey=["I", "V"], scope="medium")
    assert result == ["I", "V"]


def test_truncate_bad_scope() -> None:
    with pytest.raises(ValueError):
        truncate_journey(journey=["I", "V"], scope="huge")
