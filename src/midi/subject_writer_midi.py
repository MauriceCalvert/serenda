"""MIDI and .note file writers for the subject-writer demo.

Split out of subject_writer.py under M008. write_mid / write_note are moved
verbatim; both are re-exported from the subject_writer facade so external call
sites (and main) resolve unchanged.
"""
from fractions import Fraction
from pathlib import Path

import mido

from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.note_event import NoteEvent, note_decimal
from midi.subject_writer_events import _build_events
from midi.subject_writer_shared import (
    _midi_name,
    _to_ticks,
    TICKS_PER_QUARTER,
)
from theory.metre import bar_length as _bar_length


def write_mid(
    pair:      GeneratedSubjectPair,
    brief:     ResolvedBrief,
    path:      Path,
    tempo_bpm: int,
) -> None:
    """Write MIDI demo file from a GeneratedSubjectPair."""
    write_event_midi(events=_build_events(pair=pair, brief=brief), home_key=pair.home_key,
                     metre=pair.metre, path=path, tempo_bpm=tempo_bpm)


def write_event_midi(
    *, events: list[NoteEvent], home_key: str, metre: tuple[int, int], path: Path, tempo_bpm: int,
    end_at: Fraction | None = None, markers: tuple[tuple[Fraction, str], ...] = (),
) -> None:
    """Write already seated MIDI events with their key, metre and tempo."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "time_signature",
        numerator=metre[0],
        denominator=metre[1],
        time=0,
    ))
    tempo_track.append(mido.MetaMessage(
        "key_signature",
        key=home_key,
        time=0,
    ))
    _add_markers(tempo_track, markers, end_at)
    mid.tracks.append(tempo_track)
    channels = sorted({e.channel for e in events})
    for ch in channels:
        raw: list[tuple[int, int, mido.Message]] = []
        for ev in events:
            if ev.channel != ch:
                continue
            abs_on = _to_ticks(ev.onset)
            abs_off = _to_ticks(ev.onset + ev.duration)
            raw.append((abs_on, 1, mido.Message(
                "note_on", channel=ch, note=ev.pitch, velocity=ev.velocity, time=0,
            )))
            raw.append((abs_off, 0, mido.Message(
                "note_off", channel=ch, note=ev.pitch, velocity=0, time=0,
            )))
        # sort key: (tick, 0=off before 1=on) avoids hanging notes at same tick
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev = 0
        for abs_tick, _, msg in raw:
            delta = abs_tick - prev
            track.append(msg.copy(time=delta))
            prev = abs_tick
        mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def _add_markers(track: mido.MidiTrack, markers: tuple[tuple[Fraction, str], ...],
                 end_at: Fraction | None) -> None:
    previous = 0
    for onset, label in markers:
        tick = _to_ticks(onset)
        track.append(mido.MetaMessage("marker", text=label, time=tick - previous))
        previous = tick
    if end_at is not None:
        track.append(mido.MetaMessage("end_of_track", time=_to_ticks(end_at) - previous))


def write_note(
    pair:  GeneratedSubjectPair,
    brief: ResolvedBrief,
    path:  Path,
) -> None:
    """Write .note CSV file from a GeneratedSubjectPair."""
    events = _build_events(pair=pair, brief=brief)
    bar = _bar_length(metre=pair.metre)
    beat_dur = Fraction(1, pair.metre[1])
    rows = sorted(events, key=lambda e: (e.onset, -e.pitch))
    lines = ["offset,midi,duration,track,bar,beat,pitch"]
    for ev in rows:
        bar_num = int(ev.onset / bar) + 1
        beat_in_bar = float((ev.onset % bar) / beat_dur) + 1.0
        lines.append(
            f"{note_decimal(ev.onset)},{ev.pitch},{note_decimal(ev.duration)},"
            f"{ev.channel},{bar_num},{beat_in_bar:.2f},{_midi_name(ev.pitch)}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")
