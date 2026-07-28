"""S11 loader battery -- chunks, meta tables and the OPEN tEvent roster (S8 clauses 1, 7).

The old loader dropped empty chunks, averaged the tempo map to one number, kept only
the first time signature, and discarded every marker/lyric/cue/CC/bend; each fixture
here fails against that behaviour (E007).
"""
from __future__ import annotations

import mido

from canonical_fixture import event_rows, load_fixture, off, on


def check_every_chunk_becomes_a_track_row(tmp_path) -> None:
    tracks = [[on(60), off(60, t=480)] if i < 3 else [] for i in range(37)]
    conn = load_fixture(tmp_path, tracks=tracks)
    total, junk = conn.execute(
        "SELECT COUNT(*), COUNT(junk_reason) FROM tTrack").fetchone()
    assert (total, junk) == (37, 34)


def check_conductor_tempo_map_survives_entirely(tmp_path) -> None:
    conductor = [mido.MetaMessage("set_tempo", tempo=500000 + i, time=1)
                 for i in range(270)]
    conn = load_fixture(tmp_path, tracks=[conductor])
    rows = conn.execute(
        "SELECT seq, at_tick, usec_per_quarter FROM tTempo ORDER BY seq").fetchall()
    assert len(rows) == 270
    assert rows[0] == (0, 1, 500000)
    assert rows[269] == (269, 270, 500269)
    assert conn.execute("SELECT junk_reason FROM tTrack").fetchone() == ("meta_only",)


def check_every_time_signature_survives(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=8),
        mido.MetaMessage("time_signature", numerator=4, denominator=4, time=960)]])
    assert conn.execute(
        "SELECT at_tick, num, den FROM tTimeSignature ORDER BY seq").fetchall() == [
        (0, 3, 8), (960, 4, 4)]


def check_conflicting_same_tick_tempos_both_survive_in_file_order(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("set_tempo", tempo=500000),
        mido.MetaMessage("set_tempo", tempo=600000)]])
    assert conn.execute(
        "SELECT at_tick, usec_per_quarter FROM tTempo ORDER BY seq").fetchall() == [
        (0, 500000), (0, 600000)]


def check_key_signatures_survive_as_spelt(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("key_signature", key="F#m"),
        mido.MetaMessage("key_signature", key="D", time=960)]])
    assert conn.execute(
        "SELECT at_tick, key FROM tKeySignature ORDER BY seq").fetchall() == [
        (0, "F#m"), (960, "D")]


def check_text_class_events_all_get_rows(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("marker", text="Allegro"),
        mido.MetaMessage("lyrics", text="la"),
        mido.MetaMessage("cue_marker", text="cue1"),
        mido.MetaMessage("copyright", text="(c) nobody"),
        mido.MetaMessage("instrument_name", name="Cembalo")]])
    kinds = [(r[0], r[5]) for r in event_rows(conn)]
    assert kinds == [("marker", "Allegro"), ("lyric", "la"), ("cue", "cue1"),
                     ("copyright", "(c) nobody"), ("instrument_name", "Cembalo")]


def check_cc64_and_pitch_bend_get_rows(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.Message("control_change", control=64, value=127, channel=0),
        mido.Message("pitchwheel", pitch=100, channel=0, time=10)]])
    assert event_rows(conn) == [
        ("control_change", 0, 0, 64, 127, None),
        ("pitch_bend", 10, 0, 100, None, None)]


def check_mid_track_program_change_pair_both_survive(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.Message("program_change", program=6, channel=0),
        on(60, t=10), off(60, t=480),
        mido.Message("program_change", program=7, channel=0, time=10)]])
    programs = [r for r in event_rows(conn) if r[0] == "program_change"]
    assert programs == [("program_change", 0, 0, 6, None, None),
                        ("program_change", 500, 0, 7, None, None)]


def check_track_name_is_convenience_copy_plus_event_row(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("track_name", name="Violino I"),
        mido.MetaMessage("track_name", name="renamed later", time=5)]])
    assert conn.execute("SELECT name FROM tTrack").fetchone() == ("Violino I",)
    names = [r[5] for r in event_rows(conn) if r[0] == "track_name"]
    assert names == ["Violino I", "renamed later"]


def check_soundless_chunk_reasons_split_meta_only_vs_no_notes(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[
        [mido.MetaMessage("set_tempo", tempo=500000)],
        [],
        [mido.Message("control_change", control=7, value=100, channel=0)]])
    assert conn.execute(
        "SELECT number, junk_reason FROM tTrack ORDER BY number").fetchall() == [
        (0, "meta_only"), (1, "no_notes"), (2, "no_notes")]
