"""Where a spun span's two lines SIT: the born-in-compass seat for the figure and its
second voice, and the draw-time gate that predicts it without throwing.

Split out of figuration_spun_gesture (M008). Seating is one responsibility with two
faces that must never drift apart (A007): ``_bar_bases`` is the THROWING seat the
renderer takes each bar, and ``cell_seats_spans`` is the NON-throwing prediction the
planner's draw asks first (#0163) -- so a cell whose reach cannot fit the figure voice's
compass in some key/degree is rejected at the DRAW (L021) rather than aborting at render.
They share one budget function (``_fig_seat_window``), which is what makes the prediction
exact rather than approximate.

Determinism (A005): integer arithmetic over the drawn cell, the grid and the scoring.
"""

from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Instrument, Scoring
from figuration._skeleton import voice_base_fits, voice_base_pos
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, fig_register_target, span_roles
from theory.grid_harmony import slot_at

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

# The DEVELOP opening lift ("a descend opens an octave HIGH and marches down into the middle",
# operator ear 2026-07-15) used to be added to the register target HERE. It moved to
# ``planner.figure_register_trajectory._DEVELOP_HOME_LIFT`` (#0229 fix-direction item 3): with
# the planner naming an EXACT octave, a second lift inside the seat would double-count it, and
# "this descend span opens high" is a plan decision, so it is planned (A005).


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
    (*up*, *down*) on *fig_inst*: (max_offset above the root, a raised floor reserving the
    down-reach in semitones, inst_high). Shared by the THROWING seat (``_bar_bases``) and the
    draw-time seatability gate (``cell_seats_spans``) so the gate predicts the render seat
    exactly and the two can never drift (A007).

    THE FLOOR IS THE BOTTOM KEY, deliberately (#0244). Reserving from
    ``Instrument.planning_low()`` instead -- the tessitura floor that `periodic`,
    `periodic_arioso`, `episode_planner_register`, `render_knots_build`,
    `render_repetition_lines` and `exordium_span_register` all budget against -- was BUILT and
    MEASURED twice, and refused both times. On the harpsichord's left hand ([29, 65],
    ``tessitura_low`` 41) it lifts the seat floor to 59 against a bass figure whose target is
    52 and spawns an unprepared strong-beat dissonance on the first run; reaching the same
    height through the register TARGET instead (the span-centred seat) composes cleanly but
    turns the bass-led carrier swap into a TENOR, which the blind ear rejected -- "the section
    has no foundation" (Bob, 2026-08-01, #0244).

    This budget exists so the cell cannot fall off the KEYBOARD, which is a physical bound.
    Where the line LIVES is the register target's business, and the ear's answer for a
    bass-led spun figure is that it lives IN THE BASS.
    """
    return (
        up + _REACH_CUSHION,
        fig_inst.sounding_low + 2 * (down + _REACH_CUSHION),
        fig_inst.sounding_high,
    )


def _bar_bases(
    *, slot, spec: FigurationSpec, bar: int, roles: SpanRoles, frame_key: str,
    fig_inst, sup_inst, up: int, down: int,
) -> tuple[int, int]:
    """Seat the figure root and the support root for one bar's chord, each near its
    register role's target (finding #0072). The figure seat only reserves the ROOT
    anchor's own cell -- its up-reach above and, via a raised floor, its down-reach below,
    each plus the snap cushion -- so the seating window stays wide; the higher rotation
    anchors (third, fifth) are kept in compass by rotation_anchors itself, not the seat.

    The target is the PER-BAR one (#0229). This read `roles.fig_target` directly -- a module
    constant, so every bar of every piece was seated at one fixed height and the seat had no
    memory of where the previous bar went. `fig_register_target` is the shared accessor its
    four sibling families already use (`figuration_arpeggio`, `_chromatic`, `_bariolage`,
    `_scalar`); the spun family alone kept a private answer, which is a straight A007 fork.
    Reading it here makes the planner's trajectory authoritative where the renderer actually
    seats (the one arrangement of the three cuts #0229 measured that did not get silently
    overruled), and it is continuous ACROSS span boundaries by construction, because
    `register_targets` is indexed by ABSOLUTE bar over the whole piece.

    Where a trajectory is stamped the target is EXACT -- the planner names the root MIDI of
    the octave it chose, so ``voice_base_pos``'s argmin has a zero-distance winner and no
    decision left to make. That is L025's "the caller owns the octave" honoured at the one
    place the octave is actually decided.
    """
    assert spec.spun_develop is None or (
        spec.gait_variant is not None and spec.gait_variant.register_targets), (
        f"span at bar {spec.start_bar} sets spun_develop={spec.spun_develop!r} but carries no "
        f"register trajectory. The develop opening lift is planned now "
        f"(planner.figure_register_trajectory._DEVELOP_HOME_LIFT), not added in the seat, so a "
        f"develop span without a trajectory would open at the plain target and march from the "
        f"wrong end. Stamp plan_figure_register on every span in the model's build_spans."
    )
    fig_target: int = fig_register_target(spec=spec, roles=roles, bar=bar)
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
        roles: SpanRoles = span_roles(
            spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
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
