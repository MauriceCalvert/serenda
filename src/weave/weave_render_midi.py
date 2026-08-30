# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Write a woven surface to a multi-track .mid for the ear (design nvoice_weave_realizer, Step 5).

One MIDI track per register position (so each voice keeps its own timbre lane), tempo / time
signature / key meta on a lead track. Uses ``mido`` and the shared ``TICKS_PER_QUARTER`` (never a
hand-rolled SMF). A WIP audition is the unhumanised .mid (operator ruling); the humanisation pass
is separate and downstream.
"""
from fractions import Fraction
from pathlib import Path

import mido

from common.constants_piece import MIDI_PROGRAM_HARPSICHORD
from midi.subject_writer_shared import TICKS_PER_QUARTER
from weave.weave_note import Placed

_QUARTERS_PER_WHOLE: int = 4
_DEFAULT_BPM: int = 88


def _ticks(onset: Fraction) -> int:
    """Whole-note-unit onset -> MIDI ticks (a beat is a quarter; a whole note is four)."""
    exact: Fraction = onset * _QUARTERS_PER_WHOLE * TICKS_PER_QUARTER
    assert exact.denominator == 1, f"onset {onset} does not land on the tick grid"
    return int(exact)


def write_surface_midi(
    *, placed: list[Placed], metre: tuple[int, int], key: str, path: Path,
    tempo_bpm: int = _DEFAULT_BPM,
) -> None:
    """Write ``placed`` to ``path`` as a type-1 .mid, one track per voice."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_QUARTER)
    lead = mido.MidiTrack()
    lead.append(mido.MetaMessage("set_tempo", tempo=60_000_000 // tempo_bpm, time=0))
    lead.append(mido.MetaMessage("time_signature", numerator=metre[0], denominator=metre[1], time=0))
    mid.tracks.append(lead)
    for voice in sorted({p.voice for p in placed}):
        events: list[tuple[int, int, mido.Message]] = []
        for p in placed:
            if p.voice != voice:
                continue
            events.append((_ticks(p.onset), 1, mido.Message(
                "note_on", channel=voice, note=p.pitch, velocity=72, time=0)))
            events.append((_ticks(p.off), 0, mido.Message(
                "note_off", channel=voice, note=p.pitch, velocity=0, time=0)))
        events.sort(key=lambda e: (e[0], e[1]))
        track = mido.MidiTrack()
        track.append(mido.Message("program_change", channel=voice,
                                  program=MIDI_PROGRAM_HARPSICHORD, time=0))
        prev: int = 0
        for tick, _flag, msg in events:
            track.append(msg.copy(time=tick - prev))
            prev = tick
        mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))
