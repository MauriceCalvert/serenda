"""Where a spun span's two lines SIT: the born-in-compass seat for the figure and its
second voice, and the draw-time gate that predicts it without throwing.

Split out of figuration_spun_gesture (M008). Seating is one responsibility with two
faces that must never drift apart (A007): ``_bar_bases`` is the THROWING seat the
renderer takes each bar, and ``cell_seats_spans`` is the NON-throwing prediction the
planner's draw asks first (#0163) -- so a cell whose reach cannot fit the figure voice's
compass in some key/degree is rejected at the DRAW (L021) rather than aborting at render.
They share one budget function (``_fig_seat_window``), which is what makes the prediction
exact rather than approximate.

The two lines are seated as a PAIR, not one after the other (#0264). They used to be two
independent argmins three lines apart -- each individually in compass and on the correct side,
because the ROLE frame guarantees the side (L004) -- and "above" is satisfied by two semitones
as happily as by two octaves. It is not a hypothetical: a SOPRANO-led ``ascend`` develop span
opens the figure's home an octave BELOW its role target (``_DEVELOP_HOME_LIFT``), landing it on
52 -- the support's target exactly -- so both argmins chose the SAME octave for every bar of the
span, and the note-level clearance was bass-led-only and so had nothing to say. The gate is now
the compass and the ruled clearance TOGETHER: ``_support_octave`` picks the support's octave
against the figure's chosen one, so the pair is born clear rather than repaired after the fact
(D008). Only the SUPPORT yields -- the figure's octave is the planner's (L025, #0229).

Determinism (A005): integer arithmetic over the drawn cell, the grid and the scoring.
"""

import logging
from fractions import Fraction

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Instrument, Scoring
from figuration._skeleton import (
    _root_degree_in_frame,
    key_pos_midi,
    octave_seats,
    voice_base_fits,
    voice_base_pos,
)
from common import voice_layout
from figuration.figuration_span_frame import SpanRoles, fig_register_target, span_roles
from theory.grid_harmony import slot_at

_logger: logging.Logger = logging.getLogger(__name__)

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


def _support_octave(
    *, seats: tuple[tuple[int, int], ...], target_midi: int,
    fig_root_midi: int, fig_is_upper: bool, bar: int,
) -> int:
    """The support's octave, chosen AGAINST the figure's seat instead of beside it (#0264).

    Both lines seat the SAME chord root in the SAME frame key, so their seats differ only by
    whole octaves and the gap between them is always a multiple of 12: at this layer
    "clear by a minor sixth" therefore means "not in the figure's own octave, on the support's
    own side". *seats* is ``octave_seats``' COMPLETE choice set, so this is a choice among what
    the compass allows, never a nudge away from a chosen pitch (L025 -- the caller owns the
    octave; D008 -- nothing downstream repairs a seat).

    The FIGURE does not move: the planner names its octave exactly
    (``planner.figure_register_trajectory``), and a seat that re-decided it would silently
    overrule the plan -- the precise failure #0229 measured in 35 of 60 pieces. So the support
    yields, taking the seat nearest its OWN target among those that clear.

    Where the compass admits no clearing seat the widest gap is taken and SAID -- the compass
    has already made the decision and stating it is honest where pretending otherwise is not
    (the sanctioned, logged relaxation of R014/D015, not a quality fallback: L021 forbids
    degrading to avoid failure, and there is no non-degraded seat here to choose instead)."""
    def gap(seat: tuple[int, int]) -> int:
        return fig_root_midi - seat[1] if fig_is_upper else seat[1] - fig_root_midi
    clear: list[tuple[int, int]] = [
        s for s in seats if gap(s) >= FIGURATION_SUPPORT_CLEARANCE]
    if clear:
        return min(clear, key=lambda s: (abs(s[1] - target_midi), s[0]))[0]
    widest: tuple[int, int] = max(seats, key=lambda s: (gap(s), -abs(s[1] - target_midi)))
    _logger.debug(
        "bar %d: no support seat clears the figure's root %d by %d semitones "
        "(%s-led); taking the widest gap available, %d",
        bar, fig_root_midi, FIGURATION_SUPPORT_CLEARANCE,
        "soprano" if fig_is_upper else "bass", gap(widest),
    )
    return widest[0]


def _bar_bases(
    *, slot, spec: FigurationSpec, bar: int, roles: SpanRoles, frame_key: str,
    fig_inst, sup_inst, up: int, down: int,
) -> tuple[int, int]:
    """Seat the figure root and the support root for one bar's chord AS A PAIR (#0264) --
    the figure near its register role's target (finding #0072), the support near its own
    among the octaves that CLEAR the figure. The figure seat only reserves the ROOT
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
    place the octave is actually decided. It is also why only the SUPPORT yields to the
    clearance: the figure's octave is authored and the support's is not.
    """
    assert spec.spun_develop is None or (
        spec.gait_variant is not None and spec.gait_variant.register_targets), (
        f"span at bar {spec.start_bar} sets spun_develop={spec.spun_develop!r} but carries no "
        f"register trajectory. The develop opening lift is planned now "
        f"(planner.figure_register_trajectory._DEVELOP_HOME_LIFT), not added in the seat, so a "
        f"develop span without a trajectory would open at the plain target and march from the "
        f"wrong end. Stamp plan_figure_register on every span in the model's build_spans."
    )
    root_degree: int = _root_degree_in_frame(slot=slot, frame_key=frame_key)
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
    sup_seats: tuple[tuple[int, int], ...] = octave_seats(
        root_degree, frame_key, 0, sup_inst.sounding_low, sup_inst.sounding_high,
    )
    assert sup_seats, (
        f"bar {bar}: no octave seats the support's root (degree {root_degree} of "
        f"{frame_key!r}) inside [{sup_inst.sounding_low}, {sup_inst.sounding_high}]. The "
        f"support voice's compass cannot hold this chord at all -- fix the instrumentation, "
        f"not the seat."
    )
    sup_octave: int = _support_octave(
        seats=sup_seats, target_midi=sup_target,
        fig_root_midi=key_pos_midi(frame_key)(fig_base),
        fig_is_upper=roles.fig_is_upper, bar=bar,
    )
    return fig_base, sup_octave * 7 + (root_degree - 1)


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
