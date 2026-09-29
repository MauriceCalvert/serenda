"""The register trace table (register_authority_specs.md S4.6): the planned/realized line
builders, and the tree-mode survival that the device-schedule prelude needs (its tree otherwise
discards flat lines).
"""
import re
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import Note
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterEvent, RegisterScript,
                                    RegisterFrame)
from common.testing.dto_builders import a_grid, a_slot
from planner.register_trace import (realized_register_lines, register_plan_lines,
                                    trace_realized_register)
from tracer_pipeline import PipelineTracer, set_trace_enabled
from tracer_tree import TraceNode

_BL = Fraction(1, 2)
_WHOLE_BAR_GRID = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)),))
_SPLIT_GRID = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1, 4)), a_slot(start=Fraction(1, 4), end=Fraction(1))))


def _frame():
    return RegisterFrame(home={0: HomeBand(70.0, 2), 1: HomeBand(54.0, 3)},
                         shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
                         apex=ApexSpan(1, 2, {0: 80, 1: 66}),
                         gather=GatherSpec(3, {0: 60, 1: 50}), home_shift=None)


def _script():
    return RegisterScript(bars={0: (BarWindow(72, 69, 79), None), 1: (BarWindow(52, 47, 57),
                                                                      BarWindow(52, 47, 57))},
                          events=())


def check_plan_lines_have_a_frame_and_per_bar_rows() -> None:
    lines = register_plan_lines(script=_script(), frame=_frame(), bar_length=_BL,
                                violations=(), regime="script")
    assert lines[0].startswith("R1 Register frame [script]")
    assert sum(1 for line in lines if line.startswith("R2 Register bar ")) == 2
    assert "TACET" in "\n".join(lines)                            # bar 2 voice 0 is a rest


def check_floor_exception_is_stamped_into_the_r1_line_when_present() -> None:
    """S9.1 (#0341): a floor-exempted hull stamps its operator ruling into the trace, so a review
    can see the exemption was in play (the 15 two-part inventions draw under one)."""
    lines = register_plan_lines(script=_script(), frame=_frame(), bar_length=_BL, violations=(),
                                regime="script", floor_exception="operator-ruling-2026-08-27-inventions")
    assert "floor_exception operator-ruling-2026-08-27-inventions" in lines[0]


def check_a_full_population_r1_line_carries_no_floor_exception() -> None:
    """A full-population draw (floor_exception None, the default) leaves the R1 line unchanged --
    the exemption segment is appended only when present, so non-exempt slices stay byte-identical."""
    lines = register_plan_lines(script=_script(), frame=_frame(), bar_length=_BL, violations=(),
                                regime="script")
    assert "floor_exception" not in lines[0]


def check_realized_lines_carry_the_delta() -> None:
    notes = [Note(pitch=74, onset=Fraction(0), duration=_BL, voice=0, degree=1),
             Note(pitch=70, onset=Fraction(0), duration=_BL, voice=0, degree=1)]
    lines = realized_register_lines(script=_script(), notes=notes, bar_length=_BL, grid=_WHOLE_BAR_GRID)
    assert any("R3 Realized bar 1 v0" in line and "delta" in line for line in lines)


def _split_script() -> RegisterScript:
    """Voice 1's bar 1 split at its half (S1.0 C12): w=0 seats 52, the derived later window w=1 seats 60."""
    return RegisterScript(bars={0: (BarWindow(72, 69, 79), None), 1: (BarWindow(52, 47, 57), BarWindow(52, 47, 57))},
                          events=(), later={(1, 1, 1): BarWindow(60, 55, 65)})


def check_a_split_bar_is_read_per_chord_window_against_each_windows_target() -> None:
    """S1.0 C24: voice 1 sounds 50 in the first window and 62 in the second. Pooled against w=0's 52 the bar
    reads median 56, delta +4 -- drift that is only the second chord's seat; per window it is -2 and +2. The
    unsplit voice 0 keeps its one line."""
    notes = [Note(pitch=50, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1),
             Note(pitch=62, onset=Fraction(1, 4), duration=Fraction(1, 4), voice=1, degree=1),
             Note(pitch=74, onset=Fraction(0), duration=_BL, voice=0, degree=1)]
    lines = realized_register_lines(script=_split_script(), notes=notes, bar_length=_BL, grid=_SPLIT_GRID)
    assert lines == ["R3 Realized bar 1 v0: median 74 delta +2",
                     "R3 Realized bar 1 w0 v1: median 50 delta -2",
                     "R3 Realized bar 1 w1 v1: median 62 delta +2"], lines


def check_a_split_bar_sounding_in_one_window_states_that_window_only() -> None:
    notes = [Note(pitch=62, onset=Fraction(1, 4), duration=Fraction(1, 4), voice=1, degree=1)]
    assert realized_register_lines(script=_split_script(), notes=notes, bar_length=_BL, grid=_SPLIT_GRID) == [
        "R3 Realized bar 1 w1 v1: median 62 delta +2"]


def check_an_event_inside_a_split_bar_is_acknowledged_by_each_windows_onset() -> None:
    """The window accessor refuses an event bar read with no onset; the per-window read passes each window's
    own start, so an event mid-bar does not refuse the trace."""
    script = RegisterScript(bars=_split_script().bars, later=_split_script().later,
                            events=(RegisterEvent(kind="entry", onset=Fraction(1, 4), carriage={1: ("a", "a")}),))
    notes = [Note(pitch=50, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1)]
    assert realized_register_lines(script=script, notes=notes, bar_length=_BL, grid=_SPLIT_GRID) == [
        "R3 Realized bar 1 w0 v1: median 50 delta -2"]


def check_a_split_bar_whose_grid_disagrees_with_the_script_is_refused() -> None:
    """Must-reject: the script's later windows ARE the grid's; a bar the grid does not split cannot carry one."""
    notes = [Note(pitch=50, onset=Fraction(0), duration=_BL, voice=1, degree=1)]
    with pytest.raises(AssertionError, match=re.escape("bar 1 has 1 chord windows but voice 1's plan scripts later")):
        realized_register_lines(script=_split_script(), notes=notes, bar_length=_BL, grid=_WHOLE_BAR_GRID)


def check_the_register_block_survives_tree_mode() -> None:
    set_trace_enabled(True)
    try:
        tracer = PipelineTracer()
        tracer.trace_tree(TraceNode(label="root", children=()), legend="")   # enter tree mode
        tracer.trace_register(["R1 Register frame [script]: home v0=70.0"])
        output = tracer.get_output()
        assert "REGISTER (S1, dark)" in output and "R1 Register frame" in output
    finally:
        set_trace_enabled(False)


def check_the_realized_trace_pushes_r3_rows_through_the_tracer() -> None:
    """S13.5: the driver's post-render call stamps the R3 rows into the register buffer."""
    pushed: list[list[str]] = []
    tracer = SimpleNamespace(trace_register=pushed.append)
    notes = [Note(pitch=74, onset=Fraction(0), duration=_BL, voice=0, degree=1)]
    trace_realized_register(script=_script(), notes=notes, bar_length=_BL, grid=_WHOLE_BAR_GRID, tracer=tracer)
    assert len(pushed) == 1
    assert pushed[0][0] == "R3 Realized bar 1 v0: median 74 delta +2", pushed


def check_a_plan_without_a_register_script_traces_nothing() -> None:
    """The must-reject side: no script (no artefact for the genre, or the canon path) pushes no
    line at all, so a plan the register campaign does not cover carries no R3 rows."""
    pushed: list[list[str]] = []
    tracer = SimpleNamespace(trace_register=pushed.append)
    notes = [Note(pitch=74, onset=Fraction(0), duration=_BL, voice=0, degree=1)]
    trace_realized_register(script=None, notes=notes, bar_length=_BL, grid=_WHOLE_BAR_GRID, tracer=tracer)
    assert pushed == []
