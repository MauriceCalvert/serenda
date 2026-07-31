"""tEvent classification -- the OPEN kind roster of SPEC section 7.

Maps a mido message to (kind, channel, num, num2, text). The founding kinds carry
their spec names (mido's 'lyrics'/'cue_marker'/'pitchwheel'/'aftertouch'/'polytouch'
become 'lyric'/'cue'/'pitch_bend'/'channel_pressure'/'poly_pressure'); any type not
named still gets a row under its mido/SMF name with a best-effort lossless payload --
"every event has a row" admits no unlisted-type escape. Binary payloads (sysex,
sequencer_specific, unknown meta) are hex-encoded into ``text``.

Handled ELSEWHERE, so absent here: note_on/note_off (note_pairing), set_tempo /
time_signature / key_signature (their own tables), end_of_track (the chunk bound).
"""
from __future__ import annotations

from typing import Callable

import mido

from corpus.tools.canonical.midi_load.load_rows import EventRow

_P = tuple[str, int | None, int | None, int | None, str | None]

# mido type -> payload builder (A001: a dispatch table, not an if-chain).
_BUILDERS: dict[str, Callable[[mido.messages.BaseMessage], _P]] = {
    "program_change": lambda m: ("program_change", m.channel, m.program, None, None),
    "control_change": lambda m: ("control_change", m.channel, m.control, m.value, None),
    "pitchwheel": lambda m: ("pitch_bend", m.channel, m.pitch, None, None),
    "aftertouch": lambda m: ("channel_pressure", m.channel, m.value, None, None),
    "polytouch": lambda m: ("poly_pressure", m.channel, m.note, m.value, None),
    "sysex": lambda m: ("sysex", None, None, None, bytes(m.data).hex()),
    "text": lambda m: ("text", None, None, None, m.text),
    "copyright": lambda m: ("copyright", None, None, None, m.text),
    "track_name": lambda m: ("track_name", None, None, None, m.name),
    "instrument_name": lambda m: ("instrument_name", None, None, None, m.name),
    "lyrics": lambda m: ("lyric", None, None, None, m.text),
    "marker": lambda m: ("marker", None, None, None, m.text),
    "cue_marker": lambda m: ("cue", None, None, None, m.text),
    "device_name": lambda m: ("device_name", None, None, None, m.name),
    "channel_prefix": lambda m: ("channel_prefix", None, m.channel, None, None),
    "midi_port": lambda m: ("midi_port", None, m.port, None, None),
    "sequence_number": lambda m: ("sequence_number", None, m.number, None, None),
    "smpte_offset": lambda m: ("smpte_offset", None, None, None,
                               f"{m.hours}:{m.minutes}:{m.seconds}:{m.frames}."
                               f"{m.sub_frames}@{m.frame_rate}"),
    "sequencer_specific": lambda m: ("sequencer_specific", None, None, None,
                                     bytes(m.data).hex()),
}


def _fallback(msg: mido.messages.BaseMessage) -> _P:
    data = getattr(msg, "data", None)
    text = bytes(data).hex() if data is not None else None
    return (str(msg.type), getattr(msg, "channel", None), None, None, text)


def classify_event(*, number: int, seq: int, at_tick: int,
                   msg: mido.messages.BaseMessage) -> EventRow:
    """Build the tEvent row for a message no other table claims."""
    build = _BUILDERS.get(str(msg.type), _fallback)
    kind, channel, num, num2, text = build(msg)
    return EventRow(number=number, seq=seq, at_tick=at_tick, kind=kind,
                    channel=channel, num=num, num2=num2, text=text)
