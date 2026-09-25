"""REACHABILITY, per function, of the passage engine (`docs/Tier3_Design/violin_prelude.md` S3 row 9, S11.9).

The cello's record was 17 of 50 `solo_line_*` modules unreachable from the Form: built, tested, composing nothing.
So this test fails on any FUNCTION of the passage engine's own modules -- its frame (`solo_line_frame*`), its
surface (`solo_line_passage*`) and their types (`common/domain_frame*`, `common/domain_passage_rules`) -- that the
surface census plus the PEDAL unit fixture never execute: the exact census over every gate placement, a line of each
through the engine's own hooks and the Form's render, and the fixed-walk PEDAL pieces with the stopped twin the
backstop refuses (`tests/solo_line_passage_fixtures.py`). The run is the UNION over every genre on the engine (the
harness, `tests/solo_line_frame_fixtures.py`): each genre's census and lines, and the PEDAL fixture of each genre
declaring `pedal` -- a function no genre runs is dead. A lambda or a comprehension is not a function here; a nested
`def` is.

Every memoized function of those modules is cleared first, so what an earlier test computed in this process cannot
hide a function from the run. Execution is observed with `sys.monitoring` (PY_START, disabled at each function's
first call), and the tool is released by the `ExitStack` however the run ends.
"""
from __future__ import annotations

import importlib
import inspect
import sys
from collections.abc import Callable, Iterator
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from types import CodeType, ModuleType

import pytest

from composition_model.solo_line_passage import backstop
from tests.solo_line_frame_fixtures import GENRES, combination_draw, declarers, gate_placements, place, placement_of
from tests.solo_line_passage_fixtures import compose_stream, engine_line, fixed_line, surface_census
from theory.metre import bar_length

_SRC = Path(__file__).resolve().parents[1] / "src"
_GOVERNED = sorted({f"composition_model.{p.stem}" for pattern in ("solo_line_frame*.py", "solo_line_passage*.py")
                    for p in (_SRC / "composition_model").glob(pattern)}
                   | {f"common.{p.stem}" for pattern in ("domain_frame*.py", "domain_passage_rules.py")
                      for p in (_SRC / "common").glob(pattern)})
_MONITORING = sys.monitoring
_THUNK = "__annotate__"


def _codes(code: CodeType, where: str) -> Iterator[tuple[CodeType, str]]:
    """A function's code and every nested `def`'s, named -- never the compiler's own: a lambda or a comprehension
    (`<...>`), or the annotation thunk Python 3.14 writes for an annotated def (`__annotate__`, PEP 649)."""
    if code.co_name == _THUNK:
        return
    yield code, f"{where}.{code.co_qualname}"
    for const in code.co_consts:
        if isinstance(const, CodeType) and not const.co_name.startswith("<"):
            yield from _codes(const, where)


def _functions(module: ModuleType) -> dict[CodeType, str]:
    """Every function the module's own source defines -- module functions, methods, properties, nested defs."""
    source = inspect.getsourcefile(module)
    found: dict[CodeType, str] = {}
    members = [m for _n, m in vars(module).items() if getattr(m, "__module__", None) == module.__name__]
    members += [a for cls in members if inspect.isclass(cls) for a in vars(cls).values()]
    for member in members:
        member = member.fget if isinstance(member, property) else inspect.unwrap(member)
        code = getattr(member, "__code__", None)
        if isinstance(code, CodeType) and code.co_filename == source:
            found.update(_codes(code, module.__name__))
    return found


def _executed(targets: dict[CodeType, str], action: Callable[[], None]) -> set[CodeType]:
    """The target functions `action` starts."""
    tool = next(t for t in range(_MONITORING.PROFILER_ID + 1, _MONITORING.PROFILER_ID + 4)
                if _MONITORING.get_tool(t) is None)
    seen: set[CodeType] = set()

    def started(code: CodeType, _offset: int) -> object:
        seen.add(code)
        return _MONITORING.DISABLE

    with ExitStack() as stack:
        _MONITORING.use_tool_id(tool, "passage engine reachability")
        stack.callback(_MONITORING.free_tool_id, tool)
        stack.callback(_MONITORING.register_callback, tool, _MONITORING.events.PY_START, None)
        _MONITORING.register_callback(tool, _MONITORING.events.PY_START, started)
        for code in targets:
            _MONITORING.set_local_events(tool, code, _MONITORING.events.PY_START)
        _MONITORING.restart_events()        # a location an earlier run DISABLEd would otherwise stay silent
        action()
    return seen


def _census_and_fixture() -> None:
    for genre in GENRES:
        for key, draw, plan in gate_placements(genre):
            surface_census(genre, plan=plan, twin=None)
            engine_line(genre, draw=draw, home_key=key, content=compose_stream(draw))
    for genre in declarers("pedal"):
        spec = genre.expected.must_reject["pedal"]
        for key, combination in (placement_of(piece) for piece in spec["pieces"]):
            fixed_line(genre, place(genre, draw=combination_draw(genre, combination), home_key=key))
        key, combination = placement_of(spec["stopped"])
        plan = place(genre, draw=combination_draw(genre, combination), home_key=key)
        notes, _grid = fixed_line(genre, plan)
        first, last = next((p.first_bar, p.last_bar) for p in plan.walk.phases if p.name == "M2")
        bar = bar_length(metre=plan.draw.metre)
        stopped = [replace(n, pitch=n.pitch - 1) for n in notes if first - 1 <= n.onset // bar < last]
        with pytest.raises(AssertionError, match="closed a loop"):
            backstop(notes=stopped, metre=plan.draw.metre, open_strings=genre.open_strings)


def check_every_passage_engine_function_runs_under_the_census_and_the_fixture() -> None:
    modules = [importlib.import_module(name) for name in _GOVERNED]
    assert len(modules) >= 15, f"the passage engine's modules are missing from {_GOVERNED}"
    for module in modules:
        for member in vars(module).values():
            if callable(getattr(member, "cache_clear", None)) and getattr(member, "__module__", None) == module.__name__:
                member.cache_clear()
    targets = {code: name for module in modules for code, name in _functions(module).items()}
    seen = _executed(targets, _census_and_fixture)
    missing = sorted(name for code, name in targets.items() if code not in seen)
    assert not missing, f"{len(missing)} passage-engine function(s) never run under the census and the fixture: {missing}"


def check_a_function_the_run_never_calls_is_caught() -> None:
    """The must-reject case (E007): a run that calls one function of a module leaves every other one unseen."""
    figure = importlib.import_module("composition_model.solo_line_passage_figure")
    targets = _functions(figure)
    seen = _executed(targets, lambda: figure.laid(cycle=(("pin",),), ranks={"pin": 0}))
    assert sorted(name.rsplit(".", 1)[1] for code, name in targets.items() if code not in seen) == [
        "fall_ranks", "pin_ranks", "timed"]
