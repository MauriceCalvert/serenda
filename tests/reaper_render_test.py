"""Checks for the REAPER project generator (tools/reaper_render.py): the .rpp text
tree round-trips a plugin FX chain verbatim, the MIDI is encoded on each voice's
own channel, a per-voice base track is cloned with its FX state copied and
per-instance ids dropped (M4), the mix-level CC7 ride becomes a <VOLENV> (M4), and
one shared reverb bus receives a send per voice (M5). The headless render itself
needs REAPER and is exercised by hand; here only the generated text is checked."""
import sys
from pathlib import Path

import mido
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr
from mix.reaper_host import build_reaper_host, ReaperHost
from publisher.temperament import Temperament, load_temperament
from publisher.temperament_measure import sounding_notes

_BASE: str = (
    '<REAPER_PROJECT 0.1 "7.75" 1 0\n'
    '  TEMPO 120 4 4\n'
    '  RENDER_FILE ""\n'
    '  <TRACK {GUID}\n'
    '    NAME "Flute"\n'
    '    VOLPAN 1 0 -1 -1 1\n'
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

_REVERB: str = (
    '<REAPER_PROJECT 0.1 "7.75" 1 0\n'
    '  <TRACK {RGUID}\n'
    '    NAME "Figure"\n'
    '    <FXCHAIN\n'
    '      <VST "VST3: ReaVerb" "reaverb.vst3" 0 "" 1<2> ""\n'
    '        IRSTATE\n'
    '      >\n'
    '    >\n'
    '  >\n'
    '>'
)


def _prototype(text: str) -> "rr.Node":
    return rr._first_track_of(rr.parse_rpp(text))


def _two_voice_mid(with_cc7: bool = False) -> "mido.MidiFile":
    mid = mido.MidiFile(ticks_per_beat=480)
    tempo = mido.MidiTrack()
    tempo.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    mid.tracks.append(tempo)
    for ch in (0, 1):
        tr = mido.MidiTrack()
        if with_cc7:
            tr.append(mido.Message("control_change", control=7, value=71, time=0, channel=ch))
        tr.append(mido.Message("note_on", note=72, velocity=80, time=0, channel=ch))
        if with_cc7:
            tr.append(mido.Message("control_change", control=7, value=127, time=240, channel=ch))
        tr.append(mido.Message("note_off", note=72, velocity=0, time=240, channel=ch))
        mid.tracks.append(tr)
    return mid


def _specs(mid: "mido.MidiFile", protos: list["rr.Node"],
           pans=None, sends=None, levels=None) -> list["rr.VoiceTrackSpec"]:
    voices = rr._voice_tracks(mid)
    mids = [rr._voice_event_lines(t) for t in voices]
    pans = pans or [0.0] * len(mids)
    sends = sends or [0.0] * len(mids)
    levels = levels or [0.0] * len(mids)
    return [rr.VoiceTrackSpec(prototype=protos[i], voice=mids[i], pan=pans[i],
                              send=sends[i], level_db=levels[i],
                              name=f"Voice {i + 1}")
            for i in range(len(mids))]


def _build(mid, specs, reverb=None) -> str:
    return rr.build_project(
        base_nodes=rr.parse_rpp(_BASE), specs=specs,
        out_flac=Path("out.flac"), bpm=120.0, ppq=480, reverb_nodes=reverb)


# --- round-trip + channel (kept from the original) -------------------------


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
    assert "E 0 c2 0a" in lines
    assert "E 0 92 48 50" in lines
    assert "E 120 b2 01 40" in lines
    assert "E 360 82 48 00" in lines


# --- M4: per-voice base + VOLENV + pan -------------------------------------


def check_clone_one_reduces_to_one_instrument(tmp_path: Path) -> None:
    proto = _prototype(_BASE)
    specs = rr.clone_one_specs(proto, _two_voice_mid(), only_voice=None)
    project = _build(_two_voice_mid(), specs)
    assert project.count("<TRACK") == 2            # one cloned track per voice
    assert project.count("STATEBASE64LINE") == 2   # FX state copied to both
    assert "FXID" not in project                   # per-instance id dropped
    assert str(Path("out.flac")) in project        # render output repointed


def check_per_voice_base_uses_distinct_prototypes() -> None:
    # a mixed consort: voice 0 on the flute base, voice 1 on a different base
    other = _prototype(_BASE.replace("STATEBASE64LINE", "OBOEBASE64LINE")
                       .replace('NAME "Flute"', 'NAME "Oboe"'))
    specs = _specs(_two_voice_mid(), [_prototype(_BASE), other])
    project = _build(_two_voice_mid(), specs)
    assert "STATEBASE64LINE" in project and "OBOEBASE64LINE" in project, (
        "each voice instantiates its own fx_sources base track (M4)"
    )


def check_cc7_becomes_a_volenv_and_is_stripped() -> None:
    vm = rr._voice_event_lines(rr._voice_tracks(_two_voice_mid(with_cc7=True))[0])
    assert vm.level_points, "CC7 captured as level points for the VOLENV"
    assert not any("b0 07" in ln for ln in vm.event_lines), (
        "CC7 must be STRIPPED from the MIDI (realised as VOLENV, not doubled)"
    )
    specs = _specs(_two_voice_mid(with_cc7=True), [_prototype(_BASE)] * 2)
    project = _build(_two_voice_mid(with_cc7=True), specs)
    assert "<VOLENV" in project and "PT " in project, "the ride becomes a <VOLENV>"


def check_pan_sets_volpan() -> None:
    specs = _specs(_two_voice_mid(), [_prototype(_BASE)] * 2, pans=[-0.2, 0.2])
    project = _build(_two_voice_mid(), specs)
    # default level_db 0.0 -> unity volume 1.0000, pan in the second field
    assert "VOLPAN 1.0000 -0.2000" in project and "VOLPAN 1.0000 0.2000" in project


def check_level_db_seats_the_volpan_volume() -> None:
    # A static per-voice level_db seats the track's VOLPAN VOLUME below unity: the
    # ONLY lever that gentles a hand on a velocity-deaf instrument (the Sforzando
    # harpsichord). Falsifiable: against the old hardcoded `VOLPAN 1`, or any
    # regression that ignores level_db, the bass stays at unity and this fails.
    specs = _specs(_two_voice_mid(), [_prototype(_BASE)] * 2, levels=[0.0, -2.5])
    project = _build(_two_voice_mid(), specs)
    assert "VOLPAN 1.0000 " in project, "voice 0 (0 dB) stays at unity volume"
    # 10 ** (-2.5 / 20) = 0.7499 -- the -2.5 dB bass seat
    assert "VOLPAN 0.7499 " in project, "voice 1 (-2.5 dB) seated below unity"


def check_single_voice_render() -> None:
    proto = _prototype(_BASE)
    specs = rr.clone_one_specs(proto, _two_voice_mid(), only_voice=2)
    project = _build(_two_voice_mid(), specs)
    assert project.count("<TRACK") == 1


# --- M5: the shared reverb bus ---------------------------------------------


def check_reverb_is_one_bus_with_a_send_per_voice() -> None:
    specs = _specs(_two_voice_mid(), [_prototype(_BASE)] * 2, sends=[0.3, 0.5])
    project = _build(_two_voice_mid(), specs, reverb=rr.parse_rpp(_REVERB))
    # one aux track named "Reverb Bus" + 3 voice/bus tracks total (2 voices + 1 aux)
    assert project.count("<TRACK") == 3
    assert project.count("AUXRECV") == 2, "one receive per voice"
    assert "AUXRECV 0 0 0.300000" in project and "AUXRECV 1 0 0.500000" in project
    assert "IRSTATE" in project, "the reverb FX state is copied to the bus"


def check_no_reverb_means_no_aux() -> None:
    specs = _specs(_two_voice_mid(), [_prototype(_BASE)] * 2)
    project = _build(_two_voice_mid(), specs, reverb=None)
    assert "AUXRECV" not in project and project.count("<TRACK") == 2


# --- ReaperHost loader ------------------------------------------------------


def _host(**over) -> dict:
    # `tuning` is REQUIRED with no default (#0366), so the minimal valid host declares one.
    base: dict = {"executable": "reaper.exe", "fx_sources": {"flute_concert": "f.rpp"},
                  "tuning": {"scale": "data/tuning/werck3.scl", "tonic": "C",
                             "bend_range_cents": 200}}
    base.update(over)
    return base


def check_reaper_host_requires_a_temperament() -> None:
    """FALSIFIABLE (#0366): a host with no declared temperament renders silently equal-
    tempered, so it must not build."""
    with pytest.raises(AssertionError, match="`tuning:` is required"):
        build_reaper_host({k: v for k, v in _host().items() if k != "tuning"})


def check_reaper_host_rejects_a_non_scala_temperament() -> None:
    with pytest.raises(AssertionError, match="Scala .scl"):
        build_reaper_host(_host(tuning={"scale": "werck3.txt", "tonic": "C",
                                        "bend_range_cents": 200}))


def check_reaper_host_rejects_an_unknown_tonic() -> None:
    with pytest.raises(AssertionError, match="not a pitch name"):
        build_reaper_host(_host(tuning={"scale": "w.scl", "tonic": "H",
                                        "bend_range_cents": 200}))


def check_reaper_host_tuning_scale_resolves_against_repo_root() -> None:
    scale = build_reaper_host(_host()).tuning.scale_path()
    assert scale.is_absolute() and scale.parts[-2:] == ("tuning", "werck3.scl")


def check_pitchwheel_is_serialised_on_the_voice_channel() -> None:
    """The wheel carries the temperament (#0366); it used to be dropped as unserialised."""
    track = mido.MidiTrack()
    for pitch in (-8192, 0, 8191):
        track.append(mido.Message("pitchwheel", pitch=pitch, time=0, channel=2))
    lines = rr._voice_event_lines(track).event_lines
    assert lines[:3] == ["E 0 e2 00 00", "E 0 e2 00 40", "E 0 e2 7f 7f"]


def check_reaper_host_builds_and_defaults() -> None:
    host = build_reaper_host(_host())
    assert host.launch_flags == ("-newinst", "-nosplash")
    assert host.render_verb == "-renderproject"
    assert host.midi_ppq == 480 and host.tail_ms == 1500
    assert host.reverb_bus is None
    assert host.fx_source_for("flute_concert", "ens") == "f.rpp"


def check_reaper_host_rejects_bad_format() -> None:
    with pytest.raises(AssertionError):
        build_reaper_host(_host(render_format="mp3"))


def check_reaper_host_rejects_missing_fx_source() -> None:
    host = build_reaper_host(_host())
    with pytest.raises(AssertionError):
        host.fx_source_for("oboe", "ens")


# --- reverb room SELECTION (finding 0323) ----------------------------------


def check_reverb_room_defaults_to_reverb_bus() -> None:
    # A consort naming NO room (reverb_room None) renders through the default
    # reverb_bus -- the pre-0323 behaviour, byte-identical. Falsifiable: a resolver
    # that ignored reverb_bus for the default would return None here.
    host = build_reaper_host(_host(reverb_bus="chamber.rpp"))
    assert host.reverb_rooms == {}
    assert host.reverb_room_for(None) == "chamber.rpp"


def check_reverb_room_named_resolves_through_reverb_rooms() -> None:
    # The organ consort names `organ` -> the reverb_rooms[organ] bus, NOT reverb_bus.
    host = build_reaper_host(_host(
        reverb_bus="chamber.rpp", reverb_rooms={"organ": "lady_chapel.rpp"}))
    assert host.reverb_room_for("organ") == "lady_chapel.rpp"
    assert host.reverb_room_for(None) == "chamber.rpp"


def check_reverb_room_unknown_name_throws() -> None:
    # A consort naming a room the host has no bus for is a render-time error, named.
    # Falsifiable: without the assert, an unregistered room would resolve to None and
    # the render would silently go dry.
    host = build_reaper_host(_host(reverb_rooms={"organ": "lady_chapel.rpp"}))
    with pytest.raises(AssertionError):
        host.reverb_room_for("cathedral")


def check_reverb_rooms_rejects_empty_path() -> None:
    # A room with an empty bus path is an authoring slip, not a valid room.
    with pytest.raises(AssertionError):
        build_reaper_host(_host(reverb_rooms={"organ": ""}))


def check_reverb_rooms_rejects_non_mapping() -> None:
    with pytest.raises(AssertionError):
        build_reaper_host(_host(reverb_rooms=["organ"]))


# --- reverb_bus path resolution (repo-relative, like fx_sources) ------------


def check_reverb_bus_resolves_relative_against_repo_root() -> None:
    # A committed repo-relative reverb_bus resolves under the repo ROOT (like
    # fx_sources), so the render finds it from any cwd -- not the raw cwd-relative
    # Path it used to be. Falsifiable: a resolver that returns the bare relative
    # path (the old behaviour) fails this.
    resolved = rr._resolve_fx("src/publisher/fx_sources/reverb_bus.rpp")
    assert resolved == rr._ROOT / "src" / "publisher" / "fx_sources" / "reverb_bus.rpp"
    assert resolved.is_absolute()


def check_reverb_bus_absolute_path_is_left_as_is() -> None:
    abs_in = str(rr._ROOT / "elsewhere" / "reverb_bus.rpp")
    assert str(rr._resolve_fx(abs_in)) == abs_in


# --- LUFS-I loudness normalise (_normalize_flac) ---------------------------
# Property tests on a freshly-synthesised FLAC (no golden file, no past-output
# comparison -- E008): the output's MEASURED integrated loudness must equal the
# target, and a high-crest signal must be peak-clamped rather than clipped.


def _write_tone(path: Path, amp: float, *, seconds: float = 3.0,
                sr: int = 44100, extra_peaks: float = 0.0) -> None:
    """A 220 Hz stereo test tone at linear `amp`, written to FLAC exactly as a
    real render is (PCM_16). `extra_peaks` splices a few full-scale samples in --
    a high crest-factor signal (quiet integrated loudness, near-0 dBFS peak) that
    forces the normalise's peak clamp."""
    import numpy as np
    import soundfile as sf
    n = int(sr * seconds)
    sig = amp * np.sin(2.0 * np.pi * 220.0 * (np.arange(n) / sr))
    if extra_peaks > 0.0:
        sig[:64] = extra_peaks
    sf.write(str(path), np.stack([sig, sig], axis=1), sr, subtype="PCM_16")


def _measure_lufs(path: Path) -> float:
    import pyloudnorm as pyln
    import soundfile as sf
    data, sr = sf.read(str(path), always_2d=True)
    return float(pyln.Meter(sr).integrated_loudness(data))


def _peak_linear(path: Path) -> float:
    import numpy as np
    import soundfile as sf
    data, _ = sf.read(str(path), always_2d=True)
    return float(np.max(np.abs(data)))


def check_normalize_lands_on_target_lufs(tmp_path: Path) -> None:
    # A quiet render is brought UP to _TARGET_LUFS, a louder one brought DOWN --
    # each to the SAME measured loudness. Falsifiable: the old fixed makeup gain
    # (or any gain not derived from the measured loudness) misses the target for at
    # least one of the two input levels.
    for amp in (0.05, 0.4):
        flac = tmp_path / f"tone_{amp}.flac"
        _write_tone(flac, amp)
        rr._normalize_flac(flac)
        landed = _measure_lufs(flac)
        assert abs(landed - rr._TARGET_LUFS) < 0.5, (
            f"amp {amp}: normalise landed on {landed:.2f}, not {rr._TARGET_LUFS} LUFS")


def check_normalize_clamps_high_crest_signal_below_ceiling(tmp_path: Path) -> None:
    # Reaching the target on a quiet-loudness / full-peak signal needs a large
    # positive gain, which MUST be clamped so the output stays under the ceiling.
    # Falsifiable: without the clamp the peak blows past full-scale (clips) reaching
    # for the target; the loudness then also lands AT or UNDER target, never over.
    flac = tmp_path / "peaky.flac"
    _write_tone(flac, 0.02, extra_peaks=0.99)
    rr._normalize_flac(flac)
    peak = _peak_linear(flac)
    assert peak <= rr._NORMALIZE_CLIP_CEILING * 1.01, (
        f"clamp failed: peak {peak:.4f} over ceiling {rr._NORMALIZE_CLIP_CEILING:.4f}")
    assert _measure_lufs(flac) <= rr._TARGET_LUFS + 0.5, "clamped render must not exceed target"


def check_normalize_rejects_digital_silence(tmp_path: Path) -> None:
    # A silent render (no signal) is rejected, not divided-by-zero into an infinite gain.
    import numpy as np
    import soundfile as sf
    flac = tmp_path / "silent.flac"
    sf.write(str(flac), np.zeros((44100, 2)), 44100, subtype="PCM_16")
    with pytest.raises(AssertionError):
        rr._normalize_flac(flac)


# --- the temperament gate (#0366) -------------------------------------------
# A render must MEASURE in the declared temperament. A synthetic recording whose tuning is
# known by construction, written as a real render is, stands in for REAPER's output.

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
_GATE_RATE: int = 44100
_GATE_PPQ: int = 480
_GATE_TEMPO: int = 500000          # 120 bpm
_GATE_NOTE_TICKS: int = 432        # 0.9 beat = 0.45 s a note
_GATE_A4_HZ: float = 415.0
_GATE_RUN: tuple[int, ...] = (60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83)
_GATE_REPEATS: int = 8


def _werck3() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=200.0)


def _gate_render(tmp_path: Path, offsets: tuple[float, ...]) -> tuple[Path, "mido.MidiFile"]:
    """A C-major run played eight times, each note moved by its pitch class's offset: the FLAC
    (PCM_16, as REAPER writes) and the MIDI it played."""
    import numpy as np
    import soundfile as sf
    notes = [_GATE_RUN[i % len(_GATE_RUN)] for i in range(_GATE_REPEATS * len(_GATE_RUN))]
    seconds = mido.tick2second(_GATE_NOTE_TICKS, _GATE_PPQ, _GATE_TEMPO)
    t = np.arange(int(seconds * _GATE_RATE)) / _GATE_RATE
    signal = np.zeros(int((len(notes) + 1) * seconds * _GATE_RATE))
    voice = mido.MidiTrack()
    for i, note in enumerate(notes):
        voice.append(mido.Message("note_on", note=note, velocity=80, time=0))
        voice.append(mido.Message("note_off", note=note, velocity=0, time=_GATE_NOTE_TICKS))
        hz = _GATE_A4_HZ * 2.0 ** ((note - 69) / 12.0 + offsets[note % 12] / 1200.0)
        start = int(round(i * seconds * _GATE_RATE))
        signal[start:start + len(t)] += 0.4 * np.exp(-3.0 * t) * np.sin(2 * np.pi * hz * t)
    mid = mido.MidiFile(type=1, ticks_per_beat=_GATE_PPQ)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=_GATE_TEMPO)]))
    mid.tracks.append(voice)
    flac = tmp_path / "gate.flac"
    sf.write(str(flac), np.stack([signal, signal], axis=1), _GATE_RATE, subtype="PCM_16")
    return flac, mid


def check_temperament_gate_passes_a_tempered_render(tmp_path: Path) -> None:
    flac, mid = _gate_render(tmp_path, _werck3().offsets_cents)
    rr._assert_in_temperament(out_flac=flac, played=mid, temperament=_werck3())


def check_temperament_gate_refuses_an_equal_tempered_render(tmp_path: Path) -> None:
    """FALSIFIABLE: the render that went out for ten weeks -- equal temperament while
    Werckmeister III was declared -- must now fail the render instead of passing silently."""
    flac, mid = _gate_render(tmp_path, (0.0,) * 12)
    with pytest.raises(AssertionError, match="NOT in the declared temperament"):
        rr._assert_in_temperament(out_flac=flac, played=mid, temperament=_werck3())


def check_a_single_voice_render_is_measured_against_that_voice_alone() -> None:
    """--voice renders one voice, so the gate reads the recording against that voice's notes
    only, still under the tempo map (60 bpm: a note 480 ticks in starts at 1.0 s).
    FALSIFIABLE: handing the gate the whole MIDI would add the unrendered voice's note."""
    mid = mido.MidiFile(type=1, ticks_per_beat=_GATE_PPQ)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=1_000_000)]))
    for note in (60, 67):
        mid.tracks.append(mido.MidiTrack([
            mido.Message("note_on", note=note, velocity=80, time=_GATE_PPQ),
            mido.Message("note_off", note=note, velocity=0, time=_GATE_PPQ)]))
    assert sounding_notes(rr._played_midi(mid, 2)) == [(1.0, 67)]
    assert sounding_notes(rr._played_midi(mid, None)) == [(1.0, 60), (1.0, 67)]
