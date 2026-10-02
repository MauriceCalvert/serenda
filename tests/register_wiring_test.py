"""Wiring gate (register_authority_specs.md S4.8, S2.2, S13.7): every named register-plan object
has >= 1 NON-TEST production caller, and no renderer IMPORTS the script modules -- at S2 the walk
voice reads the script's OUTPUT through the planner-stamped carrier (the lane door, GaitVariant.lanes,
since prelude_voices.md S1.0 C14), never by importing the solver.

A stage does not land red -- these checks fail the moment an object goes dark. Static source
analysis (the call sites are known and stable) is enough. `register_driver_step.attach_register_plan`
(which wraps run_register_plan) is the single production caller for the plan-side objects but one; the
driver calls it; the tracer and the walk-target stamp carry the script's `window` accessor. The one is
`draw_frame`, which `formal_planner.plan` calls BEFORE the spans are built (S1.0 C8), and the register
step no longer does. The step asserts the script's presence (`register_presence.assert_presence`, S1.4 B3), and the
walk span builder builds the tacet node a T walk is (`register_script_costs_spans.tacet_nodes`).
"""
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"


def _read(rel: str) -> str:
    return (_SRC / rel).read_text(encoding="utf-8")


def check_driver_attaches_the_register_plan() -> None:
    driver = _read("driver.py")
    assert "attach_register_plan(" in driver, (
        "driver.py does not call attach_register_plan (the register-plan step that stamps the "
        "walk-voice script onto the figuration specs, S13.7)")


def check_step_calls_every_plan_object() -> None:
    step = _read("planner/register_driver_step.py")
    for name in ("classify_events(", "solve_register_script(",
                 "build_seam_ledger(", "validate_register_plan(", "apply_ladder(",
                 "plan_lanes(", "stamp_lanes(", "assert_presence("):
        assert name in step, f"the register-plan step does not call {name} -- {name[:-1]} is dark"


def check_the_walk_span_builder_builds_the_tacet_node() -> None:
    """S1.4 B3: a T walk is production's voiceless node, built by the walk span builder itself -- not only by the
    S1.4 dark reporter that measured it first."""
    costs = _read("planner/register_script_costs_spans.py")
    assert "return tacet_nodes(" in costs, (
        "register_script_costs_spans does not build tacet_nodes -- a T walk would be scripted, and presence refused")


def check_the_frame_is_drawn_in_the_formal_planner_and_nowhere_after() -> None:
    """S1.0 C8: `formal_planner.plan` draws the frame; the register step reads the plan's."""
    assert "draw_frame(" in _read("planner/formal_planner.py"), "draw_frame has no production caller"
    assert "draw_frame(" not in _read("planner/register_driver_step.py"), (
        "the register step draws its own frame again -- it must read FormalPlan.register_frame")


def check_script_window_has_a_production_caller() -> None:
    trace = _read("planner/register_trace.py")
    assert "script.window(" in trace, "RegisterScript.window has no production caller (S4.8)"


def check_no_renderer_reaches_the_script() -> None:
    """The script reaches the render ONLY through the planner-stamped carrier (the lane door), never by
    import (S13.7 threading = Option B): no render-layer module may import the script solver, costs,
    ladder, driver step, ledger builder or lane stamp -- the plan/render separation the register
    authority keeps."""
    forbidden = ("register_script_solve", "register_script_costs", "register_ladder",
                 "register_driver_step", "register_ledger_build", "register_lanes")
    for area in ("realizer", "output", "composition_model", "exordium", "episode",
                 "close", "cadence", "gait", "surface", "canon"):
        for module in (_SRC / area).rglob("*.py"):
            source = module.read_text(encoding="utf-8")
            for name in forbidden:
                assert name not in source, (
                    f"{module.relative_to(_SRC)} reaches {name} -- a renderer must not read the "
                    f"script at S1 (dark by construction)")
