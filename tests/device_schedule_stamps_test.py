"""composition_model.device_schedule_stamps: the device-schedule span stamps in their ONE order
(prelude_voices.md S10 S1.0 C1).

The order is the contract. The hand-over bars are read off the PRE-stamp spans; the register
trajectory must precede relief (relief reads the final spans); relief is the second and last
consumer of `content_rng`, after the phrased body -- moving either re-rolls every relief draw. The phrased
body is walked inside `plan_body_roots` (device_schedule_sounding_roots, #0527), after the break plan settles
the tiling off no stream of its own, so the pin reads the stream through that call.
The praeludium's drawn BASS (design C, `output/nvoice_parts/bass/design_c.md`) is stamped right after the peer's
rhythm, on its own streams. The planned TEXTURE (S1.0 C5) follows it: it copies each span's final family, so it reads
the spans every earlier stamp produced (the drawn bass's) and consumes no stream. FILL 1 of the line plan, the runner
(docs/Tier3_Design/figure_memory.md S3.5), is the sixth and LAST, and plans the figure ENTRY inside it
(praeludium_figure_entry.md: the rotation's, or a `voice_led` preset's planned member and octave): its
candidates are built on the runner the texture seats and the relief drawn before it, so it reads the texture's
spans, consumes no stream, is what `stamp_spans` returns, and shifts each bar on the register decision the
trajectory stamp returns beside its spans (`BarSeat`, C5) -- never a re-run of it. Each input is a DATAFLOW fact the order cannot
show: the spans handed to a stamp must be the ones the stamp before it produced, not the function's own argument
or a later rebinding, and the seats fill 1 reads must be the trajectory stamp's own. The PHRASE BREATHS (stage BR)
are planned between the texture and fill 1, off the texture's spans (their phrase ends read its owner turns), fill 1
builds that plan's breaths (stage BR.1), and the plan leaves the function beside fill 1's spans. Read structurally
(AST), so
each probe can be shown a wrong body and must REJECT it (E007).
"""
import ast
import inspect

import composition_model.device_schedule_model as device_schedule_model
import composition_model.device_schedule_sounding_roots as device_schedule_sounding_roots
import composition_model.device_schedule_stamps as device_schedule_stamps

_ORDER: tuple[str, ...] = (
    "handover_bars", "stamp_figure_register", "stamp_relief_bars", "stamp_peer_grammar", "stamp_leapbass_grammar",
    "plan_texture", "plan_breaths", "plan_spun_runners")
_LAST: str = "plan_spun_runners"
_BREATHS: str = "plan_breaths"
_TEXTURE: str = "plan_texture"
_BASS: str = "stamp_leapbass_grammar"
_CORUN: str = "stamp_corun"
_REGISTER: str = "stamp_figure_register"
_SPANS_INPUT: str = "figurations"
_SEATS_INPUT: str = "seats"
_BREATHS_INPUT: str = "breaths"
# The trajectory stamp returns (spans, seats): fill 1's seats are its SECOND result.
_SEATS_INDEX: int = 1
# content_rng's consumers, in order: build_spans hands it to the body planner then the stamps; the body planner's
# one consumer is the phrased body, the stamps' one is relief.
_BUILD_CONSUMERS: list[str] = ["plan_body_roots", "stamp_spans"]
_BODY_CONSUMERS: list[str] = ["plan_phrased_body"]
_STAMP_CONSUMERS: list[str] = ["stamp_relief_bars"]
# The six-stamp body every must-reject fixture below varies by ONE fault.
_HEAD: str = "def stamp_spans(*, figurations, content_rng, owners, scoring):\n"
_HANDOVER: str = "    handover = handover_bars(figurations=figurations)\n"
_REGISTERED: str = "    spans, seats = stamp_figure_register(figurations=figurations)\n"
_RELIEF: str = "    spans = stamp_relief_bars(spans=spans, rng=content_rng)\n"
_PEERED: str = ("    spans = stamp_peer_grammar(spans=spans, handover=handover)\n"
                 "    spans = stamp_leapbass_grammar(spans=spans)\n")
_TEXTURED: str = "    spans = plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
_BREATHED: str = "    breaths = plan_breaths(ends=device_phrase_ends(figurations=spans), figurations=spans)\n"
_FILLED: str = _BREATHED + ("    return plan_spun_runners(figurations=spans, seats=seats, breaths=breaths.breaths), "
                             "breaths\n")
_RIGHT: str = _HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED + _FILLED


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


def _returned(source: str) -> list[ast.expr]:
    """What `stamp_spans`'s LAST statement returns, element by element ([] when it returns nothing)."""
    last = _function(source, "stamp_spans").body[-1]
    value = last.value if isinstance(last, ast.Return) else None
    return [] if value is None else list(value.elts) if isinstance(value, ast.Tuple) else [value]


def _returned_call(source: str) -> str:
    """The call whose spans leave `stamp_spans` -- its return's FIRST element, the stamp whose spans the model
    reads -- or "" when that is no call."""
    returned = _returned(source)
    return _call_name(returned[0]) if returned and isinstance(returned[0], ast.Call) else ""


def _returned_breaths(source: str) -> str:
    """The call whose result leaves `stamp_spans` as its return's SECOND element (the breath plan, beside the
    spans), or "" when that is no Name the body bound to a call."""
    returned = _returned(source)
    if len(returned) != 2 or not isinstance(returned[1], ast.Name):
        return ""
    bound = [st.value for st in _function(source, "stamp_spans").body
             if any(name == returned[1].id for name, _pos in _bindings(st))]
    return _call_name(bound[-1]) if bound and isinstance(bound[-1], ast.Call) else ""


def _top_call(statement: ast.stmt) -> ast.Call | None:
    """The call a top-level statement makes: `x = f(...)`, `x: T = f(...)`, `return f(...)`, `return f(...), y`
    (the tuple's first element: stamp_spans returns fill 1's spans beside the breath plan) or a bare `f(...)`."""
    value = getattr(statement, "value", None)
    value = value.elts[0] if isinstance(value, ast.Tuple) and value.elts else value
    return value if isinstance(value, ast.Call) else None


def _handed(source: str, reader: str, keyword: str) -> tuple[int, ast.expr | None]:
    """The index of `stamp_spans`'s top-level statement that calls *reader*, and what it hands as *keyword*."""
    body = _function(source, "stamp_spans").body
    found = [(i, c) for i, c in ((i, _top_call(st)) for i, st in enumerate(body)) if c and _call_name(c) == reader]
    assert len(found) == 1, f"expected one top-level {reader} call, found {len(found)}"
    index, call = found[0]
    return index, next((k.value for k in call.keywords if k.arg == keyword), None)


def _bindings(statement: ast.stmt) -> list[tuple[str, int | None]]:
    """The Names a top-level assignment binds, each with its position in a tuple target (None: the whole value)."""
    targets = (statement.targets if isinstance(statement, ast.Assign)
               else [statement.target] if isinstance(statement, ast.AnnAssign) else [])
    out: list[tuple[str, int | None]] = []
    for target in targets:
        if isinstance(target, ast.Name):
            out.append((target.id, None))
        if isinstance(target, ast.Tuple):
            out.extend((elt.id, k) for k, elt in enumerate(target.elts) if isinstance(elt, ast.Name))
    return out


def _writer(source: str, reader: str, keyword: str) -> tuple[str, int | None]:
    """The call whose result *reader* receives as *keyword*, and which of its results (None: the whole value): the
    LAST top-level binding of that Name before *reader*'s statement -- or ("", None) when the argument is not a Name,
    or a Name the body never binds to a call (the function's own parameter)."""
    index, handed = _handed(source, reader, keyword)
    if not isinstance(handed, ast.Name):
        return "", None
    writer: tuple[str, int | None] = ("", None)
    for statement in _function(source, "stamp_spans").body[:index]:
        for name, position in _bindings(statement):
            if name == handed.id:
                value = statement.value
                writer = (_call_name(value) if isinstance(value, ast.Call) else "<not a call>", position)
    return writer


def _input_writer(source: str, reader: str) -> str:
    """The call whose spans *reader* receives as `figurations=` (`_writer`)."""
    return _writer(source, reader, _SPANS_INPUT)[0]


def _breaths_writer(source: str) -> str:
    """The call whose plan fill 1 is handed the breaths of (`breaths=<plan>.breaths`, stage BR.1): the LAST top-level
    binding of that plan's Name before fill 1's statement -- or "" when fill 1 is handed no plan's breaths."""
    index, handed = _handed(source, _LAST, _BREATHS_INPUT)
    if not (isinstance(handed, ast.Attribute) and handed.attr == _BREATHS_INPUT and isinstance(handed.value, ast.Name)):
        return ""
    bound = [st.value for st in _function(source, "stamp_spans").body[:index]
             if any(name == handed.value.id for name, _pos in _bindings(st))]
    return _call_name(bound[-1]) if bound and isinstance(bound[-1], ast.Call) else ""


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


def check_fill_1_is_last_and_its_spans_are_returned() -> None:
    assert _returned_call(inspect.getsource(device_schedule_stamps)) == _LAST


def check_the_texture_reads_the_corun_stamps_spans_and_it_the_drawn_bass_stamps() -> None:
    """A3b: the co-run stamp re-stamps the swell panel's spans after the drawn bass's stamp (design C), and the
    texture seats ITS spans."""
    source = inspect.getsource(device_schedule_stamps)
    assert _input_writer(source, _TEXTURE) == _CORUN and _writer(source, _CORUN, "spans")[0] == _BASS


def check_fill_1_reads_the_texture_stamps_spans() -> None:
    assert _input_writer(inspect.getsource(device_schedule_stamps), _LAST) == _TEXTURE


def check_the_breaths_read_the_texture_stamps_spans() -> None:
    """Stage BR: the phrase ends read the texture's owner turns, so the breath plan reads the texture's spans."""
    assert _input_writer(inspect.getsource(device_schedule_stamps), _BREATHS) == _TEXTURE


def check_the_breath_plan_leaves_beside_fill_1s_spans() -> None:
    assert _returned_breaths(inspect.getsource(device_schedule_stamps)) == _BREATHS


def check_fill_1_builds_the_breaths_the_breath_plan_planned() -> None:
    """Stage BR.1: fill 1 builds at source the breaths `plan_breaths` placed, never another set."""
    assert _breaths_writer(inspect.getsource(device_schedule_stamps)) == _BREATHS


def check_the_breaths_probe_rejects_fill_1_handed_no_breaths() -> None:
    """Must-reject: fill 1 handed an empty set, or the spans, while the plan is still returned: the order, return and
    span probes pass it, so only the breaths' probe can catch it."""
    for handed in ("()", "spans"):
        wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED + _BREATHED
                 + f"    return plan_spun_runners(figurations=spans, seats=seats, breaths={handed}), breaths\n")
        assert _stamp_order(wrong) == list(_ORDER) and _returned_breaths(wrong) == _BREATHS
        assert _breaths_writer(wrong) == ""


def check_fill_1_reads_the_register_decision_the_trajectory_stamp_returned() -> None:
    """C5: fill 1 seats each bar on the `BarSeat` the trajectory stamp made and returned beside its spans."""
    assert _writer(inspect.getsource(device_schedule_stamps), _LAST, _SEATS_INPUT) == (_REGISTER, _SEATS_INDEX)


def check_content_rng_reaches_only_the_phrased_body_then_relief() -> None:
    model_source: str = inspect.getsource(device_schedule_model)
    assert _rng_consumers(model_source, "build_spans") == _BUILD_CONSUMERS
    assert _rng_consumers(inspect.getsource(device_schedule_sounding_roots), "plan_body_roots") == _BODY_CONSUMERS
    assert _rng_consumers(inspect.getsource(device_schedule_stamps), "stamp_spans") == _STAMP_CONSUMERS


# ---- the probes' must-REJECT fixtures: each the real six-stamp body with ONE fault ----------

def check_every_probe_accepts_the_right_body() -> None:
    """The fixture every reject below varies passes every probe, so each reject breaks exactly one rule."""
    assert _stamp_order(_RIGHT) == list(_ORDER) and _returned_call(_RIGHT) == _LAST
    assert _input_writer(_RIGHT, _TEXTURE) == _BASS and _input_writer(_RIGHT, _LAST) == _TEXTURE
    assert _writer(_RIGHT, _LAST, _SEATS_INPUT) == (_REGISTER, _SEATS_INDEX)
    assert _rng_consumers(_RIGHT, "stamp_spans") == _STAMP_CONSUMERS
    assert _input_writer(_RIGHT, _BREATHS) == _TEXTURE and _returned_breaths(_RIGHT) == _BREATHS
    assert _breaths_writer(_RIGHT) == _BREATHS


def check_the_order_probe_rejects_the_breaths_before_the_texture() -> None:
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _BREATHED + _TEXTURED
             + "    return plan_spun_runners(figurations=spans, seats=seats), breaths\n")
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_dataflow_probe_rejects_the_breaths_reading_the_peer_spans() -> None:
    """The texture bound to a new name and fill 1 handed it, but the breath plan handed the peer stamp's spans: its
    owner turns would be read off spans no texture was planned on. Only the breaths' dataflow probe can catch it."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED
             + "    textured = plan_texture(figurations=spans, owners=owners, scoring=scoring)\n"
             + "    breaths = plan_breaths(figurations=spans)\n"
             + "    return plan_spun_runners(figurations=textured, seats=seats), breaths\n")
    assert _stamp_order(wrong) == list(_ORDER) and _returned_call(wrong) == _LAST
    assert _input_writer(wrong, _LAST) == _TEXTURE and _returned_breaths(wrong) == _BREATHS
    assert _input_writer(wrong, _BREATHS) == _BASS


def check_the_return_probe_rejects_a_discarded_breath_plan() -> None:
    """Every stamp in order and fill 1 returned, but the breath plan never leaves the function."""
    discarded = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED
                 + "    plan_breaths(figurations=spans)\n    return plan_spun_runners(figurations=spans, seats=seats)\n")
    replaced = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED + _BREATHED
                + "    return plan_spun_runners(figurations=spans, seats=seats), spans\n")
    assert _stamp_order(discarded) == _stamp_order(replaced) == list(_ORDER)
    assert _returned_call(discarded) == _returned_call(replaced) == _LAST
    assert _returned_breaths(discarded) == "" and _returned_breaths(replaced) == _TEXTURE


def check_the_order_probe_rejects_relief_before_the_register_stamp() -> None:
    wrong = (_HEAD + _HANDOVER + "    spans = stamp_relief_bars(spans=figurations, rng=content_rng)\n"
             "    spans, seats = stamp_figure_register(figurations=spans)\n" + _PEERED + _TEXTURED + _FILLED)
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_order_probe_rejects_the_texture_before_the_peer_grammar() -> None:
    """A texture stamped before the peer pass reads spans a later stamp still rewrites."""
    wrong = _HEAD + _HANDOVER + _REGISTERED + _RELIEF + _TEXTURED + _PEERED + _FILLED
    assert _stamp_order(wrong) != list(_ORDER)


def check_the_return_probe_rejects_a_discarded_fill_1() -> None:
    """Every stamp in order, but the runner-planned spans never leave the function: the order probe
    passes it, so only the return probe can catch it."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED + _BREATHED
             + "    plan_spun_runners(figurations=spans, seats=seats)\n    return spans, breaths\n")
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) != _LAST


def check_the_dataflow_probe_rejects_fill_1_reading_the_peer_spans() -> None:
    """Fill 1 handed the peer stamp's spans, not the texture's: its runner would be read off a span no texture was
    planned on. Only fill 1's dataflow probe can catch it."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED
             + "    textured = plan_texture(figurations=spans, owners=owners, scoring=scoring)\n" + _FILLED)
    assert _stamp_order(wrong) == list(_ORDER) and _returned_call(wrong) == _LAST
    assert _input_writer(wrong, _TEXTURE) == _BASS
    assert _input_writer(wrong, _LAST) != _TEXTURE


def check_the_seats_probe_rejects_a_re_run_or_the_wrong_result() -> None:
    """C5's must-rejects: fill 1 handed seats re-planned by its own call (the re-run C5 deletes), or handed the
    trajectory stamp's SPANS as its seats."""
    rerun = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + _TEXTURED
             + "    seats = plan_bar_seats(figurations=figurations)\n" + _FILLED)
    swapped = (_HEAD + _HANDOVER + "    seats, spans = stamp_figure_register(figurations=figurations)\n" + _RELIEF
               + _PEERED + _TEXTURED + _FILLED)
    assert _stamp_order(rerun) == _stamp_order(swapped) == list(_ORDER)
    assert _writer(rerun, _LAST, _SEATS_INPUT) == ("plan_bar_seats", None)
    assert _writer(swapped, _LAST, _SEATS_INPUT) == (_REGISTER, 0)


def check_the_rng_probe_rejects_a_second_consumer() -> None:
    """The texture handed `content_rng` would be a second consumer after relief."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED
             + "    spans = plan_texture(figurations=spans, owners=owners, scoring=scoring, rng=content_rng)\n"
             + _FILLED)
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
    """Every stamp in order and fill 1 returned -- but the texture handed the function's own argument, so every
    earlier stamp is discarded. The order and return probes both pass it; only the dataflow probe can catch it."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED
             + "    spans = plan_texture(figurations=figurations, owners=owners, scoring=scoring)\n" + _FILLED)
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) == _LAST
    assert _input_writer(wrong, _LAST) == _TEXTURE
    assert _input_writer(wrong, _TEXTURE) != _BASS


def check_the_dataflow_probe_rejects_the_peer_spans_rebound_before_the_texture() -> None:
    """The peer stamp's Name rebound to something else before the texture reads it: the LAST binding is the
    one that flows, not the first."""
    wrong = (_HEAD + _HANDOVER + _REGISTERED + _RELIEF + _PEERED + "    spans = list(figurations)\n" + _TEXTURED
             + _FILLED)
    assert _stamp_order(wrong) == list(_ORDER)
    assert _returned_call(wrong) == _LAST
    assert _input_writer(wrong, _TEXTURE) != _BASS
