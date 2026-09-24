"""The register FRAME is drawn by the formal planner, BEFORE the spans (prelude_voices.md S10 S1.0 C8), and the register
plan reads it off the plan.

- The draw precedes `model.build_spans` in `formal_planner.plan` and is guarded by the rule's one statement,
  `ResolvedBrief.draws_register_frame` (read structurally, AST, so the probe is shown bodies it must REJECT); the
  predicate itself is the genre's `register_slice:` and the absence of a `canon:` lock (S1.0 C21).
- On real plans (compose's plan prefix, `common.testing.spun_plans.plan_prefix`; genres chosen from the roster by
  their data, never named -- M010): a slice-declaring genre's plan carries exactly the frame `draw_frame` gives its
  scoring, slice, piece length and seed -- the draw the register plan made before C8 -- and a genre declaring no
  slice carries None.
- Must-reject (E007, L030): a slice-declaring plan with no frame is refused by the register plan.
"""
import ast
import inspect
from dataclasses import replace
from types import SimpleNamespace

import pytest
import yaml

from common.testing.dto_builders import a_brief, a_scoring
from common.testing.spun_plans import plan_prefix
from driver_scoring import GENRES_DIR
from planner import formal_planner
from planner.register_driver_step import run_register_plan
from planner.register_frame_draw import draw_frame
from tracer import NULL_TRACER

_SEED: int = 1


def _genre_where(predicate) -> str:
    """The first roster genre whose YAML satisfies *predicate* -- data, never a name in code."""
    for path in sorted(GENRES_DIR.glob("*.yaml")):
        if predicate(yaml.safe_load(path.read_text(encoding="ascii"))):
            return path.stem
    pytest.skip("no genre in the roster satisfies the predicate")


def _calls(source: str, function: str) -> list[ast.Call]:
    """The calls inside *function*, in source order."""
    fn = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == function)
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
    return sorted(calls, key=lambda c: (c.lineno, c.col_offset))


def _name(call: ast.Call) -> str:
    return call.func.id if isinstance(call.func, ast.Name) else getattr(call.func, "attr", "")


def _draw_precedes_spans_and_is_guarded(source: str) -> bool:
    """`draw_frame(` is called before `build_spans(` in `plan`, inside a conditional on the one predicate."""
    names = [_name(c) for c in _calls(source, "plan")]
    if "draw_frame" not in names or "build_spans" not in names:
        return False
    if names.index("draw_frame") > names.index("build_spans"):
        return False
    fn = next(n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == "plan")
    guards = [ast.unparse(n.test) for n in ast.walk(fn) if isinstance(n, (ast.IfExp, ast.If))
              and any(isinstance(c, ast.Call) and _name(c) == "draw_frame" for c in ast.walk(n))]
    return any(g == "brief.draws_register_frame" for g in guards)


def check_the_frame_is_drawn_before_the_spans_under_the_one_predicate() -> None:
    assert _draw_precedes_spans_and_is_guarded(inspect.getsource(formal_planner))


def check_the_order_probe_rejects_a_draw_after_the_spans_or_unguarded() -> None:
    after = ("def plan(brief, model):\n"
             "    spans = model.build_spans(brief=brief)\n"
             "    frame = draw_frame(slice_name=brief.register_slice) if brief.draws_register_frame else None\n")
    unguarded = ("def plan(brief, model):\n"
                 "    frame = draw_frame(slice_name=brief.register_slice)\n"
                 "    spans = model.build_spans(brief=brief)\n")
    restated = ("def plan(brief, model):\n"
                "    frame = draw_frame(slice_name=brief.register_slice) if brief.register_slice and brief.canon is None else None\n"
                "    spans = model.build_spans(brief=brief)\n")
    assert not any(_draw_precedes_spans_and_is_guarded(s) for s in (after, unguarded, restated))


@pytest.mark.parametrize("register_slice, canon, draws", [
    ("preludes", None, True), ("", None, False), ("preludes", object(), False)],
    ids=["a slice and no canon", "no slice", "a canon's own band"])
def check_the_frame_predicate_is_the_slice_without_a_canon(register_slice: str, canon, draws: bool) -> None:
    assert replace(a_brief(), register_slice=register_slice, canon=canon).draws_register_frame is draws


def check_a_slice_genre_plan_carries_the_frame_the_register_plan_drew() -> None:
    genre = _genre_where(lambda data: bool(data.get("register_slice")) and not data.get("canon"))
    built = plan_prefix(genre=genre, seed=_SEED)
    assert built.plan.register_frame is not None, genre
    assert built.plan.register_frame == draw_frame(
        scoring=built.scoring, slice_name=built.brief.register_slice, total_bars=built.plan.total_bars,
        seed=built.brief.seed), genre


def check_a_genre_with_no_slice_carries_no_frame() -> None:
    genre = _genre_where(lambda data: not data.get("register_slice") and not data.get("canon"))
    assert plan_prefix(genre=genre, seed=_SEED).plan.register_frame is None, genre


def check_the_register_plan_refuses_a_slice_plan_with_no_frame() -> None:
    genre = _genre_where(lambda data: bool(data.get("register_slice")) and not data.get("canon"))
    built = plan_prefix(genre=genre, seed=_SEED)
    bare = replace(built.plan, register_frame=None)
    with pytest.raises(AssertionError, match="but its plan carries no register frame"):
        run_register_plan(plan=bare, scoring=built.scoring, brief=built.brief, tracer=NULL_TRACER)


def check_a_brief_with_neither_slice_nor_canon_has_no_register_plan() -> None:
    """No `register_slice:` and no `canon:` lock: the register plan is None, and no frame is asked for."""
    plan = SimpleNamespace(register_frame=None, total_bars=8, bar_length=1)
    brief = replace(a_brief(), canon=None, register_slice="")
    assert run_register_plan(plan=plan, scoring=a_scoring(), brief=brief, tracer=NULL_TRACER) is None
