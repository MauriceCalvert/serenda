"""Where a spun chord window's two lines SIT: the figure root near its planned register target and
the support root among the octaves that CLEAR it (#0264).

The one seat rule, shared (A007): fill 1 seats every runner window's figure through ``figure_seat`` (plus its bar's
octave shift, on the line-plan door: ``planned_runner_root`` reads it back, docs/Tier3_Design/figure_memory.md
S3.4), fill 2 seats every chord window whose walk SOUNDS through ``planned_support_seat`` against that PLANNED root
(``realizer.spun_window.window_support_seat``; a TACET walk, a D.solo's since S1.4 B1, is not seated), and the
census tools read the SAME functions rather than a restatement of them, as the planner's register script is to
(S1.0 C12). That is why it moved out of
``realizer.spun_seat`` (prelude_voices.md S10, S1.0 C10): a plan-side reader may not import the
realizer. Its non-throwing twin, the draw-time prediction, is
``realizer.spun_seat.cell_seats_spans``; the two share one budget function (``fig_seat_window``),
which is what makes that prediction exact.

The two lines used to be two independent argmins three lines apart -- each individually in
compass and on the correct side, because the ROLE frame guarantees the side (L004) -- and "above"
is satisfied by two semitones as happily as by two octaves. It is not a hypothetical: a
SOPRANO-led ``ascend`` develop span opens the figure's home an octave BELOW its role target
(``DEVELOP_HOME_LIFT``), landing it on 52 -- the support's target exactly -- so both argmins chose
the SAME octave for every bar of the span. The gate is now the compass and the ruled clearance
TOGETHER: ``support_octave`` picks the support's octave against the figure's chosen one, so the
pair is born clear rather than repaired after the fact (D008). Only the SUPPORT yields -- the
figure's octave is the planner's (L025, #0229).

Since S1.3 (prelude_voices.md S10) the clearance is PLAN-hard: the walk DP refuses a seat that does not clear its
runner (A1, ``planner.register_principal_clearance``), so the seat rule's pick is the plan's lane itself and
``planned_support_seat`` asserts it; the pick rule survives for the plan's derivation of a split bar's later window
(``planned_support_seat_at``), and a window whose compass holds no clearing seat is refused, never relaxed.

Determinism (A005): integer arithmetic over the drawn cell, the grid and the scoring.
"""

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, HarmonicSlot, Instrument
from common.domain_line_plan import PlannedWindow
from register.seat_window import fig_seat_window
from register.skeleton import key_pos_midi, octave_seats, root_degree_in_frame, voice_base_pos
from register.span_frame import fig_register_target, texture_of

# The walk voice's HOME -- its principal seat target, the Form's lifted when bass-led (`span_frame.seat_target`,
# data/seat_targets/) -- is the register
# DP's (`planner.register_script_costs`, register_authority_specs.md S13.7). The seat never reads that
# home: it reads the LANE the DP solved from it (`support_target`). The plan-less target that added the
# lift here was deleted at S1.1a (prelude_voices.md S10), when prelude_arch, its last reader, joined
# the register plan.

# The DEVELOP opening lift ("a descend opens an octave HIGH and marches down into the middle",
# operator ear 2026-07-15) used to be added to the register target in the seat. It lives in
# ``planner.figure_register_trajectory.DEVELOP_HOME_LIFT`` (#0229 fix-direction item 3): with
# the planner naming an EXACT octave, a second lift inside the seat would double-count it, and
# "this descend span opens high" is a plan decision, so it is planned (A005).


def support_octave(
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

    Where the compass admits no clearing seat the window is REFUSED (L030). The widest gap was
    taken here, and logged, until S1.3 made the clearance plan-hard: the walk DP's A1 row now refuses
    such a window where its seat is chosen, so reaching here without a clearing seat means the
    seat was not chosen by that plan (census (i) measured no such window on the population)."""
    def gap(seat: tuple[int, int]) -> int:
        return clearance_gap(seat_midi=seat[1], fig_root_midi=fig_root_midi, fig_is_upper=fig_is_upper)
    clear: list[tuple[int, int]] = [
        s for s in seats if gap(s) >= FIGURATION_SUPPORT_CLEARANCE]
    assert clear, (
        f"bar {bar}: no support seat {[m for _o, m in seats]} clears the figure's root {fig_root_midi} by "
        f"{FIGURATION_SUPPORT_CLEARANCE} semitones on its own side ({'soprano' if fig_is_upper else 'bass'}-led). "
        f"The plan refuses such a window at the walk solve (A1, planner.register_principal_clearance, S1.3): a "
        f"seat reaching here unproven was not chosen by it -- seat off the register plan, never relax the gap")
    # A BASS-LED support is the UPPER voice: seat it AT-OR-BELOW its register target rather than
    # at the nearest root, so it sings AROUND its target (rising from below) instead of seated an
    # octave above it and climbing higher still -- the too-high bar-10 peer (D6 / the raised C#6,
    # planner_authority.md S12.7). The lower-voice (soprano-led) support keeps the nearest root:
    # its risk is the opposite (riding UP into the figure), already held by the clearance gap.
    # Fall back to the nearest clearing seat when nothing at-or-below clears (L021: no degrade).
    pool: list[tuple[int, int]] = clear if fig_is_upper else (
        [s for s in clear if s[1] <= target_midi] or clear)
    return min(pool, key=lambda s: (abs(s[1] - target_midi), s[0]))[0]


def clearance_gap(*, seat_midi: int, fig_root_midi: int, fig_is_upper: bool) -> int:
    """Semitones from a support seat to the figure root, on the support's OWN side: positive where the pair is
    ordered (the support below a soprano-led figure, above a bass-led one), negative where they cross. The
    clearance rule compares it with FIGURATION_SUPPORT_CLEARANCE (#0264)."""
    return fig_root_midi - seat_midi if fig_is_upper else seat_midi - fig_root_midi


def support_seats(*, slot: HarmonicSlot, frame_key: str, sup_inst: Instrument, bar: int) -> tuple[tuple[int, int], ...]:
    """The support's COMPLETE seat set for the window's chord: every (octave, root MIDI) the support's compass
    holds -- what `support_octave` chooses among, never a nudge away from a chosen pitch (L025)."""
    root_degree: int = root_degree_in_frame(slot=slot, frame_key=frame_key)
    seats: tuple[tuple[int, int], ...] = octave_seats(
        root_degree, frame_key, 0, sup_inst.sounding_low, sup_inst.sounding_high)
    assert seats, (
        f"bar {bar}: no octave seats the support's root (degree {root_degree} of "
        f"{frame_key!r}) inside [{sup_inst.sounding_low}, {sup_inst.sounding_high}]. The "
        f"support voice's compass cannot hold this chord at all -- fix the instrumentation, "
        f"not the seat."
    )
    return seats


def figure_seat(*, slot: HarmonicSlot, spec: FigurationSpec, bar: int, frame_key: str,
                fig_inst: Instrument, up: int, down: int) -> int:
    """The figure root's seat (a diatonic position in *frame_key*) for the window's chord: the octave nearest the
    planner's per-bar target (`fig_register_target`) whose cell fits the figure's seat window -- EXACT where a
    trajectory is stamped (L025: the planner owns the figure's octave). Fill 1's seat of every runner window
    (`planner.spun_runner_geometry`), which adds its bar's octave shift and writes the PLANNED root on the line-plan
    door (`planned_runner_root`)."""
    assert spec.spun_develop is None or (
        spec.gait_variant is not None and spec.gait_variant.register_targets), (
        f"span at bar {spec.start_bar} sets spun_develop={spec.spun_develop!r} but carries no "
        f"register trajectory. The develop opening lift is planned now "
        f"(planner.figure_register_trajectory.DEVELOP_HOME_LIFT), not added in the seat, so a "
        f"develop span without a trajectory would open at the plain target and march from the "
        f"wrong end. Stamp plan_figure_register on every span in the model's build_spans."
    )
    max_offset, seat_low, seat_high = fig_seat_window(
        fig_inst=fig_inst, up=up, down=down, root_frame=(slot, frame_key))
    return voice_base_pos(
        slot=slot, frame_key=frame_key, target_midi=fig_register_target(spec=spec, bar=bar),
        max_offset=max_offset, inst_low=seat_low, inst_high=seat_high)


def planned_support_seat(
    *, slot: HarmonicSlot, spec: FigurationSpec, bar: int, w: int, frame_key: str, sup_inst: Instrument,
) -> int:
    """The support root's seat (a diatonic position in *frame_key*) for chord window *w* of *bar*: among the octaves
    that CLEAR the window's PLANNED figure root (`planned_runner_root`, its bar's octave shift included;
    docs/Tier3_Design/figure_memory.md S3.4), the one nearest the support's target (#0264). The figure's own seat is
    fill 1's (`figure_seat` plus the bar's shift, on the line-plan door), so only the SUPPORT is seated here: the
    figure's octave is authored and the support's is not.

    The support's target is `support_target`'s: the plan's lane for this chord window (*w*, its index
    in the bar), which every spun span carries since S1.1a -- and since S1.3 the support SEATS on it: the lane
    is a root seat the walk DP chose clear of the figure (A1), on which the pick is idempotent, so a pick
    that differs means the lane is not such a seat and the plan did not prove it (asserted, never re-seated).
    The support is the span's planned texture's principal and its side the texture's (`span_frame.texture_of`)."""
    lane = support_target(spec=spec, bar=bar, w=w)
    sup_base = planned_support_seat_at(slot=slot, spec=spec, bar=bar, w=w, frame_key=frame_key, sup_inst=sup_inst,
                                       sup_target=lane)
    midi = key_pos_midi(frame_key)
    assert midi(sup_base) == lane, (
        f"bar {bar} window {w}: the plan's lane {lane} is not the support seat the seat rule picks ({midi(sup_base)}) "
        f"against the figure's planned root {planned_runner_root(spec=spec, bar=bar, w=w)}. A lane is one of the "
        f"window's root seats clearing the figure by {FIGURATION_SUPPORT_CLEARANCE} on its own side -- the walk DP's "
        f"A1 row proves it (S1.3); fix the plan that stamped this lane, never re-seat the support here")
    return sup_base


def support_target(*, spec: FigurationSpec, bar: int, w: int) -> int:
    """The support/WALK voice's register target in chord window *w* of *bar* (MIDI): the register plan's
    LANE for that window (`GaitVariant.lanes`, S1.0 C14) -- at w=0 the per-bar walk seat of
    register_authority_specs.md S13.7 (home-anchored and continuous, so the support no longer octave-flips
    as the chord root moves -- the owed-ears Bb/15 bass seam), at a split bar's later window the seat
    derived for it (S1.0 C12), on which `support_octave` is idempotent -- so the pick is the one the plan
    derived.

    There is ONE path (prelude_voices.md S10 S1.1a): every SOUNDING walk window of a spun span is seated off
    the plan (a TACET walk, a D.solo's, is not seated at all since S1.4 B1 -- fill 2 plans no window for it --
    and since B3 the plan neither scripts it nor stamps it a lane), so a span carrying no gait variant or no
    lane door, and a door without this window's lane, are refused. The plan-less target -- the role target plus the bass-led lift, read where no lanes were stamped -- was
    prelude_arch's until S1.1a and is deleted; a genre reaching here without lanes declares no
    `register_slice:`, and the fix is the genre file, never a default target here."""
    gv = spec.gait_variant
    assert gv is not None and gv.lanes is not None, (
        f"bar {bar} window {w}: the spun span at bar {spec.start_bar} carries "
        f"{'no gait variant' if gv is None else 'no lane door (lanes None)'}, so its walk voice has no planned "
        f"seat. Every spun span is seated off the register plan (S1.1a): the genre declares `register_slice:` "
        f"so the planner draws its frame, and attach_register_plan stamps the lanes (planner.register_lanes) "
        f"-- never seat on a role target here.")
    walk: int = texture_of(spec=spec).principal
    lane = gv.lanes.get(walk, {}).get((bar, w))
    assert lane is not None, (
        f"bar {bar} window {w}: the register plan gave this spun window's walk voice v{walk} no "
        f"lane (no walk seat). A sounding spun walk window must be covered by the walk DP -- fix "
        f"attach_register_plan / build_dp_spans / register_lanes, never seat at 0 (Chaz S2 review).")
    return lane.target


def planned_support_seat_at(
    *, slot: HarmonicSlot, spec: FigurationSpec, bar: int, w: int, frame_key: str, sup_inst: Instrument,
    sup_target: int,
) -> int:
    """`planned_support_seat` with the support aimed at *sup_target* (MIDI) rather than at `support_target`'s --
    the one seat arithmetic, for a caller that states the target itself: the planner deriving a split
    bar's later-window seat from the bar's own walk seat before any lane is stamped
    (`planner.register_later_windows`, prelude_voices.md S10 C12). The support clears the PLANNED figure root of
    chord window *w* (`planned_runner_root`, its bar's octave shift included; figure_memory.md S3.4)."""
    sup_octave: int = support_octave(
        seats=support_seats(slot=slot, frame_key=frame_key, sup_inst=sup_inst, bar=bar), target_midi=sup_target,
        fig_root_midi=planned_runner_root(spec=spec, bar=bar, w=w),
        fig_is_upper=texture_of(spec=spec).runner_above, bar=bar,
    )
    return sup_octave * 7 + (root_degree_in_frame(slot=slot, frame_key=frame_key) - 1)


def planned_runner_root(*, spec: FigurationSpec, bar: int, w: int) -> int:
    """The PLANNED figure root (MIDI) of chord window *w* of *bar* (figure_memory.md S3.4): `RunnerPlan.seat_midi` of
    the span's runner window on the line-plan door -- the window's trajectory seat plus 12 x its bar's shift. The one
    accessor every reader of the figure seat reads (A.0 R14). A door-less span, or a door without the window, is a
    planner-order defect (fill 1 precedes the register plan), refused (L031)."""
    window = _runner_window(spec=spec, bar=bar, w=w)
    assert window.runner is not None, f"bar {bar} window {w}: the runner window carries no runner plan"
    return window.runner.seat_midi


def planned_runner_notes(*, spec: FigurationSpec, bar: int, w: int) -> tuple[int, ...]:
    """The runner's PLANNED pitches (MIDI) in chord window *w* of *bar*, in onset order, off the same door window
    (KB3.8a.2: the lane a secondary's rows read -- the figure, not its root anchor)."""
    return tuple(note[2] for note in _runner_window(spec=spec, bar=bar, w=w).notes)


def planned_runner_lane(*, spec: FigurationSpec, bar: int, w: int) -> tuple[int, int]:
    """The runner's planned LANE in chord window *w* of *bar*: (its lowest, its highest) planned pitch."""
    notes = planned_runner_notes(spec=spec, bar=bar, w=w)
    return min(notes), max(notes)


def _runner_window(*, spec: FigurationSpec, bar: int, w: int) -> PlannedWindow:
    gv = spec.gait_variant
    assert gv is not None and gv.line_plan is not None, (
        f"bar {bar} window {w}: the spun span at bar {spec.start_bar} carries no line-plan door, so its planned "
        f"figure is unknown -- fill 1 (planner.spun_runner_plan) runs in build_spans before the register plan")
    runner: int = texture_of(spec=spec).runner
    window = gv.line_plan.get(runner, {}).get((bar, w))
    assert window is not None and window.runner is not None, (
        f"bar {bar} window {w}: the line-plan door holds no runner window of v{runner} here -- fill 1's completeness "
        f"names every runner window of every spun span (planner.spun_line_door.assert_filled); fix the plan order")
    return window
