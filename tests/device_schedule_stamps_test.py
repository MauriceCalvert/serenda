"""composition_model.device_schedule_stamps: the device-schedule span stamps in their ONE order
(prelude_voices.md S10 S1.0 C1).

The order is the contract. The hand-over bars are read off the PRE-stamp spans; the register
trajectory must precede relief (relief reads the final spans); relief is the second and last
consumer of `content_rng`, after the phrased body -- moving either re-rolls every relief draw.
Read structurally (AST), so the probe can be shown a wrong order and must REJECT it (E007).
"""
import ast
import inspect

import composition_model.device_schedule_model as device_schedule_model
import composition_model.device_schedule_stamps as device_schedule_stamps

_ORDER: tuple[str, ...] = (
    "handover_bars", "stamp_figure_register", "stamp_relief_bars", "stamp_peer_grammar")


def _function(source: str, name: str) -> ast.FunctionDef:
    found = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(found) == 1, f"expected one function {name!r}, found {len(found)}"
    return found[0]


def _call_name(call: ast.Call) -> str:
    return call.func.id if isinstance(call.func, ast.Name) else getattr(call.func, "attr", "")


def _stamp_order(source: str) -> list[str]:
    """The stamp calls inside `stamp_spans`, in source order (line, then column)."""
    calls = [n for n in ast.walk(_function(source, "stamp_spans")) if isinstance(n, ast.Call)]
    calls.sort(key=lambda c: (c.lineno, c.col_offset))
    return [_call_name(c) for c in calls if _call_name(c) in _ORDER]


def _rng_consumers(source: str, function: str) -> list[str]:
    """The calls inside *function* handed `content_rng`, in source order."""
    calls = [n for n in ast.walk(_function(source, function)) if isinstance(n, ast.Call)]
    calls.sort(key=lambda c: (c.lineno, c.col_offset))
    handed = []
    for call in calls:
        values = list(call.args) + [k.value for k in call.keywords]
        if any(isinstance(v, ast.Name) and v.id == "content_rng" for v in values):
            handed.append(_call_name(call))
    return handed


def check_the_stamps_run_in_their_one_order() -> None:
    assert _stamp_order(inspect.getsource(device_schedule_stamps)) == list(_ORDER)


def check_content_rng_reaches_only_the_phrased_body_then_relief() -> None:
    model_source: str = inspect.getsource(device_schedule_model)
    assert _rng_consumers(model_source, "build_spans") == ["plan_phrased_body", "stamp_spans"]
    assert _rng_consumers(inspect.getsource(device_schedule_stamps), "stamp_spans") == ["stamp_relief_bars"]


def check_the_order_probe_rejects_relief_before_the_register_stamp() -> None:
    wrong = (
        "def stamp_spans(*, figurations, content_rng):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=figurations, rng=content_rng)\n"
        "    spans = stamp_figure_register(figurations=spans)\n"
        "    return stamp_peer_grammar(spans=spans, handover=handover)\n"
    )
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_rng_probe_rejects_a_second_consumer() -> None:
    wrong = (
        "def stamp_spans(*, spans, content_rng):\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    return stamp_peer_grammar(spans=spans, rng=content_rng)\n"
    )
    assert _rng_consumers(wrong, "stamp_spans") != ["stamp_relief_bars"]
