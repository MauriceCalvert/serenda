"""Public entry point for the humanisation layer.

`humanise` adapts the immutable composition notes into the layer's float
PerfNote representation, runs the enabled analysis/timing/dynamics/
articulation stages, and adapts the result back into HumanisedNote values
(Fraction onset/duration on the tick grid, plus an explicit velocity)
ready for the MIDI writer.

Determinism: every shipped stage is a pure function of the input notes, the
profile, and the supplied structure, so identical inputs yield identical
output today. This is a property of the current models, not a constraint A005
imposes on this layer -- the 2026-06-22 operator ruling holds A005 bounds the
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
from humanisation.analysis import NoteContext, PerfNote, PhraseSpan, build_contexts
from humanisation.articulation import articulation_label
from humanisation.performable import assert_performable
from humanisation.voice_profiles import ProfileBinding, shape_ensemble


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
    profile: ProfileBinding,
    metre: tuple[int, int],
    tempo_bpm: int,
    bar_length: Fraction,
    phrases: Sequence[PhraseSpan],
    thematic_spans: Sequence[tuple[float, float]] = (),
    intensity: float = HUMANISATION_DEFAULT_INTENSITY,
    *,
    melody: int,
) -> list[HumanisedNote]:
    if not notes:
        return []
    assert tempo_bpm > 0, f"tempo_bpm must be positive, got {tempo_bpm}"
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    assert phrases, "humanise requires at least one phrase span"
    assert 0.0 <= intensity <= 1.0, (
        f"intensity must lie in [0, 1], got {intensity}"
    )

    performed, _labels = humanise_with_labels(
        notes=notes,
        base_velocity=base_velocity,
        profile=profile,
        metre=metre,
        tempo_bpm=tempo_bpm,
        bar_length=bar_length,
        phrases=phrases,
        thematic_spans=thematic_spans,
        intensity=intensity,
        melody=melody,
    )
    return performed


def _articulation_labels(
    base_perf: list[PerfNote],
    shaped: list[PerfNote],
    contexts: list[NoteContext],
) -> dict[int, dict[int, str]]:
    """Per-voice abstract articulation labels keyed by the note's HUMANISED
    onset tick. The label reads the analysis context and the note's NOMINAL
    duration (`base_perf`), but is keyed by the SHAPED onset so it lines up with
    the event the writer emits. Aligned by `PerfNote.index`, robust to any model
    reordering."""
    labels: dict[int, dict[int, str]] = {}
    for shaped_note in shaped:
        base: PerfNote = base_perf[shaped_note.index]
        ctx: NoteContext = contexts[shaped_note.index]
        label: str = articulation_label(note=base, ctx=ctx)
        tick: int = int(_to_fraction(shaped_note.onset) * HUMANISATION_TICKS_PER_WHOLE)
        labels.setdefault(shaped_note.voice, {})[tick] = label
    return labels


def humanise_with_labels(
    notes: Sequence[SourceNote],
    base_velocity: Mapping[int, int],
    profile: ProfileBinding,
    metre: tuple[int, int],
    tempo_bpm: int,
    bar_length: Fraction,
    phrases: Sequence[PhraseSpan],
    thematic_spans: Sequence[tuple[float, float]] = (),
    intensity: float = HUMANISATION_DEFAULT_INTENSITY,
    *,
    melody: int,
) -> tuple[list[HumanisedNote], dict[int, dict[int, str]]]:
    """As `humanise`, plus the per-voice abstract articulation labels keyed by
    HUMANISED onset tick (perf-render P3), for a keyswitch-mode render target.
    The HumanisedNote list is byte-identical to `humanise`; the labels are an
    extra output a velocity/duration target ignores.

    `profile` is one profile for every voice, or a voice -> profile mapping: each voice
    is then shaped by its own instrument's profile (`humanisation.voice_profiles`).
    `melody` is the PART that sings: the caller resolves the style's `melody:` selector on
    the piece's formation (`Formation.select`); this layer never reads a formation (A006)."""
    assert isinstance(melody, int) and not isinstance(melody, bool) and melody >= 0, (
        f"melody must be a part index resolved on the formation, got {melody!r}")
    if not notes:
        return [], {}
    assert tempo_bpm > 0, f"tempo_bpm must be positive, got {tempo_bpm}"
    assert bar_length > 0, f"bar_length must be positive, got {bar_length}"
    assert phrases, "humanise requires at least one phrase span"
    assert 0.0 <= intensity <= 1.0, (
        f"intensity must lie in [0, 1], got {intensity}"
    )

    # The articulation model gates the gap to the next attack in the voice, so
    # it relies on the composed voices being monophonic. Refuse an overlapping
    # input here rather than silently shortening a note the composer wrote long.
    assert_performable(notes, bar_length, metre, stage="input")

    base_perf: list[PerfNote] = []
    for i, note in enumerate(notes):
        assert note.voice in base_velocity, (
            f"no base velocity for voice {note.voice}; supply one per voice"
        )
        onset_whole: float = float(note.onset)
        base_perf.append(PerfNote(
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
    contexts = build_contexts(base_perf, metre_str, bar_whole, list(phrases), melody)

    # Timing, then the chord-onset snap (a double-stop, Device D S3.3a, is one struck gesture:
    # its members' onsets are re-united BEFORE articulation reads the gap to the next attack),
    # then dynamics, then articulation -- each voice through its own profile.
    perf: list[PerfNote] = shape_ensemble(
        base_perf=base_perf, contexts=contexts, profile=profile,
        tempo_bpm=tempo_bpm, intensity=intensity)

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
    assert_performable(performed, bar_length, metre, stage="output")
    labels: dict[int, dict[int, str]] = _articulation_labels(
        base_perf=base_perf, shaped=perf, contexts=contexts)
    return performed, labels


class Humaniser(Protocol):
    """The expressive-performance pass behind the `.mid` render (Phase 2 shell
    port). Injected as a parameter defaulting to `REAL_HUMANISER`; the driver
    threads it from the compose edge, a test passes an `IdentityHumaniser`.
    Drawn ON the pure-core / shell line (A008): humanisation runs PAST the
    engraving boundary and shapes only the rendered `.mid`, NEVER the engraved
    `.note` -- so it is the one sanctioned home for a render-time RNG (the A005
    exception, 2026-06-22). Signature is exactly `humanise_with_labels`."""

    def humanise_with_labels(
        self,
        notes: Sequence[SourceNote],
        base_velocity: Mapping[int, int],
        profile: ProfileBinding,
        metre: tuple[int, int],
        tempo_bpm: int,
        bar_length: Fraction,
        phrases: Sequence[PhraseSpan],
        thematic_spans: Sequence[tuple[float, float]] = (),
        intensity: float = HUMANISATION_DEFAULT_INTENSITY,
        *,
        melody: int,
    ) -> tuple[list[HumanisedNote], dict[int, dict[int, str]]]: ...


class _RealHumaniser:
    """The shipped `Humaniser`: delegates to the module-level engine functions,
    so the free `humanise` / `humanise_with_labels` stay the library entry
    points while the driver injects an object. A stateless singleton
    (`REAL_HUMANISER`), mirroring the `NULL_TRACER` pattern."""

    def humanise_with_labels(
        self,
        notes: Sequence[SourceNote],
        base_velocity: Mapping[int, int],
        profile: ProfileBinding,
        metre: tuple[int, int],
        tempo_bpm: int,
        bar_length: Fraction,
        phrases: Sequence[PhraseSpan],
        thematic_spans: Sequence[tuple[float, float]] = (),
        intensity: float = HUMANISATION_DEFAULT_INTENSITY,
        *,
        melody: int,
    ) -> tuple[list[HumanisedNote], dict[int, dict[int, str]]]:
        return humanise_with_labels(
            notes=notes, base_velocity=base_velocity, profile=profile,
            metre=metre, tempo_bpm=tempo_bpm, bar_length=bar_length,
            phrases=phrases, thematic_spans=thematic_spans, intensity=intensity,
            melody=melody,
        )


# The shipped humaniser the render path defaults to (stateless, safe to share).
REAL_HUMANISER: _RealHumaniser = _RealHumaniser()


class IdentityHumaniser:
    """A no-shaping `Humaniser`: returns every note at its per-voice BASE
    velocity, on the tick grid, with EMPTY articulation labels -- the render
    path's identity element (analogous to NullTracer). Lets the `.mid` write
    path be exercised with no performance modelling: no timing/dynamics/
    articulation, no profile or melody use, no render-time RNG. Onset/duration are
    quantised to the same tick grid the real engine and the writer expect, so
    the events are writer-valid; only the expressive shaping is dropped."""

    def humanise_with_labels(
        self,
        notes: Sequence[SourceNote],
        base_velocity: Mapping[int, int],
        profile: ProfileBinding,
        metre: tuple[int, int],
        tempo_bpm: int,
        bar_length: Fraction,
        phrases: Sequence[PhraseSpan],
        thematic_spans: Sequence[tuple[float, float]] = (),
        intensity: float = HUMANISATION_DEFAULT_INTENSITY,
        *,
        melody: int,
    ) -> tuple[list[HumanisedNote], dict[int, dict[int, str]]]:
        performed: list[HumanisedNote] = []
        for note in notes:
            assert note.voice in base_velocity, (
                f"IdentityHumaniser: no base velocity for voice {note.voice}; "
                f"supply one per voice"
            )
            performed.append(HumanisedNote(
                pitch=note.pitch,
                onset=_to_fraction(float(note.onset)),
                duration=_to_fraction(float(note.duration)),
                voice=note.voice,
                velocity=base_velocity[note.voice],
            ))
        performed.sort(key=lambda n: (n.onset, n.voice))
        return performed, {}
