"""Checks for the REAPER project generator (tools/reaper_render.py): the .rpp text
tree round-trips a plugin FX chain verbatim, the MIDI is encoded on each voice's
own channel, a per-voice base track is cloned with its FX state copied and
per-instance ids dropped (M4), the mix-level CC7 ride becomes a <VOLENV2> (M4), and
one shared reverb bus receives a send per voice (M5). The headless render itself
needs REAPER and is exercised by hand; here only the generated text is checked."""
import sys
from pathlib import Path

import mido
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import reaper_render as rr
from mix.reaper_host import build_reaper_host, ReaperHost
from publisher.temperament import (
    Temperament, load_temperament, tuned_patch_path, tuned_patch_text,
)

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


def _build(mid, specs, reverb=None, base=_BASE, render_bits=24) -> str:
    return rr.build_project(
        base_nodes=rr.parse_rpp(base), specs=specs,
        out_flac=Path("out.flac"), bpm=120.0, ppq=480, render_bits=render_bits,
        reverb_nodes=reverb)


def _render_cfgs(project: str) -> list[tuple[bytes, int, int]]:
    """Every <RENDER_CFG> block's decoded FLAC header: (fourcc, bit depth, compression)."""
    import base64
    import struct
    out: list[tuple[bytes, int, int]] = []
    for node in rr._child_nodes(rr.parse_rpp(project)[0], "RENDER_CFG"):
        raw: bytes = base64.b64decode("".join(c.strip() for c in node.children))
        out.append((raw[:4], *struct.unpack("<ii", raw[4:12])))
    return out


# --- render format: the host's bit depth, not the fx_source's saved 16-bit ----


def check_the_project_renders_flac_at_the_host_bit_depth() -> None:
    """HOLD: a base project with no <RENDER_CFG> gains one at the host's depth."""
    mid = _two_voice_mid()
    specs = _specs(mid, [_prototype(_BASE)] * 2)
    assert _render_cfgs(_build(mid, specs)) == [(b"calf", 24, 5)]
    assert _render_cfgs(_build(mid, specs, render_bits=16)) == [(b"calf", 16, 5)]


def check_a_saved_16_bit_render_cfg_is_rewritten_not_inherited() -> None:
    """MUST-REJECT the old behaviour: every committed fx_source was saved with a 16-bit FLAC
    <RENDER_CFG> (b"calf", 16, 5); a 24-bit host must replace it, leaving exactly one block."""
    saved = _BASE.replace('  RENDER_FILE ""\n',
                          '  RENDER_FILE ""\n  <RENDER_CFG\n    Y2FsZhAAAAAFAAAA\n  >\n')
    mid = _two_voice_mid()
    specs = _specs(mid, [_prototype(saved)] * 2)
    assert _render_cfgs(_build(mid, specs, base=saved)) == [(b"calf", 24, 5)]


def check_reaper_host_bit_depth_defaults_to_24_and_refuses_inherit() -> None:
    """The host's render_format is the one authority: flac24 by default, flac16 allowed, and the
    retired `inherit` (which silently took the fx_source's 16-bit) refused."""
    assert build_reaper_host(_host()).render_bits() == 24
    assert build_reaper_host(_host(render_format="flac16")).render_bits() == 16
    with pytest.raises(AssertionError, match="retired"):
        build_reaper_host(_host(render_format="inherit"))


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


# --- M4: per-voice base + VOLENV2 + pan ------------------------------------


def check_one_instrument_on_every_voice_clones_its_track_per_voice() -> None:
    # A keyboard consort binds the same fx_source to every voice: each voice still gets its own
    # clone of that track.
    specs = _specs(_two_voice_mid(), [_prototype(_BASE)] * 2)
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
    assert vm.level_points, "CC7 captured as level points for the VOLENV2"
    assert not any("b0 07" in ln for ln in vm.event_lines), (
        "CC7 must be STRIPPED from the MIDI (realised as VOLENV2, not doubled)"
    )
    specs = _specs(_two_voice_mid(with_cc7=True), [_prototype(_BASE)] * 2)
    project = _build(_two_voice_mid(with_cc7=True), specs)
    assert "<VOLENV2" in project and "PT " in project, "the ride becomes a <VOLENV2>"
    assert project.count("<VOLENV") == project.count("<VOLENV2"), (
        "every level envelope must be a <VOLENV2>; a bare <VOLENV> is REAPER's PRE-FX lane, "
        "and these tracks generate their audio in the FX chain, so it has no signal to "
        "scale -- the ride was inaudible in every render until #0484")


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
    # --voice 2 through a consort builds one track, from that voice's own fx_source.
    from mix.consort import load_consort
    from mix.reaper_host import load_reaper_host
    _binding, consort_mix = load_consort("harpsichord", voice_count=2)
    specs, _nodes = rr._consort_specs(load_reaper_host(), "harpsichord", consort_mix,
                                      _two_voice_mid(), 2, None)
    project = _build(_two_voice_mid(), specs)
    assert project.count("<TRACK") == 1


def check_a_mid_render_with_no_consort_is_refused_naming_how_to_pass_one(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """MUST-REJECT (operator ruling 2026-09-16, the --template route deleted): a render has
    nothing to play through without a consort, and says how to name one before it reads the
    MIDI. The MIDI here does not even exist."""
    monkeypatch.setattr(sys, "argv", ["reaper_render.py", "--mid", str(tmp_path / "x.human.mid"),
                                      "--out", str(tmp_path / "x.flac")])
    with pytest.raises(AssertionError, match=r"names no consort.*Pass --consort <name>"):
        rr.main()


def check_the_template_route_is_gone(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """MUST-REJECT: --template is no longer an option, so argparse refuses it outright."""
    monkeypatch.setattr(sys, "argv", ["reaper_render.py", "--template", "t.rpp",
                                      "--mid", "x.mid", "--out", str(tmp_path / "x.flac")])
    with pytest.raises(SystemExit):
        rr.main()
    assert not hasattr(rr, "clone_one_specs")


def _consortless_genres() -> list[str]:
    """Every roster genre whose YAML binds no consort (M010: read from the roster, never named)."""
    import yaml
    from driver import GENRES_DIR
    return sorted(p.stem for p in GENRES_DIR.glob("*.yaml")
                  if "consort" not in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}))


@pytest.mark.parametrize("genre", _consortless_genres())
def check_a_genre_with_no_consort_is_refused_before_it_is_composed(genre: str,
                                                                   tmp_path: Path) -> None:
    """MUST-REJECT: `--genre` of a genre that binds no consort, and no --consort, is refused
    after its brief resolves and BEFORE the compose runs, naming --consort."""
    import argparse
    args = argparse.Namespace(genre=genre, affect="Freude", key="C", seed=1000,
                              consort=None, out=tmp_path / "x.flac")
    with pytest.raises(AssertionError, match=rf"genre '{genre}' names no consort"):
        rr._compose(args)
    assert not any(tmp_path.iterdir()), "nothing may be composed for a render that cannot run"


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
                             "reference_hz": 415}}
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
                                        "reference_hz": 415}))


def check_reaper_host_rejects_an_unknown_tonic() -> None:
    with pytest.raises(AssertionError, match="not a pitch name"):
        build_reaper_host(_host(tuning={"scale": "w.scl", "tonic": "H",
                                        "reference_hz": 415}))


def check_reaper_host_requires_the_reference_pitch() -> None:
    """FALSIFIABLE (#0412): a temperament certificate checks the probe's A4 against the declared
    reference, so a host that declares none -- or a non-positive one -- must not build."""
    for tuning in ({"scale": "w.scl", "tonic": "C"},
                   {"scale": "w.scl", "tonic": "C", "reference_hz": 0}):
        with pytest.raises(AssertionError, match="reference_hz must be the positive A4"):
            build_reaper_host(_host(tuning=tuning))
    assert build_reaper_host(_host()).tuning.reference_hz == 415.0


def check_reaper_host_refuses_a_pitch_wheel_span() -> None:
    """MUST-REJECT (#0469): the temperament is tuned into each patch, so a leftover
    bend_range_cents would be read by nothing -- a stale reaper.yaml says so instead."""
    with pytest.raises(AssertionError, match="bend_range_cents"):
        build_reaper_host(_host(tuning={"scale": "w.scl", "tonic": "C", "reference_hz": 415,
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


# --- the temperament gate (#0366, #0409, #0412, #0469) --------------------------------------
# The temperament is tuned into each voice's patch: the render repoints every voice track's
# Sforzando slot at its library patch's tuned copy, and before REAPER runs refuses a project
# whose slots name anything else. The certificate speaks for how the tuned patches sound
# (publisher.temperament_certificate, tested in its own file).

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"


def _werck3() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C")


def _fx_source(tmp_path: Path) -> tuple[Path, Path]:
    """A saved fx_source whose Sforzando slot loads a library patch in tmp_path."""
    from tests.rpp_sforzando_test import _sforzando_block, _write
    library = tmp_path / "Harpsichord - Normal.sfz"
    library.write_text("<region>\nsample=h/C4.wav\npitch_keycenter=60\nlokey=60\nhikey=72\n",
                       encoding="utf-8")
    return _write(tmp_path, _sforzando_block(library.as_posix())), library


def _slots(node: "rr.Node") -> list[str]:
    from publisher.rpp_sforzando import repoint_text
    return [s.old for s in repoint_text("\n".join(rr.serialize(node)) + "\n", ())[1]]


def check_rendered_indices_name_the_consort_voices_a_render_plays() -> None:
    assert rr.rendered_indices(3, None) == [0, 1, 2]
    assert rr.rendered_indices(3, 2) == [1]          # --voice is 1-based; the index is 0-based
    with pytest.raises(AssertionError, match="out of range"):
        rr.rendered_indices(3, 4)


def check_a_voice_track_loads_its_patch_tuned_to_the_temperament(tmp_path: Path) -> None:
    """HOLD: the voice track's slot names the tuned copy, written beside the library patch and
    holding it tuned; the library patch is untouched. None -- the probe's reference render --
    keeps the library patch."""
    rpp, library = _fx_source(tmp_path)
    before = library.read_text(encoding="utf-8")
    (slot,) = _slots(rr._voice_prototype(rpp, _werck3(), {}))
    assert slot == tuned_patch_path(library, _werck3()).as_posix()
    assert Path(slot).read_text(encoding="utf-8") == tuned_patch_text(library, _werck3())
    assert library.read_text(encoding="utf-8") == before
    assert _slots(rr._voice_prototype(rpp, None, {})) == [library.as_posix()]


def check_the_gate_refuses_a_project_loading_an_untuned_patch(tmp_path: Path) -> None:
    """MUST-REJECT: a voice track still loading the library patch sounds equal temperament,
    whatever the certificate says; the gate refuses it before the certificate is consulted."""
    from mix.consort import load_consort
    from mix.reaper_host import load_reaper_host
    rpp, _library = _fx_source(tmp_path)
    binding, consort_mix = load_consort("harpsichord", voice_count=2)
    untuned = "\n".join(rr.serialize(rr._voice_prototype(rpp, None, {}))) + "\n"
    with pytest.raises(AssertionError, match="is not tuned to werck3 on C"):
        rr.assert_render_in_temperament(host=load_reaper_host(), consort_name="harpsichord",
                                        binding=binding, consort_mix=consort_mix,
                                        project=untuned, temperament=_werck3())


def check_the_resonator_bank_follows_the_sampler_only_when_switched_on(tmp_path: Path) -> None:
    """HOLD + MUST-REJECT (2026-09-29, bowed_string_dynamics.md 8.2): with no bank the voice's
    prototype is returned as it is -- the same node, so a switched-off render is the render it was;
    with one, a CLONE carries the bank as the last FX of its chain, after the sampler, with the
    sliders on its one parameter line, the cached prototype untouched, and the committed JSFX
    installed where that REAPER loads it (a portable install in tmp_path, never the real one)."""
    import types
    from publisher.sympathetic_strings import JSFX_NAME, JSFX_SOURCE
    (tmp_path / "Effects").mkdir()
    (tmp_path / "reaper.ini").write_text("", encoding="utf-8")
    host = types.SimpleNamespace(executable=str(tmp_path / "reaper.exe"))
    prototype = rr._first_track_of(rr.parse_rpp(_BASE))
    before = rr.serialize(prototype)
    assert rr._with_resonance(prototype, None, host) is prototype
    sliders = (62.11, 92.849, 138.803, 207.5, 0.0, 0.0, 1.0, 0.25, 2000.0, -24.0)
    track = rr._with_resonance(prototype, sliders, host)
    assert rr.serialize(prototype) == before
    lines = [line.strip() for line in rr.serialize(track)]
    vst, js = lines.index(next(x for x in lines if x.startswith("<VST"))), lines.index(f'<JS "{JSFX_NAME}" ""')
    assert vst < js and lines[js + 1].split()[:10] == [f"{v:.6f}" for v in sliders]
    assert (tmp_path / "Effects" / JSFX_NAME).read_bytes() == JSFX_SOURCE.read_bytes()


def check_a_voice_has_a_bank_exactly_when_its_open_strings_are_switched_on() -> None:
    """HOLD: whatever the cello's switch reads, the render adds a bank exactly when it is on, and
    never on an instrument with no strings to ring (a harpsichord)."""
    import dataclasses
    from mix.instrument_mix import load_instrument_mix
    from mix.reaper_host import load_reaper_host
    host = load_reaper_host()
    cello = load_instrument_mix("cello")
    ring = cello.string_ring
    assert ring is not None and ring.open_strings is not None
    for enabled in (False, True):
        switched = dataclasses.replace(cello, string_ring=dataclasses.replace(
            ring, open_strings=dataclasses.replace(ring.open_strings, enabled=enabled)))
        assert (rr.voice_resonance(switched, host) is not None) is enabled
    assert rr.voice_resonance(load_instrument_mix("harpsichord"), host) is None


def check_reaper_success_without_fresh_audio_preserves_previous_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    project = tmp_path / "original.rpp"
    project.write_text(_BASE, encoding="utf-8")
    output = tmp_path / "original.flac"
    output.write_bytes(b"previous render")

    def no_output(host: object, job: Path, *, report_progress: bool) -> None:
        assert not report_progress
        assert job != project
        text = job.read_text(encoding="utf-8")
        assert str(output) not in text
        assert "MASTER_VOLUME 1 0 -1 -1 1" in text

    monkeypatch.setattr(rr, "_invoke_reaper", no_output)
    with pytest.raises(AssertionError, match="no fresh FLAC"):
        rr.run_reaper(None, project, output)
    assert output.read_bytes() == b"previous render"


def check_normalize_clamps_an_inter_sample_peak(tmp_path: Path) -> None:
    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly

    rate = 48000
    quarter_rate = np.tile([0.8, 0.8, -0.8, -0.8], 8)
    signal = np.full(rate * 2, 0.001)
    signal[1000:1000 + len(quarter_rate)] = quarter_rate
    flac = tmp_path / "inter-sample.flac"
    sf.write(flac, signal, rate, subtype="PCM_24")
    rr._normalize_flac(flac)
    output, _ = sf.read(flac)
    peak = np.max(np.abs(resample_poly(output, 4, 1)))
    assert peak == pytest.approx(rr._NORMALIZE_CLIP_CEILING, abs=1e-5)
    assert np.max(np.abs(output)) < rr._NORMALIZE_CLIP_CEILING


def check_held_duck_scales_the_body_only_while_the_partner_leads() -> None:
    import numpy as np
    from publisher.held_duck import held_duck_points

    track = mido.MidiTrack([
        mido.Message("note_on", note=60, velocity=74, time=0),
        mido.Message("note_off", note=60, time=200),
        mido.Message("note_on", note=62, velocity=74, time=100),
        mido.Message("note_off", note=62, time=50),
        mido.Message("note_on", note=65, velocity=74, time=150),
        mido.Message("note_off", note=65, time=300),
    ])
    points = held_duck_points(track, own=[(0, 101), (450, 127)],
                             partner=[(0, 127), (450, 101)],
                             seconds_per_tick=0.001, depth_db=2.0)
    times, gains = zip(*points)
    current = lambda seconds: np.interp(seconds, times, gains)
    assert current(0.01) == pytest.approx(np.interp(10, [0, 450], [101, 127]) / 127)
    assert current(0.1) < np.interp(100, [0, 450], [101, 127]) / 127
    assert current(0.33) == pytest.approx(np.interp(330, [0, 450], [101, 127]) / 127)
    assert current(0.6) == pytest.approx(1.0)


def check_render_master_is_unity_even_with_a_boosted_template() -> None:
    mid = _two_voice_mid()
    prototypes = [rr._first_track_of(rr.parse_rpp(_BASE))] * len(rr._voice_tracks(mid))
    boosted = _BASE.replace('  RENDER_FILE ""', '  RENDER_FILE ""\n  MASTER_VOLUME 3.98107170553497 0 -1 -1 1')
    project = _build(mid, _specs(mid, prototypes), base=boosted)
    assert project.count("MASTER_VOLUME ") == 1
    assert "MASTER_VOLUME 1 0 -1 -1 1" in project


def check_saved_render_sources_have_unity_master_faders() -> None:
    for path in (rr._ROOT / "src" / "publisher" / "fx_sources").glob("*.rpp"):
        project = rr._find_project(rr.parse_rpp(path.read_text(encoding="utf-8")))
        assert project is not None, path
        master = [line.split()[1] for line in project.children
                  if isinstance(line, str) and line.lstrip().startswith("MASTER_VOLUME ")]
        assert len(master) == 1 and float(master[0]) == 1.0, path


def check_independent_calibration_lanes_use_one_common_voice_bus() -> None:
    mid = _two_voice_mid(with_cc7=True)
    original = rr._voice_event_lines(rr._voice_tracks(mid)[0])
    sampler = _prototype(_BASE)
    lane = rr._VoiceMidi(original.event_lines, original.end_ticks, [])
    specs = [rr.VoiceTrackSpec(rr.Node("  <TRACK", [], "  >"), original, -0.5, .2, "Voice 1",
                               sampler=sampler, note_lanes=((lane, -3.0), (lane, 4.0)))]
    text = _build(mid, specs, reverb=rr.parse_rpp(_REVERB))
    project = rr._find_project(rr.parse_rpp(text))
    tracks = rr._child_nodes(project, "TRACK")
    assert len(tracks) == 4
    assert text.count("<VOLENV2") == 1
    assert text.count("MAINSEND 0 0") == 2
    assert sum("AUXRECV " in leaf for leaf in tracks[0].children if isinstance(leaf, str)) == 2
    assert sum("AUXRECV 0 " in leaf for leaf in tracks[-1].children if isinstance(leaf, str)) == 1

def check_fixed_gain_track_strips_cc7_without_fader_automation() -> None:
    mid = _two_voice_mid(with_cc7=True)
    track = rr._voice_tracks(mid)[0]
    role = rr._voice_event_lines(track)
    fixed = rr._voice_event_lines(track, apply_role_gain=False)
    assert role.level_points
    assert fixed.level_points == []
    assert fixed.event_lines == role.event_lines
    assert fixed.end_ticks == role.end_ticks
