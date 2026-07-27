"""Falsifiable test for the MIDI metre/movement reader (E007, #0189/#0192): a synthetic
MIDI with a pickup metre change and a ``<movement>`` track name must read back exactly."""
from __future__ import annotations

import mido

from tools.bach_clean import midi_meter


def _write(path: str) -> None:
    mf = mido.MidiFile(ticks_per_beat=240)                 # 240 ticks per quarter
    tr = mido.MidiTrack()
    mf.tracks.append(tr)
    tr.append(mido.MetaMessage("track_name", name="BWV.812/1 French Suite <Allemande>", time=0))
    tr.append(mido.MetaMessage("time_signature", numerator=1, denominator=4, time=0))
    tr.append(mido.MetaMessage("time_signature", numerator=2, denominator=2, time=240))  # +1 quarter
    tr.append(mido.MetaMessage("end_of_track", time=0))
    mf.save(path)


def check_reads_time_signatures_and_movement(tmp_path) -> None:
    p = str(tmp_path / "t.mid")
    _write(p)
    # a 1/4 pickup then a 2/2 body one quarter (0.25 whole notes) in; movement from <...>.
    assert midi_meter.time_signatures(p) == [(0.0, 1, 4), (0.25, 2, 2)]
    assert midi_meter.movement(p) == "Allemande"
