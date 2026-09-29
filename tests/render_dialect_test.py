"""The render gate (`publisher.render_dialect`): a voice's MIDI speaks its patch's dialect, and the patch
speaks what its mix declares (the Philharmonia cello landing, phase B, 2026-09-29).

It replaces `reaper_render.assert_dynamics_present`, whose three fixtures are carried here (a moving
CC1 passes; none, or a constant one, is refused) -- now judged per voice by its own dialect, so a
velocity voice needs no waiver. Every rule ships the fixture it must refuse.
"""
import mido
import pytest

from humanisation.target_loader import load_target
from mix.instrument_mix import InstrumentMix, load_instrument_mix
from publisher.render_dialect import (
    assert_patch_speaks,
    assert_voice_speaks,
    loudness_ccs,
    switch_arms,
    switch_keys,
)
from publisher.sfz_regions import sfz_regions

_NOTE_TICKS: int = 240


def _track(*, notes: int = 8, cc: list[int] | None = None, control: int = 1,
           arms: tuple[int, ...] = ()) -> mido.MidiTrack:
    """One voice: *notes* played notes at velocity 74, each preceded by a 1-tick arm cycling through
    *arms*, and the CC values *cc* (one per note, before its note; the last value held after)."""
    track = mido.MidiTrack()
    for i in range(notes):
        if cc is not None:
            track.append(mido.Message("control_change", control=control, value=cc[min(i, len(cc) - 1)], time=0))
        if arms:
            track.append(mido.Message("note_on", note=arms[i % len(arms)], velocity=1, time=0))
            track.append(mido.Message("note_off", note=arms[i % len(arms)], velocity=0, time=1))
        track.append(mido.Message("note_on", note=60 + i % 12, velocity=74, time=0))
        track.append(mido.Message("note_off", note=60 + i % 12, velocity=0, time=_NOTE_TICKS))
    return track


def _speaks(track: mido.MidiTrack, mix: InstrumentMix, *, flat_ok: bool = False) -> None:
    assert_voice_speaks(track, mix, voice=0, consort="probe_consort", flat_ok=flat_ok)


_MOVING: list[int] = [50, 60, 70, 80]


# --- the MIDI half ----------------------------------------------------------------------------------------


def check_foreign_switch_arms_are_refused() -> None:
    """MUST-REJECT: the OURS_cello_v3 shape -- the violin's keys 36/40 armed on the Philharmonia cello,
    whose switches are 24/25, so the patch plays them as full-level C2/E2 notes."""
    with pytest.raises(AssertionError, match=r"arms switch keys \[36, 40\].*--consort probe_consort"):
        _speaks(_track(cc=_MOVING, arms=(36, 40)), load_instrument_mix("cello"))
    _speaks(_track(cc=_MOVING, arms=(24, 25)), load_instrument_mix("cello"))


def check_a_cc_voice_without_its_curve_is_refused() -> None:
    """MUST-REJECT (#0486, ported): a cc voice with no CC1, with a CONSTANT CC1, or with a moving CC on
    another controller renders dead-flat on its resting layer. HOLD: a moving CC1 passes."""
    violin: InstrumentMix = load_instrument_mix("violin")
    for flat in (_track(arms=(36,)), _track(cc=[64], arms=(36,)), _track(cc=_MOVING, control=11, arms=(36,))):
        with pytest.raises(AssertionError, match="no moving CC1"):
            _speaks(flat, violin)
    _speaks(_track(cc=_MOVING, arms=(36, 40)), violin)


def check_a_keyswitch_voice_that_arms_nothing_is_refused() -> None:
    """MUST-REJECT: a stale no-switch render (the old `--target vpo`) has its curve but no arms, and
    plays the patch's default switch throughout."""
    with pytest.raises(AssertionError, match="arms no switch key"):
        _speaks(_track(cc=_MOVING), load_instrument_mix("violin"))


def check_a_velocity_voice_needs_no_flag() -> None:
    """The old guard refused this without --allow-flat-dynamics: a harpsichord carries no CC by nature."""
    _speaks(_track(), load_instrument_mix("harpsichord"))


def check_a_mixed_consort_is_judged_per_voice() -> None:
    """A velocity recorder beside a cc/keyswitch flute: each passes on its own dialect, and the flute
    alone is refused once its curve is gone."""
    recorder, flute = load_instrument_mix("recorder_bass"), load_instrument_mix("flute_concert")
    _speaks(_track(), recorder)
    _speaks(_track(cc=_MOVING, arms=(36, 40)), flute)
    with pytest.raises(AssertionError, match="mix 'flute_concert'"):
        _speaks(_track(arms=(36, 40)), flute)


def check_flat_ok_waives_only_the_performance_rules() -> None:
    """A deliberately flat, unarticulated measurement MIDI (measure_key_evenness --scale-mid) passes
    with flat_ok -- but a foreign arm is refused even then."""
    violin: InstrumentMix = load_instrument_mix("violin")
    _speaks(_track(cc=[64]), violin, flat_ok=True)
    with pytest.raises(AssertionError, match="arms switch keys"):
        _speaks(_track(cc=[64], arms=(24,)), load_instrument_mix("violin"), flat_ok=True)


def check_arms_are_not_counted_as_sounding_notes() -> None:
    """The opening is 100 SOUNDING notes. A track whose CC1 first moves at its 60th note, every note
    armed: counting the arms as notes would end the window at note 50 and refuse it."""
    track = _track(notes=120, cc=[64] * 59 + [70], arms=(36,))
    _speaks(track, load_instrument_mix("violin"))
    assert switch_arms(track) == [36] * 120


def check_a_played_velocity_one_note_is_an_arm() -> None:
    """The arm's mark is its reserved velocity (midi.midi_played); a played note is never written at it."""
    track = mido.MidiTrack([mido.Message("note_on", note=24, velocity=1, time=0),
                            mido.Message("note_on", note=60, velocity=2, time=0)])
    assert switch_arms(track) == [24]


# --- the patch half ---------------------------------------------------------------------------------------

_VPO_VIOLIN: str = ("<global> sw_lokey=c2 sw_hikey=f2 sw_default=c2 amp_veltrack=60 gain_cc1=34 "
                    "<group> sw_last=c2 <region> lokey=55 hikey=100 sample=a.wav "
                    "<group> sw_last=e2 <region> lokey=55 hikey=100 sample=b.wav")
_PHILHARMONIA: str = ("<global> sw_lokey=23 sw_hikey=26 amp_veltrack=0 "
                      "<group> sw_last=24 xfin_locc1=0 xfin_hicc1=32 <region> lokey=36 hikey=76 sample=a.wav "
                      "<group> sw_last=25 xfout_locc1=96 xfout_hicc1=127 <region> lokey=36 hikey=76 sample=b.wav")
_VCSL_PIANO: str = ("<control> default_path=x/ <group> locc64=0 hicc64=63 "
                    "<region> lokey=21 hikey=108 sample=a.wav")
_VCSL_PLAIN: str = "<region> lokey=36 hikey=90 sample=a.wav"


def check_real_shapes_pass() -> None:
    """The three shipped shapes: a VPO -KS violin (gain_cc1, c2-f2), the Philharmonia cello (xf cc1,
    23-26), a VCSL piano whose locc64/hicc64 pedal condition is not loudness."""
    assert_patch_speaks(load_instrument_mix("violin"), _VPO_VIOLIN, where="vpo")
    assert_patch_speaks(load_instrument_mix("cello"), _PHILHARMONIA, where="philharmonia")
    assert_patch_speaks(load_instrument_mix("piano"), _VCSL_PIANO, where="piano")
    assert loudness_ccs(sfz_regions(_VCSL_PIANO)) == frozenset()
    assert switch_keys(sfz_regions(_PHILHARMONIA)) == frozenset({23, 24, 25, 26})


def check_patch_switch_range_must_hold_the_map() -> None:
    """MUST-REJECT both ways the cello and violin keys can land on the wrong patch: the cello's 24/25
    on a VPO -KS-C6 patch (switches c6-f6), and the violin's 36/40 on the Philharmonia shape (23-26)."""
    vpo_c6: str = "<group> sw_lokey=c6 sw_hikey=f6 gain_cc1=34 <region> lokey=36 hikey=81 sample=a.wav"
    with pytest.raises(AssertionError, match=r"arms switch keys \[24, 25\]"):
        assert_patch_speaks(load_instrument_mix("cello"), vpo_c6, where="c6")
    with pytest.raises(AssertionError, match=r"arms switch keys \[36, 40\]"):
        assert_patch_speaks(load_instrument_mix("violin"), _PHILHARMONIA, where="philharmonia")


def check_a_cc_dialect_on_a_velocity_patch_is_refused() -> None:
    with pytest.raises(AssertionError, match="declares loudness on CC1"):
        assert_patch_speaks(load_instrument_mix("violin"), _VCSL_PLAIN, where="vcsl")


def check_a_velocity_dialect_on_a_cc_patch_is_refused() -> None:
    """MUST-REJECT: #0486 declared wrongly -- every note would sit at the patch's resting CC."""
    with pytest.raises(AssertionError, match="resting CC"):
        assert_patch_speaks(load_instrument_mix("harpsichord"),
                            "<group> gain_cc1=34 <region> lokey=36 hikey=90 sample=a.wav", where="cc")


def check_a_wrong_dynamic_cc_is_refused() -> None:
    """MUST-REJECT: a CC11 dialect on a patch whose loudness rides CC1."""
    gm = InstrumentMix(name="probe", target=load_target("gm_soundfont"))
    with pytest.raises(AssertionError, match="declares loudness on CC11"):
        assert_patch_speaks(gm, "<group> gain_cc1=34 <region> lokey=36 hikey=90 sample=a.wav", where="cc1")


def check_a_keyswitch_dialect_needs_a_switch_range() -> None:
    with pytest.raises(AssertionError, match="switch range is empty"):
        assert_patch_speaks(load_instrument_mix("violin"),
                            "<group> gain_cc1=34 <region> lokey=55 hikey=100 sample=a.wav", where="nosw")


def check_a_duration_dialect_on_a_switch_patch_is_refused() -> None:
    """MUST-REJECT: every note would play the default switch."""
    with pytest.raises(AssertionError, match="switches on keys"):
        assert_patch_speaks(load_instrument_mix("harpsichord"),
                            "<group> sw_lokey=36 sw_hikey=41 <region> lokey=48 hikey=90 sample=a.wav", where="sw")


def check_half_a_switch_range_is_refused() -> None:
    with pytest.raises(AssertionError, match="half a keyswitch range"):
        switch_keys(sfz_regions("<group> sw_lokey=36 <region> lokey=48 hikey=90 sample=a.wav"))


def check_loudness_opcodes() -> None:
    """Gain, amplitude and volume rides and the layer crossfades carry loudness; a CC condition does not."""
    text: str = ("<region> amplitude_oncc7=100 sample=a.wav <region> volume_cc11=6 sample=b.wav "
                 "<region> xfin_locc2=0 xfin_hicc2=64 sample=c.wav <region> locc64=64 hicc64=127 sample=d.wav")
    assert loudness_ccs(sfz_regions(text)) == frozenset({2, 7, 11})
