"""The lane door (prelude_voices.md S4.5, S10 C14): the register plan's seat per voice and chord window,
stamped on `GaitVariant.lanes` and read by the spun seat and the moving peer.

It must change no note: the first window's lane is exactly the script's first window (the DP seat and its
bounds, what `walk_targets`/`walk_window` carried), a split bar's later lane is the derived seat inside the
first window's bounds (the bounds the peer already read), and the seat's pick is IDEMPOTENT on a derived
seat in every branch of `support_octave` -- so aiming the support at its own later-window seat returns that
seat. Must-rejects (E007): a rendered window the scripted path left without a lane; a lane whose bounds
invert. A spec with no lanes seats on the legacy target.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_lane import WindowLane
from common.domain_register import RegisterScript
from common.testing.dto_builders import a_scoring, a_variant
from common.voice_layout import from_scoring
from planner.register_events import classify_events
from planner.register_frame_draw import draw_frame
from planner.register_lanes import plan_lanes, stamp_lanes
from planner.register_script_solve import solve_register_script
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi, octave_seats
from register.span_frame import span_roles
from register.support_seat import pair_seats, support_octave, support_target
from realizer import spun_dialogue as dialogue
from realizer.spun_request import SecondVoiceRequest

_BL = Fraction(1)
_TOTAL = 4
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(Fraction(1, 8),) * 5)
RH_C = octave_seats(1, "C", 0, 53, 89)     # C roots 60, 72, 84
LH_C = octave_seats(1, "C", 0, 29, 65)     # C roots 36, 48, 60


def _grid() -> HarmonicGrid:
    """C | F then G at the half (the one split bar) | G | C."""
    def slot(start: Fraction, end: Fraction, root: int, pcs: set[int]) -> HarmonicSlot:
        return HarmonicSlot(start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root,
                            chord_pcs=frozenset(pcs), raised_natural_pcs=frozenset(), is_dominant_prep=False)
    half = _BL / 2
    return HarmonicGrid(slots=(slot(Fraction(0), _BL, 0, {0, 4, 7}), slot(_BL, _BL + half, 5, {5, 9, 0}),
                               slot(_BL + half, 2 * _BL, 7, {7, 11, 2}), slot(2 * _BL, 3 * _BL, 7, {7, 11, 2}),
                               slot(3 * _BL, 4 * _BL, 0, {0, 4, 7})))


def _solved(*, lead_role: str) -> tuple[list[FigurationSpec], RegisterScript]:
    scoring = a_scoring()
    figs = [FigurationSpec(start_bar=1, bars=_TOTAL, from_key="C", lead_voice=0, progression=(1, 4, 5, 1),
                           spun_cell=_CELL, gait_variant=a_variant(), lead_role=lead_role)]
    frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=_TOTAL, seed=3)
    events = classify_events(figurations=figs, entries=[], episodes=[], grid=_grid(), scoring=scoring,
                             total_bars=_TOTAL, bar_length=_BL)
    return figs, solve_register_script(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                                       grid=_grid(), scoring=scoring, total_bars=_TOTAL, bar_length=_BL)


@pytest.mark.parametrize("lead_role", ["soprano", "bass"])
def check_the_lanes_are_the_script_on_a_split_bar(lead_role: str) -> None:
    """Every spun bar's first window is its lane, exactly; the split bar's later window is its derived lane,
    bounded by the first. Nothing else is laned."""
    figs, script = _solved(lead_role=lead_role)
    walk = span_roles(spec=figs[0], layout=from_scoring(scoring=a_scoring())).walk_voice
    lanes = plan_lanes(script=script, figurations=figs, scoring=a_scoring(), total_bars=_TOTAL, bar_length=_BL)
    first = {(bar, 0): WindowLane(target=w.target, lo=w.lo, hi=w.hi, derived=False)
             for bar, w in enumerate(script.bars[walk], start=1)}
    later = script.later[(walk, 2, 1)]
    assert lanes == {walk: {**first, (2, 1): WindowLane(target=later.target, lo=later.lo, hi=later.hi, derived=True)}}
    assert (lanes[walk][(2, 1)].lo, lanes[walk][(2, 1)].hi) == (lanes[walk][(2, 0)].lo, lanes[walk][(2, 0)].hi)


@pytest.mark.parametrize("seats, fig_root, fig_is_upper, branch", [
    (LH_C, 72, True, "nearest clearing (soprano-led)"),
    (RH_C, 48, False, "at or below (bass-led)"),
    (octave_seats(1, "C", 0, 53, 77), 66, False, "widest gap (nothing clears)"),
], ids=["nearest", "at-or-below", "widest"])
def check_the_pick_is_idempotent_on_its_own_seat(seats: tuple[tuple[int, int], ...], fig_root: int,
                                                  fig_is_upper: bool, branch: str) -> None:
    """For EVERY aim, re-aiming at the seat it picked picks that seat again -- so a later window aimed at its
    own derived lane seats exactly what HEAD seated aiming at the bar's walk seat."""
    for aim in range(30, 100):
        picked = dict(seats)[support_octave(seats=seats, target_midi=aim, fig_root_midi=fig_root,
                                            fig_is_upper=fig_is_upper, bar=1)]
        again = dict(seats)[support_octave(seats=seats, target_midi=picked, fig_root_midi=fig_root,
                                           fig_is_upper=fig_is_upper, bar=1)]
        assert again == picked, f"{branch}: aim {aim} picks {picked}, but re-aimed there it picks {again}"


@pytest.mark.parametrize("lead_role", ["soprano", "bass"])
def check_a_later_window_seats_its_derived_lane(lead_role: str) -> None:
    """Stamped as production stamps them, the render's seat at the split bar's later window IS the derived
    seat -- the identity C14 rests on."""
    figs, script = _solved(lead_role=lead_role)
    scoring = a_scoring()
    lanes = plan_lanes(script=script, figurations=figs, scoring=scoring, total_bars=_TOTAL, bar_length=_BL)
    spec = replace(figs[0], gait_variant=stamp_lanes(gv=figs[0].gait_variant, lanes=lanes))
    roles = span_roles(spec=spec, layout=from_scoring(scoring=scoring))
    up, down = cell_reach(_CELL.intervals)
    second = _grid().slots[2]
    _fig, sup = pair_seats(slot=second, spec=spec, bar=2, w=1, roles=roles, frame_key="C", up=up, down=down,
                           fig_inst=scoring.assignments[roles.fig_voice], sup_inst=scoring.assignments[roles.walk_voice])
    assert key_pos_midi("C")(sup) == lanes[roles.walk_voice][(2, 1)].target


def check_a_rendered_window_without_a_lane_is_refused() -> None:
    """On the scripted path (lanes stamped) a window with no lane is the DP's refusal, never a seat at 0."""
    spec = FigurationSpec(start_bar=1, bars=2, from_key="C", lead_voice=0, progression=(1, 1), spun_cell=_CELL,
                          gait_variant=a_variant())
    roles = span_roles(spec=spec, layout=from_scoring(scoring=a_scoring()))
    stamped = replace(spec, gait_variant=stamp_lanes(gv=spec.gait_variant, lanes={roles.walk_voice: {
        (1, 0): WindowLane(target=48, lo=43, hi=55, derived=False)}}))
    assert support_target(spec=stamped, roles=roles, bar=1, w=0) == 48
    for bar, w in ((2, 0), (1, 1)):
        with pytest.raises(AssertionError, match=f"bar {bar} window {w}: .* no lane"):
            support_target(spec=stamped, roles=roles, bar=bar, w=w)


def check_a_spec_with_no_lanes_takes_the_legacy_target() -> None:
    """Off the scripted path (prelude_arch until S1.1a) the support aims at its role target plus the bass-led
    lift, whatever the window."""
    for lead_role, lift in (("soprano", 0), ("bass", 12)):
        spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,), spun_cell=_CELL,
                              gait_variant=a_variant(), lead_role=lead_role)
        roles = span_roles(spec=spec, layout=from_scoring(scoring=a_scoring()))
        assert support_target(spec=spec, roles=roles, bar=1, w=1) == roles.walk_target + lift


def check_an_inverted_lane_is_refused() -> None:
    with pytest.raises(AssertionError, match="lane window inverted"):
        WindowLane(target=48, lo=55, hi=43, derived=False)


def check_a_stamped_empty_door_is_the_scripted_path_and_refuses() -> None:
    """A stamped door with no lane for the walk voice is still the SCRIPTED path (HEAD's all-zero walk_targets):
    the seat refuses the window rather than falling back silently to the legacy target, which only `None` means."""
    spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,), spun_cell=_CELL,
                          gait_variant=a_variant())
    roles = span_roles(spec=spec, layout=from_scoring(scoring=a_scoring()))
    stamped = replace(spec, gait_variant=stamp_lanes(gv=spec.gait_variant, lanes={}))
    with pytest.raises(AssertionError, match="bar 1 window 0: .* no lane"):
        support_target(spec=stamped, roles=roles, bar=1, w=0)


def check_a_stamped_door_is_read_only() -> None:
    lanes = {1: {(1, 0): WindowLane(target=48, lo=43, hi=55, derived=False)}}
    door = stamp_lanes(gv=a_variant(), lanes=lanes).lanes
    assert door == lanes
    with pytest.raises(TypeError):
        door[1][(2, 0)] = WindowLane(target=50, lo=45, hi=57, derived=False)
    lanes[1][(3, 0)] = WindowLane(target=52, lo=47, hi=59, derived=False)
    assert (3, 0) not in door[1], "the stamp copies: a later edit of the planner's dict cannot reach the render"


@pytest.mark.parametrize("window_index, expected", [(1, (40, 60)), (0, (43, 55))])
def check_the_moving_peer_prefers_the_lane_of_its_window(monkeypatch: pytest.MonkeyPatch, window_index: int,
                                                        expected: tuple[int, int]) -> None:
    """The moving peer reads the lane of the bar and chord window it renders: bar 2 is `bar_span` index 1, and
    the request's `window_index` picks between two lanes with different bounds. Falsifiable: an off-by-one
    bar, or a peer that ignores `window_index`, hands spin_bar_peer the other window's bounds."""
    seen: list[object] = []
    monkeypatch.setattr(dialogue, "spin_bar_peer", lambda **kw: (seen.append(kw["window"]), ([], 0))[1])
    lanes = {(2, 0): WindowLane(target=48, lo=43, hi=55, derived=False),
             (2, 1): WindowLane(target=50, lo=40, hi=60, derived=True)}
    peer = dialogue._make_moving_peer(patterns=((0,), (0,)), rates=(0.5,) * 16, lanes=lanes)
    peer(SecondVoiceRequest(fig_notes=[], base_pos=24, fig_is_upper=True, bar_start=Fraction(1),
                            bar_end=Fraction(2), bar_span=(Fraction(1), Fraction(2)), window_index=window_index,
                            metre=(4, 4), inst_low=29, inst_high=89, prev_pos=None, pos_midi=key_pos_midi("C"),
                            raised_pcs=frozenset(), quality_pcs=frozenset(), chord_pcs=frozenset(), root_pin=None,
                            prev_fig=(), prev_sup=()))
    assert seen == [expected]

