"""Render mined gesture shapes to an audible MIDI for operator audition.

A gesture is a shape (degree-intervals + rhythm), so we instantiate it: start
on the tonic and walk the degree-intervals to concrete pitches in C major. Each
gesture is laid out starting on a fresh barline, with a rest bar between, so the
ear can separate them. MIDI is written by the project's MidiWriter -- we only
build the Note list. This is the acceptance artefact: the operator judges by ear
(operator-cannot-read-music), not by reading tuples.
"""
import math
import os
from dataclasses import dataclass
from typing import List, Tuple

from vendor.barok.datalayer.note import Note
from vendor.barok.diatonic.core.key import Key, Mode
from vendor.barok.utility.midiwriter import MidiWriter

from corpus.pipeline.constants import INTERVAL_TENTHS

_BASE_OCTAVE: int = 5      # degree 0 -> middle C (MIDI 60)
_BAR_WHOLES: float = 1.0   # one whole-note bar (4/4)
_TEMPO_BPM: int = 100      # unhurried, for listening


@dataclass(frozen=True)
class RenderedGesture:
    label: str
    intervals: Tuple[int, ...]
    durations: Tuple[float, ...]


def major_key() -> Key:
    """C major -- the rendering key (any key sounds the same shape)."""
    return Key(0, Mode.MAJOR)


def _pitch(key: Key, degree_abs: int, accidental: int) -> int:
    octave = _BASE_OCTAVE + degree_abs // 7
    degree = degree_abs % 7
    return key.scale_degree_to_pitch(degree, accidental, octave)


def gesture_to_pitches(intervals: Tuple[int, ...], key: Key) -> List[int]:
    """Walk degree-intervals (tenths) from the tonic to concrete MIDI pitches.

    interval = 10*degree_step + accidental_step (accidental in the ones place);
    both accumulate, matching DiatonicPattern's encoding.
    """
    degree_abs = 0
    accidental = 0
    pitches = [_pitch(key, degree_abs, accidental)]
    for interval in intervals:
        degree_step = round(interval / INTERVAL_TENTHS)
        accidental_step = interval - INTERVAL_TENTHS * degree_step
        degree_abs += degree_step
        accidental = max(-2, min(2, accidental + accidental_step))
        pitches.append(_pitch(key, degree_abs, accidental))
    return pitches


def _gesture_notes(gesture: RenderedGesture, key: Key, bar_offset: float, rest_bars: int) -> Tuple[List[Note], float]:
    """Notes for one gesture starting at bar_offset; returns (notes, next bar_offset)."""
    pitches = gesture_to_pitches(gesture.intervals, key)
    assert len(pitches) == len(gesture.durations), "pitch/duration length mismatch"
    notes: List[Note] = []
    offset = bar_offset
    for pitch, duration in zip(pitches, gesture.durations):
        notes.append(Note(midiNote=pitch, Offset=offset, Duration=duration, track=0))
        offset += duration
    total = offset - bar_offset
    bars_used = max(1, math.ceil(total / _BAR_WHOLES))
    next_offset = bar_offset + (bars_used + rest_bars) * _BAR_WHOLES
    return notes, next_offset


def write_audition_midi(
    gestures: List[RenderedGesture], output_folder: str, file_name: str, rest_bars: int = 0
) -> List[int]:
    """One gesture per fresh bar (rest_bars empty bars between), C major.

    rest_bars=0 (default) means consecutive barlines with no completely-silent
    bar between gestures. Returns the 1-based start bar of each gesture.
    """
    assert len(gestures) > 0, "nothing to render"
    assert rest_bars >= 0, "rest_bars must be >= 0"
    key = major_key()
    notes: List[Note] = []
    start_bars: List[int] = []
    bar_offset = 0.0
    for gesture in gestures:
        start_bars.append(int(round(bar_offset / _BAR_WHOLES)) + 1)
        gesture_notes, bar_offset = _gesture_notes(gesture, key, bar_offset, rest_bars)
        notes.extend(gesture_notes)
    # NB: MidiWriter.write_midi saves file_name relative to CWD (it ignores
    # output_folder, unlike write_piece) -- so pass the full path.
    full_path = os.path.join(output_folder, file_name)
    MidiWriter(tempo=_TEMPO_BPM).write_midi(
        file_name=full_path, notes=notes, timenum=4, timeden=4, instrument=0,
    )
    return start_bars
