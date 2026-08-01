"""The pedal idiom's unified span renderer: a continuous arpeggio figure over a
bass that alternates a held tonic DRONE and a voice-led WALKING bass, span by
span (operator 2026-07-12, "pedal as a span").

ONE renderer, ONE continuous figure -- no independent blocks glued at a seam. The
figure IS the arpeggio family's own figure (its emergent melody threads bar to bar
and it CLOSES every bar on a chord tone IMPERFECT against the bass -- _figure_tones),
so every bar seam -- drone->walk, walk->drone, walk->walk -- is imperfect and can
never be a parallel PERFECT (D013), by construction, never by repairing a note. The
walk bars reuse the arpeggio family's at-source parallel-veto walk (_bar_walk_notes);
the drone bars hold a static tonic pedal, which cannot form a parallel (it never
moves) and whose dissonances the checker's _is_pedal_at auto-exempts (R015 amended).

Determinism (A005): the span layout (pedal_walk_bars) and the opening figure peak
(figure_variant) are seed-drawn in the PLANNER (composition_model.figuration) and
reach here on the FigurationSpec; the render is a pure function of them. Reuses the
arpeggio components wholesale (A007): only the per-bar drone/walk bass switch is new.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    FIGURATION_CHORD_TONE_LADDER,
    FIGURATION_MELODY_PEAK_INDICES,
    FIGURATION_MELODY_TROUGH_INDICES,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Instrument,
    Note,
    Scoring,
)
from figuration._emit import spell_and_emit
from figuration._skeleton import PosMidi, key_pos_midi, pedal_midi
from common import voice_layout
from figuration.figuration_span_frame import (
    SpanRoles, _bar_base_positions, _imperfect_above, span_roles,
)
from figuration.figuration_arpeggio_voicing import (
    RawNote,
    _BarVoicing,
    _bar_figure_notes,
    _bar_voicing,
    _figure_tones,
)
from figuration.figuration_arpeggio_walk import _bar_walk_notes
from figuration.figuration_pedal_scale import bar_scale_notes
from theory.harmony import parse_key
from tracer import NULL_TRACER, Tracer

# The number of distinct opening figure peaks the planner draws figure_variant from
# (the emergent melody threads from the opening peak, so the drawn peak steers the
# whole top line): the soprano-lead peak menu. figuration.build_spans imports it.
PEDAL_FIGURE_VARIANT_COUNT: int = len(FIGURATION_MELODY_PEAK_INDICES)
# The drone RE-STRIKE period: the pedal is struck on each strong beat (a half note in
# 4/4) and held to the next, so it stays audible on a plucked keyboard. The same pitch
# each strike, abutting within the bar and across the seam, so the run sounds as ONE
# continuous pedal (_is_pedal_at reads it as a pedal point).
_PEDAL_STRIKE: Fraction = Fraction(1, 2)
def _seam_safe_open_peak(
    *, figure_variant: int, peak_indices: tuple[int, ...], ladder: tuple[int, ...],
    fig_base_pos: int, pedal_pitch: int, pos_midi: PosMidi,
) -> int:
    """A DRONE span's OPENING figure peak: the seed-drawn peak (figure_variant), advanced to
    the first menu peak IMPERFECT against the fixed drone so the seam INTO the span (from a
    foreign previous span -- the prelude arch's bass-led spin abutting the GATHER pedal) can
    never be a parallel PERFECT (D013): a third/sixth vertical cannot form parallel
    fifths/octaves with the previous bar's close. Searching FROM the seed index (wrapping)
    keeps the opening SEED-VARIED -- different seeds still open differently, they just skip a
    perfect peak. The triad always has an imperfect member above the drone root, so the search
    normally clears; the seed's own peak is the defensive fallback."""
    n: int = len(peak_indices)
    for step in range(n):
        off: int = ladder[peak_indices[(figure_variant + step) % n]]
        pk: int = pos_midi(fig_base_pos + off)
        if _imperfect_above(max(pk, pedal_pitch), min(pk, pedal_pitch)):
            return off
    return ladder[peak_indices[figure_variant % n]]


def _pedal_bass_notes(
    bar_start: Fraction, bar_end: Fraction, pedal_pitch: int, pedal_degree: int,
) -> list[RawNote]:
    """One drone bar's bass: the fixed pedal (tonic degree 1, or dominant degree 5 for
    the GATHER phase) re-struck each _PEDAL_STRIKE and held to the next (a bagpipe drone).
    The same pitch every strike, abutting within the bar and across the bar seam, so the
    run sounds as one continuous pedal."""
    out: list[RawNote] = []
    strike: Fraction = bar_start
    while strike < bar_end:
        strike_end: Fraction = min(strike + _PEDAL_STRIKE, bar_end)
        out.append((strike, strike_end - strike, pedal_pitch, pedal_degree))
        strike = strike_end
    return out


@dataclass(frozen=True)
class _PedalCtx:
    """The per-span pedal-render invariants, built once so the bar loop stays small (M008)."""
    spec:           FigurationSpec
    scoring:        Scoring
    bar_length:     Fraction
    metre:          tuple[int, int]
    harmonic_grid:  HarmonicGrid
    roles:          SpanRoles
    fig_voice:      int
    walk_voice:     int
    frame_key:      str
    frame_tonic_pc: int
    ladder:         tuple[int, ...]
    max_offset:     int
    peak_indices:   tuple[int, ...]
    walk_inst:      Instrument
    pos_midi:       PosMidi
    pedal_pitch:    int


def _pedal_ctx(
    spec: FigurationSpec, scoring: Scoring, bar_length: Fraction,
    metre: tuple[int, int], harmonic_grid: HarmonicGrid,
) -> _PedalCtx:
    """Resolve the span's register roles, figure ladder and fixed pedal pitch once."""
    roles: SpanRoles = span_roles(
        spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    frame_key: str = spec.from_key
    ladder: tuple[int, ...] = FIGURATION_CHORD_TONE_LADDER
    peak_indices: tuple[int, ...] = (
        FIGURATION_MELODY_PEAK_INDICES if roles.fig_is_upper
        else FIGURATION_MELODY_TROUGH_INDICES
    )
    walk_inst: Instrument = scoring.assignments[roles.walk_voice]
    return _PedalCtx(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, roles=roles, fig_voice=roles.fig_voice,
        walk_voice=roles.walk_voice, frame_key=frame_key,
        frame_tonic_pc=parse_key(key=frame_key)[0], ladder=ladder,
        max_offset=max(ladder), peak_indices=peak_indices, walk_inst=walk_inst,
        pos_midi=key_pos_midi(key=frame_key),
        pedal_pitch=pedal_midi(
            key=frame_key, degree=spec.pedal_degree, target_midi=roles.walk_target,
            inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
        ),
    )


def _walk_bar(
    ctx: _PedalCtx, *, bar: int, prev_peak_midi: int | None,
    prev_walk_midi: int | None, bar_start: Fraction, bar_end: Fraction,
) -> tuple[list[RawNote], list[RawNote], int, int]:
    """One WALK bar: the arpeggio figure over the arpeggio family's own veto-at-source
    walking bass. Returns (figure notes, bass notes, next peak MIDI, next walk MIDI)."""
    voicing: _BarVoicing = _bar_voicing(
        bar=bar, roles=ctx.roles, scoring=ctx.scoring, bar_length=ctx.bar_length,
        harmonic_grid=ctx.harmonic_grid, frame_key=ctx.frame_key,
        max_offset=ctx.max_offset, ladder=ctx.ladder, peak_indices=ctx.peak_indices,
        walk_inst=ctx.walk_inst, pos_midi=ctx.pos_midi,
        prev_peak_midi=prev_peak_midi, prev_walk_midi=prev_walk_midi,
    )
    bar_fig, s_count, s_durs, drive = _bar_figure_notes(
        bar=bar, spec=ctx.spec, slot=voicing.slot, tones=voicing.tones,
        bar_start=bar_start, bar_length=ctx.bar_length, metre=ctx.metre,
        pos_midi=ctx.pos_midi,
    )
    bass: list[RawNote] = _bar_walk_notes(
        bar=bar, spec=ctx.spec, roles=ctx.roles, scoring=ctx.scoring,
        bar_length=ctx.bar_length, metre=ctx.metre, harmonic_grid=ctx.harmonic_grid,
        frame_key=ctx.frame_key, frame_tonic_pc=ctx.frame_tonic_pc,
        max_offset=ctx.max_offset, walk_inst=ctx.walk_inst, voicing=voicing,
        bar_fig=bar_fig, s_count=s_count, s_durs=s_durs, drive=drive,
        bar_start=bar_start, bar_end=bar_end, pos_midi=ctx.pos_midi,
    )
    return bar_fig, bass, voicing.prev_peak_midi, voicing.prev_walk_midi


def _drone_peak_off(
    *, ctx: _PedalCtx, fig_base_pos: int, prev_peak_midi: int | None,
) -> int:
    """This drone bar's figure-peak offset: the seam-safe open peak (the span follows
    another -- guard the seam against a parallel perfect), the raw seed peak (a piece
    opening), or the threaded emergent-melody peak (mid-span)."""
    if prev_peak_midi is None and ctx.spec.start_bar > 1:
        return _seam_safe_open_peak(
            figure_variant=ctx.spec.figure_variant, peak_indices=ctx.peak_indices,
            ladder=ctx.ladder, fig_base_pos=fig_base_pos, pedal_pitch=ctx.pedal_pitch,
            pos_midi=ctx.pos_midi,
        )
    if prev_peak_midi is None:
        return ctx.ladder[ctx.peak_indices[ctx.spec.figure_variant % len(ctx.peak_indices)]]
    peak_idx: int = min(
        ctx.peak_indices,
        key=lambda i: abs(ctx.pos_midi(fig_base_pos + ctx.ladder[i]) - prev_peak_midi),
    )
    return ctx.ladder[peak_idx]


def _drone_bar(
    ctx: _PedalCtx, *, bar: int, prev_peak_midi: int | None,
    bar_start: Fraction, bar_end: Fraction,
) -> tuple[list[RawNote], list[RawNote], int]:
    """One DRONE bar: the figure closing IMPERFECT above the fixed pedal (so the bar seam is
    imperfect), over the re-struck drone. The emergent-melody peak threads across drone and
    walk bars alike. Returns (figure notes, bass notes, next peak MIDI).

    The SURFACE is the arpeggio unless the planner drew this bar into ``pedal_scale_bars``
    (#0165), in which case the same tone stack is run as a stepwise cascade instead -- the
    mined ~40% scale share of real pedal points. Both builders open on the peak and close on
    the anchor, so the D013 endpoint invariant is the same either way, and a cascade is only
    ever laid over the DRONE, where the bass is oblique and cannot form a parallel."""
    slot, fig_base_pos, _walk_base_pos = _bar_base_positions(
        bar=bar, roles=ctx.roles, scoring=ctx.scoring, bar_length=ctx.bar_length,
        harmonic_grid=ctx.harmonic_grid, frame_key=ctx.frame_key, max_offset=ctx.max_offset,
    )
    peak_off: int = _drone_peak_off(
        ctx=ctx, fig_base_pos=fig_base_pos, prev_peak_midi=prev_peak_midi,
    )
    tones: list[int] = _figure_tones(
        fig_base_pos=fig_base_pos, walk_midi=ctx.pedal_pitch, ladder=ctx.ladder,
        peak_off=peak_off, fig_is_upper=ctx.roles.fig_is_upper, pos_midi=ctx.pos_midi,
        bar=bar,
    )
    if bar in (ctx.spec.pedal_scale_bars or frozenset()):
        return (
            bar_scale_notes(
                bar=bar, spec=ctx.spec, slot=slot, tones=tones, bar_start=bar_start,
                bar_length=ctx.bar_length, metre=ctx.metre, pos_midi=ctx.pos_midi,
            ),
            _pedal_bass_notes(bar_start, bar_end, ctx.pedal_pitch, ctx.spec.pedal_degree),
            ctx.pos_midi(fig_base_pos + peak_off),
        )
    bar_fig, _s_count, _s_durs, _drive = _bar_figure_notes(
        bar=bar, spec=ctx.spec, slot=slot, tones=tones, bar_start=bar_start,
        bar_length=ctx.bar_length, metre=ctx.metre, pos_midi=ctx.pos_midi,
    )
    bass: list[RawNote] = _pedal_bass_notes(
        bar_start, bar_end, ctx.pedal_pitch, ctx.spec.pedal_degree,
    )
    return bar_fig, bass, ctx.pos_midi(fig_base_pos + peak_off)


def _render_pedal_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render the pedal idiom's body: a continuous arpeggio figure over a bass that is a
    held DRONE on the drone bars (spec.pedal_degree: tonic, or the dominant for the prelude
    arch's GATHER) and a voice-led WALK on the rest (spec.pedal_walk_bars). Held drone, so no
    figure-trading: lead_role must be soprano."""
    assert spec.lead_role == "soprano", (
        f"the pedal idiom runs the figure high over the bass; lead_role must be "
        f"'soprano', got {spec.lead_role!r}. Fix the figuration model."
    )
    ctx: _PedalCtx = _pedal_ctx(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid,
    )
    walk_bars: frozenset[int] = spec.pedal_walk_bars or frozenset()
    raw: dict[int, list[RawNote]] = {ctx.fig_voice: [], ctx.walk_voice: []}
    prev_peak_midi: int | None = None
    prev_walk_midi: int | None = None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        if bar in walk_bars:
            fig, bass, prev_peak_midi, prev_walk_midi = _walk_bar(
                ctx, bar=bar, prev_peak_midi=prev_peak_midi,
                prev_walk_midi=prev_walk_midi, bar_start=bar_start, bar_end=bar_end,
            )
        else:
            fig, bass, prev_peak_midi = _drone_bar(
                ctx, bar=bar, prev_peak_midi=prev_peak_midi,
                bar_start=bar_start, bar_end=bar_end,
            )
            prev_walk_midi = ctx.pedal_pitch
        raw[ctx.fig_voice].extend(fig)
        raw[ctx.walk_voice].extend(bass)
    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{ctx.frame_key}: pedal spans -- arpeggio figure (v{ctx.fig_voice}) over "
        f"drone/walk bass (v{ctx.walk_voice}), {len(walk_bars)} walk bar(s)"
    )
    return spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
