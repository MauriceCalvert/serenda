"""The co-selection ladder (register_authority_specs.md S4.4b): it re-solves from a mutated DP
input (never edits in place), a rung resolves an apex overshoot the frame draw induced, and a
committed-subject (imitative) path that exhausts the rungs refuses with a named L030, while a
figuration path returns a best-effort placement.
"""
from fractions import Fraction

import pytest

from common.domain import FigurationSpec, GestureCell, HarmonicGrid
from common.testing.dto_builders import a_scoring
from planner.register_frame_draw import draw_frame
from planner.register_events import classify_events
from planner.register_ladder import apply_ladder
from planner.register_ledger_build import reach_bounds
from planner.register_frame_load import load_register_frame
from planner.register_script_solve import solve_register_script
from planner.plan_invariants_register import validate_register_plan

_BL = Fraction(1, 2)
_Q = Fraction(1, 8)
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(_Q,) * 5)     # a taller cell -> apex risk


def _fig(start_bar, develop=None):
    return FigurationSpec(start_bar=start_bar, bars=4, from_key="C", lead_voice=0,
                          progression=(1, 4, 5, 1), spun_cell=_CELL, spun_develop=develop)


def _setup(seed, total_bars):
    scoring = a_scoring()
    figs = [_fig(1), _fig(5, develop="descend")]
    frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=total_bars, seed=seed)
    events = classify_events(figurations=figs, entries=[], episodes=[], grid=HarmonicGrid(slots=()),
                             scoring=scoring, total_bars=total_bars, bar_length=_BL)
    m4 = reach_bounds(artefact=load_register_frame(slice_name="preludes"), scoring=scoring)
    return scoring, figs, frame, events, m4


def check_ladder_returns_a_fresh_resolve_not_an_in_place_patch() -> None:
    scoring, figs, frame, events, m4 = _setup(seed=3, total_bars=8)
    original = solve_register_script(frame=frame, events=events, figurations=figs, entries=[],
                                     episodes=[], grid=HarmonicGrid(slots=()), scoring=scoring,
                                     total_bars=8, bar_length=_BL)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=HarmonicGrid(slots=()), scoring=scoring, total_bars=8,
                            bar_length=_BL, m4_bounds=m4, violations=("forced",))
    # a valid script from the mutated (rung-trimmed) input -- every window is a legal seat,
    # and it is a fresh RegisterScript object (not the original patched)
    assert laddered is not original
    assert all(w is None or w.lo <= w.target <= w.hi
               for windows in laddered.bars.values() for w in windows)


def check_ladder_resolves_an_apex_overshoot() -> None:
    # a tall cell in a short piece pushes the fig window over the drawn apex on some seeds; the
    # ladder's rung-1 pull-down clears it (the frame-derivable apex_supremacy class).
    scoring, figs, frame, events, m4 = _setup(seed=3, total_bars=8)
    laddered = apply_ladder(frame=frame, events=events, figurations=figs, entries=[], episodes=[],
                            grid=HarmonicGrid(slots=()), scoring=scoring, total_bars=8,
                            bar_length=_BL, m4_bounds=m4, violations=("forced",))
    from planner.register_ledger_build import build_seam_ledger
    ledger = build_seam_ledger(script=laddered, events=events, frame=frame, scoring=scoring,
                               m4_bounds=m4, bar_length=_BL)
    residual = validate_register_plan(ledger=ledger, script=laddered, frame=frame, scoring=scoring,
                                      bar_length=_BL, report_only=True)
    assert not any("apex_supremacy" in v for v in residual)


def check_committed_path_refuses_with_l030_when_rungs_exhaust() -> None:
    # an imitative (entries) chain with an impossible frame: an apex below the compass floor makes
    # every placement top it, so the rungs exhaust and a committed subject refuses (L030).
    from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
    from tests.register_events_test import _entry
    scoring = a_scoring()
    frame = RegisterFrame(home={v: HomeBand(70.0 if v == 0 else 54.0, 3) for v in (0, 1)},
                          shape={v: "early_corridor" for v in (0, 1)}, opening={v: 0 for v in (0, 1)},
                          apex=ApexSpan(1, 8, {v: 30 for v in (0, 1)}),   # apex below every seat
                          gather=GatherSpec(3, {v: 60 for v in (0, 1)}), home_shift=None)
    with pytest.raises(AssertionError, match="L030"):
        apply_ladder(frame=frame, events=(), figurations=[], entries=[_entry()], episodes=[],
                     grid=HarmonicGrid(slots=()), scoring=scoring, total_bars=8, bar_length=_BL,
                     m4_bounds={"continuation": 13, "entry": 24, "sequence_walk": 10,
                                "exchange": 13, "gather": 14}, violations=("forced",))
