"""Falsifiable tests for score-duration recovery (requantisation spec D8/D9, E007).

The premise these fixtures encode: `rawDuration` is a GATE TIME. A notated 1/16 is stored as
11/192 -- a sixteenth released one sequencer tick early (spec S3.6). Recovery must return
1/16, and must do it from the ONSET axis, not by trusting the gate.

REJECT fixtures, each of which a naive implementation gets wrong:
  * a gate-trusting recovery returns 11/192 and keeps a detached sixteenth;
  * an IOI-always recovery swallows a genuine rest into the preceding note;
  * a recovery without the IOI cap lets a note sound past the next onset in its own voice --
    the 0.53% failure that condemned gate-only recovery;
  * a piece over the doubt budget must be left on the binary ladder ENTIRELY (D9).
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import duration_recover, durations
from tools.bach_clean.constants import TIMING_EPS

_SCHEMA = """
CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);
CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);
CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER, voice TEXT, midiNote INTEGER,
    Offset REAL, Duration REAL, rawDuration REAL, durationDoubt INTEGER);
CREATE TABLE tMeta (piece INTEGER, type TEXT, value TEXT);
"""
_TICK = 1.0 / 192.0                       # the corpus's commonest gate gap (402 files)
_S = 1.0 / 16.0


def check_gated_sixteenths_recover_to_a_sixteenth() -> None:
    """Four running 16ths, each released a tick early: every one must come back as 1/16."""
    seq = [(i * _S, _S - _TICK) for i in range(4)]
    got = duration_recover.recover_piece([seq], TIMING_EPS)[0]
    assert [r.branch for r in got] == ["fill", "fill", "fill", "F1"]
    assert all(abs(r.duration - _S) < 1e-12 for r in got), "gate time leaked into the score"
    assert not any(r.doubt for r in got)


def check_a_real_rest_is_not_swallowed() -> None:
    """Reject fixture: an 1/8 followed by an 1/8 rest, then another note a 1/4 later.
    Taking the IOI blindly would return 1/4 and delete the rest.

    The legato run in front is load-bearing: `delta` is the MODAL gap, so a fixture without
    enough legato pairs would elect the rest itself as the file's articulation constant and
    misread the rest as a fill.
    """
    seq = [(i * _S, _S - _TICK) for i in range(4)]
    seq += [(0.25, 0.125 - _TICK), (0.5, 0.25)]
    got = duration_recover.recover_piece([seq], TIMING_EPS)[0]
    assert got[4].branch == "rest"
    assert abs(got[4].duration - 0.125) < 1e-12, "the rest was swallowed into the note"
    assert not got[4].doubt                       # leftover 1/8 notates as a rest


def check_duration_never_passes_the_next_onset() -> None:
    """The invariant whose 0.53% violation rate condemned gate-only recovery (S3.6)."""
    seq = [(0.0, 0.9), (0.125, 0.125)]            # absurd gate, far past the next onset
    got = duration_recover.recover_piece([seq], TIMING_EPS)[0]
    assert got[0].duration <= 0.125 + 1e-9, "recovery sounded past the next onset"


def check_final_sonority_takes_no_delta() -> None:
    """F1: the last note is un-gated, so its raw value is already the notated one. A recovery
    that applied the file's articulation constant here would over-extend it."""
    seq = [(0.0, _S - _TICK), (_S, 0.5)]          # final held a clean half, NOT gated
    got = duration_recover.recover_piece([seq], TIMING_EPS)[0]
    assert got[1].branch == "F1"
    assert abs(got[1].duration - 0.5) < 1e-12 and not got[1].doubt


def _db(notes: list[tuple[float, float]]) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(_SCHEMA)
    conn.execute("INSERT INTO tPiece VALUES (1)")
    conn.execute("INSERT INTO tTrack VALUES (10, 1)")
    conn.executemany(
        "INSERT INTO tNote (ID, track, voice, midiNote, Offset, Duration, rawDuration, "
        "durationDoubt) VALUES (?,10,'S',60,?,0.0625,?,NULL)",
        [(i + 1, o, g) for i, (o, g) in enumerate(notes)])
    return conn


def check_phase_rewrites_a_clean_piece_and_marks_nothing() -> None:
    conn = _db([(i * _S, _S - _TICK) for i in range(8)])
    report = durations.run(conn)
    assert report["durations_rewritten"] == 1 and report["durations_over_budget"] == 0
    assert report["duration_doubt_notes"] == 0
    rows = conn.execute("SELECT Duration, durationDoubt FROM tNote ORDER BY ID").fetchall()
    assert all(abs(d - _S) < 1e-12 and q == 0 for d, q in rows)


def check_piece_over_the_doubt_budget_is_left_entirely_alone() -> None:
    """Reject fixture for D9: over budget means NOTHING is written -- not a partial rewrite.

    Twelve legato 16ths fix the file's articulation constant, then three notes spaced 1/10
    apart with a 0.03 gate: no notated value leaves a notatable rest inside 1/10, so each is
    a guess that fails its own check. 3 of 16 notes = 18.75%, far over the 2% budget.
    """
    seq = [(i * _S, _S - _TICK) for i in range(12)]
    seq += [(0.75 + j * 0.1, 0.03) for j in range(4)]
    conn = _db(seq)
    report = durations.run(conn)
    assert report["durations_over_budget"] == 1, "an over-budget piece was rewritten"
    assert report["durations_rewritten"] == 0
    rows = conn.execute("SELECT Duration, durationDoubt FROM tNote").fetchall()
    assert all(d == 0.0625 and q is None for d, q in rows), "over-budget piece was touched"
