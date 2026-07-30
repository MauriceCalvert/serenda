"""Falsifiable checks for the catalogue home key (E007, operator ruling 2026-07-22).

The point of these is REFUSAL. A guessed tonic mislabels every degree in a movement, so
each way the catalogue fails to state one clean major/minor key must yield None rather
than a default. Measured on the built corpus: 1019/1226 movements parse, 200 have no
catalogue key, 7 are ambiguous.

Accidentals are written here as code points (L019, CLAUDE.md): the catalogue stores the
engraved glyph, but this file stays ASCII.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.decorate_key import parse_key

_SHARP = "\u266f"
_FLAT = "\u266d"


@pytest.mark.parametrize("text, want", [
    ("C major", (0, "major")),
    ("A minor", (9, "minor")),
    (f"E{_FLAT} major", (3, "major")),
    (f"C{_SHARP} minor", (1, "minor")),
    (f"B{_FLAT} minor", (10, "minor")),
    (f"F{_SHARP} major", (6, "major")),
    ("  C major  ", (0, "major")),          # the catalogue is external data; trim it
])
def check_catalogue_keys_parse(text: str, want: tuple[int, str]) -> None:
    """Both spellings of each black key occur in the catalogue, so both must resolve."""
    assert parse_key(text) == want


@pytest.mark.parametrize("text", [
    None,                                   # 200 movements carry no catalogue key
    "",
    "E major / C major",                    # 7 are ambiguous between two keys
    f"E{_FLAT} minor / D{_SHARP} minor",    # ... including enharmonic pairs
    "G Mixolydian",                         # modal: the degree maps cover major/minor only
    f"B{_FLAT} Dorian",
    "H major",                              # not a note name in this notation
    "C",                                    # a mode is required, not assumed major
    "major",
])
def check_unstateable_keys_are_refused(text: str | None) -> None:
    """REJECT every way the catalogue does not state one clean major/minor key.

    Refusing is the whole design: `decorate_line` then withholds degree and inflection,
    where defaulting to C major would silently mislabel the entire movement.
    """
    assert parse_key(text) is None, f"{text!r} was coerced into a key"


def check_a_modal_key_is_not_coerced_to_minor() -> None:
    """Dorian is not minor and Mixolydian is not major, however tempting the mapping.
    Deciding what a modal piece's degrees are is an interpretation -- Tier 2's job."""
    assert parse_key("D Dorian") is None
    assert parse_key("G Mixolydian") is None
