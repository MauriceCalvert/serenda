"""realizer.span_render_loop: the spun-path Forms' ONE body loop (prelude_voices.md S10 S1.0 C1).

What the loop owns, each pinned so breaking it fails here (E005):

- both spun-path Forms reach it (a structural read of each `render_model_body`), and the probe
  that reads them REJECTS a Form keeping a private loop;
- spans render in bar order, the VM seam carry is threaded span to span, and the spun carry is
  taken AFTER the solo drop, from the notes that survive it;
- the solo drop READS the plan (S1.0 C7): a span keeps every voice its texture does not mark
  `dropped_after_render`, so a solo span keeps its FIGURE's voice whichever register leads, and an unmarked
  span is kept whole (the planner keys the mark on the span's START bar -- texture_plan_test);
- refusals: a span with no VM SpanRecipe, and a brief without `realizer: vm`.

`realize_span` and `next_spun_carry` are replaced by recorders, so the wiring is what is tested,
not the spun engine (which its own suites cover).
"""
import ast
import inspect
from dataclasses import replace
from fractions import Fraction

import pytest

import composition_model.device_schedule_model as device_schedule_model
import composition_model.prelude_arch as prelude_arch
import realizer.span_render_loop as loop
from common import voice_layout
from common.domain import FigurationSpec
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_brief, a_figuration_spec, a_note, a_plan, a_scoring
from composition_model.device_schedule_vm_route import resolved_plan
from realizer.realize_plan import ResolvedPlan
from realizer.realize_seam import empty_carry
from register.span_frame import span_roles
from tracer import NULL_TRACER

_BAR: Fraction = Fraction(1)


def _calls_in(source: str, method: str) -> set[str]:
    """The names every call inside each function called *method* reaches (`f(...)` or `x.f(...)`)."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef) and node.name == method:
            for call in (n for n in ast.walk(node) if isinstance(n, ast.Call)):
                func = call.func
                names.add(func.id if isinstance(func, ast.Name) else getattr(func, "attr", ""))
    return names


def check_both_spun_path_forms_render_through_the_shared_loop() -> None:
    for module in (device_schedule_model, prelude_arch):
        called: set[str] = _calls_in(inspect.getsource(module), "render_model_body")
        assert "render_spans" in called, f"{module.__name__}.render_model_body does not reach render_spans"
        assert "realize_span" not in called, f"{module.__name__} still renders spans itself"


def check_the_structural_probe_rejects_a_private_loop() -> None:
    private = (
        "class M:\n"
        "    def render_model_body(self, plan):\n"
        "        for fg in plan.figurations:\n"
        "            realize_span(spec=fg)\n"
    )
    assert "render_spans" not in _calls_in(private, "render_model_body")


class _Recorder:
    """Stands in for `realize_span` / `next_spun_carry`: two notes per bar (voice 0 above voice 1),
    the VM carry named for the span that produced it, the spun carry naming the voices it saw."""

    def __init__(self) -> None:
        self.rendered: list[int] = []
        self.vm_carry_in: dict[int, object] = {}
        self.spun_carry_in: dict[int, object] = {}

    def realize_span(self, *, spec, carry, spun_carry, **_kwargs):
        self.rendered.append(spec.start_bar)
        self.vm_carry_in[spec.start_bar] = carry
        self.spun_carry_in[spec.start_bar] = spun_carry
        notes = [a_note(pitch=pitch, onset=(bar - 1) * _BAR, voice=voice)
                 for bar in range(spec.start_bar, spec.start_bar + spec.bars)
                 for voice, pitch in ((0, 72), (1, 48))]
        return notes, f"vm-carry-after-{spec.start_bar}"

    @staticmethod
    def next_spun_carry(*, notes, spec):
        return ("spun-carry", spec.start_bar, tuple(sorted({n.voice for n in notes})))


def _span(*, start: int, bars: int, lead_role: str = "soprano", solo: bool = False) -> FigurationSpec:
    """A dialogue span with its planned texture: the runner and the principal by the span's rank roles, the
    principal marked dropped on a solo span -- as the texture planner stamps it."""
    spec = replace(a_figuration_spec(start_bar=start, bars=bars, lead_role=lead_role), figure_family="spun_dialogue")
    roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=a_scoring()))
    return replace(spec, texture=seated_texture(
        runner_voice=roles.fig_voice, principal_voice=roles.walk_voice, family="spun_dialogue",
        cause="solo" if solo else "spin", principal_dropped=solo))


def _render(monkeypatch, *, figurations):
    rec = _Recorder()
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    monkeypatch.setattr(loop, "next_spun_carry", rec.next_spun_carry)
    plan = a_plan(figurations=figurations, total_bars=10)
    resolved = ResolvedPlan(span_recipes={f.start_bar: None for f in figurations}, recipes={})
    notes, counts = loop.render_spans(
        plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR, metre=(4, 4), tracer=NULL_TRACER)
    return rec, notes, counts


@pytest.mark.parametrize("lead_role, figure_voice", [("soprano", 0), ("bass", 1)])
def check_a_solo_span_keeps_its_figure_voice_and_an_unmarked_span_is_whole(
        monkeypatch, lead_role: str, figure_voice: int) -> None:
    figurations = [
        _span(start=5, bars=3),                                    # unmarked: kept whole
        _span(start=3, bars=2, lead_role=lead_role, solo=True),    # a solo span, its principal marked dropped
        _span(start=1, bars=2),
    ]
    rec, notes, counts = _render(monkeypatch, figurations=figurations)
    assert rec.rendered == [1, 3, 5], "spans render in bar order"
    solo_voices = {n.voice for n in notes if 2 * _BAR <= n.onset < 4 * _BAR}
    assert solo_voices == {figure_voice}, f"a {lead_role}-led solo keeps the figure voice {figure_voice}"
    kept_whole = [n for n in notes if n.onset >= 4 * _BAR]
    assert len(kept_whole) == 6, "an unmarked span is kept whole"
    expected_solo = tuple(2 if v == figure_voice else 0 for v in (0, 1))
    assert counts == {1: (2, 2), 3: expected_solo, 5: (3, 3)}


def check_the_carries_thread_span_to_span_and_the_spun_carry_is_taken_after_the_drop(monkeypatch) -> None:
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2, lead_role="bass", solo=True), _span(start=5, bars=2)]
    rec, _notes, _counts = _render(monkeypatch, figurations=figurations)
    assert rec.vm_carry_in[1] == empty_carry()
    assert rec.vm_carry_in[3] == "vm-carry-after-1"
    assert rec.vm_carry_in[5] == "vm-carry-after-3"
    assert rec.spun_carry_in[3] == ("spun-carry", 1, (0, 1))
    assert rec.spun_carry_in[5] == ("spun-carry", 3, (1,)), (
        "the carry into bar 5 must be built from the solo span's SURVIVING notes (voice 1 only)")


def check_a_span_with_no_span_recipe_is_refused(monkeypatch) -> None:
    rec = _Recorder()
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2)]
    plan = a_plan(figurations=figurations, total_bars=10)
    resolved = ResolvedPlan(span_recipes={1: None}, recipes={})
    with pytest.raises(AssertionError, match="bar 3 .* has no VM SpanRecipe"):
        loop.render_spans(plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR,
                          metre=(4, 4), tracer=NULL_TRACER)


def check_a_span_with_no_planned_texture_is_refused(monkeypatch) -> None:
    rec = _Recorder()
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    figurations = [_span(start=1, bars=2), replace(_span(start=3, bars=2), texture=None)]
    plan = a_plan(figurations=figurations, total_bars=10)
    resolved = ResolvedPlan(span_recipes={1: None, 3: None}, recipes={})
    with pytest.raises(AssertionError, match="span at bar 3 carries no planned texture"):
        loop.render_spans(plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR,
                          metre=(4, 4), tracer=NULL_TRACER)


def check_a_brief_without_the_vm_realizer_is_refused() -> None:
    brief = replace(a_brief(), realizer="legacy")
    with pytest.raises(AssertionError, match="composes only under `realizer: vm`"):
        resolved_plan(brief=brief, plan=a_plan())
