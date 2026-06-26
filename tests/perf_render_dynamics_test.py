"""Checks for the per-voice dynamic curve (perf-render P2).

The byte-identity anchor: `curve.sample(onset)` recovers the note's velocity
exactly (so a velocity-mode target loses nothing). The wah-wah guard: a run of
short connected notes gets NO within-note bloom (only onset anchors) -- the
failure mode the design forbids. An exposed sustained note blooms then tapers
(messa di voce); a connected sustained note blooms without a closing taper (the
slur hand-off). And the built curve emits a non-flat CC stream through the
writer."""
from fractions import Fraction
from pathlib import Path

import mido

from exordium.exordium_writer import _Event, _write_mid
from humanisation.curve import build_dynamic_curves
from humanisation.target import VoiceCurves, load_target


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


def check_exposed_held_note_blooms_then_tapers() -> None:
    # A held whole note then a long rest before the next note: bloom up, taper
    # down within the note (messa di voce).
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(1), 80),
        _ev(Fraction(2), Fraction(1, 4), 70),
    ]
    curve = build_dynamic_curves(events)[0]
    onset_level: float = 80 / 127
    within: list[float] = [curve.sample(Fraction(t, 8)) for t in range(0, 8)]
    assert max(within) > onset_level, "an exposed held note must bloom above its onset"
    assert min(within) < onset_level, "an exposed held note must taper below its onset"


def check_connected_held_note_blooms_without_taper() -> None:
    # A held half note immediately followed by another note (legato): it blooms,
    # but adds NO closing taper -- the next note hands off (no re-attack dip).
    events: list[_Event] = [
        _ev(Fraction(0), Fraction(1, 2), 80),
        _ev(Fraction(1, 2), Fraction(1, 2), 70),
    ]
    curve = build_dynamic_curves(events)[0]
    first_note_bps = [bp for bp in curve.points if bp.onset < Fraction(1, 2)]
    assert len(first_note_bps) == 2, (
        f"a connected held note carries an anchor + a peak (no taper); "
        f"got {first_note_bps}"
    )
    assert first_note_bps[1].value > first_note_bps[0].value, (
        "the connected held note must still bloom above its onset level"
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
               tempo_bpm=96, target=load_target("sine_baroque"), curves=curves)
    mid = mido.MidiFile(str(path))
    cc1: list[int] = [m.value for t in mid.tracks for m in t
                      if m.type == "control_change" and m.control == 1]
    assert len(set(cc1)) >= 3, (
        f"the built curve's messa di voce must emit a rising-then-falling CC1 "
        f"stream (>=3 distinct values); got {cc1}"
    )
