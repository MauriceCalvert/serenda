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
from typing import Callable

from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    Instrument,
    Note,
    Scoring,
)
from common.range_guard import assert_in_range
from figuration._emit import spell_and_emit
from figuration._skeleton import key_pos_midi, voice_base_fits, voice_base_pos
from figuration.figuration_span_frame import _LineRoles, _line_roles
from figuration.figuration_spun_cell import (
    RawNote,
    rotation_anchors,
    spin_bar_ascend,
    spin_bar_descend,
    spin_bar_figure,
    spin_bar_support,
)
from figuration.spun_elaboration import bar_rhythm_cell
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range
from tracer import NULL_TRACER, Tracer

# A second-voice builder: given the bar's figure notes + the support seat + the bar frame,
# produce the second voice's notes and its last position (threaded for voice-leading). The
# spun_gesture family passes the strong-beat HELD support; the spun_dialogue family passes a
# MOVING peer -- the one axis the two textures differ on (the rest of the span is shared).
SecondVoice = Callable[..., tuple[list[RawNote], int]]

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

# The develop-rosalia dispatch (A001: declarative, no if-chain): a spun_develop mode -> its
# per-bar figure builder. STATE (None) takes the rotation path below, not this table.
_ROSALIA = {"descend": spin_bar_descend, "ascend": spin_bar_ascend}

# Semitones a DEVELOP span shifts the figure SEAT so its within-bar march has room in the right
# direction and stays in a singing register (operator ear 2026-07-15: a descend that opens at the
# mid-register chord root "immediately goes far too low"). A descend opens an octave HIGH (near
# C5) and marches down into the middle; an ascend opens an octave LOW and climbs. voice_base_pos
# clamps a lift that would exit the compass, so this never overshoots. A state span (not in the
# table) keeps its register target, so spun_gesture / wtc_prelude are byte-unchanged.
_DEVELOP_SEAT_LIFT: dict[str, int] = {"descend": 12, "ascend": -12}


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


def _fig_seat_window(*, fig_inst: Instrument, up: int, down: int) -> tuple[int, int, int]:
    """The born-in-compass budget the spun figure seat reserves for a cell of reach
    (*up*, *down*) on *fig_inst*: (max_offset above the root, a raised inst_low reserving the
    down-reach in semitones, inst_high). Shared by the THROWING seat (``_bar_bases``) and the
    draw-time seatability gate (``cell_seats_spans``) so the gate predicts the render seat
    exactly and the two can never drift (A007)."""
    return (
        up + _REACH_CUSHION,
        fig_inst.sounding_low + 2 * (down + _REACH_CUSHION),
        fig_inst.sounding_high,
    )


def _bar_bases(
    *, slot, roles: _LineRoles, frame_key: str, fig_inst, sup_inst,
    up: int, down: int, develop: "str | None",
) -> tuple[int, int]:
    """Seat the figure root and the support root for one bar's chord, each near its
    register role's target (finding #0072). The figure seat only reserves the ROOT
    anchor's own cell -- its up-reach above and, via a raised floor, its down-reach below,
    each plus the snap cushion -- so the seating window stays wide; the higher rotation
    anchors (third, fifth) are kept in compass by rotation_anchors itself, not the seat.
    A DEVELOP span shifts the figure target by ``_DEVELOP_SEAT_LIFT`` so a descend opens high
    and marches down (an ascend the mirror); a state span keeps the plain target."""
    fig_target: int = roles.fig_target + _DEVELOP_SEAT_LIFT.get(develop, 0)
    max_offset, seat_low, seat_high = _fig_seat_window(fig_inst=fig_inst, up=up, down=down)
    fig_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=fig_target,
        max_offset=max_offset, inst_low=seat_low, inst_high=seat_high,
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


def _bar_fig_notes(
    *, spec: FigurationSpec, cell, fig_base: int, up: int, down: int, fig_inst,
    bar: int, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int], pos_midi,
) -> list[RawNote]:
    """One bar's figure notes. A DEVELOP span rides the cell as a rosalia (marches down/up per
    statement -- travel/develop); otherwise the cell rotates the chord (root/3rd/5th, arched by
    bar parity: odd bars sweep up, even bars down, so the figure arches bar to bar and a repeating
    harmonic sequence de-correlates) -- a STATEMENT of the head, byte-identical for spun_gesture,
    which never sets spun_develop. An ``elaborate`` span BREATHES: the cell is rhythmically varied
    per bar (periodic augmented relief) so the running figure is not a uniform ribbon
    (elaboration_rhetoric.md #4); a non-elaborate span is byte-identical (the base cell every bar)."""
    bar_cell = bar_rhythm_cell(cell=cell, bar=bar) if spec.elaborate else cell
    rosalia = _ROSALIA.get(spec.spun_develop)
    if rosalia is not None:
        return rosalia(
            cell=bar_cell, start_anchor=fig_base, bar_start=bar_start, bar_end=bar_end,
            pos_midi=pos_midi, up_reach=up, down_reach=down,
            inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high,
        )
    anchors = rotation_anchors(
        base_pos=fig_base, up_reach=up, down_reach=down,
        inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high, pos_midi=pos_midi,
    )
    if bar % 2 == 0:
        anchors = list(reversed(anchors))
    return spin_bar_figure(
        cell=bar_cell, anchors=anchors, base_pos=fig_base, bar_start=bar_start,
        bar_end=bar_end, metre=metre, pos_midi=pos_midi,
    )


def render_spun_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    *,
    second_voice: SecondVoice,
    label: str,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one spun span: the drawn cell tiled per chord in the figure voice, over a
    SECOND voice the caller supplies -- the held strong-beat support (spun_gesture) or the
    moving peer counter-line (spun_dialogue). Everything except the second voice (seating,
    rotation, carrier-swap by ``spec.lead_role``, spelling, range guard) is shared here."""
    assert spec.spun_cell is not None, (
        f"{label} span carries no cell -- the planner must draw the mined gesture and "
        "carry it on the FigurationSpec (A005); an empty cell means the executor ran "
        "without its planner draw. Fix the planner."
    )
    cell = spec.spun_cell
    roles: _LineRoles = _line_roles(spec)
    frame_key: str = spec.from_key
    pos_midi = key_pos_midi(frame_key)
    up, down = _cell_reach(cell.intervals)
    fig_inst = scoring.assignments[roles.fig_voice]
    sup_inst = scoring.assignments[roles.walk_voice]
    raw: dict[int, list[RawNote]] = {roles.fig_voice: [], roles.walk_voice: []}
    prev_sup_pos: int | None = None
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        slot = slot_at(grid=harmonic_grid, onset=bar_start)
        fig_base, sup_base = _bar_bases(
            slot=slot, roles=roles, frame_key=frame_key, fig_inst=fig_inst,
            sup_inst=sup_inst, up=up, down=down, develop=spec.spun_develop,
        )
        fig_notes = _bar_fig_notes(
            spec=spec, cell=cell, fig_base=fig_base, up=up, down=down, fig_inst=fig_inst,
            bar=bar, bar_start=bar_start, bar_end=bar_end, metre=metre, pos_midi=pos_midi,
        )
        raw[roles.fig_voice].extend(fig_notes)
        sup_notes, prev_sup_pos = second_voice(
            fig_notes=fig_notes, base_pos=sup_base, fig_is_upper=roles.fig_is_upper,
            bar_start=bar_start, bar_end=bar_end, metre=metre,
            inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high,
            prev_pos=prev_sup_pos, pos_midi=pos_midi,
        )
        raw[roles.walk_voice].extend(sup_notes)
    tracer.trace_decision(
        f"L2s {label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{frame_key}: cell {cell.intervals} ({spec.lead_role}-led figure "
        f"v{roles.fig_voice} over v{roles.walk_voice})"
    )
    notes: list[Note] = spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    assert_in_range(
        notes=notes, scoring=scoring,
        where=f"{label} bars {spec.start_bar}-{spec.start_bar + spec.bars - 1}",
    )
    return notes


def _strong_beat_support(
    *, fig_notes: list[RawNote], base_pos: int, fig_is_upper: bool, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], inst_low: int, inst_high: int,
    prev_pos: int | None, pos_midi,
) -> tuple[list[RawNote], int]:
    """The spun_gesture second voice: a held chord tone per strong beat (the drone)."""
    return spin_bar_support(
        fig_notes=fig_notes, sup_base_pos=base_pos, fig_is_upper=fig_is_upper,
        strong_onsets=strong_beat_onsets_in_range(start=bar_start, end=bar_end, metre=metre),
        bar_end=bar_end, inst_low=inst_low, inst_high=inst_high, prev_pos=prev_pos,
        pos_midi=pos_midi)


def cell_seats_spans(
    *,
    cell: GestureCell,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
) -> bool:
    """True iff *cell*'s figure seat is born in compass for EVERY bar of every spun span --
    the exact, NON-throwing prediction of the render seat (``_bar_bases`` -> ``_voice_octave``),
    over the real grid, roles and scoring. The draw-time gate (#0163): the device_schedule model
    picks the top-ranked kopfmotiv whose cell passes this, so a cell whose down-reach cannot fit
    the figure voice's narrow compass in some key/degree is never chosen -- fixing feasibility at
    the DRAW (L021), not aborting render. Non-spun specs (the head-descent intro carries no
    ``spun_cell``) do not use this seat and are skipped."""
    up, down = _cell_reach(cell.intervals)
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        roles: _LineRoles = _line_roles(spec)
        fig_inst: Instrument = scoring.assignments[roles.fig_voice]
        max_offset, seat_low, seat_high = _fig_seat_window(fig_inst=fig_inst, up=up, down=down)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            slot = slot_at(grid=harmonic_grid, onset=(bar - 1) * bar_length)
            if not voice_base_fits(
                slot=slot, frame_key=spec.from_key,
                max_offset=max_offset, inst_low=seat_low, inst_high=seat_high,
            ):
                return False
    return True


def _render_spun_gesture_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one HEAD/SPIN span: the drawn cell tiled per chord over an imperfect
    strong-beat support, carrier-swapped by ``spec.lead_role`` (the shipped prelude_arch
    texture; byte-unchanged)."""
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=_strong_beat_support, label="SpunGesture", tracer=tracer)
