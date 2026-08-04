"""Phase 1 -- catalogue parsing, tWork population, filename keying (POP section 1).

Each check pins a rule against the trap it exists to defeat, and every trap is a
MEASURED case from the real corpus: the paren cross-reference (8 files), the
collection range (BWV772-786), the own-BWV final segment (57 files), the two letter
meanings (48 English-Suite files vs the 818a variants).
"""
from __future__ import annotations

import os

import pytest

from canonical_fixture import fresh_db
from corpus.tools.canonical.catalogue_parse import parse_catalogue
from corpus.tools.canonical.source_names import parse_source_name
from corpus.tools.canonical.source_rules_load import load_movement_rules
from corpus.tools.canonical.work_identify import populate_works, resolve_work

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES_PATH = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "movement_rules.yaml"))
_CATALOGUE = os.path.normpath(os.path.join(
    _HERE, "..", "..", "docs", "Tier6_Reference", "bach_catalogue.yaml"))

_HEADER = ("| BWV | Kind | Date | Title | Key | Scoring | Time sig | Meter | "
           "Score keys | Score source | DB ids |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|\n")


def _catalogue(tmp_path, rows: str) -> str:
    path = str(tmp_path / "cat.md")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(_HEADER + rows)
    return path


def _rules():
    return load_movement_rules(_RULES_PATH)


def check_paren_cross_reference_does_not_win_the_key() -> None:
    name = parse_source_name(
        "X/Keyboard Concerto in D_BWV1054 (based on Vln. Concerto, BWV1042) - "
        "1.(Allegro).mid", rules=_rules())
    assert (name.number, name.ordinal) == ("1054", 1)


def check_collection_range_is_not_the_work() -> None:
    name = parse_source_name(
        "X/2_Part Inventions, BWV772-786 - No.10 in G, BWV781.mid", rules=_rules())
    assert (name.number, name.ordinal) == ("781", None)


def check_final_segment_with_its_own_bwv_is_a_collection_position() -> None:
    name = parse_source_name(
        "X/3 Minuets_BWV841-843 - 1.Minuet in G, BWV841 (spurious; by Bohm).mid",
        rules=_rules())
    assert (name.number, name.ordinal) == ("841", None)


def check_range_only_file_yields_no_work() -> None:
    name = parse_source_name("X/3_Part Inventions (Sinfonias), BWV787-801.mid",
                             rules=_rules())
    assert name.number == ""


def check_four_digit_letter_is_a_variant_three_digit_is_a_movement() -> None:
    variant = parse_source_name("X/bwv0818a_03.mid", rules=_rules())
    assert (variant.number, variant.letter, variant.ordinal) == ("818", "a", 3)
    movement = parse_source_name("X/bwv806a.mid", rules=_rules())
    assert (movement.number, movement.letter, movement.ordinal) == ("806", "", 1)
    assert parse_source_name("X/bwv811h.mid", rules=_rules()).ordinal == 8


def check_a_letter_series_work_must_be_declared() -> None:
    """REJECT: an undeclared 3-digit letter is a VARIANT, never a movement."""
    undeclared = parse_source_name("X/bwv925a.mid", rules=_rules())
    assert (undeclared.number, undeclared.letter, undeclared.ordinal) == (
        "925", "a", None)


def check_word_ordinals_shift_past_the_unnumbered_head() -> None:
    """BWV988 opens with an un-numbered Aria, so Variation N is ordinal N+1 --
    matching the bwv-style series, whose bwv0988_00 is shifted the same way."""
    variation = parse_source_name(
        "X/Goldberg Variations_BWV988 - Variation 25 (a 2 clav.).mid", rules=_rules())
    assert variation.ordinal == 26
    contrapunctus = parse_source_name(
        "X/Art of Fugue_BWV1080 - Contrapunctus 7.mid", rules=_rules())
    assert contrapunctus.ordinal == 7


def check_a_numbered_head_movement_is_not_shifted() -> None:
    """REJECT the shift that merges movements: BWV990's first movement IS
    'Partita 1 Sarabande' (its notes match bwv0990_01), so shifting it to 2 would
    pair it with bwv0990_02 -- a different piece -- under one ordinal."""
    first = parse_source_name(
        "X/Sarabanda con partite in C_BWV990 (spurious) - Partita 1 Sarabande in "
        "C.mid", rules=_rules())
    assert (first.number, first.ordinal) == ("990", 1)
    second = parse_source_name(
        "X/Sarabanda con partite in C_BWV990 (spurious) - Partita 2.mid",
        rules=_rules())
    assert second.ordinal == 2


def check_combined_multi_movement_segment_claims_no_ordinal() -> None:
    name = parse_source_name(
        "X/Cantata No.142, BWV142 - 1.Sinfonia; 8.Chorus Alleluia.mid",
        rules=_rules())
    assert (name.number, name.ordinal) == ("142", None)


def check_a_combined_word_ordinal_segment_also_claims_nothing() -> None:
    """The multi-movement guard binds BOTH branches: a word-ordinal segment naming
    two movements must not be claimed as the first of them."""
    name = parse_source_name(
        "X/Art of Fugue_BWV1080 - Contrapunctus 1; Contrapunctus 2.mid",
        rules=_rules())
    assert (name.number, name.ordinal) == ("1080", None)


def check_a_sub_lettered_word_ordinal_is_refused() -> None:
    """REJECT: BWV1080's mirror fugues are Contrapunctus 12a and 12b -- two
    movements. Taking the digits alone would give both ordinal 12 and merge them."""
    for tail in ("Contrapunctus 12a (rectus)", "Contrapunctus 12b (inversus)"):
        name = parse_source_name(f"X/Art of Fugue_BWV1080 - {tail}.mid",
                                 rules=_rules())
        assert name.ordinal is None, tail
    plain = parse_source_name("X/Art of Fugue_BWV1080 - Contrapunctus 12.mid",
                              rules=_rules())
    assert plain.ordinal == 12


def check_malformed_rules_are_refused(tmp_path) -> None:
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("letter_series: [806]\nword_ordinals: []\n"
                     "multi_movement_titles: []\nmarker_junk: []\n"
                     "marker_terminator: []\n"
                     "label_kinds: [marker]\nmax_label_windows: 96\n"
                     "confidence: {filename_suffix: 0.9}\n")
    with pytest.raises(AssertionError, match="confidence"):
        load_movement_rules(path)


def check_rules_without_label_kinds_are_refused(tmp_path) -> None:
    """REJECT: the label channels are DATA (four of them, ruling 2026-07-28). A rules
    file that names none would silently segment nothing."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("letter_series: []\nword_ordinals: []\n"
                     "multi_movement_titles: []\nmarker_junk: []\n"
                     "marker_terminator: []\n"
                     "label_kinds: []\nmax_label_windows: 96\n"
                     "confidence: {filename_suffix: 0.9, letter_series: 0.9, "
                     "word_ordinal: 0.85, single_movement: 0.8, midi_marker: 0.7}\n")
    with pytest.raises(AssertionError, match="label_kinds"):
        load_movement_rules(path)
