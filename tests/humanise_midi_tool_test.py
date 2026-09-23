"""`tools/humanise_midi.py --target`: a standalone MIDI rendered the way a compose renders it.

A sustained sampler (VPO) plays a note at the level its CC1 curve gives it; without that stream the
render is dead-flat and `reaper_render`'s dynamics guard refuses it. The tool humanises any MIDI --
Bach's own notes, for an audition (docs/Tier3_Design/violin_prelude.md S8, V0r) -- so it must be able
to write the same target dialect `compose.py --target` does, and must write none when asked for none.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import mido

_TOOL = Path(__file__).resolve().parents[1] / "tools" / "humanise_midi.py"
_TPQ = 480
_DYNAMIC_CC = 1
_BARS = 8
_NOTES_PER_BAR = 12                      # semiquavers in 3/4


def _running_line(path: Path) -> None:
    """Eight bars of 3/4 semiquavers on one channel, the texture of a solo prelude."""
    mid = mido.MidiFile(ticks_per_beat=_TPQ)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(108), time=0))
    track.append(mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0))
    step = _TPQ // 4
    pitches = [64, 68, 71, 76, 71, 68]
    for i in range(_BARS * _NOTES_PER_BAR):
        pitch = pitches[i % len(pitches)]
        track.append(mido.Message("note_on", note=pitch, velocity=80, channel=0, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, channel=0, time=step))
    mid.save(path)


def _cc_values(path: Path) -> list[int]:
    return [m.value for track in mido.MidiFile(path).tracks for m in track
            if m.type == "control_change" and m.control == _DYNAMIC_CC]


def _humanise(src: Path, out: Path, *extra: str) -> None:
    subprocess.run([sys.executable, str(_TOOL), str(src), str(out), "--profile", "violin/cantabile",
                    *extra], check=True, capture_output=True, text=True)


def check_a_cc_target_writes_a_moving_dynamic(tmp_path: Path) -> None:
    src, out = tmp_path / "line.mid", tmp_path / "line.human.mid"
    _running_line(src)
    _humanise(src, out, "--target", "vpo_ks")
    values = _cc_values(out)
    assert len(set(values)) > 1, f"--target vpo_ks wrote CC1 {values[:12]}: no moving dynamic"


def check_no_target_writes_no_dynamic(tmp_path: Path) -> None:
    """MUST REJECT a dynamic nobody asked for: the no-target output is the tool's old output."""
    src, out = tmp_path / "line.mid", tmp_path / "line.human.mid"
    _running_line(src)
    _humanise(src, out)
    assert not _cc_values(out), "a target-less humanise wrote a CC1 dynamic stream"
