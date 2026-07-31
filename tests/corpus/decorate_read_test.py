"""Falsifiable checks that the melodic-doubt decision is FORCED on consumers (E007).

Operator ruling 2026-07-30: flag the doubt *and ensure later consumers actually make the
decision*. That is a claim about the API's shape, not about a value, so the checks here
test the shape:

  * `policy` must have no default -- `check_policy_has_no_default` reads the signature, so
    it fails the moment someone restores one and re-opens the silent-default hole;
  * omitting it must be a TypeError, not a guess;
  * the two policies must actually DIFFER on a doubtful note, or the forcing function is
    ceremony -- and must AGREE on a clean one, or 'strict' is just lossy.
"""
from __future__ import annotations

import inspect
import sqlite3
from pathlib import Path

import pytest

from corpus.tools.canonical.decorate_read import read_movement
from corpus.tools.canonical.decorate_schema import rebuild

# (note_id, mel_interval, leap_or_step, contour, mel_doubt) -- note 1 clean, note 2 doubtful.
_DECO = ((1, 4, "leap", "up", 0), (2, 3, "leap", "up", 1))


def _db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path))
    conn.executescript("""
        CREATE TABLE tMovement (ID INTEGER PRIMARY KEY);
        CREATE TABLE tActuator (ID INTEGER PRIMARY KEY, movement INT, ordinal INT);
        CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY);
        CREATE TABLE tNote (ID INTEGER PRIMARY KEY, midiNote INT, bar INT, beat REAL,
                            rawOffset REAL, Offset REAL, Duration REAL,
                            durationDoubt INT);
        INSERT INTO tMovement VALUES (1);
        INSERT INTO tActuator VALUES (1, 1, 1);
        INSERT INTO tDerivation VALUES (1);
        INSERT INTO tNote VALUES (1, 60, 1, 1.0, 0.0, 0.0, 0.25, 0),
                                 (2, 64, 1, 2.0, 0.25, 0.25, 0.25, 1);
    """)
    rebuild(conn)
    conn.executemany(
        "INSERT INTO tNoteDeco (note_id, movement, actuator, mel_interval, leap_or_step, "
        "contour, mel_doubt, beat_strength, on_beat, degree, inflection, pitch_class, "
        "derivation) VALUES (?, 1, 1, ?, ?, ?, ?, 1.0, 1, 1, 0, 0, 1)", _DECO)
    conn.commit()
    return conn


def check_policy_has_no_default() -> None:
    """THE forcing function. If `policy` ever gains a default, a consumer inherits someone
    else's melodic-doubt policy by omission -- exactly what the ruling forbids."""
    param = inspect.signature(read_movement).parameters["policy"]
    assert param.default is inspect.Parameter.empty, (
        "read_movement(policy=...) has acquired a default; the doubt decision is no "
        "longer forced on the caller")
    assert param.kind is inspect.Parameter.KEYWORD_ONLY, (
        "policy must be keyword-only so the choice is named at every call site")


def check_omitting_policy_is_a_type_error(tmp_path: Path) -> None:
    """REJECT: a caller that does not choose. It must not resolve to a guess."""
    conn = _db(tmp_path / "c.db")
    with pytest.raises(TypeError):
        read_movement(conn, 1)                                    # type: ignore[call-arg]


def check_unknown_policy_is_rejected(tmp_path: Path) -> None:
    """REJECT: a typo. It must fail here, not resolve to a missing view deeper down."""
    conn = _db(tmp_path / "c.db")
    with pytest.raises(AssertionError, match="policy must be one of"):
        read_movement(conn, 1, policy="lenient")                  # type: ignore[arg-type]


def check_strict_withholds_only_the_doubtful_note(tmp_path: Path) -> None:
    """The two policies must DIFFER on a doubtful note, or forcing the choice is ceremony.
    Withheld means NULL, never 0: a 0 interval reads as a repeated note, which is a claim."""
    conn = _db(tmp_path / "c.db")
    strict = {n.note_id: n for n in read_movement(conn, 1, policy="strict")}
    assert strict[2].mel_interval is None and strict[2].contour is None
    assert strict[2].leap_or_step is None
    assert strict[2].mel_doubt == 1, "the doubt itself must survive, or the two cases fuse"


def check_flagged_serves_the_doubtful_note(tmp_path: Path) -> None:
    """'flagged' withholds nothing -- it is honest only for a consumer that branches."""
    conn = _db(tmp_path / "c.db")
    flagged = {n.note_id: n for n in read_movement(conn, 1, policy="flagged")}
    assert flagged[2].mel_interval == 3 and flagged[2].contour == "up"
    assert flagged[2].mel_doubt == 1


def check_policies_agree_on_a_clean_note(tmp_path: Path) -> None:
    """'strict' must be a refusal targeted at doubt, not blanket lossiness."""
    conn = _db(tmp_path / "c.db")
    strict = {n.note_id: n for n in read_movement(conn, 1, policy="strict")}
    flagged = {n.note_id: n for n in read_movement(conn, 1, policy="flagged")}
    assert strict[1] == flagged[1]


def check_undecorated_movement_is_rejected(tmp_path: Path) -> None:
    """REJECT: reading a movement the pass never covered. Returning [] would read as
    'this movement has no notes' rather than 'you have not decorated yet'."""
    conn = _db(tmp_path / "c.db")
    conn.execute("INSERT INTO tMovement VALUES (2)")
    with pytest.raises(AssertionError, match="no decoration rows"):
        read_movement(conn, 2, policy="strict")
