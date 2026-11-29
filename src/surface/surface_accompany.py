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
from surface.arioso_pulse_accompaniment import pulse_accompaniment
from surface.arioso_voicing import candidate_voicings
from surface.melody_fill import RawNote as MelodyRawNote

from surface.surface_beat_bass import beat_bass
from surface.surface_continuo import continuo_realize, root_bass_pulses
from surface.surface_types import Accompany, RawNote, RawVoices, SurfaceFrame


def bass_line(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer, placed: list = (),
) -> RawVoices:
    """The single harmonic bass: the bar chord's ROOT seated low (near `_ARIOSO_BASS_TARGET_MIDI`, inside
    the bass band), re-struck on each metrical pulse and held to the next -- the arioso's own root bass,
    standalone. `lead`/`voicer`/`placed` are unused (a root bass is harmony-driven, not melody-consonant);
    they stay on the interface. The line is the shared `root_bass_pulses` (A007), used by `continuo_realize`."""
    bass_voice: int = frame.acc_voices[0]
    return {bass_voice: root_bass_pulses(
        span=span, frame=frame, grid=grid, ranges=ranges, bass_voice=bass_voice,
    )}


def pulsing_triad(
    *, lead: list[RawNote], span, frame: SurfaceFrame, grid: HarmonicGrid,
    ranges: dict[int, tuple[int, int]], voicer, placed: list = (),
) -> RawVoices:
    """The three lower voices as a parallel-clean triad struck on each metrical pulse. `placed` (the seam
    context) is unused here -- the triad re-voices per bar with its own veto. The seed's voicer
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
    "continuo_realize": continuo_realize,
    "beat_bass": beat_bass,      # the moving left hand (surface_beat_bass; scarlatti_genre.md S4 G3)
}
