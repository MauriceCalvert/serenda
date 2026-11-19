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
from bisect import bisect_right
from dataclasses import dataclass
from fractions import Fraction
from math import ceil
from typing import Mapping, Protocol, Sequence

from common.constants import (
    HUMANISATION_DEFAULT_INTENSITY,
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import NoteContext, PerfNote, PhraseSpan, build_contexts
from humanisation.articulation import articulation_label, gate_shaping
from humanisation.performable import assert_performable
from humanisation.profile import HumanisationProfile
from humanisation.target import NoteArticulation
from humanisation.voice_profiles import ProfileBinding, profile_of, shape_ensemble

# Per voice, its NoteArticulation per performed note, keyed by humanised onset tick.
Articulation = dict[int, dict[int, NoteArticulation]]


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


def _duration_on_grid(value_whole: float) -> Fraction:
    """Quantise a legal duration without losing the audibility floor to rounding."""
    duration = _to_fraction(value_whole)
    if value_whole >= HUMANISATION_MIN_DURATION_WHOLE > duration:
        ticks = ceil(HUMANISATION_MIN_DURATION_WHOLE * HUMANISATION_TICKS_PER_WHOLE)
        return Fraction(ticks, HUMANISATION_TICKS_PER_WHOLE)
    return duration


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

    performed, _articulation = humanise_with_articulation(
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


def _written_rest_follows(notes: Sequence[SourceNote]) -> list[bool]:
    """Per note, whether a WRITTEN rest follows it in its voice: nothing attacks after it, or its
    attack's longest member (a chord's, so every member agrees) ends before the voice's next attack.
    Exact Fractions from the score, never the performed gap, which already holds the gate and the
    rubato (the ported #0487: a note in a ritardando read as a rest)."""
    ends: dict[tuple[int, Fraction], Fraction] = {}
    for note in notes:
        key: tuple[int, Fraction] = (note.voice, note.onset)
        ends[key] = max(ends.get(key, note.onset), note.onset + note.duration)
    attacks: dict[int, list[Fraction]] = {}
    for voice, onset in sorted(ends):
        attacks.setdefault(voice, []).append(onset)
    out: list[bool] = []
    for note in notes:
        later: int = bisect_right(attacks[note.voice], note.onset)
        out.append(later == len(attacks[note.voice])
                   or ends[(note.voice, note.onset)] < attacks[note.voice][later])
    return out


def _note_articulations(
    base_perf: list[PerfNote],
    shaped: list[PerfNote],
    contexts: list[NoteContext],
    rests: list[bool],
    profile: ProfileBinding,
    intensity: float,
) -> Articulation:
    """Per voice, one `NoteArticulation` per performed note, keyed by its HUMANISED onset tick so
    it lines up with the event the writer emits. The label and the shaping read the analysis
    context and the WRITTEN note (`base_perf`, so the fast clamp and the label's `fast` agree), each
    through the voice's own profile; the shaping is 1 where that profile applies no articulation (the
    fill then plays as authored). *rests* is `_written_rest_follows`, index-aligned. Aligned by
    `PerfNote.index`, robust to any model reordering."""
    records: Articulation = {}
    for shaped_note in shaped:
        base: PerfNote = base_perf[shaped_note.index]
        ctx: NoteContext = contexts[shaped_note.index]
        own: HumanisationProfile = profile_of(profile, base.voice)
        shaping: float = (
            gate_shaping(note=base, ctx=ctx, profile=own.articulation, intensity=intensity)
            if "articulation" in own.enabled_models else 1.0)
        tick: int = int(_to_fraction(shaped_note.onset) * HUMANISATION_TICKS_PER_WHOLE)
        records.setdefault(shaped_note.voice, {})[tick] = NoteArticulation(
            label=articulation_label(note=base, ctx=ctx), shaping=_to_fraction(shaping),
            rest_follows=rests[shaped_note.index])
    return records


def humanise_with_articulation(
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
) -> tuple[list[HumanisedNote], Articulation]:
    """As `humanise`, plus the per-voice articulation RECORDS keyed by HUMANISED onset tick
    (perf-render P3): each performed note's label, its gate's shaping and whether a written rest
    follows it (`humanisation.target.NoteArticulation`). The render reads them for the consort
    played length and the keyswitch arms. The HumanisedNote list is byte-identical to `humanise`.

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
            duration=_duration_on_grid(n.duration),
            voice=n.voice,
            velocity=n.velocity,
        )
        for n in perf
    ]
    performed.sort(key=lambda n: (n.onset, n.voice))
    assert_performable(performed, bar_length, metre, stage="output")
    records: Articulation = _note_articulations(
        base_perf=base_perf, shaped=perf, contexts=contexts, rests=_written_rest_follows(notes),
        profile=profile, intensity=intensity)
    return performed, records


class Humaniser(Protocol):
    """The expressive-performance pass behind the `.mid` render (Phase 2 shell
    port). Injected as a parameter defaulting to `REAL_HUMANISER`; the driver
    threads it from the compose edge, a test passes an `IdentityHumaniser`.
    Drawn ON the pure-core / shell line (A008): humanisation runs PAST the
    engraving boundary and shapes only the rendered `.mid`, NEVER the engraved
    `.note` -- so it is the one sanctioned home for a render-time RNG (the A005
    exception, 2026-06-22). Signature is exactly `humanise_with_articulation`."""

    def humanise_with_articulation(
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
    ) -> tuple[list[HumanisedNote], Articulation]: ...


class _RealHumaniser:
    """The shipped `Humaniser`: delegates to the module-level engine functions,
    so the free `humanise` / `humanise_with_articulation` stay the library entry
    points while the driver injects an object. A stateless singleton
    (`REAL_HUMANISER`), mirroring the `NULL_TRACER` pattern."""

    def humanise_with_articulation(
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
    ) -> tuple[list[HumanisedNote], Articulation]:
        return humanise_with_articulation(
            notes=notes, base_velocity=base_velocity, profile=profile,
            metre=metre, tempo_bpm=tempo_bpm, bar_length=bar_length,
            phrases=phrases, thematic_spans=thematic_spans, intensity=intensity,
            melody=melody,
        )


# The shipped humaniser the render path defaults to (stateless, safe to share).
REAL_HUMANISER: _RealHumaniser = _RealHumaniser()


class IdentityHumaniser:
    """A no-shaping `Humaniser`: returns every note at its per-voice BASE
    velocity, on the tick grid, with NO articulation records -- the render
    path's identity element (analogous to NullTracer): the writer then phrases no
    voice and arms no switch. Lets the `.mid` write
    path be exercised with no performance modelling: no timing/dynamics/
    articulation, no profile or melody use, no render-time RNG. Onset/duration are
    quantised to the same tick grid the real engine and the writer expect, so
    the events are writer-valid; only the expressive shaping is dropped."""

    def humanise_with_articulation(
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
    ) -> tuple[list[HumanisedNote], Articulation]:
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
