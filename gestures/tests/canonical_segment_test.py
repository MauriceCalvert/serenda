"""Phase 2 -- movements, windows, and the boundaries the design refuses to guess.

The old splitter shipped because nothing could reject a non-split (spec S1.6). These
checks therefore pin BOTH directions: the evidence that must produce a window, and
the absence of evidence that must produce a REPORT instead of an invented one.
"""
from __future__ import annotations

import os

import mido

from canonical_fixture import RAN_AT, fresh_db, make_file, off, on
from tools.canonical.canonical_dbio import mint_derivation
from tools.canonical.midi_load.load_source import load_file
from tools.canonical.movement_segment import segment_all
from tools.canonical.segment_plan import MarkerRow, plan_marker_windows, usable_markers
from tools.canonical.source_names import SourceName, load_movement_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES_PATH = os.path.normpath(os.path.join(
    _HERE, "..", "tools", "canonical", "movement_rules.yaml"))


def _rules():
    return load_movement_rules(_RULES_PATH)


def _work(conn, *, number: str, title: str) -> int:
    cur = conn.execute(
        "INSERT INTO tWork (catalog, catalog_number, variant, title) "
        "VALUES ('BWV', ?, '', ?)", (number, title))
    return int(cur.lastrowid)


def _load(conn, tmp_path, *, name: str, tracks) -> None:
    path = make_file(str(tmp_path / name), tracks=tracks)
    derivation = mint_derivation(conn, pass_name="load", version="test",
                                 ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)


def _segment(conn):
    return segment_all(conn, rules_path=_RULES_PATH, ran_at=RAN_AT)


def check_filename_ordinal_becomes_a_movement_over_the_whole_source(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="846", title="Prelude and Fugue")
    _load(conn, tmp_path, name="bwv0846_01.mid",
          tracks=[[on(60), off(60, t=480)]])
    report = _segment(conn)
    assert (report.movements, report.encodings) == (1, 1)
    row = conn.execute(
        "SELECT m.ordinal, m.boundary_authority, m.boundary_confidence, e.tick_lo, "
        "e.tick_hi, e.notes, e.tracks, e.voices FROM tMovement m "
        "JOIN tEncoding e ON e.movement = m.ID").fetchone()
    assert row == (1, "filename", 0.95, 0, 481, 1, 1, None)


def check_ordinal_gaps_are_legal_and_never_renumbered(tmp_path) -> None:
    """BWV147 exists in the sources only as movement 10 (S10.4: identity, not
    sequence). A build that renumbered it to 1 would re-key everything the day a
    fuller source landed."""
    conn = fresh_db()
    _work(conn, number="147", title="Cantata Herz und Mund")
    _load(conn, tmp_path, name="bwv0147_10.mid", tracks=[[on(60), off(60, t=480)]])
    _segment(conn)
    assert conn.execute("SELECT ordinal FROM tMovement").fetchall() == [(10,)]


def check_zero_suffix_shifts_the_whole_series(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="988", title="Goldberg Variations")
    for name in ("bwv0988_00.mid", "bwv0988_01.mid"):
        _load(conn, tmp_path, name=name, tracks=[[on(60), off(60, t=480)]])
    _segment(conn)
    assert conn.execute(
        "SELECT ordinal FROM tMovement ORDER BY ordinal").fetchall() == [(1,), (2,)]


def check_suffixless_single_movement_work_becomes_ordinal_one(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="847", title="Prelude and Fugue in C minor")
    _load(conn, tmp_path, name="Prelude and Fugue, BWV847.mid",
          tracks=[[on(60), off(60, t=480)]])
    _segment(conn)
    assert conn.execute(
        "SELECT ordinal, boundary_authority, boundary_confidence "
        "FROM tMovement").fetchone() == (1, "catalogue", 0.8)


def check_suffixless_multi_movement_work_is_not_claimed_as_movement_one(
        tmp_path) -> None:
    """REJECT: a Suite's suffix-less file is a COMBINED encoding, not movement 1."""
    conn = fresh_db()
    _work(conn, number="806", title="English Suite No.1 in A major")
    _load(conn, tmp_path, name="English Suite No.1 in A_BWV806.mid",
          tracks=[[on(60), off(60, t=480)]])
    report = _segment(conn)
    assert report.movements == 0
    assert len(report.unsegmented) == 1
    assert "combined" in report.unsegmented[0]


def check_a_sibling_with_an_ordinal_blocks_the_single_movement_claim(
        tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="877", title="Prelude and Fugue No.8")
    _load(conn, tmp_path, name="WTC2, BWV877 - 1.Prelude.mid",
          tracks=[[on(60), off(60, t=480)]])
    _load(conn, tmp_path, name="WTC2, BWV877.mid", tracks=[[on(62), off(62, t=480)]])
    report = _segment(conn)
    assert report.movements == 1
    assert any("combined" in u for u in report.unsegmented)


def check_markers_window_a_combined_source(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="1029", title="Gamba Sonata")
    _load(conn, tmp_path, name="Gamba Sonata, BWV1029.mid", tracks=[[
        mido.MetaMessage("marker", text="Vivace"), on(60), off(60, t=480),
        mido.MetaMessage("marker", text="Adagio"), on(62), off(62, t=480),
        mido.MetaMessage("marker", text="Allegro"), on(64), off(64, t=480)]])
    report = _segment(conn)
    assert (report.movements, report.encodings) == (3, 3)
    rows = conn.execute(
        "SELECT m.ordinal, m.title, m.boundary_authority, e.tick_lo, e.tick_hi, "
        "e.notes FROM tMovement m JOIN tEncoding e ON e.movement = m.ID "
        "ORDER BY m.ordinal").fetchall()
    assert [(r[0], r[1], r[2], r[5]) for r in rows] == [
        (1, "Vivace", "midi_marker", 1), (2, "Adagio", "midi_marker", 1),
        (3, "Allegro", "midi_marker", 1)]
    assert rows[0][4] == rows[1][3] and rows[1][4] == rows[2][3]


def check_junk_markers_never_open_a_window() -> None:
    """REJECT: the corpus's marker namespace holds adverts and form labels."""
    markers = (MarkerRow(at_tick=0, text="MIDISCAN v2.51"),
               MarkerRow(at_tick=100, text="A"), MarkerRow(at_tick=200, text="/"),
               MarkerRow(at_tick=300, text="Allemande"))
    kept = usable_markers(markers, rules=_rules())
    assert [m.text for m in kept] == ["Allemande"]


def check_one_marker_is_a_label_not_a_boundary() -> None:
    name = SourceName(path="x.mid", number="806", letter="", ordinal=None,
                      authority="", confidence=0.0, title="", shift_group="")
    plan = plan_marker_windows(name=name, markers=(MarkerRow(at_tick=0, text="Aria"),),
                               max_tick=960, confidence=0.7, expected=None)
    assert not plan.claims
    assert "no usable markers" in plan.unsegmented_reason


def check_marker_count_must_match_an_attested_movement_count() -> None:
    name = SourceName(path="x.mid", number="806", letter="", ordinal=None,
                      authority="", confidence=0.0, title="", shift_group="")
    markers = (MarkerRow(at_tick=0, text="Prelude"),
               MarkerRow(at_tick=480, text="Fugue"))
    plan = plan_marker_windows(name=name, markers=markers, max_tick=960,
                               confidence=0.7, expected=4)
    assert not plan.claims
    assert "attested" in plan.unsegmented_reason


def check_unidentified_source_is_reported_never_invented(tmp_path) -> None:
    conn = fresh_db()
    _load(conn, tmp_path, name="12 Polonaises for keyboard_F.12 - No.2 in G.mid",
          tracks=[[on(60), off(60, t=480)]])
    report = _segment(conn)
    assert report.movements == 0 and len(report.unidentified) == 1
    assert conn.execute("SELECT COUNT(*) FROM tEncoding").fetchone()[0] == 0


def check_highest_confidence_attestation_names_the_movement(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="806", title="English Suite No.1")
    _load(conn, tmp_path, name="bwv806a.mid", tracks=[[on(60), off(60, t=480)]])
    _load(conn, tmp_path, name="English Suite No.1_BWV806 - 1.Prelude.mid",
          tracks=[[on(62), off(62, t=480)]])
    report = _segment(conn)
    assert (report.movements, report.encodings) == (1, 2)
    assert conn.execute(
        "SELECT title, boundary_confidence FROM tMovement").fetchone() == (
        "1.Prelude", 0.95)


def check_a_movement_whose_window_holds_no_notes_does_not_survive(tmp_path) -> None:
    conn = fresh_db()
    _work(conn, number="846", title="Prelude")
    _load(conn, tmp_path, name="bwv0846_01.mid",
          tracks=[[mido.MetaMessage("marker", text="empty", time=480)]])
    report = _segment(conn)
    assert (report.movements, report.encodings) == (0, 0)
    assert conn.execute("SELECT COUNT(*) FROM tMovement").fetchone()[0] == 0
