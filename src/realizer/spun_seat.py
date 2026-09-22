"""Where a spun span's two lines SIT: the born-in-compass seat for the figure and its
second voice, and the draw-time gate that predicts it without throwing.

Split out of spun_gesture (M008). Seating is one responsibility with two
faces that must never drift apart (A007): ``_bar_bases`` is the THROWING seat the
renderer takes each bar, and ``cell_seats_spans`` is the NON-throwing prediction the
planner's draw asks first (#0163) -- so a cell whose reach cannot fit the figure voice's
compass in some key/degree is rejected at the DRAW (L021) rather than aborting at render.
They share one budget function (``fig_seat_window``), which is what makes the prediction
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

from common.constants import (
    BASS_LED_SUPPORT_LIFT,
    FIGURATION_SUPPORT_CLEARANCE,
    LEAP_OR_STEP_SEMITONES,
)
from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
    Scoring,
)
from theory.harmony_scale import parse_key, scale_pcs
from register.skeleton import (
    _root_degree_in_frame,
    key_pos_midi,
    octave_seats,
    voice_base_fits,
    voice_base_pos,
)
from common import voice_layout
from register.seat_window import cell_reach, fig_seat_window
from register.span_frame import SpanRoles, fig_register_target, span_roles
from realizer.realize_window import bar_windows
from theory.cell_attack import attacks_at

_logger: logging.Logger = logging.getLogger(__name__)

# BASS_LED_SUPPORT_LIFT (an octave the bass-led upper support sits above its register target) is
# promoted to common.constants_figuration (L002) -- the register-authority DP anchors the walk
# voice's ear-tuned home at the SAME `walk_target + lift` (register_authority_specs.md S13.7), so
# the scripted seat below and this legacy fallback agree.

# The DEVELOP opening lift ("a descend opens an octave HIGH and marches down into the middle",
# operator ear 2026-07-15) used to be added to the register target HERE. It moved to
# ``planner.figure_register_trajectory._DEVELOP_HOME_LIFT`` (#0229 fix-direction item 3): with
# the planner naming an EXACT octave, a second lift inside the seat would double-count it, and
# "this descend span opens high" is a plan decision, so it is planned (A005).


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
        # A BASS-LED support is the UPPER voice: seat it AT-OR-BELOW its register target rather than
        # at the nearest root, so it sings AROUND its target (rising from below) instead of seated an
        # octave above it and climbing higher still -- the too-high bar-10 peer (D6 / the raised C#6,
        # planner_authority.md S12.7). The lower-voice (soprano-led) support keeps the nearest root:
        # its risk is the opposite (riding UP into the figure), already held by the clearance gap.
        # Fall back to the nearest clearing seat when nothing at-or-below clears (L021: no degrade).
        pool: list[tuple[int, int]] = clear
        if not fig_is_upper:
            at_or_below: list[tuple[int, int]] = [s for s in clear if s[1] <= target_midi]
            pool = at_or_below or clear
        return min(pool, key=lambda s: (abs(s[1] - target_midi), s[0]))[0]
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
    each plus the snap cushion -- so the seating window stays wide; the OTHER rotation
    anchors are kept in compass by rotation_anchors itself, not the seat. WHICH chord tones
    those are is the bar chord's own business and no longer a fixed third and fifth
    (`spun_cell.chord_snap_offsets`), which is why the seat may not name them.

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
    max_offset, seat_low, seat_high = fig_seat_window(fig_inst=fig_inst, up=up, down=down)
    fig_base: int = voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=fig_target,
        max_offset=max_offset, inst_low=seat_low, inst_high=seat_high,
    )
    # The support/WALK voice's register target. On the SCRIPTED (prelude) path it is the register
    # authority's per-bar walk seat (register_authority_specs.md S13.7: `walk_targets`, home-anchored
    # and continuous, so the support no longer octave-flips as the chord root moves -- the owed-ears
    # Bb/15 bass seam). Off it (every non-scripted spun genre, `walk_targets` empty) the legacy target
    # stands: the bass-led upper voice an octave above its target (a true upper register over the
    # bass-migrated figure, not hugging it, register-continuous into GATHER). Not a fallback-as-sin
    # -- it is the legacy REGIME every later stage still owns.
    walk_targets: tuple[int, ...] = (
        spec.gait_variant.walk_targets if spec.gait_variant is not None else ())
    if walk_targets:
        assert 1 <= bar <= len(walk_targets) and walk_targets[bar - 1] != 0, (
            f"bar {bar}: this spun bar is on the SCRIPTED path but the register plan gave it no walk "
            f"seat (walk_targets spans {len(walk_targets)}). A spun bar must be covered by the walk "
            f"DP -- fix attach_register_plan / build_dp_spans, never seat at 0 (Chaz S2 review).")
        sup_target: int = walk_targets[bar - 1]
    else:
        sup_target = roles.walk_target + (0 if roles.fig_is_upper else BASS_LED_SUPPORT_LIFT)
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
    """True iff *cell*'s figure seat is born in compass for EVERY chord window of every bar of
    every spun span -- the exact, NON-throwing prediction of the render seat (``_bar_bases`` ->
    ``_voice_octave``), over the real grid, roles and scoring. The draw-time gate (#0163): the
    device_schedule model picks the top-ranked kopfmotiv whose cell passes this, so a cell whose
    down-reach cannot fit the figure voice's narrow compass in some key/degree is never chosen --
    fixing feasibility at the DRAW (L021), not aborting render. Non-spun specs (the head-descent
    intro carries no ``spun_cell``) do not use this seat and are skipped.

    Where the half-bar clock splits a bar (prelude_break_plan.md S5.3 B3) the second window's chord
    must seat too, and the cell must ATTACK at the window's start, where the figure re-seats onto
    the new chord: a cell holding one note across the half would carry the old chord's tone into
    the new one (2 of the 16 4/4 pool cells; `theory.cell_attack`, the rule the panel transforms and the
    relief gate read too). A bar the harmony holds is one window from the barline, so a bar-clock piece
    is gated exactly as before."""
    up, down = cell_reach(cell.intervals)
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        roles: SpanRoles = span_roles(
            spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
        fig_inst: Instrument = scoring.assignments[roles.fig_voice]
        max_offset, seat_low, seat_high = fig_seat_window(fig_inst=fig_inst, up=up, down=down)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            for window in bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid):
                if not voice_base_fits(
                    slot=window.slot, frame_key=spec.from_key,
                    max_offset=max_offset, inst_low=seat_low, inst_high=seat_high,
                ) or not attacks_at(cell=cell, offset=window.win_start - (bar - 1) * bar_length):
                    return False
    return True


def _statement_midis(
    *, cell: GestureCell, anchor_pos: int, key: str,
) -> list[int]:
    """One statement's semitone heights: open on *anchor_pos* and walk the cell's signed diatonic
    intervals LITERALLY -- `spun_cell._cell_positions`, read through the key's scale.

    Built from the scale's within-octave OFFSETS so it is monotone in the diatonic position.
    `harmony_scale.diatonic_pos_to_midi` takes offsets too, and feeding it absolute pitch classes
    makes its `pc < root_pc` octave branch fire wrongly -- which corrupts precisely the semitone
    intervals the leap/step classifier below reads. The absolute octave is irrelevant here: only
    the intervals and the pitch classes are.
    """
    key_pc, mode = parse_key(key)
    offsets: tuple[int, ...] = tuple((pc - key_pc) % 12 for pc in scale_pcs(key_pc, mode))
    positions: list[int] = [anchor_pos]
    for k in range(1, len(cell.durations)):
        positions.append(
            positions[-1] + (cell.intervals[k - 1] if k - 1 < len(cell.intervals) else 0))
    # Every term below is SEMITONES -- 12 per whole octave of the diatonic position, the scale's
    # within-octave offset, and the key's own pitch class -- so the sum is a semitone height.
    return [
        12 * (p // 7) + offsets[p % 7] + key_pc  # lawcheck: L028 all three terms are semitones
        for p in positions
    ]


def _anchor_states_its_chord(
    *, cell: GestureCell, anchor_pos: int, key: str, chord_pcs: frozenset[int],
) -> bool:
    """True iff every note this statement reaches AND leaves by LEAP is a chord tone (#0404).

    Bach's rule, measured over the 96 preludes the quality table is mined from: a note approached
    and quitted by a skip is a chord tone **15662/16585 = 0.944**, while one walked into and out of
    by step is free at **15799/23312 = 0.678**. The +0.266 contrast is the load-bearing number and
    it is not circular -- the harmony identifier does not choose which notes a line leaps into.
    Ours, within a statement, is 0.616 pooled over six prelude seeds.

    The classifier is the corpus's own (`tNoteDeco.leap_or_step`, step iff |interval| <= 2
    semitones), shared through `LEAP_OR_STEP_SEMITONES` so this and `tools/probe_skip_chordtone.py` cannot
    drift apart. Only INTERIOR notes are judged: the first and last note of a statement are bounded
    by the neighbouring statement, which is the ROTATION's business and not the cell's -- measured
    separately at 0.848, much nearer Bach, and not what this screens.
    """
    midis: list[int] = _statement_midis(cell=cell, anchor_pos=anchor_pos, key=key)
    for i in range(1, len(midis) - 1):
        if abs(midis[i] - midis[i - 1]) <= LEAP_OR_STEP_SEMITONES:
            continue
        if abs(midis[i + 1] - midis[i]) <= LEAP_OR_STEP_SEMITONES:
            continue
        if midis[i] % 12 not in chord_pcs:  # lawcheck: L028 semitone height to its pitch class
            return False
    return True


def clean_anchors(*, cell: GestureCell, slot: HarmonicSlot) -> list[int]:
    """The chord-tone anchors of *slot* from which *cell* states its chord (#0404).

    A statement only ever opens on a chord tone (`spun_cell.rotation_anchors`), so the candidates
    are the diatonic positions of one octave whose pitch class is in the chord. Which of them the
    rotation actually takes is the rotation's choice; this says which ones are clean.
    """
    key_pc, mode = parse_key(slot.local_key)
    scale: tuple[int, ...] = scale_pcs(key_pc, mode)
    return [
        p for p in range(7)
        if scale[p] in slot.chord_pcs
        and _anchor_states_its_chord(
            cell=cell, anchor_pos=p, key=slot.local_key, chord_pcs=slot.chord_pcs)
    ]


def cell_states_its_chords(
    *,
    cell: GestureCell,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    bar_length: Fraction,
) -> bool:
    """True iff EVERY chord window this cell will be spun over has at least one anchor from which
    the cell states it -- the #0404/#0415 SCREEN (operator ruling 2026-09-22).

    **A screen, never a re-fit.** The cell's notes are not touched: a cell that cannot state some
    chord from any anchor is REJECTED at the draw and another is drawn. Bending a drawn cell onto
    its chord is the 2026-07-13 route the operator set aside and re-refused -- it flattened the
    subject into a chord-tone arpeggio and, spun fast, collided adjacent notes into a stutter.

    **A FEASIBILITY test, deliberately, and this is the load-bearing choice.** The anchor is free:
    `rotation_anchors` picks which chord tone each statement opens on, so one anchor failing does
    not condemn the cell. Demanding that EVERY anchor be clean is stricter than Bach's own 0.944
    and was measured to collapse the pool to a single metre-fitting cell; demanding ONE per chord
    leaves 3 to 5 of the 5 to 9 that already pass the metre and interest gates, on every seed
    measured. The same shape as `cell_seats_spans` above, which asks whether the cell seats on
    every spun bar rather than how well.

    Non-spun specs carry no cell and are skipped, exactly as the seat gate skips them.
    """
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            for window in bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid):
                if not clean_anchors(cell=cell, slot=window.slot):
                    return False
    return True
