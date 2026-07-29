# lawcheck: vendored
"""MIDI file I/O."""
from typing import List, Tuple
from pathlib import Path
from vendor.barok.datalayer.note import Note
from vendor.barok.utility.midiwriter import MidiWriter


def write_midi(
    pdc: List[Tuple[int, float, float]],
    output_path: Path
) -> None:
    """Write notes to MIDI file.
    
    Args:
        pdc: List of (pitch, duration, offset) tuples
        output_path: Output MIDI file path
    """
    notes: List[Note] = []
    for pitch, duration, offset in pdc:
        note: Note = Note(
            Offset=offset,
            Duration=duration,
            rawOffset=offset,
            rawDuration=duration,
            midiNote=pitch,
            track=0
        )
        notes.append(note)
    mw: MidiWriter = MidiWriter()
    mw.write_midi(str(output_path), notes)
