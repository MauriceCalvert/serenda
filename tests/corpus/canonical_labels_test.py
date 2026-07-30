"""Phase 2 -- label windows: the only in-file segmentation (design S2d).

Split from canonical_segment_test at M008. Movement labels live on FOUR meta channels
(marker, cue, lyric, text -- operator ruling 2026-07-28), which is why the junk filter
and the window cap carry the weight here: widening the search without them would let a
per-syllable lyric channel invent hundreds of movements.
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
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)


def _segment(conn):
    return segment_all(conn, rules_path=_RULES_PATH, ran_at=RAN_AT)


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
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    plan = plan_marker_windows(name=name, markers=(MarkerRow(at_tick=0, text="Aria"),),
                               max_tick=960, confidence=0.7, expected=None, cap=96)
    assert not plan.claims
    assert "no usable labels" in plan.unsegmented_reason


def check_marker_count_must_match_an_attested_movement_count() -> None:
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    markers = (MarkerRow(at_tick=0, text="Prelude"),
               MarkerRow(at_tick=480, text="Fugue"))
    plan = plan_marker_windows(name=name, markers=markers, max_tick=960,
                               confidence=0.7, expected=4, cap=96)
    assert not plan.claims
    assert "attested" in plan.unsegmented_reason


def check_a_per_syllable_lyric_channel_is_refused_as_boundaries() -> None:
    """REJECT: widening the label search to four channels brings the lyric channel,
    which carries one event PER SYLLABLE. Without the cap a cantata would be split
    into hundreds of 'movements' and the corpus would look richer for it."""
    name = SourceName(path="x.mid", catalog="BWV", number="806", letter="",
                      ordinal=None, authority="", confidence=0.0, title="",
                      shift_group="")
    syllables = tuple(MarkerRow(at_tick=i * 10, text=f"syl{i}") for i in range(120))
    plan = plan_marker_windows(name=name, markers=syllables, max_tick=9600,
                               confidence=0.7, expected=None, cap=96)
    assert not plan.claims
    assert "exceeds the 96" in plan.unsegmented_reason
