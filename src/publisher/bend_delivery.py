"""The per-piece half of the temperament gate: every note a render hands REAPER sounds on its
voice's own channel with that channel's pitch wheel at the note's temperament bend (#0412).

A consort's certificate says each patch follows the bends it is sent, at full size, on the
channel of its voice index. Whether THIS piece sends them is a separate question with a
structural answer -- the transport #0409 verified by hand, reading a project's wheel events -- so
it is checked on the event lines the render writes into the project, before REAPER is invoked:
exact, silent-proof, and free of any audio. A note on another channel than its voice's plays on
an instrument nobody certified; a note whose channel still holds another bend sounds out of
temperament however well its patch bends.
"""
from collections.abc import Sequence

from publisher.temperament import Temperament

_NOTE_ON: int = 0x9
_PITCH_WHEEL: int = 0xE
_LAST_CHANNEL_STATUS: int = 0xEF   # above this a status byte is a system or meta event
_WHEEL_CENTRE: int = 8192
_DATA_BITS: int = 7


def _events(index: int, lines: Sequence[str]) -> list[tuple[int, int, int, int]]:
    """(kind nibble, channel, first data byte, second data byte or 0) for each channel event of
    one voice's REAPER ``E <delta> <status> <data>...`` lines."""
    out: list[tuple[int, int, int, int]] = []
    for number, line in enumerate(lines):
        fields: list[str] = line.split()
        assert len(fields) >= 3 and fields[0] == "E", (
            f"voice {index + 1}, event line {number + 1} {line!r} is not a REAPER MIDI event")
        status: int = int(fields[2], 16)
        data: list[int] = [int(f, 16) for f in fields[3:5]] + [0, 0]
        if status <= _LAST_CHANNEL_STATUS:
            out.append((status >> 4, status & 0xF, data[0], data[1]))
    return out


def assert_bends_delivered(*, voices: Sequence[tuple[int, Sequence[str]]],
                           temperament: Temperament) -> None:
    """Refuse unless every note-on of every voice -- (consort index, its REAPER event lines) --
    sounds on MIDI channel = index while that channel's wheel holds ``temperament.bend(note)``."""
    for index, lines in voices:
        wheel: int | None = None
        for kind, channel, first, second in _events(index, lines):
            bend: int = ((second << _DATA_BITS) | first) - _WHEEL_CENTRE
            wheel = bend if (kind, channel) == (_PITCH_WHEEL, index) else wheel
            if kind != _NOTE_ON or second == 0:
                continue
            assert channel == index, (
                f"voice {index + 1} plays note {first} on MIDI channel {channel + 1}, but voice "
                f"N must sound on channel N: its temperament certificate was measured there")
            assert wheel == temperament.bend(first), (
                f"voice {index + 1}, note {first}: its channel's pitch wheel holds {wheel}, but "
                f"the declared temperament needs {temperament.bend(first)} -- that note would "
                f"sound out of temperament. The bend transport (publisher.temperament."
                f"temper_track, reaper_render._event_line) is broken")
