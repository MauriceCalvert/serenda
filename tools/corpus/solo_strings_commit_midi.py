"""A committed solo-string source written as bytes: one conductor track, one instrument track.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.3). Type 1 at the source's ppq.
Track 0 carries the identity the build reads and nothing it would misread: a track name in the
auditable `BWV.nnnn/o <Title>` form `plan_titles` reads, the provenance as a text event, the time and
key signatures, and the source's opening tempo (playback only -- the build drops tempo). No markers:
the build reads a marker as a movement boundary. Track 1 is the one actuator: its name, the GM program
(none where the instrument is flagged -- no row means the file names none, never a default), and the
notes on channel 0, a release ordered before an onset at the same tick so each key pairs with its own.
`read_back` re-reads the bytes with the audit's reader, so what is checked is what is on disk.
"""
from __future__ import annotations

import io

import mido

from solo_strings_audit_midi import MidiSource, SourceNote, read_midi

Timed = tuple[int, int, mido.Message]      # (tick, order at that tick, message)
_CHANNEL: int = 0


def _track(events: list[Timed]) -> mido.MidiTrack:
    track, now = mido.MidiTrack(), 0
    for tick, _, msg in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(msg.copy(time=tick - now))
        now = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def _note_events(notes: tuple[SourceNote, ...]) -> list[Timed]:
    events: list[Timed] = []
    for n in notes:
        assert n.release > n.onset, f"a note of no length at tick {n.onset} cannot be written as a strike"
        events.append((n.onset, 3, mido.Message("note_on", channel=_CHANNEL, note=n.pitch, velocity=n.velocity)))
        events.append((n.release, 2, mido.Message("note_off", channel=_CHANNEL, note=n.pitch, velocity=0)))
    return events


def committed_bytes(*, ppq: int, notes: tuple[SourceNote, ...], conductor: list[tuple[int, mido.MetaMessage]],
                    title_name: str, provenance: str, part_name: str, program: int | None) -> bytes:
    head: list[Timed] = [(0, 0, mido.MetaMessage("track_name", name=title_name)),
                         (0, 0, mido.MetaMessage("text", text=provenance))]
    head += [(tick, 1, msg) for tick, msg in conductor]
    part: list[Timed] = [(0, 0, mido.MetaMessage("track_name", name=part_name))]
    if program is not None:
        part.append((0, 1, mido.Message("program_change", channel=_CHANNEL, program=program)))
    midi = mido.MidiFile(type=1, ticks_per_beat=ppq)
    midi.tracks.append(_track(head))
    midi.tracks.append(_track(part + _note_events(notes)))
    buffer = io.BytesIO()
    midi.save(file=buffer)
    return buffer.getvalue()


def read_back(data: bytes, notes: tuple[SourceNote, ...]) -> MidiSource:
    """The written bytes re-read: exactly these notes, one stream, nothing unpaired."""
    source = read_midi(data)
    assert not source.orphan_offs and not source.unreleased, "the committed file pairs every note"
    assert source.notes == tuple(sorted(notes, key=lambda n: (n.onset, n.pitch, n.stream))), (
        "the committed file does not re-read as the notes written")
    return source
