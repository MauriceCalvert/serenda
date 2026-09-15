"""Falsifiable guards for the home key DETECT decorates with (finding #0232).

DETECT used to derive the home key statistically and ignore the one the corpus states, and
it disagreed with the catalogue on 17 of 77 prelude-and-fugue openings -- almost all of them
reading a MINOR work as a major one. Every degree token is spelled against that tonic and
every `harm` label with it, so the damage is silent: the labels stay internally consistent.

Hermetic -- the synthetic canonical corpus, no corpus DB, so these run in a worktree.

TWO KINDS OF CHECK, and only one kind can fail against the un-fixed code:

  * the CATALOGUE checks are true reject fixtures. `check_a_catalogue_minor_beats_the_...`
    pair fails on the un-fixed tree, because the un-fixed tree answers with the guess --
    verified before the fix, `assert ('C', 'major') == ('A', 'minor')`;
  * the FALL-THROUGH checks cannot fail against un-fixed code by construction: code that
    always guesses passes every "must still guess" assertion. They reject the plausible
    WRONG fix instead -- one that demands a stated key and throws, withholds, or defaults
    to C major where the corpus states none (207 of 1,226 canonical movements, every legacy
    DB, and the DB-free decorated `.txt` route `detect_eval_workset` reads).
"""
from __future__ import annotations

import sqlite3

from analysis.device.device_probe import decorate, guess_key, piece_key
from analysis.io.corpus_key import stated_key
from analysis.io.corpus_reader import open_ro
from analysis.io.reader import load_any
from corpus.tools.canonical.interpret_schema import rebuild
from tests.analysis.analysis_slice_fixture import MovementSpec, STAMP, build
from tests.analysis.provenance_fixture import make_legacy

_MOVEMENT = 1
_NOTES = 40
# A C major scale above each actuator's base C, so the notes THEMSELVES imply C major and
# the key finder has something real to find. The default chromatic walk implies nothing.
_MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11, 12)
_GUESS = ("C", "major")
_RELATIVE_MINOR = ("A", "minor")     # same signature as the guess, a different TONIC
_PARALLEL_MINOR = ("C", "minor")     # same tonic as the guess, a different MODE
_AREA = ("F", "major")               # a Tier-2 detected key, unlike either of those


def _corpus(work_key: "str | None") -> sqlite3.Connection:
    return build(MovementSpec(movement=_MOVEMENT, actuators=2, notes=_NOTES,
                              pitches=_MAJOR_SCALE), work_key=work_key)


def _guessed(conn: sqlite3.Connection) -> tuple[str, str]:
    return guess_key(load_any(conn, _MOVEMENT).rows)


def _detected_area(conn: sqlite3.Connection, key: tuple[str, str]) -> None:
    """Give the fixture a Tier-2 opening key area -- the second tier of the precedence."""
    rebuild(conn)
    conn.execute(
        "INSERT INTO tKeyArea (movement, bar_lo, bar_hi, key, mode, method, confidence, "
        "run_date) VALUES (?, 1, 2, ?, ?, 'detected', 1.0, ?)",
        (_MOVEMENT, f"{key[0]} {key[1]}", key[1], STAMP))


def check_the_fixtures_key_finder_really_says_the_relative_major() -> None:
    """The PREMISE. A fixture whose guess already equalled the catalogue key could not tell
    the two apart, so it would pass against the un-fixed code and prove nothing."""
    assert _guessed(_corpus("A minor")) == _GUESS
    assert _GUESS != _RELATIVE_MINOR and _GUESS != _PARALLEL_MINOR


def check_a_catalogue_minor_beats_the_relative_major_guess() -> None:
    """REJECT fixture: the catalogue says A minor, the key finder says its RELATIVE major.
    On the un-fixed code this is ('C', 'major')."""
    conn = _corpus("A minor")
    assert piece_key(conn, _MOVEMENT) == _RELATIVE_MINOR, piece_key(conn, _MOVEMENT)


def check_a_catalogue_minor_beats_the_parallel_major_guess() -> None:
    """REJECT fixture: the catalogue says C minor, the key finder says its PARALLEL major.
    The corpus's commonest form of this defect -- 9 of the 17 disagreements are mode only."""
    conn = _corpus("C minor")
    assert piece_key(conn, _MOVEMENT) == _PARALLEL_MINOR, piece_key(conn, _MOVEMENT)


def check_the_degrees_are_spelled_against_the_catalogue_minor() -> None:
    """The reason it matters: the decorated tokens themselves. Against A the sounding C is
    the flat THIRD; against the guessed C major tonic it would be the tonic degree."""
    conn = _corpus("A minor")
    txt = decorate(conn, _MOVEMENT, *piece_key(conn, _MOVEMENT))
    assert txt.splitlines()[0].startswith(f"# piece {_MOVEMENT}  tonic A minor"), txt[:80]
    assert "C5:b3:" in txt, "the C is not spelled as A minor's flat third"
    assert "C5:1:" not in txt, "a C-tonic degree token survived: the guess is still in charge"


def check_no_catalogue_key_falls_through_to_the_guess() -> None:
    """The corpus states nothing (no catalogue key, Tier 2 never built), so the statistical
    guess is the honest answer and must still be reachable."""
    conn = _corpus(None)
    assert stated_key(conn, _MOVEMENT) is None
    assert piece_key(conn, _MOVEMENT) == _guessed(conn) == _GUESS


def check_an_ambiguous_catalogue_key_states_nothing() -> None:
    """The 7 works catalogued 'E major / C major': not one clean key, so not a stated one."""
    conn = _corpus("E major / C major")
    assert stated_key(conn, _MOVEMENT) is None
    assert piece_key(conn, _MOVEMENT) == _GUESS


def check_a_legacy_schema_states_no_key(tmp_path) -> None:
    """A legacy composer DB has no catalogue join and no `tKeyArea`, and its `InferPitch`
    was retired as unreliable -- so it states nothing and the guess stands."""
    conn = open_ro(make_legacy(tmp_path / "legacy.db", [_MOVEMENT]))
    assert stated_key(conn, _MOVEMENT) is None


def check_the_detected_area_is_the_second_tier() -> None:
    """No catalogue key, but Tier 2 has run: its opening area beats the guess."""
    conn = _corpus(None)
    _detected_area(conn, _AREA)
    got = piece_key(conn, _MOVEMENT)
    assert got == _AREA, f"expected the Tier-2 area {_AREA}, got {got}"
    assert _AREA != _GUESS, "the fixture's detected area equals the guess and proves nothing"


def check_the_catalogue_beats_the_detected_area() -> None:
    """PRECEDENCE, in the direction the 2026-07-22 ruling fixes: where the catalogue states
    a key, a detected one never overrides it, however confident."""
    conn = _corpus("A minor")
    _detected_area(conn, _AREA)
    got = piece_key(conn, _MOVEMENT)
    assert got == _RELATIVE_MINOR, (
        f"expected the CATALOGUE key {_RELATIVE_MINOR}, got {got}: the Tier-2 detected area "
        f"{_AREA} overrode it, which reverses the 2026-07-22 precedence")
