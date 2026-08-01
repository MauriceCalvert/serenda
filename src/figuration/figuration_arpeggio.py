"""The arpeggio figuration family: a broken-chord figure over a walking bass.

Split out of figuration_renderer for M008 (module <=80 / function <=30). This
module is the span orchestrator (``_render_arpeggio_span``); the per-bar
voicing lives in figuration_arpeggio_voicing and the per-bar walking line in
figuration_arpeggio_walk. The orchestrator's loop body is a byte-identical
sequencing of those extracts; the original module re-imports
``_render_arpeggio_span`` so ``render_figuration`` dispatches to it unchanged.

Determinism (A005): every pitch is a direct function of the grid and the fixed
figure constants -- no RNG. Chromatic spelling is the shared grid-driven
spell_and_emit tail.
"""

from fractions import Fraction

from common.constants import (
    FIGURATION_FIGURE_SHAPES,
    FIGURATION_FIGURE_VARIANT_COUNT,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Instrument,
    Note,
    Scoring,
)
from figuration.figuration_checker import figuration_bass_rhythm_faults
from figuration._emit import spell_and_emit
from figuration._skeleton import PosMidi, key_pos_midi
from common import voice_layout
from common.voice_layout import VoiceLayout
from figuration.figuration_span_frame import (
    SpanRoles,
    span_roles,
    fig_register_target,
)
from figuration.figuration_arpeggio_voicing import (
    RawNote,
    _BarVoicing,
    _bar_figure_notes,
    _bar_voicing,
)
from figuration.figuration_arpeggio_walk import _bar_walk_notes
from figuration.figuration_inner_fill import arpeggio_inner_fill
from theory.harmony import parse_key
from tracer import NULL_TRACER, Tracer


def _span_shape(
    *, figure_variant: int, fig_is_upper: bool,
) -> tuple[tuple[int, ...], int, tuple[int, ...], tuple[int, ...]]:
    """The seed-drawn broken-chord shape's (ladder, max_offset, peak_indices, wave)
    for this span (seed_must_vary_everything). figure_variant 0 selects the historical
    shape, so an un-varied span is byte-identical. The peak rungs are the upper ladder
    members for a soprano-led figure, the lower ones (troughs) for a bass-led one."""
    shape = FIGURATION_FIGURE_SHAPES[figure_variant % FIGURATION_FIGURE_VARIANT_COUNT]
    peaks: tuple[int, ...] = shape.peak_indices if fig_is_upper else shape.trough_indices
    return shape.ladder, max(shape.ladder), peaks, shape.wave


def _render_arpeggio_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """The arpeggio family (prelude_full.md S1-S3, rhythm recomputed by #0073):
    a voiced broken-chord figure in a COMPUTED rhythm with an EMERGENT MELODY on
    top, over a non-stalling walking bass whose rhythm is the soprano's
    complement.

    Per bar the slot chord is voiced as a three-tone stack [anchor, mid, peak]
    above the bass (FIGURATION_CHORD_TONE_LADDER). The PEAK is chosen as the
    chord tone nearest the previous bar's peak, so a stepwise top line rises
    across the span. Both voices' rhythms are COMPUTED from a per-bar budget and
    realised through the shared partition engine (rhythm_budget, A002/D005), not
    drawn from a table.

    Parallel-clean by an IMPERFECT-ENDPOINT invariant: the figure closes EVERY
    bar on a chord tone IMPERFECT against the walk note sounding with it, so the
    bar boundary and the span<->cadence seam can never be a parallel PERFECT; the
    walking line additionally refuses, at source, any onset that would form a
    parallel perfect with the figure (D013) -- prevention, never repair.

    Figure-trading (finding #0072): which REGISTER carries the figure is owned by
    ``spec.lead_role`` via ``span_roles``. The default ("soprano") runs the
    figure HIGH (voice 0) over the slow line LOW (voice 1) -- byte-identical to the
    pre-trade engine. With ``lead_role == "bass"`` the figure runs LOW (voice 1)
    and the slow melodic line sings HIGH (voice 0); voice 0 still stays above
    voice 1 (L004), and every parallel/seam guard holds whichever line leads
    because it is an interval-class (mod-12) predicate, not a register test."""
    layout: VoiceLayout = voice_layout.from_scoring(scoring=scoring)
    # The walk already rides `layout.bass` whatever the voice count (#0156), so the
    # 3-voice held-inner case needs no walk override: the frame seats the walk at the
    # register bass and the fill takes the free inner seat between it and the figure.
    roles: SpanRoles = span_roles(spec=spec, layout=layout)
    fig_voice: int = roles.fig_voice
    walk_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    frame_tonic_pc: int = parse_key(key=frame_key)[0]
    # The seed-drawn broken-chord shape: ladder, peak/trough rung set and interior
    # wave (seed_must_vary_everything); figure_variant 0 == the historical shape.
    ladder, max_offset, peak_indices, wave = _span_shape(
        figure_variant=spec.figure_variant, fig_is_upper=roles.fig_is_upper,
    )
    walk_inst: Instrument = scoring.assignments[walk_voice]
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    raw: dict[int, list[RawNote]] = {fig_voice: [], walk_voice: []}
    prev_peak_midi: int | None = None
    prev_walk_midi: int | None = None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        voicing: _BarVoicing = _bar_voicing(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key,
            max_offset=max_offset, ladder=ladder, peak_indices=peak_indices,
            walk_inst=walk_inst, pos_midi=pos_midi,
            prev_peak_midi=prev_peak_midi, prev_walk_midi=prev_walk_midi,
            fig_peak_target=fig_register_target(spec=spec, roles=roles, bar=bar),
        )
        prev_peak_midi = voicing.prev_peak_midi
        prev_walk_midi = voicing.prev_walk_midi
        bar_fig, s_count, s_durs, drive = _bar_figure_notes(
            bar=bar, spec=spec, slot=voicing.slot, tones=voicing.tones,
            bar_start=bar_start, bar_length=bar_length, metre=metre,
            pos_midi=pos_midi, wave=wave,
        )
        raw[fig_voice].extend(bar_fig)
        raw[walk_voice].extend(_bar_walk_notes(
            bar=bar, spec=spec, roles=roles, scoring=scoring,
            bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
            frame_key=frame_key, frame_tonic_pc=frame_tonic_pc,
            max_offset=max_offset, walk_inst=walk_inst, voicing=voicing,
            bar_fig=bar_fig, s_count=s_count, s_durs=s_durs, drive=drive,
            bar_start=bar_start, bar_end=bar_end, pos_midi=pos_midi,
        ))
    if spec.held_inner:
        # 846 held inner voice (2.5-voice fill): a sustained chord tone per bar, seated
        # in the tenor between the walk and the figure, voice-led + parallel-vetoed. A
        # real monophonic voice on the free INNER seat, NOT an intra-voice overlap.
        assert layout.inner, (
            f"held_inner needs a free seat between the figure and the walk, but the "
            f"scoring seats only {layout.present!r}; a two-voice arpeggio has no inner "
            f"voice. Widen the genre's voice_count or turn held_inner off"
        )
        raw[layout.inner[0]] = arpeggio_inner_fill(
            fig_raw=raw[fig_voice], walk_raw=raw[walk_voice],
            progression=spec.progression, start_bar=spec.start_bar,
            frame_key=frame_key, bar_length=bar_length, fig_voice=fig_voice,
            fill_voice=layout.inner[0], walk_voice=walk_voice,
        )
    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-"
        f"{spec.start_bar + spec.bars - 1} in {frame_key}: arpeggio "
        f"figure ({spec.lead_role}-led) with emergent melody (v{fig_voice}) over "
        f"voice-led walk (v{walk_voice})"
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    stalls: list[str] = figuration_bass_rhythm_faults(
        notes=notes, spec=spec, bar_length=bar_length,
    )
    assert not stalls, (
        f"figuration bass rhythm stalled -- {stalls}. Consecutive bars share one "
        f"bass rhythm despite the per-bar rotation (choose_bass_rhythm rotates the "
        f"best-complementarity tier by bar index for both lead directions): the "
        f"tier held no distinct alternative at these bars. Widen the alternatives "
        f"at source in rhythm_budget.py (band width / tier membership); do NOT "
        f"relax the #0073 guard here."
    )
    return notes
