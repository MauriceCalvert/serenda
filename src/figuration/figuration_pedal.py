"""The pedal idiom's unified section renderer: a continuous arpeggio figure over a
bass that alternates a held tonic DRONE and a voice-led WALKING bass, section by
section (operator 2026-07-12, "pedal as a section").

ONE renderer, ONE continuous figure -- no independent blocks glued at a seam. The
figure IS the arpeggio family's own figure (its emergent melody threads bar to bar
and it CLOSES every bar on a chord tone IMPERFECT against the bass -- _figure_tones),
so every bar seam -- drone->walk, walk->drone, walk->walk -- is imperfect and can
never be a parallel PERFECT (D013), by construction, never by repairing a note. The
walk bars reuse the arpeggio family's at-source parallel-veto walk (_bar_walk_notes);
the drone bars hold a static tonic pedal, which cannot form a parallel (it never
moves) and whose dissonances the checker's _is_pedal_at auto-exempts (R015 amended).

Determinism (A005): the section layout (pedal_walk_bars) and the opening figure peak
(figure_variant) are seed-drawn in the PLANNER (composition_model.figuration) and
reach here on the FigurationSpec; the render is a pure function of them. Reuses the
arpeggio components wholesale (A007): only the per-bar drone/walk bass switch is new.
"""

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
from figuration._skeleton import PosMidi, key_pos_midi, tonic_pedal_midi
from figuration.figuration_span_frame import _LineRoles, _bar_base_positions, _line_roles
from figuration.figuration_arpeggio_voicing import (
    RawNote,
    _BarVoicing,
    _bar_figure_notes,
    _bar_voicing,
    _figure_tones,
)
from figuration.figuration_arpeggio_walk import _bar_walk_notes
from theory.harmony import parse_key
from tracer import NULL_TRACER, Tracer

# The number of distinct opening figure peaks the planner draws figure_variant from
# (the emergent melody threads from the opening peak, so the drawn peak steers the
# whole top line): the soprano-lead peak menu. figuration.build_sections imports it.
PEDAL_FIGURE_VARIANT_COUNT: int = len(FIGURATION_MELODY_PEAK_INDICES)
# The drone RE-STRIKE period: the pedal is struck on each strong beat (a half note in
# 4/4) and held to the next, so it stays audible on a plucked keyboard. The same pitch
# each strike, abutting within the bar and across the seam, so the run sounds as ONE
# continuous pedal (_is_pedal_at reads it as a pedal point).
_PEDAL_STRIKE: Fraction = Fraction(1, 2)
# The drone bass note's scale degree (metadata): the drone IS the frame key's tonic.
_PEDAL_SCALE_DEGREE: int = 1


def _pedal_bass_notes(
    bar_start: Fraction, bar_end: Fraction, pedal_midi: int,
) -> list[RawNote]:
    """One drone bar's bass: the fixed tonic pedal re-struck each _PEDAL_STRIKE and
    held to the next (a bagpipe drone). The same pitch every strike, abutting within
    the bar and across the bar seam, so the run sounds as one continuous pedal."""
    out: list[RawNote] = []
    strike: Fraction = bar_start
    while strike < bar_end:
        strike_end: Fraction = min(strike + _PEDAL_STRIKE, bar_end)
        out.append((strike, strike_end - strike, pedal_midi, _PEDAL_SCALE_DEGREE))
        strike = strike_end
    return out


def _render_pedal_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render the pedal idiom's body: a continuous arpeggio figure over a bass that is
    a held tonic DRONE on the drone bars and a voice-led WALK on the rest
    (spec.pedal_walk_bars). Held drone, so no figure-trading: lead_role must be
    soprano."""
    assert spec.lead_role == "soprano", (
        f"the pedal idiom runs the figure high over the bass; lead_role must be "
        f"'soprano', got {spec.lead_role!r}. Fix the figuration model."
    )
    walk_bars: frozenset[int] = spec.pedal_walk_bars or frozenset()
    roles: _LineRoles = _line_roles(spec=spec)
    fig_voice: int = roles.fig_voice
    walk_voice: int = roles.walk_voice
    frame_key: str = spec.from_key
    frame_tonic_pc: int = parse_key(key=frame_key)[0]
    ladder: tuple[int, ...] = FIGURATION_CHORD_TONE_LADDER
    max_offset: int = max(ladder)
    peak_indices: tuple[int, ...] = (
        FIGURATION_MELODY_PEAK_INDICES if roles.fig_is_upper
        else FIGURATION_MELODY_TROUGH_INDICES
    )
    walk_inst: Instrument = scoring.assignments[walk_voice]
    pos_midi: PosMidi = key_pos_midi(key=frame_key)
    pedal_midi: int = tonic_pedal_midi(
        key=frame_key, target_midi=roles.walk_target,
        inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
    )
    # The seed-drawn OPENING figure peak (A005): the emergent melody threads from it.
    open_peak_off: int = ladder[peak_indices[spec.figure_variant % len(peak_indices)]]

    raw: dict[int, list[RawNote]] = {fig_voice: [], walk_voice: []}
    prev_peak_midi: int | None = None
    prev_walk_midi: int | None = None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        if bar in walk_bars:
            voicing: _BarVoicing = _bar_voicing(
                bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
                harmonic_grid=harmonic_grid, frame_key=frame_key,
                max_offset=max_offset, ladder=ladder, peak_indices=peak_indices,
                walk_inst=walk_inst, pos_midi=pos_midi,
                prev_peak_midi=prev_peak_midi, prev_walk_midi=prev_walk_midi,
            )
            prev_peak_midi = voicing.prev_peak_midi
            prev_walk_midi = voicing.prev_walk_midi
            bar_fig, s_count, s_durs, drive = _bar_figure_notes(
                bar=bar, spec=spec, slot=voicing.slot, tones=voicing.tones,
                bar_start=bar_start, bar_length=bar_length, metre=metre,
                pos_midi=pos_midi,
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
            continue
        # DRONE bar: the SAME arpeggio figure, closing IMPERFECT above the fixed pedal
        # (so the bar seam is imperfect), over a held tonic drone. The emergent-melody
        # peak threads across drone and walk bars alike, so the figure never leaps.
        slot, fig_base_pos, _walk_base_pos = _bar_base_positions(
            bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
            harmonic_grid=harmonic_grid, frame_key=frame_key, max_offset=max_offset,
        )
        if prev_peak_midi is None:
            peak_off: int = open_peak_off
        else:
            threaded: int = prev_peak_midi
            peak_idx: int = min(
                peak_indices,
                key=lambda i: abs(pos_midi(fig_base_pos + ladder[i]) - threaded),
            )
            peak_off = ladder[peak_idx]
        tones: list[int] = _figure_tones(
            fig_base_pos=fig_base_pos, walk_midi=pedal_midi, ladder=ladder,
            peak_off=peak_off, fig_is_upper=roles.fig_is_upper, pos_midi=pos_midi,
            bar=bar,
        )
        bar_fig, _s_count, _s_durs, _drive = _bar_figure_notes(
            bar=bar, spec=spec, slot=slot, tones=tones, bar_start=bar_start,
            bar_length=bar_length, metre=metre, pos_midi=pos_midi,
        )
        raw[fig_voice].extend(bar_fig)
        raw[walk_voice].extend(_pedal_bass_notes(bar_start, bar_end, pedal_midi))
        prev_peak_midi = pos_midi(fig_base_pos + peak_off)
        prev_walk_midi = pedal_midi

    tracer.trace_decision(
        f"L2f Figuration bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: pedal sections -- arpeggio figure (v{fig_voice}) over "
        f"drone/walk bass (v{walk_voice}), {len(walk_bars)} walk bar(s)"
    )
    return spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
