"""The shared spun seat, `register.support_seat` (prelude_voices.md S10, S1.0 C10: moved out of
`realizer.spun_seat` so the planner reads the render's own rule, never a restatement).

`support_octave` picks the support's octave AGAINST the figure's seat (#0264): the nearest clearing
seat, and a bass-led support at or below its target; where the compass admits none it refuses (S1.3 deleted
the widest-gap relaxation: the plan refuses that window). `pair_seats` is the whole pair: the render's seat
(`spun_gesture._seat`) returns exactly its seats, the support SEATED on its window's lane on either lead
(there is no plan-less target since S1.1a). Falsifiers (E007): a compass with no clearing seat, a lane that is
not a root seat, a lane that does not clear the figure, a develop span with no trajectory, a support compass
that holds no chord root, and a spun span with no gait variant or no lane door (the deleted plan-less path) are
refused by name; a zero walk seat is refused in register_carrier_thread_test.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicSlot, Instrument
from common.domain_lane import WindowLane
from common.testing.dto_builders import a_figuration_spec, a_instrument, a_scoring, a_slot, a_variant
from common import voice_layout
from realizer.spun_gesture import _seat, _SpanFrame, _strong_beat_support
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi, octave_seats
from register.span_frame import span_roles
from register.support_seat import pair_seats, pair_seats_at, support_octave, support_target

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


# ---- pair_seats ----------------------------------------------------------------------------------------------

def _spec(*, register_targets: tuple[int, ...], walk_targets: tuple[int, ...] = (),
          lead_role: str = "soprano") -> FigurationSpec:
    """One spun bar; *walk_targets* are stamped as first-window lanes of its walk voice (the plan's walk seats)."""
    spec = replace(a_figuration_spec(start_bar=1, bars=1, lead_role=lead_role,
                                     gait_variant=a_variant(register_targets=register_targets)),
                   spun_cell=CELL, figure_family="spun_gesture")
    walk = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=a_scoring())).walk_voice
    lanes = {walk: {(bar, 0): WindowLane(target=t, lo=0, hi=127, derived=False)
                    for bar, t in enumerate(walk_targets, start=1)}} if walk_targets else None
    return replace(spec, gait_variant=replace(spec.gait_variant, lanes=lanes))


def _seats(spec: FigurationSpec, *, slot: HarmonicSlot | None = None,
           sup_inst: Instrument | None = None) -> tuple[int, int]:
    scoring = a_scoring()
    roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
    up, down = cell_reach(CELL.intervals)
    return pair_seats(slot=slot if slot is not None else a_slot(), spec=spec, bar=1, w=0, roles=roles, frame_key="C",
                      fig_inst=scoring.assignments[roles.fig_voice],
                      sup_inst=sup_inst if sup_inst is not None else scoring.assignments[roles.walk_voice],
                      up=up, down=down)


def check_the_render_seat_is_the_shared_function() -> None:
    """`spun_gesture._seat`, the seat every spun chord window takes, returns `pair_seats`' seats -- on a
    tonic and a dominant window, soprano-led and bass-led."""
    scoring = a_scoring()
    dominant = a_slot(function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
    for slot, register_target, lane, lead_role in ((a_slot(), 72, 48, "soprano"), (dominant, 72, 55, "soprano"),
                                                    (a_slot(), 48, 72, "bass"), (dominant, 48, 67, "bass")):
        spec = _spec(register_targets=(register_target,), walk_targets=(lane,), lead_role=lead_role)
        roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
        up, down = cell_reach(CELL.intervals)
        frame = _SpanFrame(spec=spec, cell=CELL, roles=roles, pos_midi=_MIDI, up=up, down=down,
                           fig_inst=scoring.assignments[roles.fig_voice], sup_inst=scoring.assignments[roles.walk_voice],
                           metre=(4, 4), opens_on_root=True, second_voice=_strong_beat_support)
        assert _seat(frame=frame, bar=1, slot=slot, w=0) == _seats(spec, slot=slot)
        assert _MIDI(_seats(spec, slot=slot)[1]) == lane, "the support seats on the lane (S1.3)"


def check_the_support_reads_its_walk_seat_on_either_lead() -> None:
    """Soprano-led: under a figure planned at 72 the walk seats 60 and 48 each seat the support there -- the
    lane decides the octave. Bass-led: the RH support seats on its lane, 72 or 84, over a figure planned at 48."""
    assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(72,), walk_targets=(60,)))) == (72, 60)
    assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(72,), walk_targets=(48,)))) == (72, 48)
    for lane in (72, 84):
        assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(48,), walk_targets=(lane,),
                                                    lead_role="bass"))) == (48, lane)


@pytest.mark.parametrize("register_target, lane, lead_role", [
    (72, 72, "soprano"), (72, 54, "soprano"), (48, 76, "bass"), (48, 48, "bass"),
], ids=["in the figure's octave", "not a root seat", "not a root seat, bass-led", "in the figure's octave, bass-led"])
def check_a_lane_the_support_cannot_seat_on_is_refused(register_target: int, lane: int, lead_role: str) -> None:
    """Must-reject (S1.3): the render seats on the plan's lane, so a lane that is no root seat, or one that does
    not clear the figure, is a plan the walk DP did not prove -- refused by name, never re-seated."""
    with pytest.raises(AssertionError, match=rf"the plan's lane {lane} is not the support seat the render picks"):
        _seats(_spec(register_targets=(register_target,), walk_targets=(lane,), lead_role=lead_role))


@pytest.mark.parametrize("lead_role", ["soprano", "bass"])
def check_a_spun_span_with_no_gait_variant_is_refused(lead_role: str) -> None:
    """Must-reject (S1.1a): the plan-less target is deleted, so a spun span reaching the seat with no gait
    variant names the fix -- the genre's register slice and the lane stamp -- whatever its lead."""
    spec = replace(a_figuration_spec(start_bar=1, bars=1, lead_role=lead_role), spun_cell=CELL,
                   figure_family="spun_gesture")
    roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=a_scoring()))
    with pytest.raises(AssertionError, match=r"no gait variant.*declares `register_slice:`.*stamps the lanes"):
        support_target(spec=spec, roles=roles, bar=1, w=0)


@pytest.mark.parametrize("lead_role", ["soprano", "bass"])
def check_a_spun_span_with_no_lane_door_is_refused(lead_role: str) -> None:
    """Must-reject (S1.1a): a gait variant whose door was never stamped (`lanes` None) is the deleted plan-less
    path -- refused, never aimed at the role target plus the bass-led lift."""
    spec = _spec(register_targets=(72,), lead_role=lead_role)
    assert spec.gait_variant is not None and spec.gait_variant.lanes is None, "fixture: an unstamped door"
    with pytest.raises(AssertionError, match=r"no lane door \(lanes None\).*declares `register_slice:`"):
        _seats(spec)


def check_a_develop_span_without_a_trajectory_is_refused() -> None:
    spec = replace(_spec(register_targets=(), walk_targets=(48,)), spun_develop="descend")
    with pytest.raises(AssertionError, match="carries no register trajectory"):
        _seats(spec)


def check_a_support_compass_holding_no_root_is_refused() -> None:
    """A support compass of [61, 70] holds no C at all."""
    with pytest.raises(AssertionError, match="no octave seats the support's root"):
        _seats(_spec(register_targets=(72,), walk_targets=(48,)),
               sup_inst=a_instrument(name="lh", sounding_low=61, sounding_high=70))


def check_pair_seats_is_pair_seats_at_aimed_at_the_support_target() -> None:
    """S1.0 C12's split: `pair_seats` aims the support at `support_target` (the stamped walk seat);
    `pair_seats_at` takes the aim from its caller and moves ONLY the support with it."""
    scoring = a_scoring()
    for spec in (_spec(register_targets=(72,), walk_targets=(60,)), _spec(register_targets=(72,), walk_targets=(48,))):
        roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
        up, down = cell_reach(CELL.intervals)
        common = dict(slot=a_slot(), spec=spec, bar=1, w=0, roles=roles, frame_key="C", up=up, down=down,
                      fig_inst=scoring.assignments[roles.fig_voice], sup_inst=scoring.assignments[roles.walk_voice])
        at = {k: v for k, v in common.items() if k != "w"}
        assert pair_seats(**common) == pair_seats_at(**at, sup_target=support_target(spec=spec, roles=roles, bar=1, w=0))
        aimed = pair_seats_at(**at, sup_target=40)
        assert aimed[0] == pair_seats(**common)[0] and _MIDI(aimed[1]) == 36, "only the support follows the aim"
