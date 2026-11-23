"""Apex supremacy priced where the walk's seat is chosen (register_authority_specs.md S4.1; prelude_voices.md
S10 S1.0 C29).

`RegisterFrame.breaks_apex` is the one statement of the rule -- a corridor voice passes its summit nowhere, a
late singleton only inside its apex span -- and two readers share it: the figuration walk's DPSpan refuses a
seat that breaks it (`admissible`), and `validate_register_plan` reports one that reaches the script. So the
first solve never hands the ladder an apex breach on the walk, and rung 1 (drop EVERY bar's top seat) no longer
moves bars that never broke it. Must-reject (E007): a walk bar whose every seat passes the apex refuses by name
(L030), never a seat outside the row.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot, Note
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame, RegisterScript
from common.testing.dto_builders import a_scoring, a_seat_targets, a_textured, a_variant
from planner.register_frame_draw import draw_frame
from planner.register_script_costs_spans import pedal_nodes
from planner.register_script_solve import solve_register_script
from register.span_frame import seat_target
from tests.formed_scoring import formed
from tests.runner_door_fixture import with_runner_door

_BL = Fraction(1, 2)
_BARS = 8
_WALK = 1                                                    # the figure leads on voice 0: voice 1 walks
_DEG_PC_C = {1: 0, 4: 5, 5: 7}
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(Fraction(1, 8),) * 5)


def _corridor(apex: int, *, shape: str = "flat", span: tuple[int, int] = (1, _BARS)) -> RegisterFrame:
    return RegisterFrame(home={0: HomeBand(70.0, 3), 1: HomeBand(54.0, 3)}, shape={0: "flat", 1: shape},
                         opening={0: 0, 1: 0}, apex=ApexSpan(span[0], span[1], {0: 90, 1: apex}),
                         gather=GatherSpec(2, {0: 60, 1: 48}), home_shift=None)


@pytest.mark.parametrize("shape, bar, hi, breaks", [
    ("flat", 3, 60, False),
    ("flat", 3, 61, True),
    ("early_corridor", 8, 61, True),
    ("late_singleton", 6, 61, False),
    ("late_singleton", 5, 61, False),
    ("late_singleton", 4, 61, True),
    ("late_singleton", 4, 60, False),
], ids=["corridor at the apex", "corridor above it", "any corridor shape", "singleton inside its span",
        "singleton at its span's edge", "singleton outside its span", "singleton outside, at the apex"])
def check_breaks_apex_is_the_s4_1_rule(shape: str, bar: int, hi: int, breaks: bool) -> None:
    assert _corridor(60, shape=shape, span=(5, 6)).breaks_apex(voice=_WALK, bar=bar, hi=hi) is breaks


def _grid() -> HarmonicGrid:
    prog = (1, 4, 5, 1)
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=(b - 1) * _BL, end=b * _BL, local_key="C", function="T", numeral="I",
                     root_pc=_DEG_PC_C[prog[(b - 1) % 4]], chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(1, _BARS + 1)))


def _solve(frame: RegisterFrame) -> RegisterScript:
    # The figure's register trajectory, flat at the runner's (v0's) seat target, and fill 1's door planning the runner
    # there: the plan seats the walk against the door's planned root (`runner_roots`, figure_memory.md S3.4).
    planned = a_variant(register_targets=(seat_target(seats=a_seat_targets(), part=0, above_runner=False),) * _BARS)
    figs = with_runner_door(figurations=[a_textured(spec=FigurationSpec(
        start_bar=start, bars=4, from_key="C", progression=(1, 4, 5, 1), spun_cell=_CELL, gait_variant=planned),
        scoring=a_scoring()) for start in (1, 5)], grid=_grid(), bar_length=_BL, scoring=a_scoring())
    return solve_register_script(frame=frame, events=(), figurations=figs, entries=[], episodes=[], grid=_grid(),
                                 scoring=a_scoring(), total_bars=_BARS, bar_length=_BL)


def _walk_his(script: RegisterScript) -> list[int]:
    return [w.hi for w in script.bars[_WALK]]


def _open_frame() -> RegisterFrame:
    """A drawn frame, the walk a corridor with its apex out of reach: the walk seats where the DP alone puts it. The
    frame is drawn by part (K7), so the draw reads `a_scoring` on its shipped formation, instruments untouched."""
    drawn = draw_frame(scoring=formed(a_scoring(), formation="keyboard_2"), slice_name="preludes", total_bars=_BARS,
                       seed=3)
    return replace(drawn, shape={**drawn.shape, _WALK: "flat"},
                   apex=replace(drawn.apex, midi_by_voice={**drawn.apex.midi_by_voice, _WALK: 127}))


def check_the_walk_seats_under_an_apex_that_cuts_its_unconstrained_seat() -> None:
    """The apex one semitone under the walk's highest unconstrained window: every bar now sounds at or under it,
    and a bar the cut never touched keeps its seat -- rung 1 would have dropped the top seat of EVERY bar."""
    frame = _open_frame()
    free = _walk_his(_solve(frame))
    apex = max(free) - 1
    cut = _walk_his(_solve(replace(frame, apex=replace(frame.apex, midi_by_voice={
        **frame.apex.midi_by_voice, _WALK: apex}))))
    assert max(cut) <= apex, (free, cut, apex)
    assert cut != free
    assert any(c == f for c, f in zip(cut, free) if f <= apex), (free, cut, apex)


def check_a_late_singleton_walk_may_pass_its_apex_inside_the_span() -> None:
    frame = _open_frame()
    free = _solve(frame)
    singleton = replace(frame, shape={**frame.shape, _WALK: "late_singleton"},
                        apex=ApexSpan(1, _BARS, {**frame.apex.midi_by_voice, _WALK: max(_walk_his(free)) - 1}))
    assert _solve(singleton).bars[_WALK] == free.bars[_WALK]


def check_a_walk_bar_with_no_seat_under_the_apex_is_refused() -> None:
    """Must-reject: an apex under every seat -- the DP names the row, never seats outside it (L030)."""
    with pytest.raises(AssertionError, match=r"L030.*apex_supremacy v1 bar 1"):
        _solve(_corridor(20))


def check_pedal_holder_uses_sounded_pitches_for_apex_admission() -> None:
    spec = a_textured(spec=FigurationSpec(
        start_bar=1, bars=2, from_key="A", progression=(1, 4), figure_family=FIGURE_FAMILY_PEDAL,
        pedal_notes=(Note(pitch=69, onset=0, duration=_BL, voice=_WALK, degree=1),
                     Note(pitch=66, onset=_BL, duration=_BL, voice=_WALK, degree=6))),
        scoring=a_scoring())
    first, second = pedal_nodes(spec=spec, frame=_corridor(68), bar_length=_BL)
    assert first.candidates == {_WALK: (69,)}
    assert first.window == {_WALK: {69: (69, 69)}}
    assert first.admissible is not None
    assert first.admissible({_WALK: 69}) == ("apex_supremacy v1 bar 1",)
    assert second.window == {_WALK: {66: (66, 66)}}
    assert second.admissible is not None
    assert second.admissible({_WALK: 66}) == ()
