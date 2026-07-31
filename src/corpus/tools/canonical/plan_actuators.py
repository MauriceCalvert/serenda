"""The elision (E5/E6/E7): (track, channel) becomes an actuator, a GM program an instrument.

Pure. This is the last place a MIDI transport coordinate exists -- the plan it returns
carries actuator ORDINALS and the notes under them, and the pair that decided the
identity is gone. That is not recoverable without a rebuild, so certify re-reads the
files and counts actuators per movement rather than trusting it.

Identity is the distinct PAIR, not the channel (E6). Measured: a channel-only rule
collapses 14 movements whose several tracks all sit on one channel into a single
actuator, and fuses lines the file kept apart in 114 movements (9.3%) where pairs
outnumber channels. "Actuators = channels" is right about intent and wrong as a rule.

Ordinal is MIDI order (E7) -- the order the file packs the pairs, which is what
sorting on (track number, channel) reproduces. It is NOT register, and no consumer may
read it as one: over 1202 multi-actuator movements MIDI order runs top-line-first in
787 (65%), bass-first in 9, and interleaved in 406 (34%). Median pitch is derivable
from the notes at any time, so taking the given order loses nothing.

The instrument is read ONCE, at the movement's start (E8). A later program change on the
same actuator is a registration or timbre change -- a performance decision below this
model's resolution -- and goes with the rest of the transport.
"""
from __future__ import annotations

from dataclasses import dataclass

from corpus.tools.canonical.instrument_map import InstrumentMap
from corpus.tools.canonical.midi_load.load_rows import EventRow, NoteRow

_PROGRAM_CHANGE = "program_change"


@dataclass(frozen=True)
class ActuatorPlan:
    ordinal: int                 # MIDI order, NOT register
    instrument: str | None       # None where the GM value names no instrument
    notes: tuple[NoteRow, ...]   # in (onset_tick, ID-order) as parsed


def _program_at(events: tuple[EventRow, ...], *, track: int, channel: int,
                tick_lo: int, tick_hi: int) -> int | None:
    """The program in force at the movement's start, else the first one inside it.

    "In force at the start" is the rule; the fallback exists because a sequencer that
    writes its program changes just after a movement boundary is stating the same fact
    a few ticks late, and refusing to read it would leave the actuator unnamed for no
    musical reason. Both are the movement's own evidence -- nothing outside it is read.
    """
    mine = [e for e in events
            if e.kind == _PROGRAM_CHANGE and e.number == track and e.channel == channel]
    before = [e for e in mine if e.at_tick <= tick_lo]
    if before:
        return before[-1].num
    inside = [e for e in mine if tick_lo < e.at_tick < tick_hi]
    return inside[0].num if inside else None


def plan_actuators(*, notes: tuple[NoteRow, ...], events: tuple[EventRow, ...],
                   tick_lo: int, tick_hi: int,
                   instruments: InstrumentMap) -> tuple[ActuatorPlan, ...]:
    """One actuator per distinct (track, channel) among these notes, in MIDI order."""
    grouped: dict[tuple[int, int], list[NoteRow]] = {}
    for note in notes:
        grouped.setdefault((note.number, note.channel), []).append(note)
    plans: list[ActuatorPlan] = []
    for ordinal, pair in enumerate(sorted(grouped), start=1):
        track, channel = pair
        program = _program_at(events, track=track, channel=channel,
                              tick_lo=tick_lo, tick_hi=tick_hi)
        plans.append(ActuatorPlan(
            ordinal=ordinal,
            instrument=None if program is None else instruments.instrument(program),
            notes=tuple(grouped[pair])))
    return tuple(plans)
