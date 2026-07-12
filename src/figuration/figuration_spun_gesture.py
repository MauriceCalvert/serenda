"""The spun_gesture figuration family: the prelude-arch's invariant cell spun through
travelling harmony (the WTC 846-family SPIN / HEAD, wtc_prelude_analysis form_dossier S3).

A mined head gesture, drawn once per seed in the planner (A005, choose_head) and carried
on the FigurationSpec as a ``GestureCell``, is TILED -- shape AND coupled rhythm -- to fill
each bar from that bar's chord anchor, and the descending-fifths grid transposes it bar to
bar: one invariant cell over travelling harmony. A supporting chord-tone voice sounds one
imperfect consonance per strong beat below (or above) the figure. The carrier-swap is owned
by ``spec.lead_role`` via the shared register-role frame (finding #0072): the figure runs
HIGH over a slow support (soprano-led) or LOW under one (bass-led), so voice 0 stays above
voice 1 (L004) whichever leads.

This module is the span orchestrator; the per-bar note-making (the tiled figure, the
imperfect support) lives in figuration_spun_cell. Determinism (A005): every pitch is a
function of the drawn cell and the grid -- no RNG; the born-in-compass seat reserves the
cell's reach both ways and the single-exit range guard is the net.
"""

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from figuration._emit import spell_and_emit
from figuration._skeleton import key_pos_midi, voice_base_pos
from figuration.figuration_span_frame import _LineRoles, _line_roles
from figuration.figuration_spun_cell import (
    rotation_anchors,
    spin_bar_figure,
    spin_bar_support,
)
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

# Diatonic-step headroom beyond the cell's bare reach: the strong/skip snap can round
# a note up to the next triad member (~a third) past its literal position, so the seat
# reserves this cushion or the snapped note would overshoot the compass. The seat only
# has to fit the ROOT anchor's cell (rotation_anchors keeps every rotated anchor's cell
# in compass itself), so this stays small and the seating window stays wide.
_REACH_CUSHION: int = 2

# Semitones the BASS-LED support (the slow upper voice, over the figure migrated to the
# bass) is lifted above its register target: an octave, so it sings in a genuine upper
# register clear of the low figure -- not hugging just above it -- which also keeps voice 0
# register-continuous into the GATHER's high figure re-entry (no phase-seam physical leap).
_BASS_LED_SUPPORT_LIFT: int = 12


def _cell_reach(intervals: tuple[int, ...]) -> tuple[int, int]:
    """The cell's (up, down) diatonic reach from its anchor -- the running sum's range.
    The seat reserves both so the whole tiled cell is born in the instrument compass."""
    prefix: int = 0
    up: int = 0
    down: int = 0
    for iv in intervals:
        prefix += iv
        up = max(up, prefix)
        down = min(down, prefix)
    return up, -down


def _bar_bases(
    *, slot, roles: _LineRoles, frame_key: str, fig_inst, sup_inst,
    up: int, down: int,
) -> tuple[int, int]:
    """Seat the figure root and the support root for one bar's chord, each near its
    register role's target (finding #0072). The figure seat only reserves the ROOT
    anchor's own cell -- its up-reach above and, via a raised floor, its down-reach below,
    each plus the snap cushion -- so the seating window stays wide; the higher rotation
    anchors (third, fifth) are kept in compass by rotation_anchors itself, not the seat."""
    fig_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=roles.fig_target,
        max_offset=up + _REACH_CUSHION,
        inst_low=fig_inst.sounding_low + 2 * (down + _REACH_CUSHION),
        inst_high=fig_inst.sounding_high,
    )
    # The bass-led upper voice sings an octave above its target -- a true upper register
    # over the bass-migrated figure, not hugging it (and register-continuous into GATHER).
    sup_target: int = roles.walk_target + (
        0 if roles.fig_is_upper else _BASS_LED_SUPPORT_LIFT)
    sup_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=sup_target,
        max_offset=0, inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high,
    )
    return fig_base, sup_base


def _render_spun_gesture_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one HEAD/SPIN span: the drawn cell tiled per chord over an imperfect
    strong-beat support, carrier-swapped by ``spec.lead_role``."""
    assert spec.spun_cell is not None, (
        "spun_gesture span carries no cell -- the prelude-arch planner must draw the "
        "mined gesture (choose_head) and carry it on the FigurationSpec (A005); an "
        "empty cell means the executor ran without its planner draw. Fix the planner."
    )
    cell = spec.spun_cell
    roles: _LineRoles = _line_roles(spec)
    frame_key: str = spec.from_key
    pos_midi = key_pos_midi(frame_key)
    up, down = _cell_reach(cell.intervals)
    fig_inst = scoring.assignments[roles.fig_voice]
    sup_inst = scoring.assignments[roles.walk_voice]
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        roles.fig_voice: [], roles.walk_voice: [],
    }
    prev_sup_pos: int | None = None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        fig_base, sup_base = _bar_bases(
            slot=slot, roles=roles, frame_key=frame_key, fig_inst=fig_inst,
            sup_inst=sup_inst, up=up, down=down,
        )
        anchors = rotation_anchors(
            base_pos=fig_base, up_reach=up, down_reach=down,
            inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high,
            pos_midi=pos_midi,
        )
        # Alternate the rotation direction by bar parity: odd bars sweep the cell UP the
        # chord (root->3rd->5th), even bars DOWN (5th->3rd->root). This arches the figure
        # bar to bar instead of climbing the same staircase every bar, and de-correlates a
        # repeating harmonic sequence -- a station recurring an odd number of bars later
        # (the descending-fifths cycle re-tiles every 5) lands on the opposite parity, so
        # the two cycles are no longer byte-identical bars.
        if bar % 2 == 0:
            anchors = list(reversed(anchors))
        fig_notes = spin_bar_figure(
            cell=cell, anchors=anchors, base_pos=fig_base, bar_start=bar_start,
            bar_end=bar_end, metre=metre, pos_midi=pos_midi,
        )
        raw[roles.fig_voice].extend(fig_notes)
        sup_notes, prev_sup_pos = spin_bar_support(
            fig_notes=fig_notes, sup_base_pos=sup_base, fig_is_upper=roles.fig_is_upper,
            strong_onsets=strong_beat_onsets_in_range(
                start=bar_start, end=bar_end, metre=metre),
            bar_end=bar_end, inst_low=sup_inst.sounding_low,
            inst_high=sup_inst.sounding_high, prev_pos=prev_sup_pos, pos_midi=pos_midi,
        )
        raw[roles.walk_voice].extend(sup_notes)
    tracer.trace_decision(
        f"L2s SpunGesture bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: cell {cell.intervals} ({spec.lead_role}-led figure "
        f"v{roles.fig_voice} over support v{roles.walk_voice})"
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"spun_gesture bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    return notes
