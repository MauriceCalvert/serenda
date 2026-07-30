"""Phase 2 -- movements, windows, and the boundaries the design refuses to guess.

The old splitter shipped because nothing could reject a non-split (spec S1.6). These
checks therefore pin BOTH directions: the evidence that must produce a window, and
the absence of evidence that must produce a REPORT instead of an invented one.
"""
from __future__ import annotations

import os

import mido

from canonical_fixture import RAN_AT, fresh_db, make_file, off, on
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.midi_load.load_source import load_file
from corpus.tools.canonical.movement_segment import segment_all
from corpus.tools.canonical.segment_plan import MarkerRow, plan_marker_windows, usable_markers
from corpus.tools.canonical.source_names import SourceName, load_movement_rules

_HERE = os.path.dirname(os.path.abspath(__file__))
_RULES_PATH = os.path.normpath(os.path.join(
    _HERE, "..", "..", "src", "corpus", "tools", "canonical", "movement_rules.yaml"))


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
        "e.tick_hi, e.notes, e.tracks FROM tMovement m "
        "JOIN tEncoding e ON e.movement = m.ID").fetchone()
    assert row == (1, "filename", 0.95, 0, 481, 1, 1)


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


def check_unidentified_source_is_reported_never_invented(tmp_path) -> None:
    """A filename citing NO catalogue at all -- the corpus's Beethoven ringer is the
    real instance. Since D1 identifies Wq/H/F/Anh, the unidentified set is now exactly
    the files that name nothing, and those must still yield no movement rather than a
    guessed one."""
    conn = fresh_db()
    _load(conn, tmp_path, name="6610d_rondo_a_capriccio_129_(nc)smythe.mid",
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


# --- the refusal must be RECORDED, not merely logged -------------------------------
# Each of the three paths that ends with "this source gets no encoding" writes its
# reason to tSource. Before this, the reason lived in a local list that reached a
# logger and then died with the build, so the corpus knew THAT a source was refused
# and never why.

def check_unidentified_source_records_its_reject_on_the_source(tmp_path) -> None:
    conn = fresh_db()
    _load(conn, tmp_path, name="6610d_rondo_a_capriccio_129_(nc)smythe.mid",
          tracks=[[on(60), off(60, t=480)]])
    report = _segment(conn)
    assert len(report.unidentified) == 1
    assert conn.execute(
        "SELECT kind, detail <> '', stamp IS NOT NULL FROM tSegmentReject"
    ).fetchone() == ("unidentified", 1, 1)


def check_unsegmented_source_records_the_planner_own_reason(tmp_path) -> None:
    """The detail is the planner's sentence, not a generic label: "combined: ..." is
    what tells an operator the file is a whole suite with no usable boundaries."""
    conn = fresh_db()
    _work(conn, number="806", title="English Suite No.1 in A major")
    _load(conn, tmp_path, name="English Suite No.1 in A_BWV806.mid",
          tracks=[[on(60), off(60, t=480)]])
    _segment(conn)
    kind, detail = conn.execute(
        "SELECT kind, detail FROM tSegmentReject").fetchone()
    assert kind == "unsegmented"
    assert "combined" in detail


def check_a_source_whose_windows_all_hold_no_notes_records_a_reject(tmp_path) -> None:
    """The third path: identified AND planned, but every window turned out empty.
    It produced no log line at all before -- it is not even in the SegmentReport."""
    conn = fresh_db()
    _work(conn, number="846", title="Prelude")
    _load(conn, tmp_path, name="bwv0846_01.mid",
          tracks=[[mido.MetaMessage("marker", text="empty", time=480)]])
    report = _segment(conn)
    assert len(report.empty_windows) == 1
    assert conn.execute("SELECT kind, detail FROM tSegmentReject").fetchone() == (
        "empty_windows", "every planned window held no notes")


def check_a_segmented_source_is_left_unstamped(tmp_path) -> None:
    """REJECT fixture for the recorder itself. A column stamped on every source
    would carry no information; only a refusal may write it."""
    conn = fresh_db()
    _work(conn, number="846", title="Prelude and Fugue")
    _load(conn, tmp_path, name="bwv0846_01.mid", tracks=[[on(60), off(60, t=480)]])
    _segment(conn)
    assert conn.execute("SELECT COUNT(*) FROM tSegmentReject").fetchone() == (0,)
