"""Cut one movement out of a whole-suite MIDI source, as a corpus source file of its own (#0461).

The output keeps the source's track layout and every event inside the movement's segments, in
source order, rebased onto the movement's own timeline. What the movement inherits from before
its start -- the time and key signatures, tempo, programs, controllers, track names in force --
is restated at tick 0, because the canonical build reads a movement's metre, key and instrument
from what is in force at ITS start (`plan_metre`, `plan_actuators`).

Bar 1 is the corpus's padded bar: an upbeat of `pickup` ticks starts `bar - pickup` ticks in, so
the build's bar line at tick 0 is the real downbeat grid. A note sounding across any cut is
refused rather than clipped -- a clipped note is a note the source never played.

The movement's own repairs (`suite_split_repair`: off-grid section entries moved onto the bar
grid, time signatures the source states but its music never takes) are applied to the raw events
FIRST, and the segment boundaries move with them, so everything below reads one repaired
timeline. A seam tick must be a note onset -- it names a section's entry, not a position.
"""
from __future__ import annotations

import mido

from corpus.tools.canonical.plan_metre import bar_ticks
from corpus.tools.suite_split_repair import (apply_seams, drop_metres, shift_at,
                                             shift_before)
from corpus.tools.suite_split_table import SplitMovement

Timed = tuple[int, mido.Message]

_STATE = ("time_signature", "key_signature", "set_tempo", "program_change", "control_change",
          "pitchwheel")
_IDENTITY = ("track_name", "device_name", "instrument_name")
_METRE_MIN_NUMERATOR = 2


def absolute(track: mido.MidiTrack) -> list[Timed]:
    tick, timed = 0, []
    for msg in track:
        tick += msg.time
        timed.append((tick, msg))
    return timed


def note_spans(timed: list[Timed]) -> list[tuple[int, int]]:
    """(onset, release) of every note, paired first-in first-out per (channel, pitch)."""
    sounding: dict[tuple[int, int], list[int]] = {}
    spans = []
    for tick, msg in timed:
        if msg.type == "note_on" and msg.velocity > 0:
            sounding.setdefault((msg.channel, msg.note), []).append(tick)
        elif msg.type in ("note_on", "note_off"):
            starts = sounding.get((msg.channel, msg.note))
            assert starts, f"a release of pitch {msg.note} at tick {tick} has no onset"
            spans.append((starts.pop(0), tick))
    assert not any(sounding.values()), "a note is still sounding at the end of its track"
    return spans


def _bar(tracks: list[list[Timed]], start: int, ppq: int) -> int:
    sigs = [(tick, index, seq, msg) for index, timed in enumerate(tracks)
            for seq, (tick, msg) in enumerate(timed)
            if msg.type == "time_signature" and tick <= start]
    assert sigs, f"no time signature is in force at tick {start}: the movement has no metre"
    in_force = max(sigs, key=lambda sig: sig[:3])[3]
    num, den = in_force.numerator, in_force.denominator
    assert num >= _METRE_MIN_NUMERATOR, (
        f"the signature in force at tick {start} is {num}/{den}, an anacrusis marker, not a metre")
    return bar_ticks(num=num, den=den, ppq=ppq)


def _restated(timed: list[Timed], start: int) -> list[Timed]:
    """Identity before the start, and the latest state event of each kind at or before it."""
    identity = [msg for tick, msg in timed if tick < start and msg.type in _IDENTITY]
    latest: dict[tuple, mido.Message] = {}
    for tick, msg in timed:
        if tick <= start and msg.type in _STATE:
            latest[(msg.type, getattr(msg, "channel", None), getattr(msg, "control", None))] = msg
    return [(0, msg) for msg in identity + list(latest.values())]


def _rebased(timed: list[Timed], segments: tuple[tuple[int, int], ...], offset: int) -> list[Timed]:
    start, base, kept = segments[0][0], offset, []
    for lo, hi in segments:
        kept += [(base + tick - lo, msg) for tick, msg in timed
                 if lo <= tick < hi and msg.type != "end_of_track"
                 and not (tick == start and msg.type in _STATE)]
        base += hi - lo
    return kept


def _track(timed: list[Timed]) -> mido.MidiTrack:
    track, now = mido.MidiTrack(), 0
    for tick, msg in timed:
        assert tick >= now, f"events out of order at tick {tick} after {now}"
        track.append(msg.copy(time=tick - now))
        now = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def repaired_segments(movement: SplitMovement) -> tuple[tuple[int, int], ...]:
    """The movement's segments on its repaired timeline; a boundary moves with the seams before it."""
    return tuple((lo + shift_before(movement.seams, lo), hi + shift_before(movement.seams, hi))
                 for lo, hi in movement.segments)


def split_movement(source: mido.MidiFile, movement: SplitMovement, provenance: str) -> mido.MidiFile:
    tracks = [apply_seams(drop_metres(absolute(t), movement.dropped_metres), movement.seams)
              for t in source.tracks]
    segments = repaired_segments(movement)
    start = segments[0][0]
    bar = _bar(tracks, start, source.ticks_per_beat)
    assert movement.pickup < bar, f"{movement.title}: a pickup of {movement.pickup} is a bar or more"
    offset = bar - movement.pickup if movement.pickup else 0
    cuts = sorted({edge for segment in segments for edge in segment})
    spans = [span for timed in tracks for span in note_spans(timed)]
    crossing = [(on, off, cut) for on, off in spans for cut in cuts if on < cut <= off]
    assert not crossing, f"{movement.title}: notes sound across a cut (onset, release, cut): {crossing}"
    onsets = [on for on, _ in spans if any(lo <= on < hi for lo, hi in segments)]
    assert onsets and min(onsets) == start, (
        f"{movement.title}: the first note is at {min(onsets, default=None)}, the table says {start}")
    entries = sorted({entry + shift_at(movement.seams, entry) for entry, _ in movement.seams}
                     - set(onsets))
    assert not entries, f"{movement.title}: a seam names {entries}, which is no note's onset"
    out = mido.MidiFile(type=source.type, ticks_per_beat=source.ticks_per_beat)
    for index, timed in enumerate(tracks):
        head = [(0, mido.MetaMessage("text", text=provenance))] if index == 0 else []
        out.tracks.append(_track(head + _restated(timed, start)
                                 + _rebased(timed, segments, offset)))
    return out
