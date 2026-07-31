"""Message dispatch for the chunk walk -- a table, not an if-chain (A001).

Each SMF message type routes to the table it belongs in: notes to the per-chunk
pairer, the three metre/tempo/key types to their own tables, end_of_track to the
chunk bound, and everything else to the OPEN tEvent roster (SPEC section 7). The single
remaining conditional is inside `_note_on`, where velocity 0 means note_off -- a
property of one message type, not a dispatch over many.
"""
from __future__ import annotations

from typing import Callable

import mido

from corpus.tools.canonical.midi_load.event_kinds import classify_event
from corpus.tools.canonical.midi_load.load_rows import KeySigRow, TempoRow, TimeSigRow
from corpus.tools.canonical.midi_load.note_pairing import NotePairer


class ChunkAccumulator:
    """Mutable walk state for ONE chunk (A008: the imperative core of the parse)."""

    def __init__(self, *, number: int) -> None:
        self.number = number
        self.pairer = NotePairer(number=number)
        self.tempos: list[TempoRow] = []
        self.time_sigs: list[TimeSigRow] = []
        self.key_sigs: list[KeySigRow] = []
        self.events = []
        self.name = ""
        self.eot_tick: int | None = None

    def feed(self, *, seq: int, tick: int, msg: mido.messages.BaseMessage) -> None:
        _DISPATCH.get(str(msg.type), _event)(self, seq, tick, msg)


def _note_on(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    if msg.velocity > 0:
        acc.pairer.note_on(tick=tick, channel=msg.channel, pitch=msg.note,
                           velocity=msg.velocity)
        return
    acc.pairer.note_off(seq=seq, tick=tick, channel=msg.channel, pitch=msg.note)


def _note_off(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    acc.pairer.note_off(seq=seq, tick=tick, channel=msg.channel, pitch=msg.note)


def _tempo(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    acc.tempos.append(TempoRow(number=acc.number, seq=seq, at_tick=tick,
                               usec_per_quarter=msg.tempo))


def _time_signature(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    acc.time_sigs.append(TimeSigRow(number=acc.number, seq=seq, at_tick=tick,
                                    num=msg.numerator, den=msg.denominator))


def _key_signature(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    acc.key_sigs.append(KeySigRow(number=acc.number, seq=seq, at_tick=tick,
                                  key=msg.key))


def _end_of_track(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    acc.eot_tick = tick


def _event(acc: ChunkAccumulator, seq: int, tick: int, msg) -> None:
    row = classify_event(number=acc.number, seq=seq, at_tick=tick, msg=msg)
    if row.kind == "track_name" and not acc.name:
        acc.name = row.text or ""
    acc.events.append(row)


_DISPATCH: dict[str, Callable[[ChunkAccumulator, int, int, object], None]] = {
    "note_on": _note_on,
    "note_off": _note_off,
    "set_tempo": _tempo,
    "time_signature": _time_signature,
    "key_signature": _key_signature,
    "end_of_track": _end_of_track,
}
