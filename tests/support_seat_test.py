"""The shared spun seat, `register.support_seat` (prelude_voices.md S10, S1.0 C10: moved out of
`realizer.spun_seat` so the planner reads the plan's own rule, never a restatement).

`support_octave` picks the support's octave AGAINST the figure's seat (#0264): the nearest clearing
seat, and a bass-led support at or below its target; where the compass admits none it refuses (S1.3 deleted
the widest-gap relaxation: the plan refuses that window). `planned_support_seat` seats the support of a sounding
chord window -- the seat fill 2 takes (`spun_window.window_support_seat`) -- SEATED on its window's lane on either
lead (there is no plan-less target since S1.1a), clear of the runner's PLANNED root on the line-plan door
(`planned_runner_root`, its bar's octave shift included; docs/Tier3_Design/figure_memory.md S3.4), the support the
span's planned texture's principal and its side the texture's (`span_frame.texture_of`, the parts core's K5). Every
fixture span carries fill 1's door at its trajectory seat (`tests.runner_door_fixture`), or a door stated outright.
Falsifiers (E007): a compass with no clearing seat, a lane that is not a root seat, a lane that does not clear the
figure, a develop span with no trajectory (at the runner's seat, `figure_seat`), a support compass that holds no
chord root, and a spun span with no gait variant or no lane door (the deleted plan-less path) are refused by name; a
zero walk seat is refused in register_carrier_thread_test. A lane that clears only a shifted planned root seats
there, the same lane under an unshifted door is refused, and a door-less span or a door without the window is
refused by `planned_runner_root`.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot, Instrument
from common.domain_lane import WindowLane
from common.testing.dto_builders import a_figuration_spec, a_instrument, a_scoring, a_slot, a_textured, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from realizer.spun_window import span_frame, window_support_seat
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi, octave_seats
from register.support_seat import (figure_seat, planned_runner_root, planned_support_seat, planned_support_seat_at,
                                   support_octave, support_target)
from tests.runner_door_fixture import planned_at, with_runner_door

CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)
LH_C = octave_seats(1, "C", 0, 29, 65)     # C roots 36, 48, 60
RH_C = octave_seats(1, "C", 0, 53, 89)     # C roots 60, 72, 84
_MIDI = key_pos_midi("C")


def _pick(seats: tuple[tuple[int, int], ...], *, target: int, fig_root: int, fig_is_upper: bool) -> int:
    """The MIDI of the seat `support_octave` chooses."""
    return dict(seats)[support_octave(seats=seats, target_midi=target, fig_root_midi=fig_root,
                                      fig_is_upper=fig_is_upper, bar=1)]


# ---- support_octave ------------------------------------------------------------------------------------------

def check_a_soprano_led_support_takes_the_nearest_clearing_seat() -> None:
    assert (LH_C[0][1], LH_C[-1][1]) == (36, 60), "fixture: the LH seats C at 36, 48, 60"
    assert _pick(LH_C, target=60, fig_root=72, fig_is_upper=True) == 60
    assert _pick(LH_C, target=54, fig_root=80, fig_is_upper=True) == 48, "a tie keeps the LOWER octave"


def check_a_support_in_the_figures_octave_is_reoctaved() -> None:
    """Target 60 on the figure's own root: 60 is no gap at all, so the nearest clearing seat, 48."""
    assert _pick(LH_C, target=60, fig_root=60, fig_is_upper=True) == 48


def check_a_bass_led_support_sits_at_or_below_its_target() -> None:
    """Target 80: the nearest seat is 84, but a bass-led support sits at or below its target, on 72; with
    nothing at or below (target 50) it takes the nearest clearing seat, 60."""
    assert _pick(RH_C, target=80, fig_root=48, fig_is_upper=False) == 72
    assert _pick(RH_C, target=50, fig_root=48, fig_is_upper=False) == 60


def check_the_clearance_comes_before_at_or_below() -> None:
    """Figure root 66: only 84 clears by 8, so it is taken though it lies above the target 80."""
    assert _pick(RH_C, target=80, fig_root=66, fig_is_upper=False) == 84


def check_where_nothing_clears_the_pick_is_refused() -> None:
    """Must-reject (S1.3): seats 60 and 72 under a bass-led figure root of 66 -- gaps -6 and 6, neither a minor
    sixth. The widest gap used to be taken and logged; the plan now refuses such a window, so the pick names
    it rather than relaxing."""
    seats = octave_seats(1, "C", 0, 53, 77)
    assert [m for _o, m in seats] == [60, 72]
    with pytest.raises(AssertionError, match=r"no support seat \[60, 72\] clears the figure's root 66 by 8"):
        _pick(seats, target=60, fig_root=66, fig_is_upper=False)


# ---- planned_support_seat --------------------------------------------------------------------------------------

def _spec(*, register_targets: tuple[int, ...], walk_targets: tuple[int, ...] = (), lead_part: int = 0,
          slot: HarmonicSlot | None = None) -> FigurationSpec:
    """One spun bar, its texture planned as the texture plan stamps it (the runner *lead_part*, the walk its
    principal), fill 1's door planning the runner at its trajectory seat in *slot*'s chord (the tonic by default;
    `tests.runner_door_fixture`); *walk_targets* are stamped as first-window lanes of its walk voice (the plan's walk
    seats)."""
    bare = a_textured(spec=replace(a_figuration_spec(start_bar=1, bars=1, lead_part=lead_part,
                                                     gait_variant=a_variant(register_targets=register_targets)),
                                   spun_cell=CELL, figure_family="spun_gesture"), scoring=a_scoring())
    (spec,) = with_runner_door(figurations=[bare], grid=HarmonicGrid(slots=(slot if slot is not None else a_slot(),)),
                               bar_length=Fraction(1), scoring=a_scoring())
    walk = spec.texture.principal
    lanes = {walk: {(bar, 0): WindowLane(target=t, lo=0, hi=127, derived=False)
                    for bar, t in enumerate(walk_targets, start=1)}} if walk_targets else None
    return replace(spec, gait_variant=replace(spec.gait_variant, lanes=lanes))


def _seats(spec: FigurationSpec, *, slot: HarmonicSlot | None = None,
           sup_inst: Instrument | None = None) -> tuple[int, int]:
    """The runner's planned root (MIDI, the door's) and the support's seat (a diatonic position) fill 2 seats."""
    inst = sup_inst if sup_inst is not None else a_scoring().assignments[spec.texture.principal]
    sup = planned_support_seat(slot=slot if slot is not None else a_slot(), spec=spec, bar=1, w=0, frame_key="C",
                               sup_inst=inst)
    return planned_runner_root(spec=spec, bar=1, w=0), sup


def check_the_window_seat_is_the_shared_function() -> None:
    """`spun_window.window_support_seat`, the seat every sounding chord window of fill 2 takes, is
    `planned_support_seat` -- on a tonic and a dominant window, soprano-led and bass-led. The frame is fill 2's
    own (`span_frame`), over the two-part keyboard's formation (the same hands as the fixture scoring)."""
    scoring = a_keyboard_scoring()
    dominant = a_slot(function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
    for slot, register_target, lane, lead_part in ((a_slot(), 72, 48, 0), (dominant, 72, 55, 0),
                                                    (a_slot(), 48, 72, 1), (dominant, 48, 67, 1)):
        spec = _spec(register_targets=(register_target,), walk_targets=(lane,), lead_part=lead_part, slot=slot)
        frame = span_frame(spec=spec, scoring=scoring, metre=(4, 4), opens_on_root=True)
        assert window_support_seat(frame=frame, bar=1, slot=slot, w=0) == _seats(spec, slot=slot)[1]
        assert _MIDI(_seats(spec, slot=slot)[1]) == lane, "the support seats on the lane (S1.3)"


def check_the_support_reads_its_walk_seat_on_either_lead() -> None:
    """Soprano-led: under a figure planned at 72 the walk seats 60 and 48 each seat the support there -- the
    lane decides the octave. Bass-led: the RH support seats on its lane, 72 or 84, over a figure planned at 48."""
    assert _view(_spec(register_targets=(72,), walk_targets=(60,))) == (72, 60)
    assert _view(_spec(register_targets=(72,), walk_targets=(48,))) == (72, 48)
    for lane in (72, 84):
        assert _view(_spec(register_targets=(48,), walk_targets=(lane,), lead_part=1)) == (48, lane)


def _view(spec: FigurationSpec) -> tuple[int, int]:
    """(the planned root, the support's MIDI)."""
    root, sup = _seats(spec)
    return root, _MIDI(sup)


@pytest.mark.parametrize("register_target, lane, lead_part", [
    (72, 72, 0), (72, 54, 0), (48, 76, 1), (48, 48, 1),
], ids=["in the figure's octave", "not a root seat", "not a root seat, bass-led", "in the figure's octave, bass-led"])
def check_a_lane_the_support_cannot_seat_on_is_refused(register_target: int, lane: int, lead_part: int) -> None:
    """Must-reject (S1.3): the support seats on the plan's lane, so a lane that is no root seat, or one that does
    not clear the figure, is a plan the walk DP did not prove -- refused by name, never re-seated."""
    with pytest.raises(AssertionError, match=rf"the plan's lane {lane} is not the support seat the seat rule picks"):
        _seats(_spec(register_targets=(register_target,), walk_targets=(lane,), lead_part=lead_part))


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_spun_span_with_no_gait_variant_is_refused(lead_part: int) -> None:
    """Must-reject (S1.1a): the plan-less target is deleted, so a spun span reaching the seat with no gait
    variant names the fix -- the genre's register slice and the lane stamp -- whatever its lead."""
    spec = a_textured(spec=replace(a_figuration_spec(start_bar=1, bars=1, lead_part=lead_part), spun_cell=CELL,
                                   figure_family="spun_gesture"), scoring=a_scoring())
    with pytest.raises(AssertionError, match=r"no gait variant.*declares `register_slice:`.*stamps the lanes"):
        support_target(spec=spec, bar=1, w=0)


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_spun_span_with_no_lane_door_is_refused(lead_part: int) -> None:
    """Must-reject (S1.1a): a gait variant whose door was never stamped (`lanes` None) is the deleted plan-less
    path -- refused, never aimed at the role target plus the bass-led lift."""
    spec = _spec(register_targets=(72,) if lead_part == 0 else (48,), lead_part=lead_part)
    assert spec.gait_variant is not None and spec.gait_variant.lanes is None, "fixture: an unstamped door"
    with pytest.raises(AssertionError, match=r"no lane door \(lanes None\).*declares `register_slice:`"):
        _seats(spec)


def check_a_develop_span_without_a_trajectory_is_refused_at_its_figure_seat() -> None:
    """Must-reject: the develop lift is planned, so the runner's trajectory seat (`figure_seat`, fill 1's) refuses a
    develop span carrying no register trajectory."""
    spec = a_textured(spec=replace(a_figuration_spec(start_bar=1, bars=1, gait_variant=a_variant(register_targets=())),
                                   spun_cell=CELL, figure_family="spun_gesture", spun_develop="descend"),
                      scoring=a_scoring())
    up, down = cell_reach(CELL.intervals)
    with pytest.raises(AssertionError, match="carries no register trajectory"):
        figure_seat(slot=a_slot(), spec=spec, bar=1, frame_key="C", fig_inst=a_scoring().assignments[0], up=up,
                    down=down)


def check_a_support_compass_holding_no_root_is_refused() -> None:
    """A support compass of [61, 70] holds no C at all."""
    with pytest.raises(AssertionError, match="no octave seats the support's root"):
        _seats(_spec(register_targets=(72,), walk_targets=(48,)),
               sup_inst=a_instrument(name="lh", sounding_low=61, sounding_high=70))


# ---- the planned root (figure_memory.md S3.4) ------------------------------------------------------------------

def _door(spec: FigurationSpec, *, seat_midi: int, shift: int, key: tuple[int, int] = (1, 0)) -> FigurationSpec:
    """*spec* carrying a line-plan door whose runner window *key* plans the root *seat_midi* (its bar's *shift*)."""
    return planned_at(spec, windows={key: (Fraction(key[0] - 1), Fraction(key[0]), seat_midi, shift)})


def check_a_shifted_runner_seats_its_support_on_the_lane_that_clears_the_shifted_root() -> None:
    """An upper runner planned at 60 and shifted +1 (its planned root 72): the lane 60 clears 72 by an octave, not
    the unshifted 60 -- so the support seats on it, against the planned root."""
    spec = _door(_spec(register_targets=(60,), walk_targets=(60,)), seat_midi=72, shift=1)
    assert _view(spec) == (72, 60)


def check_the_same_lane_under_an_unshifted_door_is_refused() -> None:
    """Must-reject: the lane 60 under a door holding shift 0 (the root 60) clears nothing -- the lane assert trips."""
    spec = _door(_spec(register_targets=(60,), walk_targets=(60,)), seat_midi=60, shift=0)
    with pytest.raises(AssertionError, match=r"the plan's lane 60 is not the support seat the seat rule picks"):
        _seats(spec)


def check_planned_runner_root_refuses_a_door_less_span_or_a_missing_window() -> None:
    """Must-reject (L031): no door, and a door without the (bar, w) asked, are planner-order defects."""
    spec = _spec(register_targets=(60,), walk_targets=(60,))
    bare = replace(spec, gait_variant=replace(spec.gait_variant, line_plan=None))
    with pytest.raises(AssertionError, match=r"carries no line-plan door"):
        planned_runner_root(spec=bare, bar=1, w=0)
    with pytest.raises(AssertionError, match=r"holds no runner window of v0 here"):
        planned_runner_root(spec=_door(bare, seat_midi=72, shift=1, key=(2, 0)), bar=1, w=0)
    assert planned_runner_root(spec=_door(bare, seat_midi=72, shift=1), bar=1, w=0) == 72


def check_the_seat_is_the_seat_at_aimed_at_the_support_target() -> None:
    """S1.0 C12's split: `planned_support_seat` aims the support at `support_target` (the stamped walk seat);
    `planned_support_seat_at` takes the aim from its caller, and the support follows it."""
    scoring = a_scoring()
    for spec in (_spec(register_targets=(72,), walk_targets=(60,)), _spec(register_targets=(72,), walk_targets=(48,))):
        common = dict(slot=a_slot(), spec=spec, bar=1, w=0, frame_key="C",
                      sup_inst=scoring.assignments[spec.texture.principal])
        assert planned_support_seat(**common) == planned_support_seat_at(
            **common, sup_target=support_target(spec=spec, bar=1, w=0))
        assert _MIDI(planned_support_seat_at(**common, sup_target=40)) == 36, "the support follows the aim"
