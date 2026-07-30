"""An INDEPENDENT recount of one source file, for invariant 1 (spec S10.1).

Deliberately does NOT import corpus.tools.canonical.midi_load: it is a parallel
implementation of the S8 clauses, so a loader bug shows up here as a mismatch instead
of being reproduced identically by a shared helper. That independence is the whole
value of the gate -- the old loader failed invariant 1 on every count, and a
self-referential check would have passed it.

Kept deliberately small: it counts, it does not model. Anything it needs to know
about the contract is a clause of S8 restated as arithmetic.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass, field

import mido

_PERCUSSION_CHANNEL = 9
_PITCH_LO, _PITCH_HI = 1, 108
# mido type -> the loader's tEvent kind name (spec S7's founding roster).
_KIND_ALIASES = {"lyrics": "lyric", "cue_marker": "cue", "pitchwheel": "pitch_bend",
                 "aftertouch": "channel_pressure", "polytouch": "poly_pressure"}
# Where each message type is accounted (A001: a route table, not an if-chain).
_OWN_COUNT, _NOTE, _BOUND, _OTHER = "own", "note", "bound", "event"
_ROUTES = {"set_tempo": _OWN_COUNT, "time_signature": _OWN_COUNT,
           "key_signature": _OWN_COUNT, "note_on": _NOTE, "note_off": _NOTE,
           "end_of_track": _BOUND}


@dataclass(frozen=True)
class Recount:
    chunks: int
    notes: int
    tempos: int
    time_sigs: int
    key_sigs: int
    events: dict[str, int] = field(default_factory=dict)
    truncated: int = 0
    hanging: int = 0
    zero_duration: int = 0
    percussion: int = 0
    out_of_range: int = 0
    # (chunk, pitch, channel, velocity, onset, release, junk, doubt), close order --
    # the loader's insertion order, so invariant 10 can compare row for row.
    rows: tuple[tuple, ...] = ()


def recount(*, path: str) -> Recount:
    mid = mido.MidiFile(path)
    kinds: collections.Counter[str] = collections.Counter()
    totals = collections.Counter()
    rows: list[tuple] = []
    for number, track in enumerate(mid.tracks):
        _recount_chunk(number=number, track=track, kinds=kinds, totals=totals,
                       rows=rows)
    return Recount(chunks=len(mid.tracks), notes=totals["notes"],
                   tempos=totals["set_tempo"], time_sigs=totals["time_signature"],
                   key_sigs=totals["key_signature"], events=dict(kinds),
                   truncated=totals["overlap_truncated"], hanging=totals["hanging"],
                   zero_duration=totals["zero_duration"],
                   percussion=totals["percussion"],
                   out_of_range=totals["out_of_range"], rows=tuple(rows))


def _recount_chunk(*, number: int, track, kinds: collections.Counter,
                   totals: collections.Counter, rows: list[tuple]) -> None:
    open_notes: dict[tuple[int, int], tuple[int, int]] = {}
    tick, eot, last = 0, None, 0
    pending: list[tuple] = []
    for msg in track:
        tick += msg.time
        last = tick
        route = _ROUTES.get(str(msg.type), _OTHER)
        if route == _OWN_COUNT:
            totals[str(msg.type)] += 1
        elif route == _NOTE:
            _pair(number=number, msg=msg, tick=tick, open_notes=open_notes,
                  kinds=kinds, totals=totals, rows=pending)
        elif route == _BOUND:
            eot = tick
        else:
            kinds[_KIND_ALIASES.get(str(msg.type), str(msg.type))] += 1
    end_tick = eot if eot is not None else last
    for key in sorted(open_notes):
        _close(number=number, key=key, opened=open_notes[key], release=end_tick,
               doubt="hanging", totals=totals, rows=pending)
    rows.extend(pending)


def _pair(*, number: int, msg, tick: int, open_notes: dict, kinds, totals,
          rows: list[tuple]) -> None:
    """The S8.4 per-chunk (channel, pitch) pairing, restated independently."""
    key = (msg.channel, msg.note)
    if str(msg.type) == "note_on" and msg.velocity > 0:
        if key in open_notes:
            _close(number=number, key=key, opened=open_notes[key], release=tick,
                   doubt="overlap_truncated", totals=totals, rows=rows)
        open_notes[key] = (tick, msg.velocity)
        return
    if key not in open_notes:
        kinds["orphan_note_off"] += 1
        return
    _close(number=number, key=key, opened=open_notes.pop(key), release=tick,
           doubt="", totals=totals, rows=rows)


def _close(*, number: int, key: tuple[int, int], opened: tuple[int, int],
           release: int, doubt: str, totals: collections.Counter,
           rows: list[tuple]) -> None:
    """One closed note: count it, then its junk class OR its release doubt.

    Junk wins (S5, schema CHECK): the unreliable gate of a note that should not
    sound at all is moot, so a junk note carries no release_doubt and must not be
    counted as one. A synthesized zero length (same-tick truncation, chunk-end
    closure) is doubt, never zero_duration junk (S8.6) -- only a FILE-GIVEN note-off
    at the onset tick is junk.
    """
    channel, pitch = key
    onset, velocity = opened
    totals["notes"] += 1
    junk = ""
    if channel == _PERCUSSION_CHANNEL:
        junk = "percussion"
    elif pitch < _PITCH_LO or pitch > _PITCH_HI:
        junk = "out_of_range"
    elif not doubt and release == onset:
        junk = "zero_duration"
    if junk:
        totals[junk] += 1
    elif doubt:
        totals[doubt] += 1
    rows.append((number, pitch, channel, velocity, onset, release, junk or None,
                 (doubt if not junk else "") or None))
