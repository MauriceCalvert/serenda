"""Phase 5 -- the quality VECTOR, and the rules file that keys on it.

Split from `canonical_select_test` under M008 (#0210), along a seam that file already
drew for itself: it carried `# --- the quality vector ---` and `# --- the rules file ---`
section markers, and those two sections are about MEASURING an encoding, while the rest is
about RANKING measured candidates. Two questions, two modules.

The heaviest reject here is SPEC section 14: a rule keying on a raw count is refused at LOAD, because
an encoding with a written-out repeat must not read as richer than one with a repeat sign.
"""
from __future__ import annotations

import os

import pytest

from canonical_fixture import (RAN_AT, fresh_db, load_into, make_file, off,
                               on)
from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.canonical_quantise import quantise_all
from corpus.tools.canonical.movement_quality import measure_quality
from corpus.tools.canonical.selection_engine import load_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "selection_rules.yaml"))
_PPQ = 480


def _percussion_track(count: int, clean: int):
    track = []
    for i in range(clean):
        track += [on(60 + (i % 12), t=0 if i else 0), off(60 + (i % 12), t=120)]
    for _ in range(count):
        track += [on(36, ch=9), off(36, t=120, ch=9)]
    return track


def _measured(tmp_path, *, tracks, ppq: int = _PPQ, name: str = "bwv0846_01.mid"):
    """Load one file through the merged pass, quantise it, and measure its movement."""
    path = make_file(str(tmp_path / name), tracks=tracks, ppq=ppq)
    conn = load_into(fresh_db(), path, number="846", title="Prelude")
    quantise_all(conn, ran_at=RAN_AT)
    return conn, measure_quality(conn)


def check_is_junk_flips_only_above_the_budget(tmp_path) -> None:
    """REJECT: exactly JUNK_MAX is NOT junk -- the gate is strictly greater."""
    conn, quality = _measured(tmp_path, tracks=[_percussion_track(2, 98)])
    vector = quality[1]
    assert (vector.junk_notes, vector.notes) == (2, 100)
    assert vector.junk_notes / vector.notes == JUNK_MAX and vector.is_junk == 0


def check_release_doubt_never_counts_toward_junk(tmp_path) -> None:
    """The junk/doubt exclusivity reject (SPEC section 10 invariant 2): a real note read
    imperfectly is not a note that should not sound."""
    conn, quality = _measured(tmp_path, tracks=[[on(60), on(60, t=240), off(60, t=240)]])
    assert (quality[1].junk_notes, quality[1].is_junk) == (0, 0)
    assert conn.execute("SELECT COUNT(*) FROM tNoteReleaseDoubt").fetchone()[0] == 1


def check_grid_class_flags_an_off_grid_onset(tmp_path) -> None:
    # ppq 1024: one tick is 1/4096 of a whole note, which neither grid represents,
    # so an odd tick is genuinely off-grid (at ppq 480 nothing can be).
    _conn, quality = _measured(tmp_path, ppq=1024, tracks=[[
        on(60), off(60, t=1024), on(62, t=1), off(62, t=100)]])
    assert (quality[1].grid_class, quality[1].onsets_displaced) == ("flagged", 1)


def check_grid_class_is_coarse_when_every_onset_is_binary(tmp_path) -> None:
    _conn, quality = _measured(tmp_path, tracks=[[
        on(60), off(60, t=480), on(62), off(62, t=240)]])
    assert (quality[1].grid_class, quality[1].onsets_displaced) == ("coarse", 0)


def check_rules_refuse_a_raw_count_key(tmp_path) -> None:
    """REJECT (SPEC section 14): written-out repeats must not make an encoding look richer."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: quantise_quality\n    kind: ranked\n"
                     "    keys:\n      - {column: notes, order: desc}\n")
    with pytest.raises(AssertionError, match="raw count"):
        load_rules(path)


def check_rules_refuse_an_unknown_kind(tmp_path) -> None:
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: whatever\n    kind: coin_flip\n")
    with pytest.raises(AssertionError, match="unknown rule kind"):
        load_rules(path)


def check_a_ranked_key_naming_an_unknown_column_is_refused(tmp_path) -> None:
    """REJECT: such a key sorts every candidate equal and vanishes without a word."""
    path = str(tmp_path / "rules.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("rules:\n  - reason: quantise_quality\n    kind: ranked\n"
                     "    keys:\n      - {column: tick_hi, order: desc}\n")
    with pytest.raises(AssertionError, match="raw count|not a column"):
        load_rules(path)
