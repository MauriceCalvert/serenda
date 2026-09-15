"""Tests for the render temperament (publisher.temperament, finding #0366).

The temperament used to live in each fx_source's Sforzando microtuning, which provably never
reached the audio. These pin the replacement: A-anchored per-pitch-class bends from a Scala
scale, the pitch-wheel events that carry them, and the refusals that stop a render being tuned
wrongly -- two notes needing different bends on one channel, a voice that already bends, and a
patch whose wheel spans something other than the declared range.
"""
from pathlib import Path

import mido
import pytest

from publisher.temperament import (
    Temperament, assert_patch_bends, load_temperament, temper_midi, temper_track,
)

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"
_C, _E, _F_SHARP, _A = 60, 64, 66, 69


def _scl(tmp: Path, degrees: list[str], name: str = "t.scl") -> Path:
    p: Path = tmp / name
    p.write_text("! test\n" + f"{len(degrees)}\n!\n" + "\n".join(degrees) + "\n", encoding="utf-8")
    return p


def _werckmeister() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=200.0)


# --- the offsets ------------------------------------------------------------

def check_werckmeister_is_anchored_on_a() -> None:
    """A keeps the host's reference pitch; the rest move by their tempered deviation. The
    values are the retired FFT-verified MTS chain's (C4 = 248.5 Hz at A4 = 415)."""
    offsets = _werckmeister().offsets_cents
    assert offsets[9] == 0.0                       # A
    # F# sits where A does, to the scale's written precision: werck3.scl gives A as the rounded
    # "888.26999" cents but F# as the exact ratio 1024/729, so they differ by ~5e-6 cents.
    assert offsets[6] == pytest.approx(0.0, abs=1e-3)
    assert offsets[0] == pytest.approx(11.73, abs=0.01)        # C
    assert offsets[4] == pytest.approx(1.955, abs=0.01)        # E
    assert offsets[7] == pytest.approx(7.82, abs=0.01)         # G


def check_an_equal_tempered_scale_bends_nothing(tmp_path: Path) -> None:
    equal = [f"{100.0 * k:.1f}" for k in range(1, 13)]
    temperament = load_temperament(scale=_scl(tmp_path, equal), tonic="C", bend_range_cents=200)
    assert temperament.offsets_cents == pytest.approx((0.0,) * 12, abs=1e-9)


def check_the_tonic_decides_where_the_scale_sits() -> None:
    """Werckmeister on A is a different tuning from Werckmeister on C: its major third lands
    on C#, not E."""
    on_a = load_temperament(scale=_WERCK3, tonic="A", bend_range_cents=200.0).offsets_cents
    assert on_a[1] == pytest.approx(390.225 - 400.0, abs=0.01)   # C# = degree 4 above A
    assert on_a != _werckmeister().offsets_cents


def check_bend_scales_cents_onto_the_wheel() -> None:
    assert _werckmeister().bend(_A) == 0
    assert _werckmeister().bend(_C) == round(11.73 / 200.0 * 8192)


def check_rejects_a_scale_that_is_not_twelve_degrees(tmp_path: Path) -> None:
    seven = ["200.0", "400.0", "500.0", "700.0", "900.0", "1100.0", "1200.0"]
    with pytest.raises(AssertionError, match="12 degrees"):
        load_temperament(scale=_scl(tmp_path, seven), tonic="C", bend_range_cents=200.0)


def check_rejects_an_unknown_tonic() -> None:
    with pytest.raises(AssertionError, match="not a pitch name"):
        load_temperament(scale=_WERCK3, tonic="H", bend_range_cents=200.0)


def check_rejects_an_offset_that_does_not_fit_the_wheel(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="does not fit"):
        load_temperament(scale=_WERCK3, tonic="C", bend_range_cents=5.0)


# --- the pitch-wheel events ---------------------------------------------------

def _voice(*events: tuple[str, int, int]) -> mido.MidiTrack:
    """(kind, note, delta) on channel 1."""
    track = mido.MidiTrack()
    for kind, note, delta in events:
        velocity = 80 if kind == "note_on" else 0
        track.append(mido.Message(kind, note=note, velocity=velocity, time=delta, channel=1))
    return track


def _absolute(track: mido.MidiTrack) -> list[tuple[int, str]]:
    tick, out = 0, []
    for msg in track:
        tick += msg.time
        out.append((tick, msg.type))
    return out


def check_a_bend_precedes_each_note_on_the_same_tick() -> None:
    track = _voice(("note_on", _C, 120), ("note_off", _C, 240), ("note_on", _E, 0),
                   ("note_off", _E, 240))
    tempered = temper_track(track, _werckmeister())
    assert _absolute(tempered) == [(120, "pitchwheel"), (120, "note_on"), (360, "note_off"),
                                   (360, "pitchwheel"), (360, "note_on"), (600, "note_off")]
    wheels = [m for m in tempered if m.type == "pitchwheel"]
    assert [w.pitch for w in wheels] == [_werckmeister().bend(_C), _werckmeister().bend(_E)]
    assert all(w.channel == 1 for w in wheels)


def check_a_note_needing_the_held_bend_emits_no_redundant_wheel() -> None:
    track = _voice(("note_on", _C, 0), ("note_off", _C, 240), ("note_on", _C + 12, 0),
                   ("note_off", _C + 12, 240))
    assert sum(m.type == "pitchwheel" for m in temper_track(track, _werckmeister())) == 1


def check_refuses_concurrent_notes_needing_different_bends() -> None:
    """FALSIFIABLE: one wheel cannot tune C and E at once, so the chord is refused."""
    chord = _voice(("note_on", _C, 0), ("note_on", _E, 0), ("note_off", _C, 480),
                   ("note_off", _E, 0))
    with pytest.raises(AssertionError, match="different temperament bends"):
        temper_track(chord, _werckmeister())


def check_allows_concurrent_notes_sharing_one_bend() -> None:
    """F# and A both sit at 0 in Werckmeister on C, so one wheel tunes both."""
    chord = _voice(("note_on", _F_SHARP, 0), ("note_on", _A, 0), ("note_off", _F_SHARP, 480),
                   ("note_off", _A, 0))
    assert sum(m.type == "pitchwheel" for m in temper_track(chord, _werckmeister())) == 1


def check_refuses_a_voice_that_already_bends() -> None:
    """FALSIFIABLE: a bend stream (vibrato) and a temperament bend would clobber each other."""
    track = _voice(("note_on", _C, 0), ("note_off", _C, 240))
    track.insert(0, mido.Message("pitchwheel", pitch=300, channel=1, time=0))
    with pytest.raises(AssertionError, match="already carries pitch-wheel"):
        temper_track(track, _werckmeister())


def check_temper_midi_leaves_the_tempo_track_alone() -> None:
    mid = mido.MidiFile(ticks_per_beat=480)
    tempo = mido.MidiTrack()
    tempo.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    mid.tracks += [tempo, _voice(("note_on", _C, 0), ("note_off", _C, 480))]
    tempered = temper_midi(mid, _werckmeister())
    assert tempered.tracks[0] is tempo and tempered.ticks_per_beat == 480
    assert any(m.type == "pitchwheel" for m in tempered.tracks[1])


# --- the patch's wheel span ---------------------------------------------------

def check_a_patch_using_the_sfz_default_span_is_accepted(tmp_path: Path) -> None:
    sfz = tmp_path / "harpsichord.sfz"
    sfz.write_text("<region> sample=a.wav pitch_keycenter=60\n", encoding="utf-8")
    assert_patch_bends(sfz=sfz, temperament=_werckmeister())


def check_refuses_a_patch_that_bends_further_than_declared(tmp_path: Path) -> None:
    """FALSIFIABLE: a 12-semitone wheel would make every tempered offset six times too big.
    The override hides in an #include, where it is easiest to miss."""
    (tmp_path / "controls.sfzh").write_text("bend_up=1200 bend_down=-1200\n", encoding="utf-8")
    sfz = tmp_path / "strings.sfz"
    sfz.write_text('#include "controls.sfzh"\n<region> sample=a.wav\n', encoding="utf-8")
    with pytest.raises(AssertionError, match="wrong size"):
        assert_patch_bends(sfz=sfz, temperament=_werckmeister())


def check_refuses_a_patch_that_does_not_exist(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="load no sound"):
        assert_patch_bends(sfz=tmp_path / "gone.sfz", temperament=_werckmeister())
