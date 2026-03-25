"""Tests for key_journey_resolver, plus mandatory infrastructure tests (L018, M006)."""
from pathlib import Path

import pytest

from src.planner.key_journey_resolver import resolve_journey, truncate_journey


# ---------------------------------------------------------------------------
# Infrastructure tests (mandatory: first test file carries these per todo.md)
# ---------------------------------------------------------------------------

def check_init_empty() -> None:
    """src/__init__.py must be empty (L018)."""
    init_path = Path(__file__).parent.parent / "src" / "__init__.py"
    content = init_path.read_text(encoding="utf-8").strip()
    assert content == "", f"src/__init__.py must be empty, found: {content!r}"


def check_filenames_unique() -> None:
    """No two .py files under src/ may share the same basename (M006)."""
    src_root = Path(__file__).parent.parent / "src"
    names = [p.name for p in src_root.rglob("*.py") if p.name != "__init__.py"]
    assert len(names) == len(set(names)), (
        "Duplicate filenames: "
        + str([n for n in names if names.count(n) > 1])
    )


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
