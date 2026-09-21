"""The loader battery -- note pairing.

Each check pins one contract row. Where the OLD loader had a defined behaviour the
fixture is constructed to fail against it (it kept one note of a re-onset pair, dropped
zero-length notes, skipped channel 9, left hanging notes unmarked).

Two things moved with the entity model and are visible in every assertion here:

  * the second field of `note_rows` is the ACTUATOR ORDINAL, not the channel. `(track,
    channel)` is elided at load and dropped (E5/E6), and the actuator carries the same
    distinction at the level the model keeps -- two channels in one track are actuators
    1 and 2. Asserting on a channel would assert on a coordinate the corpus refuses to
    hold.
  * an orphan note-off leaves NO trace. It used to become a tEvent row; there is no
    tEvent, because transport does not enter the model (E5). The substantive claim --
    that it produces no NOTE -- is unchanged and is what these checks pin.
"""
from __future__ import annotations

import mido

from canonical_fixture import load_fixture, note_rows, off, on


def check_same_channel_reonset_truncates_and_keeps_both(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=240), off(60, t=240)]])
    assert note_rows(conn) == [
        (60, 1, 0, 240, None, "overlap_truncated"),
        (60, 1, 240, 480, None, None)]


def check_cross_channel_unison_is_two_actuators(tmp_path) -> None:
    """One track, two channels: E6's rule makes them two actuators, so the unison is
    two independent notes and not one note read twice."""
    conn = load_fixture(tmp_path, tracks=[[
        on(60, ch=0), on(60, ch=1), off(60, t=480, ch=0), off(60, ch=1)]])
    assert note_rows(conn) == [
        (60, 1, 0, 480, None, None),
        (60, 2, 0, 480, None, None)]


def check_cross_track_unison_on_one_channel_keeps_both_notes(tmp_path) -> None:
    """SPEC section 8 clause 4, and the fixture it never had (#0471).

    Two chunks both using channel 0 must not truncate each other's unisons: pairing state
    is per CHUNK, so the second voice's note is not a re-onset of the first. This is the
    sinfonia case exactly -- BWV 789 and BWV 801 write all three voices on channel 0 of
    three separate tracks -- and #0471 alleged the corpus loses one of them there. It does
    not, and this is what says so out loud from now on.
    """
    conn = load_fixture(tmp_path, tracks=[
        [on(64, ch=0), off(64, t=480, ch=0)],
        [on(64, ch=0), off(64, t=480, ch=0)]])
    assert note_rows(conn) == [
        (64, 1, 0, 480, None, None),
        (64, 2, 0, 480, None, None)]


def check_a_coincident_note_stays_on_the_stream_that_wrote_it(tmp_path) -> None:
    """A note's actuator is the (track, channel) the FILE wrote it on. Nothing else.

    #0471 inferred from four sinfonias that "the loader's note-to-actuator split resolves
    shared or coincident notes by track order, not by the voice that owns them". There is
    no such resolution to get wrong: `NotePairer` never alters a note's chunk index and
    `plan_actuators` groups strictly by each note's own pair. This pins that, against the
    shape most likely to tempt a future rewrite -- the lower stream sounding ABOVE the
    upper one at a coincident onset. Register may not move a note between actuators;
    deciding which voice owns a note is voice separation, which is REFUSED work.
    """
    conn = load_fixture(tmp_path, tracks=[
        [on(60, ch=0), off(60, t=480, ch=0)],     # chunk 1 sounds LOW
        [on(72, ch=0), off(72, t=480, ch=0)]])    # chunk 2 sounds HIGH, same onset
    assert note_rows(conn) == [
        (60, 1, 0, 480, None, None),
        (72, 2, 0, 480, None, None)]


def check_velocity_zero_note_on_closes_cleanly(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=480, vel=0)]])
    assert note_rows(conn) == [(60, 1, 0, 480, None, None)]


def check_orphan_note_off_produces_no_note_and_no_actuator(tmp_path) -> None:
    """A file whose only content is an orphan has no sounding note, therefore no
    actuator, therefore no movement -- and the load pass refuses it rather than writing
    an empty one, because an actuator that produces no sound is not an entity."""
    conn = load_fixture(tmp_path, tracks=[[off(64, t=100)], [on(60), off(60, t=480)]])
    assert note_rows(conn) == [(60, 1, 0, 480, None, None)]
    assert conn.execute("SELECT COUNT(*) FROM tActuator").fetchone() == (1,)


def check_orphan_velocity_zero_note_on_is_also_an_orphan(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(72, t=50, vel=0)], [on(60), off(60, t=480)]])
    assert note_rows(conn) == [(60, 1, 0, 480, None, None)]


def check_hanging_note_closes_at_its_own_chunks_end(tmp_path) -> None:
    # Two chunks with different end ticks: the hanging note in chunk 0 must close at
    # chunk 0's end (960), never at the file's furthest tick (1920).
    conn = load_fixture(tmp_path, tracks=[
        [on(60), mido.MetaMessage("marker", text="pad", time=960)],
        [on(62), off(62, t=1920)]])
    assert note_rows(conn) == [
        (60, 1, 0, 960, None, "hanging"),
        (62, 2, 0, 1920, None, None)]


def check_file_given_zero_length_note_is_kept_as_junk(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[on(60), off(60, t=0)]])
    assert note_rows(conn) == [(60, 1, 0, 0, "zero_duration", None)]


def check_same_tick_reonset_is_doubt_never_zero_duration_junk(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60), on(60, t=0), off(60, t=480)]])
    assert note_rows(conn) == [
        (60, 1, 0, 0, None, "overlap_truncated"),
        (60, 1, 0, 480, None, None)]


def check_channel_nine_note_is_kept_and_marked_percussion(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(36, ch=9), off(36, t=480, ch=9)]])
    assert note_rows(conn) == [(36, 1, 0, 480, "percussion", None)]


def check_junk_and_release_doubt_are_exclusive_junk_wins(tmp_path) -> None:
    # A hanging percussion note: junk names why it must not sound; the unreliable gate
    # of a note that must not sound is moot -- and certify inv 2 forbids both.
    conn = load_fixture(tmp_path, tracks=[[
        on(36, ch=9), mido.MetaMessage("marker", text="pad", time=960)]])
    assert note_rows(conn) == [(36, 1, 0, 960, "percussion", None)]


def check_ticks_stored_unchanged_across_ppq(tmp_path) -> None:
    for ppq in (96, 480, 960):
        conn = load_fixture(tmp_path, tracks=[[
            on(60, t=ppq * 3), off(60, t=ppq)]], ppq=ppq)
        assert note_rows(conn) == [(60, 1, ppq * 3, ppq * 4, None, None)]
        assert conn.execute("SELECT ppq FROM tFile").fetchone() == (ppq,)


def check_no_derived_column_is_written_at_load(tmp_path) -> None:
    # A piece in 3/8: the old loader computed bars as 4/4; the load pass computes
    # NOTHING. `voice` is not in this list because the column does not exist -- line
    # inference is not a later pass the loader must leave alone, it is refused outright.
    conn = load_fixture(tmp_path, tracks=[[
        mido.MetaMessage("time_signature", numerator=3, denominator=8),
        on(60), off(60, t=240), on(62), off(62, t=240)]])
    derived = conn.execute(
        "SELECT COUNT(*) FROM tNote WHERE bar IS NOT NULL OR beat IS NOT NULL "
        "OR rawOffset IS NOT NULL OR Offset IS NOT NULL OR Duration IS NOT NULL "
        "OR durationDoubt IS NOT NULL").fetchone()[0]
    assert derived == 0
