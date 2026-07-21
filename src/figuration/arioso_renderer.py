"""The arioso span renderer (arioso_prelude.md S3/S4) -- the render_body seam for a
cantabile-arioso span, mirroring render_melody_core's assembly.

Realise the singing top line (arioso_fill over arioso_rhythm, head from the subject
generator) into voice 0, lay the pulsing triad accompaniment beneath (voices 1-3),
spell ALL four voices together ONCE (spell_and_emit -- coordinated chromatic
decisions across the moving melody and the chordal pulse), then the single-exit
born-in-compass net (assert_in_range). Pure/deterministic: every choice was drawn in
the periodic planner (A005) and carried on the spec; the executor draws no RNG.
"""

from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, GaitVariant, HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from figuration._emit import spell_and_emit
from figuration.arioso_accompaniment import pulse_accompaniment
from figuration.arioso_fill import arioso_fill
from figuration.arioso_rhythm import arioso_rhythm
from figuration.melody_core.melody_fill import RawNote
from figuration.melody_core.melody_skeleton import MelodyFrame, build_frame
from theory.gestures import GestureSeed
from tracer import NULL_TRACER, Tracer

_MEL_VOICE: int = 0


def _tuples(notes: list[RawNote]) -> list[tuple[Fraction, Fraction, int, int]]:
    """The pre-spelling tuple form spell_and_emit consumes."""
    return [(r.onset, r.duration, r.midi, r.degree) for r in notes]


def render_arioso(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one arioso span (melody + pulsing triad) -- same contract as render_gait."""
    variant: GaitVariant | None = spec.gait_variant
    assert variant is not None and variant.head_name and spec.arioso_plan is not None, (
        "render_arioso needs a GaitVariant with a subject-generator head and an "
        "AriosoPlan; the periodic planner draws both in draw_arioso_sections when "
        "idiom == 'arioso' (A005). A missing head/plan means the planner draw did not "
        "run -- fix the planner, not here"
    )
    head: GestureSeed = GestureSeed(
        name=variant.head_name, intervals=variant.head_intervals,
        durations=variant.head_durations,
    )
    frame: MelodyFrame = build_frame(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    rhythm: list[list[Fraction]] = arioso_rhythm(
        plan=spec.arioso_plan, span=spec, bl=bar_length,
    )
    mel_raw: list[RawNote] = arioso_fill(
        head=head, span=spec, rhythm=rhythm, frame=frame, plan=spec.arioso_plan,
    )
    # Each accompaniment voice's own sounding range (harpsichord4 splits voice 1 to
    # the right hand, voices 2-3 to the left), so the voicing seats inside the hand.
    ranges: dict[int, tuple[int, int]] = {
        v: (scoring.assignments[v].sounding_low, scoring.assignments[v].sounding_high)
        for v in (1, 2, 3)
    }
    acc: dict[int, list[RawNote]] = pulse_accompaniment(
        mel_raw=mel_raw, span=spec, frame=frame, harmonic_grid=harmonic_grid,
        ranges=ranges,
    )
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        _MEL_VOICE: _tuples(mel_raw),
    }
    for v, notes in acc.items():
        raw[v] = _tuples(notes)
    last_bar: int = spec.start_bar + spec.bars - 1
    tracer.trace_decision(
        f"L2a Arioso bars {spec.start_bar}-{last_bar} in {spec.from_key}: "
        f"head={variant.head_name} classes="
        f"{[spec.arioso_plan.bar_class[spec.start_bar - 1 + i] for i in range(spec.bars)]}"
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(
        notes=notes, scoring=scoring, where=f"arioso bars {spec.start_bar}-{last_bar}",
    )
    # Stamp the arioso's own key so the speller reads the frame off the note (0179).
    return [replace(n, local_key=spec.from_key) for n in notes]
