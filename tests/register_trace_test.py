"""The register trace table (register_authority_specs.md S4.6): the planned/realized line
builders, and the tree-mode survival that the device-schedule prelude needs (its tree otherwise
discards flat lines).
"""
from fractions import Fraction
from types import SimpleNamespace

from common.domain import Note
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, RegisterScript,
                                    RegisterFrame)
from planner.register_trace import (realized_register_lines, register_plan_lines,
                                    trace_realized_register)
from tracer_pipeline import PipelineTracer, set_trace_enabled
from tracer_tree import TraceNode

_BL = Fraction(1, 2)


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
    lines = realized_register_lines(script=_script(), notes=notes, bar_length=_BL)
    assert any("R3 Realized bar 1 v0" in line and "delta" in line for line in lines)


def check_the_register_block_survives_tree_mode() -> None:
    set_trace_enabled(True)
    try:
        tracer = PipelineTracer()
        tracer.trace_tree(TraceNode(label="root", children=()))   # enter tree mode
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
    trace_realized_register(script=_script(), notes=notes, bar_length=_BL, tracer=tracer)
    assert len(pushed) == 1
    assert pushed[0][0] == "R3 Realized bar 1 v0: median 74 delta +2", pushed


def check_a_plan_without_a_register_script_traces_nothing() -> None:
    """The must-reject side: no script (no artefact for the genre, or the canon path) pushes no
    line at all, so a plan the register campaign does not cover carries no R3 rows."""
    pushed: list[list[str]] = []
    tracer = SimpleNamespace(trace_register=pushed.append)
    notes = [Note(pitch=74, onset=Fraction(0), duration=_BL, voice=0, degree=1)]
    trace_realized_register(script=None, notes=notes, bar_length=_BL, tracer=tracer)
    assert pushed == []
