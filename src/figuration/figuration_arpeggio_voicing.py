"""Per-bar voicing of the arpeggio figuration family.

Split out of figuration_arpeggio for M008 (module <=80). Owns the span-open
voicing brute force (``_span_open_voicing``), the per-bar voicing resolver
(``_bar_voicing`` / ``_BarVoicing``), the figure tone stack (``_figure_tones``),
and the figure-note emitter (``_bar_figure_notes``). Every body is a byte-
identical extract of the original per-bar loop; the span orchestrator in
figuration_arpeggio drives these once per bar.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_INVERSION_OFFSETS,
    FIGURATION_DRIVE_FUNCTIONS,
    FIGURATION_FIGURE_ROLE_WAVE,
    PIECE_MAX_SPACING_SEMITONES,
)
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
    Scoring,
)
from figuration.rhythm_budget import (
    choose_soprano_rhythm,
    soprano_note_count,
)
from figuration._skeleton import PosMidi
from figuration.figuration_span_frame import (
    _LineRoles,
    _bar_base_positions,
    _imperfect_above,
)
from figuration.figuration_walk_line import _bass_line_pos

# The raw pre-spelling tuple shape: (onset, duration, natural-midi, degree).
RawNote = tuple[Fraction, Fraction, int, int]


def _span_open_voicing(
    fig_base_pos: int,
    walk_base_pos: int,
    ladder: tuple[int, ...],
    peak_indices: tuple[int, ...],
    fig_is_upper: bool,
    walk_target_midi: int,
    inst_low: int,
    inst_high: int,
    pos_midi,
    peak_target: int | None = None,
) -> tuple[int, int]:
    """The first bar of a span: pick (walk_pos, peak_offset) whose downbeat
    vertical (figure peak vs walk anchor) is IMPERFECT -- so the cadence -> span
    seam can never be a parallel perfect whatever the cadence played -- AND within
    the spacing ceiling, with the walk on its side of the figure peak (no
    crossing). Preference: the most outward peak (the brightest top when the
    figure leads, the deepest bottom when the bass leads), then a walk anchor near
    its register target. Brute-forced over the chord-tone inversions and the peaks
    (a handful of combinations), deterministic.

    Register-role generalised (finding #0072): when the figure is the upper line
    the walk anchor must sit BELOW the figure's lowest tone; when the figure is the
    lower line the walk sits ABOVE its highest tone (the figure's INNER edge facing
    the walk -- its whole arpeggio span stays on its side, no crossing whichever
    close is later chosen). ``walk_target_midi`` is the walk voice's register
    target; its octave is searched on the walk instrument [inst_low, inst_high]."""
    # The figure's edge facing the walk: its lowest tone (offset 0) when it leads
    # from above -- the soprano-leads cap, byte-identical -- its highest tone
    # (max ladder offset) when it leads from below.
    edge_midi: int = (
        pos_midi(fig_base_pos) if fig_is_upper
        else pos_midi(fig_base_pos + max(ladder))
    )
    best: tuple[tuple[int, int], int, int] | None = None
    for peak_i in peak_indices:
        peak_off: int = ladder[peak_i]
        pk: int = pos_midi(fig_base_pos + peak_off)
        for inv in FIGURATION_BASS_INVERSION_OFFSETS:
            for oct_shift in range(-2, 3):
                wpos: int = walk_base_pos + inv + 7 * oct_shift
                wm: int = pos_midi(wpos)
                if wm < inst_low or wm > inst_high:
                    continue
                if fig_is_upper and wm >= edge_midi:
                    continue
                if not fig_is_upper and wm <= edge_midi:
                    continue
                hi_m: int = pk if fig_is_upper else wm
                lo_m: int = wm if fig_is_upper else pk
                if hi_m - lo_m > PIECE_MAX_SPACING_SEMITONES or not _imperfect_above(hi_m, lo_m):
                    continue
                # The peak preference: nearest the seed-drawn contour target when
                # one is given (so the span opens on the drawn arc, not always the
                # extreme), else the historical most-OUTWARD peak (brightest top
                # when the figure leads from above, deepest bottom when from below).
                # Then a walk anchor near its register target.
                peak_key: int = (
                    -abs(pk - peak_target) if peak_target is not None
                    else (pk if fig_is_upper else -pk)
                )
                key: tuple[int, int] = (peak_key, -abs(wm - walk_target_midi))
                if best is None or key > best[0]:
                    best = (key, wpos, peak_off)
    assert best is not None, "no clean span-open voicing fits the register"
    return best[1], best[2]


@dataclass(frozen=True)
class _BarVoicing:
    """One bar's resolved voicing: the slot, the figure/walk base positions, the
    chosen walk anchor and figure peak offset, the walk MIDI, the three figure
    tones (close/mid/peak), and the loop-carried prev-peak / prev-walk MIDIs the
    next bar reads."""
    slot:          HarmonicSlot
    fig_base_pos:  int
    walk_base_pos: int
    walk_pos:      int
    walk_midi:     int
    tones:         list[int]
    prev_peak_midi: int
    prev_walk_midi: int


def _bar_voicing(
    bar: int,
    roles: _LineRoles,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
    ladder: tuple[int, ...],
    peak_indices: tuple[int, ...],
    walk_inst: Instrument,
    pos_midi: PosMidi,
    prev_peak_midi: int | None,
    prev_walk_midi: int | None,
    fig_peak_target: int | None = None,
) -> _BarVoicing:
    """Resolve this bar's walk anchor, figure peak, and figure tone stack.

    A span's first bar (``prev_peak_midi is None``) brute-forces an imperfect,
    spacing-safe opening voicing; later bars take the voice-led walk (nearest the
    previous walk note) and the emergent-melody peak. The figure CLOSES on the
    chord tone nearest the walk that is IMPERFECT against it (the parallel
    invariant); mid is the chord tone between the close and the peak.

    *fig_peak_target* (seed_must_vary_everything): the seed-drawn per-bar contour
    target the emergent-melody PEAK aims at, so two seeds trace different melodic
    arcs. It biases ONLY which chord-tone rung peaks (the melody), NOT the figure's
    base octave -- the base and thus the walking-bass relationship stay byte-stable,
    so the contour never destabilises the bass-rhythm complement (#0073). None (the
    default) keeps the historical "nearest the previous peak" line -- byte-identical
    to the pre-variety engine."""
    slot, fig_base_pos, walk_base_pos = _bar_base_positions(
        bar=bar, roles=roles, scoring=scoring, bar_length=bar_length,
        harmonic_grid=harmonic_grid, frame_key=frame_key,
        max_offset=max_offset,
    )
    if prev_peak_midi is None:
        walk_pos, peak_off = _span_open_voicing(
            fig_base_pos=fig_base_pos, walk_base_pos=walk_base_pos,
            ladder=ladder, peak_indices=peak_indices,
            fig_is_upper=roles.fig_is_upper, walk_target_midi=roles.walk_target,
            inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
            pos_midi=pos_midi, peak_target=fig_peak_target,
        )
    else:
        walk_pos = _bass_line_pos(
            root_base_pos=walk_base_pos, prev_bass_midi=prev_walk_midi,
            seed_target_midi=roles.walk_target,
            floor_midi=(walk_inst.sounding_low if roles.fig_is_upper
                        else pos_midi(fig_base_pos + max_offset) + 1),
            ceil_midi=(pos_midi(fig_base_pos) if roles.fig_is_upper
                       else walk_inst.sounding_high + 1),
            inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
            pos_midi=pos_midi,
        )
        # The emergent melody aims at the seed-drawn contour target when one is
        # given (so the arc differs per seed), else threads nearest the previous
        # peak (the historical smooth line). Either way the peak stays a real ladder
        # rung, so the tone stack and every parallel guard are unchanged.
        peak_ref: int = prev_peak_midi if fig_peak_target is None else fig_peak_target
        peak_idx: int = min(
            peak_indices,
            key=lambda i: abs(pos_midi(fig_base_pos + ladder[i]) - peak_ref),
        )
        peak_off = ladder[peak_idx]
    walk_midi: int = pos_midi(walk_pos)
    next_prev_peak_midi: int = pos_midi(fig_base_pos + peak_off)
    tones: list[int] = _figure_tones(
        fig_base_pos=fig_base_pos, walk_midi=walk_midi, ladder=ladder,
        peak_off=peak_off, fig_is_upper=roles.fig_is_upper, pos_midi=pos_midi,
        bar=bar,
    )
    return _BarVoicing(
        slot=slot, fig_base_pos=fig_base_pos, walk_base_pos=walk_base_pos,
        walk_pos=walk_pos, walk_midi=walk_midi, tones=tones,
        prev_peak_midi=next_prev_peak_midi, prev_walk_midi=walk_midi,
    )


def _figure_tones(
    fig_base_pos: int,
    walk_midi: int,
    ladder: tuple[int, ...],
    peak_off: int,
    fig_is_upper: bool,
    pos_midi: PosMidi,
    bar: int,
) -> list[int]:
    """The bar's [close, mid, peak] figure tone positions. The close is the chord
    tone nearest the walk that is IMPERFECT against this bar's walk note -- the
    lowest such tone when the figure leads from above (reaching DOWN toward the
    walk), the highest from below (reaching UP); mid is the chord tone between the
    close and the peak. Byte-identical extract of the original block."""
    imperfect_offs: list[int] = [
        o for o in ladder
        if _imperfect_above(
            max(pos_midi(fig_base_pos + o), walk_midi),
            min(pos_midi(fig_base_pos + o), walk_midi),
        )
    ]
    assert imperfect_offs, (
        f"no figure chord tone is imperfect against the walk at bar {bar}"
    )
    close_off: int = min(imperfect_offs) if fig_is_upper else max(imperfect_offs)
    if fig_is_upper:
        mid_off: int = max(
            (o for o in ladder if close_off < o < peak_off), default=close_off,
        )
    else:
        mid_off = min(
            (o for o in ladder if peak_off < o < close_off), default=close_off,
        )
    return [
        fig_base_pos + close_off,
        fig_base_pos + mid_off,
        fig_base_pos + peak_off,
    ]


def _bar_figure_notes(
    bar: int,
    spec: FigurationSpec,
    slot: HarmonicSlot,
    tones: list[int],
    bar_start: Fraction,
    bar_length: Fraction,
    metre: tuple[int, int],
    pos_midi: PosMidi,
    wave: tuple[int, ...] = FIGURATION_FIGURE_ROLE_WAVE,
) -> tuple[list[RawNote], int, list[Fraction], bool]:
    """This bar's figure notes plus the (s_count, s_durs, drive) the walk needs.

    Density rises toward the span's cadence and on a driving harmony (a span's
    last bar always drives). The FIGURE rhythm is COMPUTED from the budget; the
    role *wave* (the seed-drawn figure shape's interior arpeggiation order,
    seed_must_vary_everything) is cycled across the attacks, then FORCED to open on
    the peak (role 2, the outward extreme) and close on the anchor (role 0,
    imperfect against the slow line) -- so every shape keeps the imperfect-endpoint
    seam invariant (D013). *wave* defaults to the historical rocking wave, so a
    caller that does not vary the shape is byte-identical."""
    arc_pos: Fraction = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))
    is_pre_cadence: bool = bar == spec.start_bar + spec.bars - 1
    drive: bool = slot.function in FIGURATION_DRIVE_FUNCTIONS or is_pre_cadence
    s_count: int = soprano_note_count(
        arc_pos=arc_pos, metre=metre, bar_length=bar_length,
    )
    s_durs: list[Fraction] = choose_soprano_rhythm(
        bar_length=bar_length, metre=metre, zone_onset=bar_start, count=s_count,
    )
    wave_roles: list[int] = [
        wave[i % len(wave)]
        for i in range(len(s_durs))
    ]
    wave_roles[0] = 2  # open on the peak (the outward extreme)
    if len(wave_roles) > 1:
        wave_roles[-1] = 0  # close on the anchor (imperfect against the slow line)
    bar_fig: list[RawNote] = []
    t: Fraction = bar_start
    for role, dur in zip(wave_roles, s_durs):
        pos: int = tones[role]
        bar_fig.append((t, dur, pos_midi(pos), (pos % 7) + 1))
        t += dur
    return bar_fig, s_count, s_durs, drive
