"""The accompaniment family -- the LOWER voices (surface_algebra.md S4.4).

`ACCOMPANY` is the (4) family: a table from an accompaniment name to the lower voices, from the
realised lead + the grid + the injected voicer. Two entries ship:

- `pulsing_triad` wraps the arioso's `pulse_accompaniment` (a THREE-voice triad re-struck on each
  metrical pulse). NOTE: superseded for the live melody-led genres by `bass_line` under the standing
  STRICT 2-voice rule (2026-07-17); kept for the isolation harnesses.
- `bass_line` is the 2-voice accompaniment: a single HARMONIC bass -- the bar chord's ROOT, seated low,
  struck on each metrical pulse and held. It is the arioso's own bass (the bass voice of the pulsing
  triad, standalone), NOT a melody-consonant bass: the arioso/siciliano melody deliberately places
  DISSONANCES on strong beats (the appoggiatura/sigh), and a melody-consonant bass (`derive_bass`)
  cannot sit under them -- it has no consonant seat and throws. Against a root bass those dissonances
  are the intended ache, exactly as they sounded against the triad. The melody sits on the chord THIRD
  (arioso_fill anchors there), so melody-vs-root motion is imperfect (tenths), never a parallel perfect.
  The voicer is inert (the root fixes the one bass note).
"""
from __future__ import annotations

from common.domain import HarmonicGrid
from figuration._skeleton import PosMidi, _root_degree_in_frame, key_pos_midi
from figuration.arioso_accompaniment import pulse_accompaniment
from figuration.arioso_voicing import _ARIOSO_BASS_TARGET_MIDI, _seat_degree, candidate_voicings
from figuration.gait_renderer import _strong_beat_offsets
from figuration.melody_core.melody_fill import RawNote as MelodyRawNote
from theory.grid_harmony import slot_at

from surface.surface_types import Accompany, RawNote, RawVoices, SurfaceFrame


def bass_line(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer,
) -> RawVoices:
    """The single harmonic bass: the bar chord's ROOT seated low (near `_ARIOSO_BASS_TARGET_MIDI`, inside
    the bass band), re-struck on each metrical pulse and held to the next -- the arioso's own root bass,
    standalone. `lead` is unused (a root bass is harmony-driven, not melody-consonant); it stays on the
    interface. Pure/deterministic."""
    mf = frame.melody_frame
    bass_voice: int = frame.acc_voices[0]
    lo, hi = ranges[bass_voice]
    out: list[RawNote] = []
    for i in range(span.bars):
        bar_start = (mf.start_bar - 1 + i) * mf.bar_length
        bar_end = bar_start + mf.bar_length
        local_key: str = mf.local_keys[i]
        pos_midi: PosMidi = key_pos_midi(local_key)
        slot = slot_at(grid=grid, onset=bar_start)
        root_deg: int = _root_degree_in_frame(slot=slot, frame_key=local_key)
        bass_pos: int = _seat_degree(
            degree=root_deg, local_key=local_key, target_midi=_ARIOSO_BASS_TARGET_MIDI,
            inst_low=lo, inst_high=hi,
        )
        midi: int = pos_midi(bass_pos)
        degree: int = (bass_pos % 7) + 1
        pulses: list = [bar_start + o for o in _strong_beat_offsets(mf.bar_length, mf.metre)]
        ends = pulses[1:] + [bar_end]
        for onset, end in zip(pulses, ends):
            out.append((onset, end - onset, midi, degree))
    return {bass_voice: out}


def pulsing_triad(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer,
) -> RawVoices:
    """The three lower voices as a parallel-clean triad struck on each metrical pulse. The seed's voicer
    is baked into `pulse_accompaniment` (the arioso stays verbatim), so this asserts the injected voicer
    IS that one -- the injection point becomes live when a second accompaniment uses a different voicer."""
    assert voicer is candidate_voicings, (
        f"pulsing_triad uses the arioso's candidate_voicings internally; the recipe injected {voicer!r} "
        f"-- register a new accompaniment primitive to consume a different voicer (surface_algebra.md S4.4)"
    )
    mel_raw = [MelodyRawNote(onset=o, duration=d, midi=m, degree=g) for o, d, m, g in lead]
    acc = pulse_accompaniment(
        mel_raw=mel_raw, span=span, frame=frame.melody_frame, harmonic_grid=grid, ranges=ranges,
    )
    return {
        voice: [(r.onset, r.duration, r.midi, r.degree) for r in notes]
        for voice, notes in acc.items()
    }


ACCOMPANY: dict[str, Accompany] = {
    "pulsing_triad": pulsing_triad,
    "bass_line": bass_line,
}
