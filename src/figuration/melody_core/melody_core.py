"""The melody-core orchestrator (stage 1).

``render_melody_core`` swaps the soprano-melody stage of the periodic gait for a
goal-directed, head-seeded line, keeping the SAME signature and return type as
``render_gait`` so everything downstream (bass derivation, chromatic spelling,
mix, humanisation) is unchanged. Pure and deterministic (A005): the only seeded
choice -- the opening head -- is made in the planner and carried on the
``GaitVariant``, so the executor draws no RNG.

Orchestration: read the head -> register frame -> tonal goal skeleton -> rhythm
plane -> idiom fill -> inherited consonant bass -> the shared spell-and-emit tail.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    Note,
    Scoring,
)
from common.range_guard import assert_in_range
from common import voice_layout
from figuration._emit import spell_and_emit
from figuration.melody_core.melody_bass import derive_bass
from figuration.melody_core.melody_fill import RawNote, fill_line
from figuration.melody_core.melody_rhythm import rhythm_plane
from figuration.melody_core.melody_skeleton import (
    GoalNote,
    MelodyFrame,
    build_frame,
    goal_skeleton,
)
from theory.gestures import GestureSeed
from tracer import NULL_TRACER, Tracer


def _raw_tuples(
    *, notes: list[RawNote],
) -> list[tuple[Fraction, Fraction, int, int]]:
    """The pre-spelling tuple form ``spell_and_emit`` consumes."""
    return [(r.onset, r.duration, r.midi, r.degree) for r in notes]


def render_melody_core(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one periodic span as a goal-directed, head-seeded melody over the
    inherited consonant bass -- the same contract as ``render_gait``."""
    mel_voice: int = spec.lead_voice
    bass_voice: int = voice_layout.from_scoring(scoring=scoring).bass
    variant: GaitVariant | None = spec.gait_variant
    assert variant is not None and variant.head_name, (
        "render_melody_core needs a GaitVariant carrying a chosen head; the "
        "periodic planner draws it in build_spans when "
        "PERIODIC_USE_MELODY_CORE is on (A005). An empty head means the melody "
        "core ran without its planner draw -- fix the planner, not here"
    )
    head: GestureSeed = GestureSeed(
        name=variant.head_name, intervals=variant.head_intervals,
        durations=variant.head_durations,
    )
    frame: MelodyFrame = build_frame(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    goals: list[GoalNote] = goal_skeleton(
        grid=harmonic_grid, span=spec, variant=variant, bl=bar_length,
        frame=frame,
    )
    rhythm: list[list[Fraction]] = rhythm_plane(
        span=spec, variant=variant, metre=metre, bl=bar_length,
    )
    mel_raw: list[RawNote] = fill_line(
        head=head, goals=goals, rhythm=rhythm, grid=harmonic_grid, span=spec,
        frame=frame,
    )
    bass_inst = scoring.assignments[bass_voice]
    # Seat the bass in its PLANNING band (tessitura), not the sounding floor: the
    # bass visits the bottom keys, it does not live there (operator: bass below
    # tessitura on some seeds). Born-in-band by construction; the sounding range
    # stays the hard bound the single-exit assert enforces.
    bass_raw: list[RawNote] = derive_bass(
        mel_raw=mel_raw, frame=frame, bass_low=bass_inst.planning_low(),
        bass_high=bass_inst.planning_high(),
    )
    tracer.trace_decision(
        f"L2m MelodyCore bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} "
        f"in {spec.from_key}: head={variant.head_name} "
        f"intervals={variant.head_intervals} (melody v{mel_voice} over bass "
        f"v{bass_voice})"
    )
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        mel_voice: _raw_tuples(notes=mel_raw), bass_voice: _raw_tuples(notes=bass_raw),
    }
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    # Single-exit born-in-compass guard (operator law): every emitted note must
    # sound within its voice instrument's range. A failure here is a register bug
    # in this generator -- fix the seating at source, never fold the pitch.
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"melody_core bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    # Stamp the span's own key so the speller reads the frame off the note (0179).
    return [replace(n, local_key=spec.from_key) for n in notes]
