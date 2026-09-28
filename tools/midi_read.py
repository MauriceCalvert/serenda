"""Read a standalone .mid into the notes, header and programs a re-render needs.

Split from `tools/humanise_midi.py` (M008). Each MIDI channel is a voice; the tempo, metre and key come from the
file's meta messages (a later declaration wins, as playback does), each voice's nominal velocity is its most
common note-on velocity, and each voice's General MIDI program is its channel's program_change, where the file
declares one (`programs`; a channel it does not program is absent, never defaulted).
"""
import argparse
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from typing import Callable

import mido
from mido.messages import BaseMessage

from common.domain import Note

_DEFAULT_KEY: str = "C"
_DEFAULT_TEMPO_US: int = 500_000  # 120 bpm
_DEFAULT_METRE: tuple[int, int] = (4, 4)
# A MIDI beat is a quarter note, so a whole note is four of them.
_BEATS_PER_WHOLE: int = 4
_US_PER_MINUTE: int = 60_000_000


@dataclass(frozen=True)
class _Header:
    """What the file's meta messages declare about the piece as a whole. Each
    field defaults to what is assumed when the file declares nothing."""

    tempo_us: int = _DEFAULT_TEMPO_US
    metre: tuple[int, int] = _DEFAULT_METRE
    home_key: str = _DEFAULT_KEY


# The meta dispatch as a rule table rather than an if/elif chain (A001):
# message type -> the _Header field it sets, and how to read its payload.
_HEADER_FIELDS: dict[str, tuple[str, Callable[[BaseMessage], object]]] = {
    "set_tempo": ("tempo_us", lambda m: m.tempo),
    "time_signature": ("metre", lambda m: (m.numerator, m.denominator)),
    "key_signature": ("home_key", lambda m: m.key),
}


class MidiRead(argparse.Namespace):
    notes: list[Note]
    metre: tuple[int, int]
    tempo_bpm: int
    home_key: str
    base_velocity: dict[int, int]
    programs: dict[int, int]


def _absorb_header(*, msg: BaseMessage, header: _Header) -> _Header:
    """*header* with the field *msg* declares replaced, or *header* itself when
    the message declares none. A later declaration wins, as playback does."""
    field: tuple[str, Callable[[BaseMessage], object]] | None = (
        _HEADER_FIELDS.get(msg.type))
    if field is None:
        return header
    name, read = field
    return replace(header, **{name: read(msg)})


def _is_note_off(*, msg: BaseMessage) -> bool:
    """True for a note_off, and for the zero-velocity note_on MIDI permits
    in its place."""
    return msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)


def _scan_track(
    *, track: mido.MidiTrack, ticks_per_whole: int, header: _Header,
    notes: list[Note], velocities: dict[int, list[int]], programs: dict[int, int],
) -> _Header:
    """Walk one track: append its sounding notes to *notes*, its note-on
    velocities to *velocities*, its channels' General MIDI programs to *programs*
    (the humanised copy keeps each voice's timbre), and return the header as this
    track leaves it.
    The header threads across tracks because a .mid declares tempo, metre and key
    once, in whichever track carries the meta events."""
    clock: int = 0
    open_notes: dict[tuple[int, int], tuple[int, int]] = {}
    for msg in track:
        clock += msg.time
        header = _absorb_header(msg=msg, header=header)
        if msg.type == "program_change":
            programs[msg.channel] = msg.program
            continue
        if msg.type == "note_on" and msg.velocity > 0:
            open_notes[(msg.channel, msg.note)] = (clock, msg.velocity)
            velocities.setdefault(msg.channel, []).append(msg.velocity)
            continue
        if not _is_note_off(msg=msg):
            continue
        started: tuple[int, int] | None = open_notes.pop(
            (msg.channel, msg.note), None)
        if started is None:
            continue
        onset_tick, _ = started
        notes.append(Note(
            pitch=msg.note,
            onset=Fraction(onset_tick, ticks_per_whole),
            duration=Fraction(max(1, clock - onset_tick), ticks_per_whole),
            voice=msg.channel,
            degree=1,
        ))
    return header


def read_midi(path: Path) -> MidiRead:
    """Extract notes (whole-note Fraction timing, channel as voice) plus
    the tempo / metre / key / per-voice nominal velocity from a .mid."""
    mid = mido.MidiFile(str(path))
    ticks_per_whole: int = mid.ticks_per_beat * _BEATS_PER_WHOLE
    header: _Header = _Header()

    notes: list[Note] = []
    velocities: dict[int, list[int]] = {}
    programs: dict[int, int] = {}
    for track in mid.tracks:
        header = _scan_track(
            track=track, ticks_per_whole=ticks_per_whole, header=header,
            notes=notes, velocities=velocities, programs=programs,
        )
    assert notes, f"no notes found in {path}"
    base_velocity: dict[int, int] = {
        channel: Counter(vels).most_common(1)[0][0]
        for channel, vels in velocities.items()
    }
    result = MidiRead()
    result.notes = notes
    result.metre = header.metre
    result.tempo_bpm = round(_US_PER_MINUTE / header.tempo_us)
    result.home_key = header.home_key
    result.base_velocity = base_velocity
    result.programs = programs
    return result
