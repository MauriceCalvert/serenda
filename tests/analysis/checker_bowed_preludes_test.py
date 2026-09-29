"""BACH THROUGH THE CHECKER: the twelve bowed running preludes, each one line, through the real `check_piece`.

The committed calibration of the piece checker on the bowed-prelude family (`docs/Tier3_Design/cello_prelude_passage.md`
S7.8), which replaced the cello miners' checker-calibration file as the record: that file predated #0491, W4 and P1,
was measured on the 2026-09-17 corpus, and left with its miner (S5.5); this runs on TODAY's `canonical.db`. It is the committed form of
the violin session's scratch `bach_real.py` and the design's `bach_check.py`, read exactly as they read it.

THE READING. Each movement is read by catalogue triple (vMovement: the preferred movement), never by id, from the
`canonical_db` fixture (read-only). Per metre segment, ONE line: every actuator's notes with their written ornaments
collapsed (`canonical_stream.signed_streams`), every pitch of an onset kept (a chord stays a chord), each note lasting
to the next onset (the segment's end, or its own length, for the last), its onset an exact Fraction from the segment's
start. The F3 six are checked on `violin.yaml`'s open strings and compass, the cello six on `cello.yaml`'s -- 1011/1
(scordatura) and 1012/1 (written for five strings) included, on the four-string cello, instrument-free facts only.

THE COUNTS are S7.8's, exactly, per movement and bar (a fault's bar is the one it starts in; a `literal_repeat` run
is named by its first bar: 1006/1 92 is the run 92-93, 1009/1 21 is 21-23, 1010/1 56 is 56-57). A mismatch is the
plan's HARD STOP 6: stop and explain, never adjust. Two families:

- F3 (1006/1, 1001/4, 1002/2, 1002/4, 1003/4, 1005/4, violin): `literal_repeat` 3 after P1 (5 before: P1 clears
  1006/1 16-28 and 66-78, the open E5 and A4 bariolage), `dead_repeat` 0, `range` 0, `unseated_repeat` 1,
  `bar_shape_repeat` 0. The pre-2026-09-23 corpus read 7 -> 5: its 1005/4 source wrote the repeats out.
- the cello six (1007/1-1012/1): `literal_repeat` 8 after P1 (10 before: 1007/1 31-33 and 1009/1 45-47 cleared),
  `dead_repeat` 10, `range` 20 (1012/1's G5 above the four-string cello's D5), `unseated_repeat` 39,
  `bar_shape_repeat` 2.

Run from a worktree with SERENDA_CORPUS pointing at the main checkout's corpus/ (tests/analysis/conftest.py); a skip
at a gate is hard stop 15, never a green.
"""
from __future__ import annotations

import sqlite3
from collections import Counter
from fractions import Fraction

import pytest

from analysis.io.canonical_grid import movement_grid
from analysis.io.canonical_stream import signed_streams
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT, formation_scope
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from common.domain import Note
from common.formation_load import load_formation
from common.testing.scoring_builders import a_lines_scoring
from theory.metre import bar_length

_F3 = ("1006/1", "1001/4", "1002/2", "1002/4", "1003/4", "1005/4")
_CELLO = ("1007/1", "1008/1", "1009/1", "1010/1", "1011/1", "1012/1")
_INSTRUMENT = {**{m: "violin" for m in _F3}, **{m: "cello" for m in _CELLO}}
# Per movement, per (severity, kind): the bar each fault starts in, sorted, repeats kept. Absent = none.
_FAULTS: dict[str, dict[tuple[str, str], list[int]]] = {
    "1006/1": {("error", "literal_repeat"): [92], ("warning", "unseated_repeat"): [137]},
    "1001/4": {}, "1002/2": {}, "1002/4": {}, "1003/4": {},
    "1005/4": {("error", "literal_repeat"): [35, 95]},
    "1007/1": {},
    "1008/1": {("warning", "bar_shape_repeat"): [59]},
    "1009/1": {("error", "literal_repeat"): [21, 62, 64, 66, 68, 70], ("warning", "unseated_repeat"): [6]},
    "1010/1": {("error", "literal_repeat"): [56], ("warning", "unseated_repeat"): [73]},
    "1011/1": {("warning", "unseated_repeat"): [6, 7, 10]},
    "1012/1": {("error", "dead_repeat"): [1, 2, 12, 13, 54, 55, 90, 91, 92, 93], ("error", "literal_repeat"): [94],
               ("error", "range"): [69, 71, 72, 73, 74, 75], ("warning", "bar_shape_repeat"): [90],
               ("warning", "unseated_repeat"): [1, 2, 12, 13, 23, 24, 25, 26, 30, 31, 54, 55, 90, 91, 92, 93]},
}
# Where one bar carries several faults of a kind, the count is stated apart: (movement, kind) -> faults.
_COUNTS: dict[tuple[str, str], int] = {("1012/1", "range"): 20, ("1012/1", "unseated_repeat"): 34}
# `literal_repeat` with P1 withheld (no open strings): the same runs plus the open-string bariolage P1 clears.
_BEFORE_P1: dict[str, list[int]] = {"1006/1": [16, 66, 92], "1005/4": [35, 95], "1007/1": [31],
                                    "1009/1": [21, 45, 62, 64, 66, 68, 70], "1010/1": [56], "1012/1": [94]}
# S7.8's family totals, the numbers the laws and specs cite.
_TOTALS: dict[tuple[str, ...], dict[str, int]] = {
    _F3: {"literal_repeat": 3, "dead_repeat": 0, "range": 0, "unseated_repeat": 1, "bar_shape_repeat": 0},
    _CELLO: {"literal_repeat": 8, "dead_repeat": 10, "range": 20, "unseated_repeat": 39, "bar_shape_repeat": 2},
}
_TOTALS_BEFORE_P1: dict[tuple[str, ...], int] = {_F3: 5, _CELLO: 10}


def _movement(conn: sqlite3.Connection, triple: str) -> int:
    number, ordinal = triple.split("/")
    rows = conn.execute("SELECT ID FROM vMovement WHERE catalog = 'BWV' AND catalog_number = ? AND ordinal = ?",
                        (number, int(ordinal))).fetchall()
    assert len(rows) == 1, f"BWV {triple}: {len(rows)} preferred movements in canonical.db, not one"
    return int(rows[0][0])


def _segments(conn: sqlite3.Connection, movement: int) -> list[tuple[list[Note], tuple[int, int], int]]:
    """(notes, metre, bars before) per metre segment: ONE line with chords intact and Fraction onsets."""
    grid = movement_grid(conn, movement)
    segments = grid.metre.segments
    streams, _refused = signed_streams(conn, movement, grid=grid, metre=(segments[0].num, segments[0].den))
    pitches: dict[Fraction, set[int]] = {}
    last: dict[Fraction, Fraction] = {}
    for stream in streams.values():
        for note in stream:
            pitches.setdefault(note.onset, set()).add(note.pitch)
            last[note.onset] = max(last.get(note.onset, Fraction(0)), note.duration)
    out = []
    for index, segment in enumerate(segments):
        lo = Fraction(segment.at_whole)
        hi = Fraction(segments[index + 1].at_whole) if index + 1 < len(segments) else None
        onsets = sorted(o for o in pitches if o >= lo and (hi is None or o < hi))
        notes = []
        for k, onset in enumerate(onsets):
            end = onsets[k + 1] if k + 1 < len(onsets) else (hi if hi is not None else onset + last[onset])
            notes.extend(Note(pitch=p, onset=onset - lo, duration=end - onset, voice=0, degree=1)
                         for p in sorted(pitches[onset]))
        assert all(isinstance(n.onset, Fraction) and isinstance(n.duration, Fraction) for n in notes)
        out.append((notes, (segment.num, segment.den), segment.bars_before))
    return out


def _faults(conn: sqlite3.Connection, triple: str, *, open_strings: bool) -> dict[tuple[str, str], list[int]]:
    """Every fault the real check_piece reports on the movement, as (severity, kind) -> the bars they start in: on
    the final gate's pair input of the solo formation a composed solo line is scored on (`solo_1`)."""
    scoring = a_lines_scoring(stems=(_INSTRUMENT[triple],))
    found: dict[tuple[str, str], list[int]] = {}
    for notes, metre, before in _segments(conn, _movement(conn, triple)):
        faults = _check_piece(notes=notes, metre=metre, voice_ranges=scoring.voice_compass(),
                              pairs=formation_scope(load_formation("solo_1")),
                              open_strings=scoring.voice_open_strings() if open_strings else None)
        for fault in faults:
            bar = int(fault.onset // bar_length(metre=metre)) + 1 + before
            found.setdefault((fault.severity, fault.kind), []).append(bar)
    return {key: sorted(bars) for key, bars in found.items()}


def _read(db: str) -> dict[str, dict[tuple[str, str], list[int]]]:
    """Every movement's faults, from the DB opened read-only."""
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    return {triple: _faults(conn, triple, open_strings=True) for triple in _F3 + _CELLO}


Measured = dict[str, dict[tuple[str, str], list[int]]]


@pytest.fixture(scope="module")
def measured_cache() -> dict[str, Measured]:
    """One read of the twelve movements per module, keyed by the DB path."""
    return {}


def _measured(db: str, cache: dict[str, Measured]) -> Measured:
    if db not in cache:
        cache[db] = _read(db)
    return cache[db]


@pytest.mark.parametrize("triple", _F3 + _CELLO)
def check_each_movement_faults_exactly_as_s7_8_states(triple: str, canonical_db: str,
                                                      measured_cache: dict[str, Measured]) -> None:
    """Every fault of every kind, bar for bar: nothing missing, nothing extra."""
    found = _measured(canonical_db, measured_cache)[triple]
    distinct = {key: sorted(set(bars)) for key, bars in found.items()}
    assert distinct == {key: sorted(set(bars)) for key, bars in _FAULTS[triple].items()}, (
        f"BWV {triple}: the checker reports {found}, S7.8 states {_FAULTS[triple]} -- HARD STOP 6: explain, "
        f"never adjust")
    for (severity, kind), bars in found.items():
        assert len(bars) == _COUNTS.get((triple, kind), len(_FAULTS[triple][(severity, kind)])), (
            f"BWV {triple}: {len(bars)} {kind} faults, S7.8 states {_COUNTS.get((triple, kind))}")


@pytest.mark.parametrize("family", list(_TOTALS), ids=["F3", "cello"])
def check_each_family_totals_s7_8(family: tuple[str, ...], canonical_db: str,
                                  measured_cache: dict[str, Measured]) -> None:
    """The family totals the laws and specs cite (D019, piece_checker.md), by kind."""
    measured = _measured(canonical_db, measured_cache)
    totals: Counter[str] = Counter()
    for triple in family:
        totals.update({kind: len(bars) for (_severity, kind), bars in measured[triple].items()})
    assert {kind: totals[kind] for kind in _TOTALS[family]} == _TOTALS[family]


@pytest.mark.parametrize("family", list(_TOTALS_BEFORE_P1), ids=["F3", "cello"])
def check_p1_is_what_clears_the_open_string_bariolage(family: tuple[str, ...], canonical_db: str) -> None:
    """With P1 withheld (no open strings) the same runs fire plus exactly the bariolage P1 exempts: F3 5 -> 3 and the
    cello 10 -> 8 are P1's doing and nothing else's."""
    conn = sqlite3.connect(f"file:{canonical_db}?mode=ro", uri=True)
    before = {t: _faults(conn, t, open_strings=False).get(("error", "literal_repeat"), []) for t in family}
    assert {t: bars for t, bars in before.items() if bars} == {t: _BEFORE_P1[t] for t in family if t in _BEFORE_P1}
    assert sum(len(bars) for bars in before.values()) == _TOTALS_BEFORE_P1[family]
