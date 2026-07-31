"""A movement's metre and key (E13). Pure.

Metre and key are MOVEMENT facts, and the catalogue is canonical for them -- but only
where it speaks. It speaks for 24 movements of the corpus, because its `time_sig` comes
from Humdrum kern editions and covers a fraction of what the corpus holds; the MIDI
fills the rest, and `metre_authority` records which, so no consumer has to guess what it
is reading. A WORK-level catalogue value is an aggregate over every digitised movement
of the BWV and is never read here: the catalogue file names those columns
`*_aggregate`, so the mistake is not available.

TEMPO IS DROPPED, ENTIRE. 111,497 events, 59 per file, 736 distinct values in one file,
changing inside 82% of movements, with 988 instants where two tracks state different
tempi at once. That is rubato and ritardandi painted in by a sequencer -- the same
species as control_change and pitch_bend, and it goes with them.

KEY DOES NOT CHANGE AND IS NOT MODELLED. Only 29 movements show a change and 23 of them
involve C major, which is a sequencer resetting to zero accidentals rather than a
modulation; the loader ignores a mid-movement reset to C.

A NUMERATOR-1 SIGNATURE IS AN ANACRUSIS MARKER, NOT A METRE (finding 0220). Measured on
the raw bytes: BWV711 states `1/4` at tick 0 and `3/4` at tick 192, one crotchet later
at ppq 192 -- the sequencer wrote the pickup bar as its own short bar. Corpus-wide, 269
of the 285 such events with a successor (94.4%) are followed by a real metre exactly one
such bar later. The events are given data and are read faithfully; what may not happen
is a movement taking one as its metre, which is how 74 movements came to serve an
Allemande in 1/16.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from corpus.tools.canonical.canonical_constants import METRE_MIN_NUMERATOR
from corpus.tools.canonical.midi_load.load_rows import KeySigRow, TimeSigRow

_SINGLE_METRE = re.compile(r"^\s*(\d+)\s*/\s*(\d+)\s*$")
_KEY_RESET = "C"
# A whole note is four quarters; a bar of num/den is num of them. Guard on the bar walk in
# `notated_origin` -- a corpus movement is under 2,000 bars, so anything past this is a
# malformed metre stream rather than long music (L011: a while loop needs a ceiling).
_QUARTERS_PER_WHOLE = 4
_MAX_BARS_WALKED = 100_000


@dataclass(frozen=True)
class MetrePlan:
    time_num: int | None
    time_den: int | None
    authority: str                              # 'catalogue' | 'midi' | 'none'
    key_sig: str | None
    changes: tuple[tuple[int, int, int], ...]   # (at_tick, num, den), after the start
    # The movement's NOTATED start: the bar line at or before its window, not its first
    # sounding note (#0225). Decided HERE because it cannot be recovered later -- the window
    # boundary is discarded after planning and the numerator-1 anacrusis markers are filtered
    # out below, so by quantise time nothing survives that could tell a pickup from a downbeat.
    origin_tick: int = 0


def _bar_ticks(*, num: int, den: int, ppq: int) -> int:
    """One bar of num/den in ticks. Exact: a metre the tick grid cannot express is a fault to
    report, not a rounding to absorb."""
    numerator = _QUARTERS_PER_WHOLE * ppq * num
    assert numerator % den == 0, (
        f"a bar of {num}/{den} is not a whole number of ticks at ppq {ppq} "
        f"({numerator}/{den}); the file's grid cannot express its own metre")
    return numerator // den


def notated_origin(*, time_sigs: tuple[TimeSigRow, ...], tick_lo: int, ppq: int) -> int:
    """The tick of the bar line at or before `tick_lo` -- where the movement is NOTATED to
    begin, which is not where it first sounds.

    `MIN(onset_tick)` is the first NOTE, and that is the notated downbeat only when the
    movement opens on the beat with no rest. Where it does not -- an upbeat, a leading rest, a
    window boundary inside a combined file -- anchoring on it rotates every bar and beat in the
    movement by that offset, silently, and a note notated on beat 2 is stored as beat 1
    (#0225). Measured over the 3/4 sarabandes and menuets: 6 of 59 movements start off the bar
    line, by a whole number of beats or a clean fraction of one -- an upbeat, not noise.

    Numerator-1 signatures are read HERE, unlike everywhere else. `plan_metre` filters them out
    because an anacrusis is not a metre (#0220) -- but it IS a bar, and a short one, so
    counting it is exactly what puts the following bar line on the real downbeat.

    Where no signature is in force at `tick_lo`, `tick_lo` is returned: no metre means no bar
    lines to align to, and bar/beat are withheld for that movement anyway.
    """
    events = sorted(time_sigs, key=lambda row: row.at_tick)
    if not events or events[0].at_tick > tick_lo:
        return tick_lo
    cursor: int = events[0].at_tick
    index: int = 0
    for _ in range(_MAX_BARS_WALKED):
        while index + 1 < len(events) and events[index + 1].at_tick <= cursor:
            index += 1
        step = _bar_ticks(num=events[index].num, den=events[index].den, ppq=ppq)
        if cursor + step > tick_lo:
            return cursor
        cursor += step
    raise AssertionError(
        f"walked {_MAX_BARS_WALKED} bars from tick {events[0].at_tick} without reaching "
        f"{tick_lo}: the time-signature stream is malformed, not the music long")


def catalogue_metre(time_sig: str | None) -> tuple[int, int] | None:
    """A catalogue movement's metre, or None where it states none or several.

    A value reading `3/4; 4/4` is a SUMMARY, not a metre. 40 of the 216 movement-level
    values hold more than one, and taking the first would turn a summary into a claim.
    """
    if not time_sig:
        return None
    found = _SINGLE_METRE.match(time_sig)
    if found is None:
        return None
    num, den = int(found.group(1)), int(found.group(2))
    return None if num < METRE_MIN_NUMERATOR else (num, den)


def _in_force(rows: list, *, tick_lo: int):
    """The row governing tick_lo: greatest at_tick <= tick_lo, ties to the LAST stated
    in file order (MIDI semantics). None where the file states nothing before it -- never
    a default."""
    before = [r for r in rows if r.at_tick <= tick_lo]
    if not before:
        return None
    return max(before, key=lambda r: (r.at_tick, r.number, r.seq))


def plan_metre(*, time_sigs: tuple[TimeSigRow, ...], key_sigs: tuple[KeySigRow, ...],
               tick_lo: int, tick_hi: int, ppq: int,
               from_catalogue: tuple[int, int] | None) -> MetrePlan:
    # The origin is computed from the UNFILTERED stream, before the numerator-1 rows are
    # dropped below: an anacrusis is not a metre but it IS a bar, and counting it is what puts
    # the next bar line on the real downbeat (#0225).
    origin = notated_origin(time_sigs=time_sigs, tick_lo=tick_lo, ppq=ppq)
    real = [r for r in time_sigs if r.num >= METRE_MIN_NUMERATOR]
    keys = [k for k in key_sigs if not k.key.startswith(_KEY_RESET) or k.at_tick <= tick_lo]
    key_row = _in_force(keys, tick_lo=tick_lo)
    start = _in_force(real, tick_lo=tick_lo)
    inside = sorted({(r.at_tick, r.num, r.den) for r in real
                     if tick_lo < r.at_tick < tick_hi})
    changes: list[tuple[int, int, int]] = []
    current = (start.num, start.den) if start is not None else None
    for at_tick, num, den in inside:
        if (num, den) == current:
            continue
        changes.append((at_tick, num, den))
        current = (num, den)
    if from_catalogue is not None:
        return MetrePlan(time_num=from_catalogue[0], time_den=from_catalogue[1],
                         authority="catalogue",
                         key_sig=None if key_row is None else key_row.key,
                         changes=tuple(changes), origin_tick=origin)
    if start is None:
        return MetrePlan(time_num=None, time_den=None, authority="none",
                         key_sig=None if key_row is None else key_row.key,
                         changes=tuple(changes), origin_tick=origin)
    return MetrePlan(time_num=start.num, time_den=start.den, authority="midi",
                     key_sig=None if key_row is None else key_row.key,
                     changes=tuple(changes), origin_tick=origin)
