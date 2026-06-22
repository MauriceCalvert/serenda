"""Public entry point for the humanisation layer.

`humanise` adapts the immutable composition notes into the layer's float
PerfNote representation, runs the enabled analysis/timing/dynamics/
articulation stages, and adapts the result back into HumanisedNote values
(Fraction onset/duration on the tick grid, plus an explicit velocity)
ready for the MIDI writer.

Determinism: every shipped stage is a pure function of the input notes, the
profile, and the supplied structure, so identical inputs yield identical
output today. This is a property of the current models, not a constraint A005
imposes on this layer — the 2026-06-22 operator ruling holds A005 bounds the
engraved music, not the performance pass, so a render-time RNG stage (drift /
touch variation) may be added here later (plan C3).
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Protocol, Sequence

from common.constants import (
    HUMANISATION_DEFAULT_INTENSITY,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import PerfNote, PhraseSpan, build_contexts
from humanisation.articulation import apply_articulation
from humanisation.dynamics import apply_dynamics
from humanisation.profile import HumanisationProfile
from humanisation.timing import apply_timing


class SourceNote(Protocol):
    """The slice of the composition `Note` this layer reads. Kept as a
    Protocol so the layer never imports domain types (A006)."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


@dataclass(frozen=True)
class HumanisedNote:
    """A performed note: tick-grid Fraction timing plus an explicit
    velocity. Trivially convertible to the writer's event type."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int
    velocity: int


def _to_fraction(value_whole: float) -> Fraction:
    return Fraction(
        round(value_whole * HUMANISATION_TICKS_PER_WHOLE),
        HUMANISATION_TICKS_PER_WHOLE,
    )


def _is_thematic(onset: float, spans: Sequence[tuple[float, float]]) -> bool:
    return any(start <= onset < end for start, end in spans)


def humanise(
    notes: Sequence[SourceNote],
    base_velocity: Mapping[int, int],
    profile: HumanisationProfile,
    metre: tuple[int, int],
    tempo_bpm: int,
    bar_length: Fraction,
    phrases: Sequence[PhraseSpan],
    thematic_spans: Sequence[tuple[float, float]] = (),
    intensity: float = HUMANISATION_DEFAULT_INTENSITY,
) -> list[HumanisedNote]:
    if not notes:
        return []
    assert tempo_bpm > 0, f"tempo_bpm must be positive, got {tempo_bpm}"
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    assert phrases, "humanise requires at least one phrase span"
    assert 0.0 <= intensity <= 1.0, (
        f"intensity must lie in [0, 1], got {intensity}"
    )

    perf: list[PerfNote] = []
    for i, note in enumerate(notes):
        assert note.voice in base_velocity, (
            f"no base velocity for voice {note.voice}; supply one per voice"
        )
        onset_whole: float = float(note.onset)
        perf.append(PerfNote(
            index=i,
            pitch=note.pitch,
            onset=onset_whole,
            duration=float(note.duration),
            voice=note.voice,
            velocity=base_velocity[note.voice],
            is_thematic=_is_thematic(onset_whole, thematic_spans),
        ))

    metre_str: str = f"{metre[0]}/{metre[1]}"
    bar_whole: float = float(bar_length)
    contexts = build_contexts(perf, metre_str, bar_whole, list(phrases))

    enabled: tuple[str, ...] = profile.enabled_models
    if "timing" in enabled:
        perf = apply_timing(perf, contexts, profile, tempo_bpm, intensity)
    if "dynamics" in enabled:
        perf = apply_dynamics(perf, contexts, profile, intensity)
    if "articulation" in enabled:
        perf = apply_articulation(perf, contexts, profile, intensity)

    performed: list[HumanisedNote] = [
        HumanisedNote(
            pitch=n.pitch,
            onset=_to_fraction(n.onset),
            duration=_to_fraction(n.duration),
            voice=n.voice,
            velocity=n.velocity,
        )
        for n in perf
    ]
    performed.sort(key=lambda n: (n.onset, n.voice))
    return performed
