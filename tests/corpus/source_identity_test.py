"""The authored re-identification roster (finding 0275).

A roster that silently stops applying is worse than no roster: the file goes back to the
filename's wrong answer and nothing says so. So most of what is checked here is REFUSAL --
every way a statement can rot has a fixture that must throw.
"""
from __future__ import annotations

import os

import pytest
import yaml

from corpus.tools.canonical.catalogue_parse import parse_catalogue
from corpus.tools.canonical.source_identity import (assert_roster_real, load_identities,
                                                    reidentify)
from corpus.tools.canonical.source_names import SourceName

_HERE = os.path.dirname(os.path.abspath(__file__))
_PKG = os.path.normpath(os.path.join(_HERE, "..", "..", "src", "corpus", "tools", "canonical"))
_ROSTER = os.path.join(_PKG, "source_identity.yaml")
_CATALOGUE = os.path.normpath(os.path.join(
    _HERE, "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))

_CANONS = ("Goldberg Variations_BWV988 (Clavier-\u0161bung IV) - "
           "14 Canons on the Goldberg Ground.mid")


def _write(tmp_path, entries) -> str:
    path = str(tmp_path / "identities.yaml")
    with open(path, "w", encoding="utf-8") as handle:
        yaml.safe_dump({"identities": entries}, handle)
    return path


def _name(path: str, *, number: str = "988", letter: str = "") -> SourceName:
    return SourceName(path=path, catalog="BWV", number=number, letter=letter,
                      ordinal=None, authority="", confidence=0.7, title="tail",
                      shift_group="")


def check_the_shipped_roster_names_only_real_catalogue_works() -> None:
    """The one entry must land on a work `bach_catalogue.yaml` actually carries.

    Without this the roster could re-point a file onto a number that does not exist, and
    the file would be filed as unidentified -- trading a wrong attribution for a lost one.
    """
    identities = load_identities(_ROSTER)
    assert identities, "the roster is empty; #0275's entry should be in it"
    keys = {(w.catalog, w.catalog_number) for w in parse_catalogue(_CATALOGUE).works}
    for entry in identities.values():
        assert (entry.catalog, entry.number) in keys, (
            f"{entry.file!r} is re-pointed onto {entry.catalog} {entry.number}, "
            f"which the catalogue does not carry")


def check_the_goldberg_canons_are_repointed_to_bwv_1087() -> None:
    """The corpus fact the roster exists for: this file holds BWV 1087, not BWV 988."""
    identities = load_identities(_ROSTER)
    assert _CANONS in identities
    moved, note = reidentify(_name("E:/x/" + _CANONS), identities=identities)
    assert (moved.catalog, moved.number) == ("BWV", "1087")
    assert "1087" in note and "988" in note


def check_reidentify_moves_only_the_work_key() -> None:
    """The roster states what WORK a file holds and nothing about how it divides -- the
    canons' ordinals still come from their own markers."""
    identities = load_identities(_ROSTER)
    before = _name("E:/x/" + _CANONS)
    after, _note = reidentify(before, identities=identities)
    assert (after.ordinal, after.title, after.authority, after.confidence) == (
        before.ordinal, before.title, before.authority, before.confidence)


def check_a_variant_letter_is_cleared_by_a_repointing() -> None:
    """A letter qualifies the number it was parsed beside. Carried across a re-pointing it
    would build the key '1087a' and resolve to nothing."""
    identities = load_identities(_ROSTER)
    after, _note = reidentify(_name("E:/x/" + _CANONS, letter="a"), identities=identities)
    assert after.letter == ""


def check_an_unlisted_file_is_untouched() -> None:
    identities = load_identities(_ROSTER)
    before = _name("E:/x/bwv0846_01.mid", number="846")
    after, note = reidentify(before, identities=identities)
    assert after == before
    assert note == ""


def check_a_roster_naming_an_absent_source_is_refused(tmp_path) -> None:
    """REJECT: a renamed source must stop the build, not fall back to the filename."""
    path = _write(tmp_path, [{"file": "gone.mid", "catalog": "BWV", "number": "1087",
                              "reason": "r", "detail": "d"}])
    with pytest.raises(AssertionError, match="absent from the source directory"):
        assert_roster_real(load_identities(path), source_names=frozenset({"other.mid"}),
                           catalogue_keys=frozenset({("BWV", "1087")}))


def check_a_roster_naming_an_absent_work_is_refused(tmp_path) -> None:
    """REJECT: re-pointing onto a work the catalogue does not carry would lose the file."""
    path = _write(tmp_path, [{"file": "a.mid", "catalog": "BWV", "number": "9999",
                              "reason": "r", "detail": "d"}])
    with pytest.raises(AssertionError, match="does not carry|not carry"):
        assert_roster_real(load_identities(path), source_names=frozenset({"a.mid"}),
                           catalogue_keys=frozenset({("BWV", "1087")}))


def check_an_unquoted_catalogue_number_is_refused(tmp_path) -> None:
    """REJECT: YAML hands over a bare 1087 as an int, which never matches
    tWork.catalog_number and would silently leave the file where it was."""
    path = _write(tmp_path, [{"file": "a.mid", "catalog": "BWV", "number": 1087,
                              "reason": "r", "detail": "d"}])
    with pytest.raises(AssertionError, match="Quote it"):
        load_identities(path)


def check_a_file_repointed_twice_is_refused(tmp_path) -> None:
    """REJECT: two entries for one file mean the roster disagrees with itself."""
    path = _write(tmp_path, [{"file": "a.mid", "catalog": "BWV", "number": "1087",
                              "reason": "r", "detail": "d"},
                             {"file": "a.mid", "catalog": "BWV", "number": "988",
                              "reason": "r", "detail": "d"}])
    with pytest.raises(AssertionError, match="re-pointed twice"):
        load_identities(path)


def check_a_missing_key_is_refused(tmp_path) -> None:
    """REJECT: an entry without a reason is an undocumented override, which is the thing
    an authored roster exists to not be."""
    path = _write(tmp_path, [{"file": "a.mid", "catalog": "BWV", "number": "1087"}])
    with pytest.raises(AssertionError, match="missing required key"):
        load_identities(path)
