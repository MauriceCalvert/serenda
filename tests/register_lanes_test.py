"""The lane door (prelude_voices.md S4.5, S10 C14): the register plan's seat per voice and chord window,
stamped on `GaitVariant.lanes` and read by the spun seat and the moving peer.

It must change no note: the first window's lane is exactly the script's first window (the DP seat and its
bounds, what `walk_targets`/`walk_window` carried), a split bar's later lane is the derived seat inside the
first window's bounds (the bounds the peer already read), and the seat's pick is IDEMPOTENT on a derived
seat in every branch of `support_octave` -- so aiming the support at its own later-window seat returns that
seat. Must-rejects (E007): a rendered window the plan left without a lane; a lane whose bounds invert; a
spec with no lane door (`lanes` None) -- the plan-less legacy target is deleted at S1.1a, so it is refused,
never seated; a moving peer with no lane for the chord window it renders, and a dialogue span whose door
is None or holds no lane for its walk voice.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_lane import WindowLane
from common.domain_register import RegisterScript
from common.domain_plan import GaitVariant
from common.testing.dto_builders import a_scoring, a_seat_targets, a_textured, a_variant
from common.voice_layout import from_scoring
from planner.register_events import classify_events
from planner.register_frame_draw import draw_frame
from planner.register_lanes import plan_lanes, stamp_lanes
from planner.register_script_solve import solve_register_script
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi, octave_seats
from register.span_frame import seat_target, span_roles
from register.support_seat import pair_seats, support_octave, support_target
from realizer import spun_dialogue as dialogue
from realizer.spun_request import SecondVoiceRequest

_BL = Fraction(1)
_TOTAL = 4
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(Fraction(1, 8),) * 5)
RH_C = octave_seats(1, "C", 0, 53, 89)     # C roots 60, 72, 84
LH_C = octave_seats(1, "C", 0, 29, 65)     # C roots 36, 48, 60


def _planned(lead_part: int) -> GaitVariant:
    """The figure register trajectory of a span led by *lead_part*, stamped flat at its runner's seat target over
    the whole piece: the octave the planner hands the seat (K4: a span with none is refused at `figure_seat`)."""
    return a_variant(register_targets=(seat_target(seats=a_seat_targets(), part=lead_part, runner=lead_part),) * _TOTAL)


def _grid() -> HarmonicGrid:
    """C | F then G at the half (the one split bar) | G | C."""
    def slot(start: Fraction, end: Fraction, root: int, pcs: set[int]) -> HarmonicSlot:
        return HarmonicSlot(start=start, end=end, local_key="C", function="T", numeral="I", root_pc=root,
                            chord_pcs=frozenset(pcs), raised_natural_pcs=frozenset(), is_dominant_prep=False)
    half = _BL / 2
    return HarmonicGrid(slots=(slot(Fraction(0), _BL, 0, {0, 4, 7}), slot(_BL, _BL + half, 5, {5, 9, 0}),
                               slot(_BL + half, 2 * _BL, 7, {7, 11, 2}), slot(2 * _BL, 3 * _BL, 7, {7, 11, 2}),
                               slot(3 * _BL, 4 * _BL, 0, {0, 4, 7})))


def _solved(*, lead_part: int) -> tuple[list[FigurationSpec], RegisterScript]:
    scoring = a_scoring()
    # S1.4 B3: the walk is the texture's principal.
    figs = [a_textured(spec=FigurationSpec(start_bar=1, bars=_TOTAL, from_key="C", lead_voice=0,
                                           progression=(1, 4, 5, 1), spun_cell=_CELL,
                                           gait_variant=_planned(lead_part), lead_part=lead_part), scoring=scoring)]
    frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=_TOTAL, seed=3)
    events = classify_events(figurations=figs, entries=[], episodes=[], grid=_grid(), scoring=scoring,
                             total_bars=_TOTAL, bar_length=_BL)
    return figs, solve_register_script(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                                       grid=_grid(), scoring=scoring, total_bars=_TOTAL, bar_length=_BL)


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_the_lanes_are_the_script_on_a_split_bar(lead_part: int) -> None:
    """Every spun bar's first window is its lane, exactly; the split bar's later window is its derived lane,
    bounded by the first. Nothing else is laned."""
    figs, script = _solved(lead_part=lead_part)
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
], ids=["nearest", "at-or-below"])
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


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_later_window_seats_its_derived_lane(lead_part: int) -> None:
    """Stamped as production stamps them, the render's seat at the split bar's later window IS the derived
    seat -- the identity C14 rests on."""
    figs, script = _solved(lead_part=lead_part)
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


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_spec_with_no_lanes_is_refused_not_seated_on_the_legacy_target(lead_part: int) -> None:
    """S1.1a deleted the plan-less branch (prelude_arch's until then): an unstamped door names the fix, at
    every window, where it used to aim at the role target plus the bass-led lift. Falsifiable: the old branch
    returns the walk's role target (+12 bass-led) here instead of refusing."""
    spec = FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,), spun_cell=_CELL,
                          gait_variant=a_variant(), lead_part=lead_part)
    roles = span_roles(spec=spec, layout=from_scoring(scoring=a_scoring()))
    for w in (0, 1):
        with pytest.raises(AssertionError, match=f"bar 1 window {w}: .* no lane door .*`register_slice:`"):
            support_target(spec=spec, roles=roles, bar=1, w=w)


def check_an_inverted_lane_is_refused() -> None:
    with pytest.raises(AssertionError, match="lane window inverted"):
        WindowLane(target=48, lo=55, hi=43, derived=False)


def check_a_stamped_empty_door_is_the_scripted_path_and_refuses() -> None:
    """A stamped door with no lane for the walk voice refuses the window (HEAD's all-zero walk_targets rule): an
    empty door is the plan declining the seat, never a fallback, as a None door is refused too (S1.1a)."""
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
    peer(_bar_two_request(window_index=window_index))
    assert seen == [expected]


def _bar_two_request(*, window_index: int) -> SecondVoiceRequest:
    """Bar 2's request (`bar_span` index 1) for chord window *window_index*, with an empty figure."""
    return SecondVoiceRequest(fig_notes=[], base_pos=24, fig_is_upper=True, bar_start=Fraction(1),
                              bar_end=Fraction(2), bar_span=(Fraction(1), Fraction(2)), window_index=window_index,
                              metre=(4, 4), inst_low=29, inst_high=89, prev_pos=None, pos_midi=key_pos_midi("C"),
                              raised_pcs=frozenset(), quality_pcs=frozenset(), chord_pcs=frozenset(), root_pin=None,
                              prev_fig=(), prev_sup=())


@pytest.mark.parametrize("lanes", [{(2, 0): WindowLane(target=48, lo=43, hi=55, derived=False)},
                                   {(1, 1): WindowLane(target=48, lo=43, hi=55, derived=False)}, {}],
                         ids=["another window of the bar", "another bar", "no lane at all"])
def check_a_moving_peer_with_no_lane_for_its_window_is_refused(lanes: dict[tuple[int, int], WindowLane]) -> None:
    """Must-reject (S1.1a): the window is required, so a peer asked for bar 2's window 1 with no lane at
    (2, 1) names the fix. Falsifiable: the deleted window-None path rendered it unranked instead."""
    peer = dialogue._make_moving_peer(patterns=((0,), (0,)), rates=(0.5,) * 16, lanes=lanes)
    with pytest.raises(AssertionError, match=r"bar 2 window 1: the moving peer .* has no lane .*the lane stamp"):
        peer(_bar_two_request(window_index=1))


def _dialogue_spec(*, lanes: dict[int, dict[tuple[int, int], WindowLane]] | None) -> FigurationSpec:
    """A soprano-led dialogue bar seated as the texture planner stamps it: `_walk_lanes` reads its walk off the
    planned texture (`span_frame.texture_roles`), the principal v1."""
    return a_textured(spec=FigurationSpec(start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,),
                                          spun_cell=_CELL, gait_variant=replace(a_variant(), lanes=lanes)),
                      scoring=a_scoring())


def check_a_dialogue_span_reads_its_walk_voices_lanes() -> None:
    """The peer IS the walk voice, the texture's principal: `_walk_lanes` hands it that voice's lanes, never the
    figure's."""
    walk = _dialogue_spec(lanes=None).texture.principal
    assert walk == 1
    mine = {(1, 0): WindowLane(target=48, lo=43, hi=55, derived=False)}
    other = {(1, 0): WindowLane(target=72, lo=67, hi=79, derived=False)}
    spec = _dialogue_spec(lanes={walk: mine, 1 - walk: other})
    assert dialogue._walk_lanes(spec=spec, scoring=a_scoring()) == mine


@pytest.mark.parametrize("door, message", [
    (None, r"no lane door \(lanes None\).*declares `register_slice:`"),
    ({}, r"holds voices \[\] but not its walk voice"),
], ids=["an unstamped door", "a door without the walk voice"])
def check_a_dialogue_span_without_its_walk_lanes_is_refused(door: dict | None, message: str) -> None:
    """Must-reject (S1.1a): `_NO_LANES` is gone, so a dialogue span whose door is None, or holds no lanes for
    its walk voice, is refused before its peer is built."""
    with pytest.raises(AssertionError, match=message):
        dialogue._walk_lanes(spec=_dialogue_spec(lanes=door), scoring=a_scoring())


def check_a_dialogue_span_with_no_gait_variant_is_refused() -> None:
    spec = replace(_dialogue_spec(lanes=None), gait_variant=None)
    with pytest.raises(AssertionError, match=r"no gait variant.*stamps the lanes"):
        dialogue._walk_lanes(spec=spec, scoring=a_scoring())

