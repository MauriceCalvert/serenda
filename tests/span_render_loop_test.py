"""realizer.span_render_loop: the spun-path Forms' ONE body loop (prelude_voices.md S10 S1.0 C1).

What the loop owns, each pinned so breaking it fails here (E005):

- both spun-path Forms reach it (a structural read of each `render_model_body`), and the probe
  that reads them REJECTS a Form keeping a private loop;
- spans render in bar order, the VM seam carry is threaded span to span, and the spun carry is
  taken from the notes each span RENDERED;
- solo presence READS the plan (S1.0 C7; S1.4 B1): a span whose texture seats its principal T renders its runner
  alone -- the recorder stands in for `realize_spun_delegate` and renders a T span's runner only -- so a solo
  span sounds its FIGURE's voice whichever register leads, and a span seating no voice T sounds whole (the
  planner keys the T seat on the span's START bar -- texture_plan_test);
- refusals: a span with no VM SpanRecipe, a span with no planned texture, a span that renders a note in a
  voice its texture seats T (never render-and-drop), and a brief without `realizer: vm`.

`realize_span` and `next_spun_carry` are replaced by recorders, so the wiring is what is tested,
not the spun engine (which its own suites cover; the runner-alone render is spun_runner_alone_test's).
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
    """Stands in for `realize_span` / `next_spun_carry`: a note per bar in each voice the span's texture does
    not seat T (voice 0 above voice 1) -- a T span its runner alone, as `realize_spun_delegate` renders it;
    *leaky*, every voice whatever the texture, the render-and-drop S1.4 B1 retired -- the VM carry named for
    the span that produced it, the spun carry naming the voices it saw."""

    def __init__(self, *, leaky: bool = False) -> None:
        self.leaky = leaky
        self.rendered: list[int] = []
        self.vm_carry_in: dict[int, object] = {}
        self.spun_carry_in: dict[int, object] = {}

    def realize_span(self, *, spec, carry, spun_carry, **_kwargs):
        self.rendered.append(spec.start_bar)
        self.vm_carry_in[spec.start_bar] = carry
        self.spun_carry_in[spec.start_bar] = spun_carry
        resting = frozenset() if self.leaky else spec.texture.tacet_voices
        notes = [a_note(pitch=pitch, onset=(bar - 1) * _BAR, voice=voice)
                 for bar in range(spec.start_bar, spec.start_bar + spec.bars)
                 for voice, pitch in ((0, 72), (1, 48)) if voice not in resting]
        return notes, f"vm-carry-after-{spec.start_bar}"

    @staticmethod
    def next_spun_carry(*, notes, spec):
        return ("spun-carry", spec.start_bar, tuple(sorted({n.voice for n in notes})))


def _span(*, start: int, bars: int, lead_role: str = "soprano", solo: bool = False) -> FigurationSpec:
    """A dialogue span with its planned texture: the runner and the principal by the span's rank roles, the
    principal seated T on a solo span -- as the texture planner stamps it."""
    spec = replace(a_figuration_spec(start_bar=start, bars=bars, lead_role=lead_role), figure_family="spun_dialogue")
    roles = span_roles(spec=spec, layout=voice_layout.from_scoring(scoring=a_scoring()))
    return replace(spec, texture=seated_texture(
        runner_voice=roles.fig_voice, principal_voice=roles.walk_voice, family="spun_dialogue",
        cause="solo" if solo else "spin", principal_tacet=solo))


def _render(monkeypatch, *, figurations, leaky: bool = False):
    rec = _Recorder(leaky=leaky)
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    monkeypatch.setattr(loop, "next_spun_carry", rec.next_spun_carry)
    plan = a_plan(figurations=figurations, total_bars=10)
    resolved = ResolvedPlan(span_recipes={f.start_bar: None for f in figurations}, recipes={})
    notes, counts = loop.render_spans(
        plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR, metre=(4, 4), tracer=NULL_TRACER)
    return rec, notes, counts


@pytest.mark.parametrize("lead_role, figure_voice", [("soprano", 0), ("bass", 1)])
def check_a_solo_span_sounds_its_figure_voice_alone_and_a_sounding_span_is_whole(
        monkeypatch, lead_role: str, figure_voice: int) -> None:
    figurations = [
        _span(start=5, bars=3),                                    # no T seat: sounds whole
        _span(start=3, bars=2, lead_role=lead_role, solo=True),    # a solo span, its principal seated T
        _span(start=1, bars=2),
    ]
    rec, notes, counts = _render(monkeypatch, figurations=figurations)
    assert rec.rendered == [1, 3, 5], "spans render in bar order"
    solo_voices = {n.voice for n in notes if 2 * _BAR <= n.onset < 4 * _BAR}
    assert solo_voices == {figure_voice}, f"a {lead_role}-led solo sounds the figure voice {figure_voice} alone"
    whole = [n for n in notes if n.onset >= 4 * _BAR]
    assert len(whole) == 6, "a span seating no voice T sounds whole"
    expected_solo = tuple(2 if v == figure_voice else 0 for v in (0, 1))
    assert counts == {1: (2, 2), 3: expected_solo, 5: (3, 3)}


def check_the_carries_thread_span_to_span_and_the_spun_carry_is_the_rendered_notes(monkeypatch) -> None:
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2, lead_role="bass", solo=True), _span(start=5, bars=2)]
    rec, _notes, _counts = _render(monkeypatch, figurations=figurations)
    assert rec.vm_carry_in[1] == empty_carry()
    assert rec.vm_carry_in[3] == "vm-carry-after-1"
    assert rec.vm_carry_in[5] == "vm-carry-after-3"
    assert rec.spun_carry_in[3] == ("spun-carry", 1, (0, 1))
    assert rec.spun_carry_in[5] == ("spun-carry", 3, (1,)), (
        "the carry into bar 5 must be built from the notes the solo span RENDERED (its runner, voice 1, alone)")


@pytest.mark.parametrize("lead_role", ["soprano", "bass"])
def check_a_span_rendering_a_note_in_a_tacet_voice_is_refused(monkeypatch, lead_role: str) -> None:
    """Must-reject: a stand-in family that renders the pair on a T span (the render-and-drop S1.4 B1 retired) is
    refused by name -- the loop never drops a note, it asserts none lies in a T voice."""
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2, lead_role=lead_role, solo=True)]
    with pytest.raises(AssertionError, match="span at bar 3 rendered notes in voices .* a T seat is never rendered"):
        _render(monkeypatch, figurations=figurations, leaky=True)


def check_a_leaky_family_on_spans_seating_no_voice_t_is_accepted(monkeypatch) -> None:
    """The leaky stand-in's counterpart: rendering every voice is right where no voice is T."""
    _rec, notes, _counts = _render(monkeypatch, figurations=[_span(start=1, bars=2)], leaky=True)
    assert {n.voice for n in notes} == {0, 1}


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
