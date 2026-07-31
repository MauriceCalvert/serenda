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


@dataclass(frozen=True)
class MetrePlan:
    time_num: int | None
    time_den: int | None
    authority: str                              # 'catalogue' | 'midi' | 'none'
    key_sig: str | None
    changes: tuple[tuple[int, int, int], ...]   # (at_tick, num, den), after the start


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
               tick_lo: int, tick_hi: int,
               from_catalogue: tuple[int, int] | None) -> MetrePlan:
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
                         changes=tuple(changes))
    if start is None:
        return MetrePlan(time_num=None, time_den=None, authority="none",
                         key_sig=None if key_row is None else key_row.key,
                         changes=tuple(changes))
    return MetrePlan(time_num=start.num, time_den=start.den, authority="midi",
                     key_sig=None if key_row is None else key_row.key,
                     changes=tuple(changes))
