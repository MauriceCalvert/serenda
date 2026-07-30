"""S11 loader battery -- note pairing (spec S8 clauses 2, 4, 5, 6, 8).

Each check pins a contract row of the S11 fixture table. Where the OLD loader has a
defined behaviour the fixture is constructed to fail against it (it kept one note of a
re-onset pair, dropped zero-length notes, skipped channel 9, left hanging notes
unmarked); the v=0 and orphan rows pin NEW contract surface (E007).
"""
from __future__ import annotations

import mido

from canonical_fixture import event_rows, load_fixture, note_rows, off, on


def check_same_channel_reonset_truncates_and_keeps_both(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=240), off(60, t=240)]])
    assert note_rows(conn) == [
        (60, 0, 0, 240, None, "overlap_truncated"),
        (60, 0, 240, 480, None, None)]


def check_cross_channel_unison_is_two_independent_notes(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60, ch=0), on(60, ch=1), off(60, t=480, ch=0), off(60, ch=1)]])
    assert note_rows(conn) == [
        (60, 0, 0, 480, None, None),
        (60, 1, 0, 480, None, None)]


def check_velocity_zero_note_on_closes_cleanly(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=480, vel=0)]])
    assert note_rows(conn) == [(60, 0, 0, 480, None, None)]


def check_orphan_note_off_becomes_event_not_note(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[off(64, t=100)]])
    assert note_rows(conn) == []
    assert (("orphan_note_off", 100, 0, 64, None, None)
            in event_rows(conn))


def check_orphan_velocity_zero_note_on_is_also_an_orphan(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(72, t=50, vel=0)]])
    assert note_rows(conn) == []
    assert (("orphan_note_off", 50, 0, 72, None, None)
            in event_rows(conn))


def check_hanging_note_closes_at_its_own_chunks_end(tmp_path) -> None:
    # Two chunks with different end ticks: the hanging note in chunk 0 must close at
    # chunk 0's end (960), never at the file's furthest tick (1920).
    conn = load_fixture(tmp_path, tracks=[
        [on(60), mido.MetaMessage("marker", text="pad", time=960)],
        [on(62), off(62, t=1920)]])
    assert note_rows(conn) == [
        (60, 0, 0, 960, None, "hanging"),
        (62, 0, 0, 1920, None, None)]


def check_file_given_zero_length_note_is_kept_as_junk(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=0)]])
    assert note_rows(conn) == [(60, 0, 0, 0, "zero_duration", None)]


def check_same_tick_reonset_is_doubt_never_zero_duration_junk(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=0), off(60, t=480)]])
    assert note_rows(conn) == [
        (60, 0, 0, 0, None, "overlap_truncated"),
        (60, 0, 0, 480, None, None)]


def check_channel_nine_note_is_kept_and_marked_percussion(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(36, ch=9), off(36, t=480, ch=9)]])
    assert note_rows(conn) == [(36, 9, 0, 480, "percussion", None)]


def check_junk_and_release_doubt_are_exclusive_junk_wins(tmp_path) -> None:
    # A hanging percussion note: junk names why it must not sound; the unreliable gate
    # of a note that must not sound is moot (S5) -- and the schema CHECK forbids both.
    conn = load_fixture(tmp_path, tracks=[[
        on(36, ch=9), mido.MetaMessage("marker", text="pad", time=960)]])
    assert note_rows(conn) == [(36, 9, 0, 960, "percussion", None)]


def check_ticks_stored_unchanged_across_ppq(tmp_path) -> None:
    for ppq in (96, 480, 960):
        conn = load_fixture(tmp_path, tracks=[[
            on(60, t=ppq * 3), off(60, t=ppq)]], ppq=ppq)
        assert note_rows(conn) == [(60, 0, ppq * 3, ppq * 4, None, None)]
        assert conn.execute("SELECT ppq FROM tSource").fetchone() == (ppq,)


def check_no_derived_column_is_written_at_load(tmp_path) -> None:
    # A piece in 3/8: the old loader computed bars as 4/4; phase 0 computes NOTHING.
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=8),
        on(60), off(60, t=240), on(62), off(62, t=240)]])
    # `voice` is not in this list because the column does not exist (spec S4a): line
    # inference is not a later pass the loader must leave alone, it is refused outright.
    derived = conn.execute(
        "SELECT COUNT(*) FROM tNote WHERE bar IS NOT NULL OR beat IS NOT NULL "
        "OR rawOffset IS NOT NULL OR Offset IS NOT NULL OR Duration IS NOT NULL "
        "OR durationDoubt IS NOT NULL").fetchone()[0]
    assert derived == 0
