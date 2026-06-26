"""Checks for the REAPER project generator (tools/reaper_render.py): the .rpp
text tree round-trips a plugin FX chain verbatim, the MIDI is encoded on each
voice's own channel, and a base project is cloned per voice with its FX state
copied and per-instance ids dropped. The headless render itself needs REAPER and
is exercised by hand."""
import sys
from pathlib import Path

import mido

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr  # noqa: E402

_BASE: str = (
    '<REAPER_PROJECT 0.1 "7.75" 1 0\n'
    '  TEMPO 120 4 4\n'
    '  RENDER_FILE ""\n'
    '  <TRACK {GUID}\n'
    '    NAME "Flute"\n'
    '    <FXCHAIN\n'
    '      <VST "VST3i: X (Vendor)" "X.vst3" 0 "" 1577<5653> ""\n'
    '        STATEBASE64LINE\n'
    '      >\n'
    '      FXID {F}\n'
    '      WAK 0 0\n'
    '    >\n'
    '  >\n'
    '>'
)


def check_rpp_parse_serialize_is_faithful() -> None:
    nodes = rr.parse_rpp(_BASE)
    assert "\n".join(rr.serialize(nodes[0])) == _BASE


def check_voice_event_lines_keep_the_source_channel() -> None:
    track = mido.MidiTrack()
    track.append(mido.Message("program_change", program=10, time=0, channel=2))
    track.append(mido.Message("note_on", note=72, velocity=80, time=0, channel=2))
    track.append(mido.Message("control_change", control=1, value=64, time=120, channel=2))
    track.append(mido.Message("note_off", note=72, velocity=0, time=360, channel=2))
    lines = rr._voice_event_lines(track).event_lines
    # channel 2 -> status nibble 2: c2 / 92 / b2 / 82 (hex bytes)
    assert "E 0 c2 0a" in lines
    assert "E 0 92 48 50" in lines       # note 0x48=72, vel 0x50=80
    assert "E 120 b2 01 40" in lines     # CC1 = 0x40
    assert "E 360 82 48 00" in lines


def _two_voice_mid() -> "mido.MidiFile":
    mid = mido.MidiFile(ticks_per_beat=480)
    tempo = mido.MidiTrack()
    tempo.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    mid.tracks.append(tempo)
    for ch in (0, 1):
        tr = mido.MidiTrack()
        tr.append(mido.Message("note_on", note=72, velocity=80, time=0, channel=ch))
        tr.append(mido.Message("note_off", note=72, velocity=0, time=480, channel=ch))
        mid.tracks.append(tr)
    return mid


def check_build_project_clones_fx_and_repoints_render(tmp_path: Path) -> None:
    out = tmp_path / "out.wav"
    project = rr.build_project(
        base_nodes=rr.parse_rpp(_BASE), mid=_two_voice_mid(),
        out_wav=out, only_voice=None)
    assert project.count("<TRACK") == 2            # one cloned track per voice
    assert project.count("STATEBASE64LINE") == 2   # FX state copied to both
    assert "FXID" not in project                   # per-instance id dropped
    assert str(out.resolve()) in project           # render output repointed


def check_build_project_single_voice(tmp_path: Path) -> None:
    project = rr.build_project(
        base_nodes=rr.parse_rpp(_BASE), mid=_two_voice_mid(),
        out_wav=tmp_path / "v.wav", only_voice=2)
    assert project.count("<TRACK") == 1            # only voice 2 rendered
