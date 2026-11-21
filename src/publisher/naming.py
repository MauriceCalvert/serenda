"""Publish-folder naming: the monotonic index, the ``001_Prelude_D_Major``
stem, and the Roman-month publication date.

Pure string/formatting logic (no IO except scanning the publish dir for the
next free index)."""

import re
from datetime import date
from pathlib import Path

# Roman numerals for the twelve months (I = January .. XII = December), the
# baroque date convention the operator asked for ("16 VII 2026").
_ROMAN_MONTHS: tuple[str, ...] = (
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII",
)
_CONSORT_LABELS = {"organ_toccata": "Organ"}
_INDEX_PAD: int = 3
_LEADING_INDEX: re.Pattern[str] = re.compile(r"^(\d+)_")


def next_index(publish_dir: Path) -> int:
    """The next free 1-based ordinal: one past the highest ``NNN_`` folder that
    already exists (1 when the publish dir is empty or absent)."""
    if not publish_dir.exists():
        return 1
    used: list[int] = [
        int(m.group(1))
        for child in publish_dir.iterdir()
        if child.is_dir() and (m := _LEADING_INDEX.match(child.name))
    ]
    return max(used, default=0) + 1


def _key_root(home_key: str, mode: str) -> str:
    """The display root letter(s): the key string minus the minor 'm' suffix
    ('Am' -> 'A', 'F#m' -> 'F#', 'D' -> 'D'). Sharps are the house notation."""
    if mode == "minor" and home_key.endswith("m"):
        return home_key[:-1]
    return home_key


def piece_stem(
    *, index: int, genre: str, home_key: str, mode: str,
    consort: str | None = None, title: str | None = None,
) -> str:
    """The folder-and-artifact stem, e.g. ``001_Prelude_D_Major``. When the piece
    names an consort it is appended -- ``005_Minuet_D_Major_Florence`` -- so two
    renders of the SAME piece through different consorts get distinct bundles. An
    explicit `title` (genre YAML) supersedes the genre string AND the consort
    suffix -- ``009_Goldberg_Aria_G_Major`` -- the operator's human name for a
    genre whose registry key is not the piece's title."""
    name: str = title if title else genre.capitalize()
    stem: str = (
        f"{index:0{_INDEX_PAD}d}_{name}_"
        f"{_key_root(home_key, mode)}_{mode.capitalize()}"
    )
    if title:
        return stem
    if not consort:
        return stem
    display = _CONSORT_LABELS.get(consort, consort.capitalize())
    return f"{stem}_{display}"


def piece_title(*, genre: str, home_key: str, mode: str,
                title: str | None = None) -> str:
    """The human title for metadata, e.g. ``Prelude in C Major`` /
    ``Chaconne in A Minor``. An explicit `title` (underscores read as spaces)
    supersedes the genre string: ``Goldberg Aria in G Major``."""
    name: str = title.replace("_", " ") if title else genre.capitalize()
    return f"{name} in {_key_root(home_key, mode)} {mode.capitalize()}"


def roman_date(when: date) -> str:
    """A date as day + Roman-numeral month + year, e.g. ``16 VII 2026``."""
    assert 1 <= when.month <= len(_ROMAN_MONTHS), f"bad month {when.month}"
    return f"{when.day} {_ROMAN_MONTHS[when.month - 1]} {when.year}"
