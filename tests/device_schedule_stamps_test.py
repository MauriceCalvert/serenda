"""composition_model.device_schedule_stamps: the device-schedule span stamps in their ONE order
(prelude_voices.md S10 S1.0 C1).

The order is the contract. The hand-over bars are read off the PRE-stamp spans; the register
trajectory must precede relief (relief reads the final spans); relief is the second and last
consumer of `content_rng`, after the phrased body -- moving either re-rolls every relief draw. The phrased
body is walked inside `plan_body_roots` (device_schedule_sounding_roots, #0527), after the break plan settles
the tiling off no stream of its own, so the pin reads the stream through that call.
The planned TEXTURE (S1.0 C5) is the fifth and LAST stamp: it copies each span's final family, so
it reads the spans every earlier stamp produced, consumes no stream, and is what `stamp_spans` returns.
Its input is a DATAFLOW fact the order cannot show: the spans handed to it must be the ones the peer
stamp produced, not the function's own argument or a later rebinding. Read structurally (AST), so each
probe can be shown a wrong body and must REJECT it (E007).
"""
import ast
import inspect

import composition_model.device_schedule_model as device_schedule_model
import composition_model.device_schedule_sounding_roots as device_schedule_sounding_roots
import composition_model.device_schedule_stamps as device_schedule_stamps

_ORDER: tuple[str, ...] = (
    "handover_bars", "stamp_figure_register", "stamp_relief_bars", "stamp_peer_grammar", "plan_texture")
_LAST: str = "plan_texture"
_PEER: str = "stamp_peer_grammar"
_TEXTURE_INPUT: str = "figurations"
# content_rng's consumers, in order: build_spans hands it to the body planner then the stamps; the body planner's
# one consumer is the phrased body, the stamps' one is relief.
_BUILD_CONSUMERS: list[str] = ["plan_body_roots", "stamp_spans"]
_BODY_CONSUMERS: list[str] = ["plan_phrased_body"]
_STAMP_CONSUMERS: list[str] = ["stamp_relief_bars"]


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


def _returned_call(source: str) -> str:
    """The call `stamp_spans`'s LAST statement returns -- the stamp whose spans leave the function --
    or "" when it returns no call."""
    last = _function(source, "stamp_spans").body[-1]
    value = last.value if isinstance(last, ast.Return) else None
    return _call_name(value) if isinstance(value, ast.Call) else ""


def _texture_input_writer(source: str) -> str:
    """The call whose result `stamp_spans`'s returned call receives as `figurations=`: the LAST top-level
    binding of that Name before the return -- or "" when the argument is not a Name, or a Name the body
    never binds to a call (the function's own parameter)."""
    function = _function(source, "stamp_spans")
    last = function.body[-1]
    call = last.value if isinstance(last, ast.Return) else None
    if not isinstance(call, ast.Call):
        return ""
    handed = next((k.value for k in call.keywords if k.arg == _TEXTURE_INPUT), None)
    if not isinstance(handed, ast.Name):
        return ""
    writer = ""
    for statement in function.body[:-1]:
        targets = (statement.targets if isinstance(statement, ast.Assign)
                   else [statement.target] if isinstance(statement, ast.AnnAssign) else [])
        if any(isinstance(t, ast.Name) and t.id == handed.id for t in targets):
            value = statement.value
            writer = _call_name(value) if isinstance(value, ast.Call) else "<not a call>"
    return writer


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


def check_the_texture_stamp_is_last_and_its_spans_are_returned() -> None:
    assert _returned_call(inspect.getsource(device_schedule_stamps)) == _LAST


def check_the_texture_reads_the_peer_stamps_spans() -> None:
    assert _texture_input_writer(inspect.getsource(device_schedule_stamps)) == _PEER


def check_content_rng_reaches_only_the_phrased_body_then_relief() -> None:
    model_source: str = inspect.getsource(device_schedule_model)
    assert _rng_consumers(model_source, "build_spans") == _BUILD_CONSUMERS
    assert _rng_consumers(inspect.getsource(device_schedule_sounding_roots), "plan_body_roots") == _BODY_CONSUMERS
    assert _rng_consumers(inspect.getsource(device_schedule_stamps), "stamp_spans") == _STAMP_CONSUMERS


# ---- the probes' must-REJECT fixtures: each the real five-stamp body with ONE fault ----------

def check_the_order_probe_rejects_relief_before_the_register_stamp() -> None:
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=figurations, rng=content_rng)\n"
        "    spans = stamp_figure_register(figurations=spans)\n"
        "    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
        "    return plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
    )
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_order_probe_rejects_the_texture_before_the_peer_grammar() -> None:
    """A texture stamped before the peer pass reads spans a later stamp still rewrites."""
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_figure_register(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    spans = plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
        "    return stamp_peer_grammar(spans=spans, handover=handover)\n"
    )
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_return_probe_rejects_a_discarded_texture() -> None:
    """Every stamp in order, but the texture-stamped spans never leave the function: the order probe
    passes it, so only the return probe can catch it."""
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_figure_register(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
        "    plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
        "    return spans\n"
    )
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) != _LAST


def check_the_rng_probe_rejects_a_second_consumer() -> None:
    """The texture handed `content_rng` would be a second consumer after relief."""
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_figure_register(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
        "    return plan_texture(figurations=spans, owners=owners, scoring=scoring, rng=content_rng)\n"
    )
    assert _rng_consumers(wrong, "stamp_spans") != _STAMP_CONSUMERS


def check_the_rng_probe_rejects_the_break_plan_drawing_before_the_walk() -> None:
    """The break plan handed `content_rng` inside the body planner would consume it before the phrased body, and
    every walked root would re-roll."""
    wrong = (
        "def plan_body_roots(*, blocks, probe, key_journey, cadences, brief, total_bars, content_rng):\n"
        "    blocks, climax, liquidation, break_plan = plan_break(blocks=blocks, brief=brief, rng=content_rng)\n"
        "    fixed = fixed_body_roots(blocks=blocks, cadences=cadences, key_journey=key_journey, brief=brief)\n"
        "    roots, phrases = plan_phrased_body(key_journey=key_journey, rng=content_rng, fixed=fixed)\n"
        "    return sequence_climax_panel(body_roots=roots, blocks=blocks, climax=climax)\n"
    )
    assert _rng_consumers(wrong, "plan_body_roots") != _BODY_CONSUMERS


def check_the_rng_probe_rejects_a_consumer_before_the_body_planner() -> None:
    """build_spans drawing its cell off `content_rng` before the body planner makes the phrased body the stream's
    second consumer."""
    wrong = (
        "def build_spans(self, *, brief, blocks, key_journey, cadences, content_rng):\n"
        "    probe = draw_cell(brief=brief, rng=content_rng)\n"
        "    body = plan_body_roots(blocks=blocks, probe=probe, key_journey=key_journey, cadences=cadences,\n"
        "                           brief=brief, content_rng=content_rng)\n"
        "    return stamp_spans(figurations=[], content_rng=content_rng, break_plan=body.break_plan)\n"
    )
    assert _rng_consumers(wrong, "build_spans") != _BUILD_CONSUMERS


def check_the_dataflow_probe_rejects_the_texture_reading_the_unstamped_spans() -> None:
    """The four stamps in order and the texture stamp returned -- but handed the function's own argument,
    so every earlier stamp is discarded. The order and return probes both pass it; only the dataflow
    probe can catch it."""
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_figure_register(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
        "    return plan_texture(figurations=figurations, owners=owners, scoring=scoring)\n"
    )
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) == _LAST
    assert _texture_input_writer(wrong) != _PEER


def check_the_dataflow_probe_rejects_the_peer_spans_rebound_before_the_texture() -> None:
    """The peer stamp's Name rebound to something else before the texture reads it: the LAST binding is the
    one that flows, not the first."""
    wrong = (
        "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
        "    handover = handover_bars(figurations=figurations)\n"
        "    spans = stamp_figure_register(figurations=figurations)\n"
        "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
        "    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
        "    spans = list(figurations)\n"
        "    return plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
    )
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) == _LAST
    assert _texture_input_writer(wrong) != _PEER
