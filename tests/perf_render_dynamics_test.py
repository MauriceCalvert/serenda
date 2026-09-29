"""Checks for the per-voice dynamic curve (perf-render P2).

The byte-identity anchor: `curve.sample(onset)` recovers the note's velocity
exactly (so a velocity-mode target loses nothing). The wah-wah guard: a run of
short connected notes gets NO within-note shaping (only onset anchors) -- the
failure mode the design forbids. A sustained note SETTLES: it never swells above
its onset and tapers below it by its end (a bowed note loses energy, operator ear
2026-07-12) -- the reverse of the old messa-di-voce bloom. And the built curve
emits a non-flat CC stream through the writer."""
from fractions import Fraction
from pathlib import Path

import mido

from exordium.exordium_writer import _Event, _write_mid
from humanisation.curve import build_dynamic_curves
from humanisation.target import VoiceCurves
from humanisation.target_loader import load_target
from mix.instrument_mix import InstrumentMix

# Every channel's General MIDI program (the harpsichord's): the writer takes no default (S9.3).
_PROGRAMS: dict[int, int] = {ch: 6 for ch in range(16)}


def _ev(onset: Fraction, duration: Fraction, velocity: int,
        channel: int = 0, pitch: int = 72) -> _Event:
    return _Event(onset=onset, duration=duration, pitch=pitch,
                  channel=channel, velocity=velocity)


def check_sample_at_onset_recovers_velocity() -> None:
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(1, 2), 80),
        _ev(Fraction(1, 2), Fraction(1, 2), 70),
        _ev(Fraction(1), Fraction(1), 95),
    ]
    curve = build_dynamic_curves(events)[0]
    for ev in events:
        assert round(curve.sample(ev.onset) * 127) == ev.velocity, (
            f"sample at onset {ev.onset} must recover velocity {ev.velocity}; "
            f"got {curve.sample(ev.onset) * 127}"
        )


def check_short_connected_run_has_no_per_note_bloom() -> None:
    # A run of eighth notes (each 1/8 < the bloom threshold): the curve carries
    # ONLY the onset anchors, no within-note swell -- the wah-wah guard.
    events: list[_Event] = [
        _ev(Fraction(i, 8), Fraction(1, 8), 70 + i) for i in range(8)
    ]
    curve = build_dynamic_curves(events)[0]
    bloom_onsets: set[Fraction] = {bp.onset for bp in curve.points}
    assert bloom_onsets == {ev.onset for ev in events}, (
        f"short notes must not bloom (wah-wah guard); extra breakpoints "
        f"{bloom_onsets - {ev.onset for ev in events}}"
    )


def check_held_note_settles_below_onset() -> None:
    # A held whole note then a rest: the within-note envelope NEVER rises above
    # the onset level and ends below it (a bowed note loses energy, operator ear
    # 2026-07-12) -- the reverse of the old messa-di-voce bloom.
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(1), 80),
        _ev(Fraction(2), Fraction(1, 4), 70),
    ]
    curve = build_dynamic_curves(events)[0]
    onset_level: float = 80 / 127
    within: list[float] = [curve.sample(Fraction(t, 8)) for t in range(0, 8)]
    assert max(within) <= onset_level + 1e-9, (
        "a held note must never swell above its onset level (no bloom)"
    )
    assert within[-1] < onset_level, (
        "a held note must taper below its onset level by its end (settle)"
    )


def check_connected_held_note_tapers_not_blooms() -> None:
    # A held half note immediately followed by another note (legato): it carries
    # an anchor + a single taper point BELOW the onset level, then hands off to
    # the next note -- it settles, it does not bloom.
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(1, 2), 80),
        _ev(Fraction(1, 2), Fraction(1, 2), 70),
    ]
    curve = build_dynamic_curves(events)[0]
    first_note_bps = [bp for bp in curve.points if bp.onset < Fraction(1, 2)]
    assert len(first_note_bps) == 2, (
        f"a held note carries an anchor + a taper point; got {first_note_bps}"
    )
    assert first_note_bps[1].value < first_note_bps[0].value, (
        "the held note's taper point must sit below its onset level (settle, "
        "not bloom)"
    )


def check_built_curve_emits_nonflat_cc_through_writer(tmp_path: Path) -> None:
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(2), 80),       # the held wind note
        _ev(Fraction(3), Fraction(1, 4), 70),
    ]
    curves = {
        voice: VoiceCurves(dynamic=curve)
        for voice, curve in build_dynamic_curves(events).items()
    }
    path: Path = tmp_path / "built.mid"
    _write_mid(events=events, metre=(4, 4), home_key="C", path=path,
               tempo_bpm=96, programs=_PROGRAMS, curves=curves,
               dialects=tuple(InstrumentMix(name="probe_sine", target=load_target("sine_baroque"),
                                            keyswitch={"legato": 24, "tenuto": 24, "non_legato": 24,
                                                       "staccato": 26})
                              for _ in range(1 + max(e.channel for e in events))))
    mid = mido.MidiFile(str(path))
    cc1: list[int] = [m.value for t in mid.tracks for m in t
                      if m.type == "control_change" and m.control == 1]
    assert len(set(cc1)) >= 3, (
        f"the built curve's within-note settle must emit a shaped (non-flat) CC1 "
        f"stream (>=3 distinct values: onset, taper, next); got {cc1}"
    )
