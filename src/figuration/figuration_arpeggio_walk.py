"""Per-bar walking-line emission of the arpeggio figuration family.

Split out of figuration_arpeggio for M008 (module <=80). Owns the next-bar
anchor lookahead (``_next_anchor_pos``), the walk register window
(``_walk_window``), the tie-coalescing emitter (``_coalesce_walk_notes``), and
the per-bar walk driver (``_bar_walk_notes``). Every body is a byte-identical
extract of the original per-bar loop; the span orchestrator in
figuration_arpeggio drives ``_bar_walk_notes`` once per bar.
"""

from fractions import Fraction

from common.constants import PIECE_MAX_SPACING_SEMITONES
from common.domain import (
    FigurationSpec,
    HarmonicGrid,
    Instrument,
    Scoring,
)
from figuration.rhythm_budget import (
    bass_note_band,
    choose_bass_rhythm,
    harmonic_tension,
)
from figuration._skeleton import PosMidi
from figuration.figuration_span_frame import _LineRoles, _bar_base_positions
from figuration.figuration_walk_line import (
    _bass_line_pos,
    _walk_bass_pitches,
    figure_at,
    figure_before,
)
from figuration.figuration_arpeggio_voicing import RawNote, _BarVoicing
from theory.metre import is_strong_beat_onset


def _next_anchor_pos(
    bar: int,
    spec: FigurationSpec,
    roles: _LineRoles,
    scoring: Scoring,
    bar_length: Fraction,
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    max_offset: int,
    walk_inst: Instrument,
    walk_pos: int,
    walk_midi: int,
    pos_midi: PosMidi,
) -> int:
    """The next bar's walk anchor (the walk's target sizing this bar's run), or
    this bar's own anchor at the span's last bar. Byte-identical extract."""
    if bar + 1 >= spec.start_bar + spec.bars:
        return walk_pos
    _ns, next_fb, next_wb = _bar_base_positions(
        bar=bar + 1, roles=roles, scoring=scoring, bar_length=bar_length,
        harmonic_grid=harmonic_grid, frame_key=frame_key,
        max_offset=max_offset,
    )
    return _bass_line_pos(
        root_base_pos=next_wb, prev_bass_midi=walk_midi,
        seed_target_midi=roles.walk_target,
        floor_midi=(walk_inst.sounding_low if roles.fig_is_upper
                    else pos_midi(next_fb + max_offset) + 1),
        ceil_midi=(pos_midi(next_fb) if roles.fig_is_upper
                   else walk_inst.sounding_high + 1),
        inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
        pos_midi=pos_midi,
    )


def _walk_window(
    bar_fig: list[RawNote],
    fig_is_upper: bool,
    walk_inst: Instrument,
) -> tuple[int, int]:
    """The walk's register window [walk_low_midi, walk_high_midi) -- its side of
    the figure within the spacing ceiling (finding #0072): below the figure when
    it leads from above (the historical band), above it when it leads from below.
    Byte-identical extract."""
    fig_lo: int = min(m for _o, _d, m, _g in bar_fig)
    fig_hi: int = max(m for _o, _d, m, _g in bar_fig)
    if fig_is_upper:
        return (
            max(walk_inst.sounding_low, fig_hi - PIECE_MAX_SPACING_SEMITONES),
            fig_lo,
        )
    return (
        fig_hi + 1,
        min(walk_inst.sounding_high + 1, fig_lo + PIECE_MAX_SPACING_SEMITONES + 1),
    )


def _coalesce_walk_notes(
    positions: list[int],
    bass_onsets: list[Fraction],
    bar_end: Fraction,
    pos_midi: PosMidi,
) -> list[RawNote]:
    """Emit the walk pitches, coalescing consecutive equal pitches into ONE
    sustained note (a held bass, never a re-articulation) -- the sole place a
    repeat becomes a tie rather than a re-strike. Byte-identical extract."""
    out: list[RawNote] = []
    k: int = 0
    while k < len(positions):
        j: int = k
        while j + 1 < len(positions) and positions[j + 1] == positions[k]:
            j += 1
        onset: Fraction = bass_onsets[k]
        end: Fraction = (
            bass_onsets[j + 1] if j + 1 < len(bass_onsets) else bar_end
        )
        bpos: int = positions[k]
        out.append((onset, end - onset, pos_midi(bpos), (bpos % 7) + 1))
        k = j + 1
    return out


def _bar_walk_notes(
    bar: int,
    spec: FigurationSpec,
    roles: _LineRoles,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    frame_tonic_pc: int,
    max_offset: int,
    walk_inst: Instrument,
    voicing: _BarVoicing,
    bar_fig: list[RawNote],
    s_count: int,
    s_durs: list[Fraction],
    drive: bool,
    bar_start: Fraction,
    bar_end: Fraction,
    pos_midi: PosMidi,
) -> list[RawNote]:
    """This bar's walk notes: the figure's rhythmic COMPLEMENT laid as a
    non-stalling melodic line over the engine onsets, then coalesced. Byte-
    identical extract of the original walk block."""
    next_anchor_pos: int = _next_anchor_pos(
        bar=bar, spec=spec, roles=roles, scoring=scoring, bar_length=bar_length,
        harmonic_grid=harmonic_grid, frame_key=frame_key, max_offset=max_offset,
        walk_inst=walk_inst, walk_pos=voicing.walk_pos,
        walk_midi=voicing.walk_midi, pos_midi=pos_midi,
    )
    fig_at = lambda when, _bf=bar_fig: figure_at(_bf, when)
    fig_before = lambda when, _bf=bar_fig: figure_before(_bf, when)
    walk_low_midi, walk_high_midi = _walk_window(
        bar_fig=bar_fig, fig_is_upper=roles.fig_is_upper, walk_inst=walk_inst,
    )
    contour_steps: int = abs(next_anchor_pos - voicing.walk_pos)
    tension: int = harmonic_tension(
        root_pc=voicing.slot.root_pc, tonic_pc=frame_tonic_pc,
    )
    band: tuple[int, int] = bass_note_band(
        soprano_count=s_count, drive=drive, tension=tension,
        contour_steps=contour_steps, metre=metre, bar_length=bar_length,
        variety_index=bar - spec.start_bar,   # rotate per bar in BOTH lead directions (#0073)
    )
    b_durs: list[Fraction] = choose_bass_rhythm(
        bar_length=bar_length, metre=metre, zone_onset=bar_start,
        band=band, soprano_durations=s_durs,
        variety_index=bar - spec.start_bar,   # rotate per bar in BOTH lead directions (#0073)
    )
    bass_onsets: list[Fraction] = []
    t: Fraction = bar_start
    for d in b_durs:
        bass_onsets.append(t)
        t += d
    is_strong: list[bool] = [
        is_strong_beat_onset(onset=o, metre=metre) for o in bass_onsets
    ]
    positions: list[int] = _walk_bass_pitches(
        onsets=bass_onsets, is_strong=is_strong, anchor_pos=voicing.walk_pos,
        next_anchor_pos=next_anchor_pos, chord_root_pos=voicing.walk_base_pos,
        close_midi=bar_fig[-1][2], fig_at=fig_at, fig_before=fig_before,
        walk_low_midi=walk_low_midi,
        walk_high_midi=walk_high_midi,
        inst_low=walk_inst.sounding_low, inst_high=walk_inst.sounding_high,
        pos_midi=pos_midi,
    )
    return _coalesce_walk_notes(
        positions=positions, bass_onsets=bass_onsets, bar_end=bar_end,
        pos_midi=pos_midi,
    )
