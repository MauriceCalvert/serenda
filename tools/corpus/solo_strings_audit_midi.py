"""A solo-string MIDI source, read from its BYTES, and the bar grid it is audited on.

Part of `tools/corpus/solo_strings_audit.py`. The reader takes bytes, not a path, so the must-reject
fixtures can doctor an in-memory copy of a real source and never touch one on disk. It keeps what a
source SAYS -- every note with its (track, channel) stream, velocity and gate, every time and key
signature, every marker -- and records what it cannot pair (an orphan note-off, a note never
released) instead of dropping it silently.

The bar grid is the corpus's metre map (`quantise_rebar`, the authority behind `tNote.bar`) anchored on
`tMovement.origin_tick` -- or, for a file no corpus holds, the file's own (`solo_strings_file_facts`);
positions in a bar are in QUARTERS, the unit the comparator speaks.
"""
from __future__ import annotations

import io
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

import mido

from corpus.tools.canonical.quantise_rebar import MetreMap, segment_at

_QUARTERS_PER_WHOLE: int = 4


@dataclass(frozen=True)
class SourceNote:
    onset: int
    release: int
    pitch: int
    velocity: int
    stream: tuple[int, int]          # (track index, channel): the file's own coordinate


@dataclass(frozen=True)
class MidiSource:
    ppq: int
    midi_format: int
    notes: tuple[SourceNote, ...]    # ordered by onset, pitch, stream
    metres: tuple[tuple[int, int, int], ...]
    keys: tuple[tuple[int, str], ...]
    markers: tuple[tuple[int, str], ...]
    orphan_offs: tuple[tuple[int, int, tuple[int, int]], ...]
    unreleased: tuple[tuple[int, int, tuple[int, int]], ...]


@dataclass(frozen=True)
class BarGrid:
    ppq: int
    origin: int
    metre: MetreMap


def _track_events(track_index: int, track: mido.MidiTrack) -> tuple[list, list, list]:
    """(notes, metas, faults) of one track; notes pair FIFO per (channel, pitch)."""
    pending: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    notes, metas, faults = [], [], []
    tick = 0
    for msg in track:
        tick += msg.time
        if msg.is_meta:
            metas.append((tick, msg))
            continue
        is_on = msg.type == "note_on" and msg.velocity > 0
        is_off = msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0)
        key = (getattr(msg, "channel", -1), getattr(msg, "note", -1))
        if is_on:
            pending[key].append((tick, msg.velocity))
        if is_off and not pending[key]:
            faults.append(("orphan", tick, key[1], (track_index, key[0])))
        if is_off and pending[key]:
            onset, velocity = pending[key].pop(0)
            notes.append(SourceNote(onset=onset, release=tick, pitch=key[1], velocity=velocity,
                                    stream=(track_index, key[0])))
    faults += [("unreleased", onset, key[1], (track_index, key[0]))
               for key, held in pending.items() for onset, _ in held]
    return notes, metas, faults


def read_midi(data: bytes) -> MidiSource:
    midi = mido.MidiFile(file=io.BytesIO(data))
    notes, metas, faults = [], [], []
    for index, track in enumerate(midi.tracks):
        track_notes, track_metas, track_faults = _track_events(index, track)
        notes += track_notes
        metas += track_metas
        faults += track_faults
    metres = sorted({(t, m.numerator, m.denominator) for t, m in metas if m.type == "time_signature"})
    return MidiSource(
        ppq=int(midi.ticks_per_beat), midi_format=int(midi.type),
        notes=tuple(sorted(notes, key=lambda n: (n.onset, n.pitch, n.stream))),
        metres=tuple(metres),
        keys=tuple(sorted({(t, m.key) for t, m in metas if m.type == "key_signature"})),
        markers=tuple(sorted((t, m.text) for t, m in metas if m.type == "marker")),
        orphan_offs=tuple((t, p, s) for kind, t, p, s in faults if kind == "orphan"),
        unreleased=tuple((t, p, s) for kind, t, p, s in faults if kind == "unreleased"))


def locate_whole(grid: BarGrid, whole: Fraction) -> tuple[int, Fraction]:
    """(1-based bar, position in the bar in quarters) of a movement position in whole notes."""
    segment = segment_at(offset=whole, metre=grid.metre)
    bar_len = Fraction(segment.num, segment.den)
    rel = whole - Fraction(segment.at_whole)
    bars_in = rel // bar_len
    return segment.bars_before + int(bars_in) + 1, (rel - bars_in * bar_len) * _QUARTERS_PER_WHOLE


def locate(grid: BarGrid, tick: int) -> tuple[int, Fraction]:
    """(1-based bar, position in the bar in quarters) of a FILE tick."""
    return locate_whole(grid, Fraction(tick - grid.origin, _QUARTERS_PER_WHOLE * grid.ppq))


def bar_quarters(grid: BarGrid, tick: int) -> Fraction:
    """The length in quarters of the bar holding a file tick."""
    whole = Fraction(tick - grid.origin, _QUARTERS_PER_WHOLE * grid.ppq)
    segment = segment_at(offset=whole, metre=grid.metre)
    return Fraction(segment.num, segment.den) * _QUARTERS_PER_WHOLE


def quarters(grid: BarGrid, tick: int) -> Fraction:
    """A file tick as quarters from the movement's notated start."""
    return Fraction(tick - grid.origin, grid.ppq)
