"""Falsifiable tests for compose.py's brief-source builder and key validation.

The inline flags path (--genre / --home-key) and the positional YAML path must
each build the right brief_dict, and every ambiguous or malformed source must be
REJECTED: both sources at once, neither source, a missing file, a YAML that is not
a mapping, and a --home-key that is not a note. --home-key accepts sharp AND flat
spellings (C, Eb, F#) with an optional trailing 'm' for minor. Each rejection
ships its own fixture, so a builder that stopped validating could not pass
silently.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

import tools.compose as cc


def _args(**kw: object) -> SimpleNamespace:
    """An argparse-shaped namespace with the fields _brief_dict_from_args reads,
    all defaulting to the parser's own defaults (None)."""
    base: dict = {
        "brief": None, "genre": None, "home_key": None,
        "occasion": None, "form": None, "idiom": None,
    }
    base.update(kw)
    return SimpleNamespace(**base)


# --------------------------------------------------------------------------- #
# Inline (--genre) path
# --------------------------------------------------------------------------- #
def check_inline_genre_only() -> None:
    assert cc._brief_dict_from_args(_args(genre="fortspinnung")) == {
        "genre": "fortspinnung",
    }


def check_inline_genre_and_home() -> None:
    assert cc._brief_dict_from_args(
        _args(genre="fortspinnung", home_key="C"),
    ) == {"genre": "fortspinnung", "home_key": "C"}


def check_inline_omits_home_when_none() -> None:
    # home_key absent (not home_key=None) so the resolver seed-draws it.
    assert "home_key" not in cc._brief_dict_from_args(_args(genre="minuet"))


# --------------------------------------------------------------------------- #
# Inline vector flags (--occasion / --form / --idiom, genre_taxonomy.md S4)
# --------------------------------------------------------------------------- #
def check_inline_occasion_only() -> None:
    # --occasion is a valid inline source on its own (no --genre needed).
    assert cc._brief_dict_from_args(_args(occasion="prelude")) == {
        "occasion": "prelude",
    }


def check_inline_explicit_vectors_carry_through() -> None:
    # Explicit occasion/form/idiom all reach the brief; omitted ones stay absent.
    assert cc._brief_dict_from_args(
        _args(occasion="prelude", form="figuration", idiom="broken_chord"),
    ) == {"occasion": "prelude", "form": "figuration", "idiom": "broken_chord"}


def check_inline_genre_plus_idiom_override() -> None:
    # A genre preset plus an explicit --idiom (the override case).
    assert cc._brief_dict_from_args(
        _args(genre="prelude", idiom="chromatic"),
    ) == {"genre": "prelude", "idiom": "chromatic"}


def check_inline_form_idiom_without_source_rejected() -> None:
    # --form/--idiom alone (no --genre and no --occasion) is not a valid source.
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args(form="figuration", idiom="chromatic"))


# --------------------------------------------------------------------------- #
# Positional YAML path
# --------------------------------------------------------------------------- #
def check_brief_file_loads_mapping(tmp_path: Path) -> None:
    p = tmp_path / "b.yaml"
    p.write_text("genre: prelude\nhome_key: G\n", encoding="utf-8")
    assert cc._brief_dict_from_args(_args(brief=p)) == {
        "genre": "prelude", "home_key": "G",
    }


# --------------------------------------------------------------------------- #
# Rejections (each with a fixture it must refuse)
# --------------------------------------------------------------------------- #
def check_rejects_both_sources(tmp_path: Path) -> None:
    p = tmp_path / "b.yaml"
    p.write_text("genre: prelude\n", encoding="utf-8")
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args(brief=p, genre="minuet"))


def check_rejects_neither_source() -> None:
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args())


def check_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args(brief=tmp_path / "nope.yaml"))


def check_rejects_non_mapping_yaml(tmp_path: Path) -> None:
    p = tmp_path / "list.yaml"
    p.write_text("- a\n- b\n", encoding="utf-8")   # a YAML list, not a mapping
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args(brief=p))


# --------------------------------------------------------------------------- #
# --home-key validation (sharps AND flats; 'm' = minor)
# --------------------------------------------------------------------------- #
def check_home_key_accepts_sharps_flats_minor_and_auto() -> None:
    for key in ("C", "F#", "Eb", "Bb", "Am", "F#m", "Ebm", "auto"):
        cc._assert_home_key(key)          # must not raise


def check_home_key_carries_through_to_brief() -> None:
    assert cc._brief_dict_from_args(
        _args(genre="prelude", home_key="Ebm"),
    ) == {"genre": "prelude", "home_key": "Ebm"}


def check_home_key_rejects_non_notes() -> None:
    for bad in ("H", "Xb", "m", "", "C#b", "flat"):
        with pytest.raises(AssertionError):
            cc._assert_home_key(bad)


def check_inline_rejects_bad_home_key() -> None:
    with pytest.raises(AssertionError):
        cc._brief_dict_from_args(_args(genre="prelude", home_key="H"))
