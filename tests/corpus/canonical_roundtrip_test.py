"""The loader battery -- loud rejection, tick-exact recovery, byte-identical re-load.

The determinism gate compares EVERY table including ids: `ran_at` is injected, so two
loads of one file are exact duplicates. The real-corpus check pins the reference numbers
for bwv0846_01.mid: 549 sounding note_ons, on THREE actuators.

The old reference said 37, which was the chunk count. Measured: that file has 37 chunks
of which 34 carry no note at all, and its 549 notes sit on exactly three (track, channel)
pairs -- (4,11), (5,12), (6,13). Three producers of sound in a WTC prelude, and 34 chunks
of transport. Which is the elision's whole point (E5/E6): the corpus counts what makes
sound, not how the file was packed.

The table roster shrank with the model. tSource/tTrack/tEvent/tTempo are gone -- transport
does not enter the corpus -- and what replaces them on the determinism gate is the chain
the loader now writes.
"""
from __future__ import annotations

import os
import sqlite3

import mido
import pytest

from canonical_fixture import (RAN_AT, load_fixture, load_path, make_file, off, on)

_BWV0846_01 = r"E:\Music\midi\Bach\bwv0846_01.mid"

_TABLES = ("tFile", "tMovement", "tMovementMetre", "tActuator", "tActuatorInstrument",
           "tNote", "tNoteJunk", "tNoteReleaseDoubt", "tDerivation")


def _dump(conn: sqlite3.Connection) -> dict[str, list[tuple]]:
    return {t: conn.execute(f"SELECT * FROM {t} ORDER BY rowid").fetchall()
            for t in _TABLES}


def _load_path(path: str) -> sqlite3.Connection:
    return load_path(path)


def check_smpte_division_is_rejected_naming_the_file(tmp_path) -> None:
    path = str(tmp_path / "smpte.mid")
    header = b"MThd" + (6).to_bytes(4, "big") + (0).to_bytes(2, "big") \
        + (1).to_bytes(2, "big") + bytes([0xE7, 0x28])
    with open(path, "wb") as handle:
        handle.write(header + b"MTrk" + (0).to_bytes(4, "big"))
    with pytest.raises(AssertionError, match="SMPTE"):
        _load_path(path)


def check_garbage_file_fails_loudly_naming_the_file(tmp_path) -> None:
    path = str(tmp_path / "garbage.mid")
    with open(path, "wb") as handle:
        handle.write(b"not a midi file at all")
    with pytest.raises(AssertionError, match="garbage.mid"):
        _load_path(path)


def check_truncated_header_fails_loudly(tmp_path) -> None:
    path = str(tmp_path / "stub.mid")
    with open(path, "wb") as handle:
        handle.write(b"MTh")
    with pytest.raises(AssertionError, match="stub.mid"):
        _load_path(path)


def check_a_chunk_beyond_the_declared_count_is_refused(tmp_path) -> None:
    """REJECT: a reader stops at ntrks, so an extra chunk would vanish in silence --
    the exact loss invariant 1 forbids."""
    path = make_file(str(tmp_path / "extra.mid"), tracks=[[on(60), off(60, t=480)]])
    with open(path, "rb") as handle:
        data = bytearray(handle.read())
    empty_chunk = b"MTrk" + (4).to_bytes(4, "big") + bytes([0x00, 0xFF, 0x2F, 0x00])
    with open(path, "wb") as handle:
        handle.write(bytes(data) + empty_chunk)
    with pytest.raises(AssertionError, match="declares"):
        _load_path(path)


def check_hanging_notes_close_in_a_defined_order(tmp_path) -> None:
    """Two hanging notes in one chunk share a release tick, so nothing in the file
    orders them; the loader sorts by (channel, pitch) rather than leaving the order
    to a dict, which another conforming reader would not reproduce."""
    conn = load_fixture(tmp_path, tracks=[[
        on(67), on(62), on(59), mido.MetaMessage("marker", text="pad", time=960)]])
    assert [r[0] for r in conn.execute(
        "SELECT midiNote FROM tNote ORDER BY ID")] == [59, 62, 67]


def check_tick_exact_recovery(tmp_path) -> None:
    conn = load_fixture(tmp_path, tracks=[[
        on(60, t=7), off(60, t=11), on(62, t=13), off(62, t=17)]])
    assert conn.execute(
        "SELECT onset_tick, release_tick FROM tNote ORDER BY ID").fetchall() == [
        (7, 18), (31, 48)]


def check_byte_identical_reload_including_ids(tmp_path) -> None:
    path = make_file(str(tmp_path / "twice.mid"), tracks=[
        [mido.MetaMessage("set_tempo", tempo=500000),
         on(60), off(60, t=480), on(60, t=0), off(60, t=240)],
        [on(48, ch=1), off(48, t=960, ch=1)]])
    first, second = _dump(_load_path(path)), _dump(_load_path(path))
    assert first == second


@pytest.mark.skipif(not os.path.isfile(_BWV0846_01),
                    reason="real source corpus not present on this machine")
def check_real_corpus_no_silent_loss_reference() -> None:
    """No note is lost. The NOTE count is the claim; the actuator count is the elision
    reporting how many things in that file actually sound."""
    conn = _load_path(_BWV0846_01)
    actuators = conn.execute("SELECT COUNT(*) FROM tActuator").fetchone()[0]
    notes = conn.execute("SELECT COUNT(*) FROM tNote").fetchone()[0]
    assert (actuators, notes) == (3, 549)
