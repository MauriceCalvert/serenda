"""Checks for the target-agnostic emitter in `_write_mid` (perf-render spec 3,
test matrix rows 2-6).

The keystone is byte-identity: a keyboard event list rendered with no target,
and again with a velocity-mode target carrying a curve, must produce identical
bytes (row 2). The other rows pin the CC stream (row 3), the no-CC modes
(row 4), the keyswitch (row 5), and the gm soundfont's CC11/keyswitch-no-op
(row 6). Curves and labels are supplied by hand here; P2/P3 generate them."""
from fractions import Fraction
from pathlib import Path

import mido

from exordium.exordium_writer import _Event, _write_mid
from humanisation.curve import Breakpoint, ControlCurve, constant_curve
from humanisation.target import VoiceCurves, load_target


def _keyboard_events() -> list[_Event]:
    """A small two-voice keyboard fragment (a chord and a melody step)."""
    return [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=60,
               channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48,
               channel=1, velocity=72),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=64,
               channel=0, velocity=76),
    ]


def _held_wind_event() -> list[_Event]:
    """One voice, a single two-whole-note held note (the messa-di-voce case)."""
    return [_Event(onset=Fraction(0), duration=Fraction(2), pitch=72,
                   channel=0, velocity=80)]


def _bloom_curve() -> ControlCurve:
    """Rise to a mid-note peak, then taper — a messa di voce across [0, 2]."""
    return ControlCurve(points=(
        Breakpoint(onset=Fraction(0), value=0.20),
        Breakpoint(onset=Fraction(1), value=0.95),
        Breakpoint(onset=Fraction(2), value=0.30),
    ))


def _cc_values(path: Path, control: int) -> list[int]:
    mid = mido.MidiFile(str(path))
    return [m.value for t in mid.tracks for m in t
            if m.type == "control_change" and m.control == control]


def _abs_messages(path: Path, channel: int) -> list[tuple[int, mido.Message]]:
    mid = mido.MidiFile(str(path))
    out: list[tuple[int, mido.Message]] = []
    for track in mid.tracks:
        tick: int = 0
        for m in track:
            tick += m.time
            if not m.is_meta and getattr(m, "channel", None) == channel:
                out.append((tick, m))
    return out


# ---------------------------------------------------------------------------
# Row 2 — byte-identity (the keystone).
# ---------------------------------------------------------------------------


def check_no_target_and_velocity_target_are_byte_identical(tmp_path: Path) -> None:
    events: list[_Event] = _keyboard_events()
    none_path: Path = tmp_path / "none.mid"
    velocity_path: Path = tmp_path / "velocity.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C",
               path=none_path, tempo_bpm=96)
    # A velocity-mode target WITH a supplied curve must still emit no CC, so the
    # bytes do not move (the keyboard loses nothing).
    _write_mid(events=events, metre=(4, 4), home_key="C",
               path=velocity_path, tempo_bpm=96,
               target=load_target("pianoteq_harpsichord"),
               curves={0: VoiceCurves(dynamic=_bloom_curve()),
                       1: VoiceCurves(dynamic=_bloom_curve())})
    assert none_path.read_bytes() == velocity_path.read_bytes(), (
        "a velocity-mode target with a curve changed the keyboard bytes; the "
        "byte-identity keystone is broken"
    )


# ---------------------------------------------------------------------------
# Row 3 — CC emission (the bloom).
# ---------------------------------------------------------------------------


def check_cc_mode_emits_a_nonflat_dynamic_stream(tmp_path: Path) -> None:
    path: Path = tmp_path / "wind.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96,
               target=load_target("sine_baroque"),
               curves={0: VoiceCurves(dynamic=_bloom_curve())})
    cc1: list[int] = _cc_values(path, control=1)
    assert len(set(cc1)) >= 2, (
        f"a held wind note + a shaped curve must emit a non-flat CC1 stream "
        f"(messa di voce); got {cc1}"
    )


# ---------------------------------------------------------------------------
# Row 4 — no-CC modes.
# ---------------------------------------------------------------------------


def check_velocity_mode_emits_no_cc(tmp_path: Path) -> None:
    path: Path = tmp_path / "kbd.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96,
               target=load_target("pianoteq_harpsichord"),
               curves={0: VoiceCurves(dynamic=_bloom_curve())})
    mid = mido.MidiFile(str(path))
    assert not any(m.type == "control_change" for t in mid.tracks for m in t), (
        "a velocity-mode target emitted a CC; velocity IS the dynamic"
    )


# ---------------------------------------------------------------------------
# Row 5 — keyswitch.
# ---------------------------------------------------------------------------


def check_keyswitch_fires_immediately_before_onset_on_sine(tmp_path: Path) -> None:
    onset: Fraction = Fraction(1, 4)            # tick 480
    events: list[_Event] = [_Event(onset=onset, duration=Fraction(1, 4),
                                    pitch=72, channel=0, velocity=80)]
    onset_tick: int = int(onset * 1920)
    path: Path = tmp_path / "ks.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, target=load_target("sine_baroque"),
               curves={0: VoiceCurves(dynamic=constant_curve(0.5),
                                      articulation={onset_tick: "staccato"})})
    ks_ons: list[tuple[int, mido.Message]] = [
        (t, m) for t, m in _abs_messages(path, channel=0)
        if m.type == "note_on" and m.note == 26
    ]
    assert len(ks_ons) == 1, (
        f"sine_baroque must fire the staccato keyswitch (note 26) once; "
        f"got {ks_ons}"
    )
    ks_tick, ks_msg = ks_ons[0]
    assert ks_tick == onset_tick - 1, (
        f"the keyswitch must arm a tick before the onset {onset_tick}, "
        f"fired at {ks_tick}"
    )
    assert ks_msg.velocity == 1, f"keyswitch velocity must be 1, got {ks_msg.velocity}"


def check_keyswitch_silent_on_velocity_duration_target(tmp_path: Path) -> None:
    onset: Fraction = Fraction(1, 4)
    events: list[_Event] = [_Event(onset=onset, duration=Fraction(1, 4),
                                    pitch=72, channel=0, velocity=80)]
    onset_tick: int = int(onset * 1920)
    path: Path = tmp_path / "noks.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, target=load_target("pianoteq_harpsichord"),
               curves={0: VoiceCurves(articulation={onset_tick: "staccato"})})
    assert not any(
        m.note == 26 for _t, m in _abs_messages(path, channel=0)
        if m.type in ("note_on", "note_off")
    ), "a duration-mode target must not emit a keyswitch note"


# ---------------------------------------------------------------------------
# Row 6 — gm soundfont (CC11, keyswitch no-op).
# ---------------------------------------------------------------------------


def check_gm_emits_cc11_not_cc1_and_keyswitch_noops(tmp_path: Path) -> None:
    path: Path = tmp_path / "gm.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96,
               target=load_target("gm_soundfont"),
               curves={0: VoiceCurves(dynamic=_bloom_curve(),
                                      articulation={0: "staccato"})})
    assert len(set(_cc_values(path, control=11))) >= 2, (
        "gm_soundfont must shape CC11 (amplitude) from the curve"
    )
    assert _cc_values(path, control=1) == [], (
        "gm_soundfont must not emit CC1 (the SINE dynamic CC)"
    )
    mid = mido.MidiFile(str(path))
    assert not any(
        m.type in ("note_on", "note_off") and m.note == 26
        for t in mid.tracks for m in t
    ), "gm_soundfont is duration-mode; its keyswitch labels must no-op"
