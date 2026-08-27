"""S1 wiring gate (register_authority_specs.md S4.8, S2.2): every named S1 object has >= 1
NON-TEST production caller, and NO renderer reaches the script (dark by construction).

A stage does not land red -- these checks fail the moment an object goes dark. Static source
analysis (the call sites are known and stable) is enough: the byte-inertness of the .note is
proved separately by the compose gate. `register_driver_step.run_register_plan` is the single
production caller for the plan-side objects; the driver calls it; the tracer carries the script's
`window` accessor.
"""
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"


def _read(rel: str) -> str:
    return (_SRC / rel).read_text(encoding="utf-8")


def check_driver_calls_the_dark_step() -> None:
    driver = _read("driver.py")
    assert "run_register_plan(" in driver, "driver.py does not call run_register_plan (dark step)"


def check_dark_step_calls_every_plan_object() -> None:
    step = _read("planner/register_driver_step.py")
    for name in ("draw_frame(", "classify_events(", "solve_register_script(",
                 "build_seam_ledger(", "validate_register_plan(", "apply_ladder("):
        assert name in step, f"the dark step does not call {name} -- {name[:-1]} would be dark"


def check_script_window_has_a_production_caller() -> None:
    trace = _read("planner/register_trace.py")
    assert "script.window(" in trace, "RegisterScript.window has no production caller (S4.8)"


def check_no_renderer_reaches_the_script() -> None:
    """The ONLY production readers at S1 are the driver dark path and the tracer (S4.8). No
    render-layer module may import the script solver, the ladder, or the driver step."""
    forbidden = ("register_script_solve", "register_script_costs", "register_ladder",
                 "register_driver_step", "register_ledger_build")
    for area in ("realizer", "output", "composition_model", "exordium", "episode",
                 "close", "gait", "surface", "canon"):
        for module in (_SRC / area).rglob("*.py"):
            source = module.read_text(encoding="utf-8")
            for name in forbidden:
                assert name not in source, (
                    f"{module.relative_to(_SRC)} reaches {name} -- a renderer must not read the "
                    f"script at S1 (dark by construction)")
