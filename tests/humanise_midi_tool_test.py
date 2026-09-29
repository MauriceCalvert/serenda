"""`tools/humanise_midi.py --consort`: a standalone MIDI humanised and written the way its consort's
patches speak.

The tool humanises any MIDI -- Bach's own notes for an audition (docs/Tier3_Design/violin_prelude.md
S8, V0r), or a composed piece's mechanical .mid (the violin V1 recipe). Each channel is the consort's
voice of that index, humanised as its row's profile (only the STYLE is --profile's, ruling 2026-08-24)
and written in its instrument mix's dialect: the moving CC1 a VPO or Philharmonia patch plays its level
from, and ITS OWN switch keys. `--target` (one dialect for every voice) was retired 2026-09-29: it armed
the violin's keys 36/40 on the Philharmonia cello, whose switches are 24/25.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import mido
import yaml

_ROOT = Path(__file__).resolve().parents[1]
_TOOL = _ROOT / "tools" / "humanise_midi.py"
_TPQ = 480
_DYNAMIC_CC = 1
_BARS = 8
_NOTES_PER_BAR = 12                      # semiquavers in 3/4
_VIOLIN_LINE: tuple[int, ...] = (64, 68, 71, 76, 71, 68)
_CELLO_LINE: tuple[int, ...] = (41, 48, 53, 56, 53, 48)


def _running_line(path: Path, pitches: tuple[int, ...] = _VIOLIN_LINE, channel: int = 0) -> None:
    """Eight bars of 3/4 semiquavers on one channel, the texture of a solo prelude."""
    mid = mido.MidiFile(ticks_per_beat=_TPQ)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(108), time=0))
    track.append(mido.MetaMessage("time_signature", numerator=3, denominator=4, time=0))
    step = _TPQ // 4
    for i in range(_BARS * _NOTES_PER_BAR):
        pitch = pitches[i % len(pitches)]
        track.append(mido.Message("note_on", note=pitch, velocity=80, channel=channel, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, channel=channel, time=step))
    mid.save(path)


def _messages(path: Path) -> list[mido.Message]:
    return [m for track in mido.MidiFile(path).tracks for m in track if not m.is_meta]


def _humanise(src: Path, out: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(_TOOL), str(src), str(out), *args],
                          capture_output=True, text=True)


def check_a_consort_writes_its_dialect(tmp_path: Path) -> None:
    """The violin (vpo_ks): a moving CC1, arms only at its own keys, every played note pinned to 74."""
    src, out = tmp_path / "line.mid", tmp_path / "line.human.mid"
    _running_line(src)
    proc = _humanise(src, out, "--consort", "violin_unaccompanied", "--profile", "violin/cantabile")
    assert proc.returncode == 0, proc.stderr[-600:]
    msgs = _messages(out)
    values = [m.value for m in msgs if m.type == "control_change" and m.control == _DYNAMIC_CC]
    arms = {m.note for m in msgs if m.type == "note_on" and m.velocity == 1}
    played = {m.velocity for m in msgs if m.type == "note_on" and m.velocity >= 2}
    assert len(set(values)) > 1, f"the violin consort wrote CC1 {values[:12]}: no moving dynamic"
    assert arms and arms <= {36, 40}, f"the violin's arms must be its own keys 36/40, got {sorted(arms)}"
    assert played == {74}, f"vpo_ks pins every played note-on to 74, got {sorted(played)}"


def check_the_cello_consort_arms_the_cello_keys(tmp_path: Path) -> None:
    """MUST REJECT the defect: a cello humanised through its consort arms the Philharmonia patch's own
    switches, never the violin's 36/40 (full-level C2/E2 notes on that patch)."""
    src, out = tmp_path / "cello.mid", tmp_path / "cello.human.mid"
    _running_line(src, _CELLO_LINE)
    proc = _humanise(src, out, "--consort", "cello_solo", "--profile", "cello/cantabile")
    assert proc.returncode == 0, proc.stderr[-600:]
    arms = {m.note for m in _messages(out) if m.type == "note_on" and m.velocity == 1}
    assert arms and arms <= {24, 25}, f"the cello's arms must be its own keys 24/25, got {sorted(arms)}"


def check_consort_is_required_and_target_refused(tmp_path: Path) -> None:
    """MUST REJECT: no --consort (who plays is not optional), and the retired --target, which names
    what replaced it."""
    src, out = tmp_path / "line.mid", tmp_path / "line.human.mid"
    _running_line(src)
    missing = _humanise(src, out, "--profile", "violin/cantabile")
    assert missing.returncode != 0 and "--consort" in missing.stderr
    retired = _humanise(src, out, "--consort", "violin_unaccompanied", "--target", "vpo_ks")
    assert retired.returncode != 0 and "--target vpo_ks is retired" in retired.stderr
    assert not out.exists(), "a refused humanise wrote a file"


def check_a_channel_the_consort_does_not_bind_is_refused(tmp_path: Path) -> None:
    """MUST REJECT: channel i is voice i, so notes on channel 3 have no player in a one-voice consort."""
    src, out = tmp_path / "ch3.mid", tmp_path / "ch3.human.mid"
    _running_line(src, channel=3)
    proc = _humanise(src, out, "--consort", "violin_unaccompanied")
    assert proc.returncode != 0 and "plays on channels [3]" in proc.stderr, proc.stderr[-600:]


def check_the_profile_names_only_the_style(tmp_path: Path) -> None:
    """The consort's row is who plays (ruling 2026-08-24; the retired mismatch assert is not
    reintroduced): a harpsichord profile on the cello consort humanises as the cello, byte for byte, and
    the program is the consort's instrument's, whatever the input says."""
    src = tmp_path / "cello.mid"
    _running_line(src, _CELLO_LINE)
    outs = [tmp_path / f"{i}.human.mid" for i in range(3)]
    for out, profile in zip(outs, ("harpsichord/cantabile", "cello/cantabile", "cantabile")):
        proc = _humanise(src, out, "--consort", "cello_solo", "--profile", profile)
        assert proc.returncode == 0, proc.stderr[-600:]
    assert outs[0].read_bytes() == outs[1].read_bytes() == outs[2].read_bytes()
    program = int(yaml.safe_load((_ROOT / "data" / "instruments" / "cello.yaml").read_text(encoding="utf-8"))
                  ["gm_program"])
    assert {m.program for m in _messages(outs[0]) if m.type == "program_change"} == {program}
