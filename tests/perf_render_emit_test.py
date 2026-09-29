"""Checks for the target-agnostic emitter in `_write_mid` (perf-render spec 3,
test matrix rows 2-6).

The keystone is byte-identity: a keyboard event list rendered with no dialect,
and again with a velocity-mode dialect carrying a curve, must produce identical
bytes (row 2). The other rows pin the CC stream (row 3), the no-CC modes
(row 4), the keyswitch (row 5), and the gm soundfont's CC11/keyswitch-no-op
(row 6). Curves and articulation records are supplied by hand here; P2/P3 generate them.
A keyswitch voice arms every note from its record (`VoiceCurves.note_at`), so every fixture
that arms keys a record at every onset.

Since 2026-09-29 (the Philharmonia cello landing, phase B) a voice's dialect is its
instrument mix's -- its `target` and its own `keyswitch` -- passed one per voice as
`dialects`, with no MixPlan (so no phrasing pass moves these fixtures' lengths)."""
from fractions import Fraction
from pathlib import Path

import mido
import pytest

from exordium.exordium_ccrender import _append_keyswitch
from exordium.exordium_writer import _Event, _build_mid, _write_mid
from humanisation.curve import Breakpoint, ControlCurve, constant_curve
from humanisation.target import NoteArticulation, RenderTarget, VoiceCurves
from humanisation.target_loader import build_target, load_target
from mix.instrument_mix import InstrumentMix

# Every channel's General MIDI program (the harpsichord's): the writer takes no default (S9.3).
_PROGRAMS: dict[int, int] = {ch: 6 for ch in range(16)}


def _art(labels: dict[int, str]) -> dict[int, NoteArticulation]:
    """Articulation records for hand fixtures: each tick's label, unshaped, no written rest."""
    return {tick: NoteArticulation(label=label, shaping=Fraction(1), rest_follows=False)
            for tick, label in labels.items()}


def _keys(sustain: int, staccato: int) -> dict[str, int]:
    """A full four-label switch map (a keyswitch mix names every label)."""
    return {"legato": sustain, "tenuto": sustain, "non_legato": sustain, "staccato": staccato}


def _dialect(target: str | RenderTarget, keyswitch: dict[str, int] | None = None) -> InstrumentMix:
    """An instrument mix carrying one dialect: a shipped target by name, or a built one."""
    loaded: RenderTarget = load_target(target) if isinstance(target, str) else target
    return InstrumentMix(name=f"probe_{loaded.name}", target=loaded, keyswitch=keyswitch or {})


_SINE: tuple[InstrumentMix, ...] = (_dialect("sine_baroque", _keys(24, 26)),)
_PIANOTEQ: tuple[InstrumentMix, ...] = (_dialect("pianoteq_harpsichord"),) * 2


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
    """Rise to a mid-note peak, then taper -- a messa di voce across [0, 2]."""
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
# Row 2 -- byte-identity (the keystone).
# ---------------------------------------------------------------------------


def check_no_dialect_and_velocity_dialect_are_byte_identical(tmp_path: Path) -> None:
    events: list[_Event] = _keyboard_events()
    none_path: Path = tmp_path / "none.mid"
    velocity_path: Path = tmp_path / "velocity.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C",
               path=none_path, tempo_bpm=96, programs=_PROGRAMS)
    # A velocity-mode dialect WITH a supplied curve must still emit no CC, so the
    # bytes do not move (the keyboard loses nothing).
    _write_mid(events=events, metre=(4, 4), home_key="C",
               path=velocity_path, tempo_bpm=96, programs=_PROGRAMS,
               dialects=_PIANOTEQ,
               curves={0: VoiceCurves(dynamic=_bloom_curve()),
                       1: VoiceCurves(dynamic=_bloom_curve())})
    assert none_path.read_bytes() == velocity_path.read_bytes(), (
        "a velocity-mode target with a curve changed the keyboard bytes; the "
        "byte-identity keystone is broken"
    )


# ---------------------------------------------------------------------------
# Row 3 -- CC emission (the bloom).
# ---------------------------------------------------------------------------


def check_cc_mode_emits_a_nonflat_dynamic_stream(tmp_path: Path) -> None:
    path: Path = tmp_path / "wind.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96, programs=_PROGRAMS,
               dialects=_SINE,
               curves={0: VoiceCurves(dynamic=_bloom_curve())})
    cc1: list[int] = _cc_values(path, control=1)
    assert len(set(cc1)) >= 2, (
        f"a held wind note + a shaped curve must emit a non-flat CC1 stream "
        f"(messa di voce); got {cc1}"
    )


# ---------------------------------------------------------------------------
# Row 4 -- no-CC modes.
# ---------------------------------------------------------------------------


def check_velocity_mode_emits_no_cc(tmp_path: Path) -> None:
    path: Path = tmp_path / "kbd.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96, programs=_PROGRAMS,
               dialects=_PIANOTEQ,
               curves={0: VoiceCurves(dynamic=_bloom_curve())})
    mid = mido.MidiFile(str(path))
    assert not any(m.type == "control_change" for t in mid.tracks for m in t), (
        "a velocity-mode target emitted a CC; velocity IS the dynamic"
    )


# ---------------------------------------------------------------------------
# Row 5 -- keyswitch.
# ---------------------------------------------------------------------------


def check_keyswitch_fires_immediately_before_onset_on_sine(tmp_path: Path) -> None:
    onset: Fraction = Fraction(1, 4)            # tick 480
    events: list[_Event] = [_Event(onset=onset, duration=Fraction(1, 4),
                                    pitch=72, channel=0, velocity=80)]
    onset_tick: int = int(onset * 1920)
    path: Path = tmp_path / "ks.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, dialects=_SINE,
               curves={0: VoiceCurves(dynamic=constant_curve(0.5),
                                      articulation=_art({onset_tick: "staccato"}))})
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
               tempo_bpm=96, programs=_PROGRAMS, dialects=_PIANOTEQ,
               curves={0: VoiceCurves(articulation=_art({onset_tick: "staccato"}))})
    assert not any(
        m.note == 26 for _t, m in _abs_messages(path, channel=0)
        if m.type in ("note_on", "note_off")
    ), "a duration-mode target must not emit a keyswitch note"


# ---------------------------------------------------------------------------
# Row 6 -- gm soundfont (CC11, keyswitch no-op).
# ---------------------------------------------------------------------------


def check_gm_emits_cc11_not_cc1_and_keyswitch_noops(tmp_path: Path) -> None:
    path: Path = tmp_path / "gm.mid"
    _write_mid(events=_held_wind_event(), metre=(4, 4), home_key="C",
               path=path, tempo_bpm=96, programs=_PROGRAMS,
               dialects=(_dialect("gm_soundfont"),),
               curves={0: VoiceCurves(dynamic=_bloom_curve(),
                                      articulation=_art({0: "staccato"}))})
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


def check_cc_attack_velocity_pins_note_on(tmp_path: Path) -> None:
    # A cc-mode target with attack_velocity emits EVERY played note-on at that
    # fixed velocity (CC1 owns loudness, so the composed velocity must not
    # double-count through the engine's amp_veltrack) -- while the keyswitch
    # ARMING note keeps its own velocity 1. The two events carry different
    # composed velocities (55, 99); both must come out pinned.
    target = build_target(
        data={"dynamic": {"mode": "cc", "dynamic_cc": 1, "attack_velocity": 74},
              "articulation": {"mode": "keyswitch"}},
        name="pin_test")
    events = [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=72,
               channel=0, velocity=55),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=74,
               channel=0, velocity=99),
    ]
    path: Path = tmp_path / "pinned.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=100, programs=_PROGRAMS, dialects=(_dialect(target, _keys(36, 40)),),
               curves={0: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)),
                                      articulation=_art({0: "staccato", 480: "staccato"}))})
    mid = mido.MidiFile(str(path))
    played = [m.velocity for t in mid.tracks for m in t
              if m.type == "note_on" and m.velocity > 0 and m.note >= 48]
    ks = [m.velocity for t in mid.tracks for m in t
          if m.type == "note_on" and m.velocity > 0 and m.note == 40]
    assert played and all(v == 74 for v in played), (
        f"a cc attack_velocity target must pin every played note-on to 74; "
        f"got {played}"
    )
    assert ks and all(v == 1 for v in ks), (
        f"the keyswitch arming note keeps velocity 1, not the pin; got {ks}"
    )


def check_cc_without_attack_velocity_keeps_composed_velocity(tmp_path: Path) -> None:
    # The pin is opt-in: a cc-mode target with NO attack_velocity leaves the
    # composed note-on velocities untouched (today's behaviour).
    target = build_target(
        data={"dynamic": {"mode": "cc", "dynamic_cc": 1}}, name="unpinned")
    events = [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=72,
               channel=0, velocity=55),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=74,
               channel=0, velocity=99),
    ]
    path: Path = tmp_path / "unpinned.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=100, programs=_PROGRAMS, dialects=(_dialect(target),),
               curves={0: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)))})
    mid = mido.MidiFile(str(path))
    played = sorted(m.velocity for t in mid.tracks for m in t
                    if m.type == "note_on" and m.velocity > 0 and m.note >= 48)
    assert played == [55, 99], (
        f"no attack_velocity -> composed velocities are untouched; got {played}"
    )


def check_keyswitch_uses_per_voice_instrument_map(tmp_path: Path) -> None:
    # Two voices on ONE keyswitch dialect, each on a patch with its OWN keyswitch
    # octave (voice 0 staccato -> 40 = e2, voice 1 staccato -> 88 = e6). The emitter
    # must arm EACH voice at its own switch note -- a mixed VPO consort places its
    # switch keys at different octaves to clear each instrument's range.
    v0 = InstrumentMix(name="hi", target=load_target("vpo_ks"), keyswitch=_keys(36, 40))
    v1 = InstrumentMix(name="lo", target=load_target("vpo_ks"), keyswitch=_keys(84, 88))
    events = [
        _Event(onset=Fraction(0), duration=Fraction(1, 8), pitch=72,
               channel=0, velocity=80),
        _Event(onset=Fraction(0), duration=Fraction(1, 8), pitch=50,
               channel=1, velocity=80),
    ]
    curves = {
        0: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)),
                       articulation=_art({0: "staccato"})),
        1: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)),
                       articulation=_art({0: "staccato"})),
    }
    path: Path = tmp_path / "perkey.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=100, programs=_PROGRAMS, curves=curves, dialects=(v0, v1))
    v0_ks = {m.note for _t, m in _abs_messages(path, channel=0)
             if m.type == "note_on" and m.note in (40, 88)}
    v1_ks = {m.note for _t, m in _abs_messages(path, channel=1)
             if m.type == "note_on" and m.note in (40, 88)}
    assert v0_ks == {40}, f"voice 0 must arm its own staccato switch (40); got {v0_ks}"
    assert v1_ks == {88}, f"voice 1 must arm its own staccato switch (88); got {v1_ks}"


def check_non_ks_voice_in_ks_consort_arms_nothing(tmp_path: Path) -> None:
    # A voice on a patch with NO switch range (a VCSL patch: the vcsl dialect, no
    # keyswitch map) must arm NO switch notes and write no CC, even labelled and with a
    # curve -- otherwise a c2/e2 switch would SOUND on it. Per-voice, not piece-global.
    v0 = InstrumentMix(name="novks", target=load_target("vcsl"))   # no keyswitch map
    events = [_Event(onset=Fraction(0), duration=Fraction(1, 8), pitch=72,
                     channel=0, velocity=80)]
    curves = {0: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)),
                             articulation=_art({0: "staccato"}))}
    path: Path = tmp_path / "noks.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=100, programs=_PROGRAMS, curves=curves, dialects=(v0,))
    switch_notes = [m.note for _t, m in _abs_messages(path, channel=0)
                    if m.type in ("note_on", "note_off") and m.note < 55]
    assert not switch_notes, (
        f"a non-KS voice must arm no switch notes; got {switch_notes}"
    )
    assert _cc_values(path, control=1) == [], "a velocity dialect writes no dynamic CC"


def check_a_velocity_voice_beside_a_cc_voice_keeps_its_velocity(tmp_path: Path) -> None:
    """MUST-REJECT the old piece-global dialect: one target for every voice pinned a VCSL recorder to
    velocity 74 and gave it a CC1 it ignores. Per voice, the vcsl voice keeps its composed velocities
    (55, 99) with no CC and no arm, while the vpo_ks voice beside it rides CC1, arms and pins 74."""
    events = [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=72, channel=0, velocity=55),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=74, channel=0, velocity=99),
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=60, channel=1, velocity=55),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=62, channel=1, velocity=99),
    ]
    curves = {v: VoiceCurves(dynamic=_bloom_curve(), articulation=_art({0: "staccato", 480: "legato"}))
              for v in (0, 1)}
    path: Path = tmp_path / "mixed.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path, tempo_bpm=100, programs=_PROGRAMS,
               curves=curves, dialects=(_dialect("vpo_ks", _keys(36, 40)), _dialect("vcsl")))
    cc_voice = _abs_messages(path, channel=0)
    velocity_voice = _abs_messages(path, channel=1)
    assert sorted(m.velocity for _t, m in velocity_voice if m.type == "note_on") == [55, 99]
    assert not any(m.type == "control_change" for _t, m in velocity_voice)
    assert [m.velocity for _t, m in cc_voice if m.type == "note_on" and m.note >= 48] == [74, 74]
    assert {m.note for _t, m in cc_voice if m.type == "note_on" and m.velocity == 1} == {36, 40}
    assert len({m.value for _t, m in cc_voice if m.type == "control_change" and m.control == 1}) >= 2


def check_no_dialect_writes_no_dialect(tmp_path: Path) -> None:
    """The consort-less path (the keyboard corpus): with no dialects, curves and labels write nothing --
    no CC, no arm, the composed velocities."""
    path: Path = tmp_path / "none.mid"
    _write_mid(events=_keyboard_events(), metre=(4, 4), home_key="C", path=path, tempo_bpm=96,
               programs=_PROGRAMS, curves={0: VoiceCurves(dynamic=_bloom_curve(), articulation=_art({0: "staccato"}))})
    mid = mido.MidiFile(str(path))
    assert not any(m.type == "control_change" for t in mid.tracks for m in t)
    assert sorted(m.velocity for t in mid.tracks for m in t if m.type == "note_on") == [72, 76, 80]


def check_a_voice_the_dialects_do_not_cover_is_refused() -> None:
    """MUST-REJECT: a consort voice plays a patch, and a patch speaks a dialect -- never the empty one."""
    with pytest.raises(AssertionError, match="voice 1 has no dialect"):
        _build_mid(events=_keyboard_events(), metre=(4, 4), home_key="C", tempo_bpm=96, programs=_PROGRAMS,
                   dialects=(_dialect("vcsl"),))


def check_a_mix_plan_without_dialects_is_refused() -> None:
    """MUST-REJECT: phrasing a consort (a MixPlan) while writing no dialect is #0486 at the writer."""
    from mix.consort import DuckTreatment
    from mix.mix_resolve_types import MixPlan, VoicePhrasing
    plan = MixPlan(voices={0: VoicePhrasing(_dialect("vcsl"), ((Fraction(0), Fraction(4)),))},
                   duck=DuckTreatment(depth_db=0.0))
    with pytest.raises(AssertionError, match="handed no dialects"):
        _build_mid(events=_held_wind_event(), metre=(4, 4), home_key="C", tempo_bpm=96, programs=_PROGRAMS,
                   mix=plan)


def check_an_unmapped_label_on_a_keyswitch_voice_asserts() -> None:
    """MUST-REJECT: a label with no key would play whichever switch latched last (was a silent no-op).
    There is no unlabelled note to skip any more: every note of an armed voice carries its record, and a
    note without one is refused before it reaches the arm (check_a_keyswitch_note_without_a_record_is_refused)."""
    with pytest.raises(AssertionError, match="has no switch key"):
        _append_keyswitch(raw=[], ch=0, onset_tick=480, label="staccato", keyswitch={"legato": 36})
    raw: list = []
    _append_keyswitch(raw=raw, ch=0, onset_tick=480, label="legato", keyswitch={"legato": 36})
    assert [m.note for _t, _k, m in raw] == [36, 36], "a mapped label arms its key (on, then off at the onset)"


def check_a_played_note_at_the_arm_velocity_is_refused() -> None:
    """MUST-REJECT: velocity 1 is the keyswitch arm's, reserved by the writer, and 0 is a release --
    a played note written at either would be read back as an arm or a release and never heard as a
    note. The writer refuses it (`exordium_shape.shape_for_render`). The HOLD half: velocity 2, the
    softest played note, builds."""
    def _one(velocity: int) -> list[_Event]:
        return [_Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=60,
                       channel=0, velocity=velocity)]
    for velocity in (0, 1):
        with pytest.raises(AssertionError, match="keyswitch arm"):
            _build_mid(events=_one(velocity), metre=(4, 4), home_key="C", tempo_bpm=60,
                       programs=_PROGRAMS)
    built = _build_mid(events=_one(2), metre=(4, 4), home_key="C", tempo_bpm=60,
                       programs=_PROGRAMS)
    assert [m.velocity for t in built.tracks for m in t if m.type == "note_on"] == [2]


def check_a_keyswitch_note_without_a_record_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: an armed voice whose records miss one note's onset. Before 2026-09-29 the arm was
    skipped (`articulation.get` -> None), so the note played whichever switch latched last; now the
    writer refuses, naming the tick."""
    events = [
        _Event(onset=Fraction(0), duration=Fraction(1, 4), pitch=72, channel=0, velocity=80),
        _Event(onset=Fraction(1, 4), duration=Fraction(1, 4), pitch=74, channel=0, velocity=80),
    ]
    curves = {0: VoiceCurves(dynamic=constant_curve(Fraction(1, 2)), articulation=_art({0: "staccato"}))}
    with pytest.raises(AssertionError, match="no articulation record at tick 480"):
        _write_mid(events=events, metre=(4, 4), home_key="C", path=tmp_path / "missing.mid", tempo_bpm=100,
                   programs=_PROGRAMS, curves=curves, dialects=(_dialect("vpo_ks", _keys(36, 40)),))
