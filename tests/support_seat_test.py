"""The shared spun seat, `register.support_seat` (prelude_voices.md S10, S1.0 C10: moved out of
`realizer.spun_seat` so the planner reads the render's own rule, never a restatement).

`support_octave` picks the support's octave AGAINST the figure's seat (#0264): the nearest clearing
seat, a bass-led support at or below its target, and the widest gap -- logged -- where the compass
admits none. `pair_seats` is the whole pair: the render's seat (`spun_gesture._seat`) returns exactly
its seats. Falsifiers (E007): a develop span with no trajectory, and a support compass that holds no
chord root, are refused by name; a zero walk seat is refused in register_carrier_thread_test.
"""
import logging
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


def check_where_nothing_clears_the_widest_gap_is_taken_and_said(caplog: pytest.LogCaptureFixture) -> None:
    """Seats 60 and 72 under a bass-led figure root of 66: gaps -6 and 6, neither a minor sixth. The widest,
    72, is taken although 60 is the target -- and the relaxation is logged, never silent."""
    seats = octave_seats(1, "C", 0, 53, 77)
    assert [m for _o, m in seats] == [60, 72]
    with caplog.at_level(logging.DEBUG, logger="register.support_seat"):
        assert _pick(seats, target=60, fig_root=66, fig_is_upper=False) == 72
    assert "taking the widest gap available, 6" in caplog.text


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
    tonic and a dominant window, scripted and legacy."""
    scoring = a_scoring()
    dominant = a_slot(function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
    for spec in (_spec(register_targets=(72,), walk_targets=(48,)), _spec(register_targets=(48,), lead_role="bass")):
        roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
        up, down = cell_reach(CELL.intervals)
        frame = _SpanFrame(spec=spec, cell=CELL, roles=roles, pos_midi=_MIDI, up=up, down=down,
                           fig_inst=scoring.assignments[roles.fig_voice], sup_inst=scoring.assignments[roles.walk_voice],
                           metre=(4, 4), opens_on_root=True, second_voice=_strong_beat_support)
        for slot in (a_slot(), dominant):
            assert _seat(frame=frame, bar=1, slot=slot, w=0) == _seats(spec, slot=slot)


def check_the_scripted_support_reads_its_walk_seat_and_the_legacy_one_its_lifted_target() -> None:
    """Scripted: the walk seat 60 under a figure planned at 72 -- the legacy target (52) would seat 48, so
    this separates the two. Legacy, bass-led: the RH support targets 64 + the 12 lift = 76 and sits at or
    below it, on 72, over a figure planned at 48."""
    assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(72,)))) == (72, 48), "fixture: legacy seats 48"
    assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(72,), walk_targets=(60,)))) == (72, 60)
    assert tuple(_MIDI(p) for p in _seats(_spec(register_targets=(48,), lead_role="bass"))) == (48, 72)


def check_a_develop_span_without_a_trajectory_is_refused() -> None:
    spec = replace(a_figuration_spec(start_bar=1, bars=1), spun_cell=CELL, figure_family="spun_gesture",
                   spun_develop="descend")
    with pytest.raises(AssertionError, match="carries no register trajectory"):
        _seats(spec)


def check_a_support_compass_holding_no_root_is_refused() -> None:
    """A support compass of [61, 70] holds no C at all."""
    with pytest.raises(AssertionError, match="no octave seats the support's root"):
        _seats(_spec(register_targets=(72,)), sup_inst=a_instrument(name="lh", sounding_low=61, sounding_high=70))


def check_pair_seats_is_pair_seats_at_aimed_at_the_support_target() -> None:
    """S1.0 C12's split: `pair_seats` aims the support at `support_target` (the stamped walk seat, else the
    legacy target); `pair_seats_at` takes the aim from its caller and moves ONLY the support with it."""
    scoring = a_scoring()
    for spec in (_spec(register_targets=(72,), walk_targets=(60,)), _spec(register_targets=(72,))):
        roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=scoring))
        up, down = cell_reach(CELL.intervals)
        common = dict(slot=a_slot(), spec=spec, bar=1, w=0, roles=roles, frame_key="C", up=up, down=down,
                      fig_inst=scoring.assignments[roles.fig_voice], sup_inst=scoring.assignments[roles.walk_voice])
        at = {k: v for k, v in common.items() if k != "w"}
        assert pair_seats(**common) == pair_seats_at(**at, sup_target=support_target(spec=spec, roles=roles, bar=1, w=0))
        aimed = pair_seats_at(**at, sup_target=40)
        assert aimed[0] == pair_seats(**common)[0] and _MIDI(aimed[1]) == 36, "only the support follows the aim"
