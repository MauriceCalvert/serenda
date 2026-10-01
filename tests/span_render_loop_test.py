"""realizer.span_render_loop: the spun-path Forms' ONE body loop (prelude_voices.md S10 S1.0 C1).

What the loop owns, each pinned so breaking it fails here (E005):

- both spun-path Forms reach it (a structural read of each `render_model_body`), and the probe
  that reads them REJECTS a Form keeping a private loop;
- spans render in bar order, and the ONE seam carry (S10 S1.5b R0) is threaded span to span: the first span is
  handed the EMPTY carry, span k the close (`span_close`) of the notes span k-1 RENDERED;
- solo presence READS the plan (S1.0 C7; S1.4 B1): a span whose texture seats its principal T renders its runner
  alone -- the recorder stands in for `realize_spun_delegate` and renders a T span's runner only -- so a solo
  span sounds its FIGURE's voice whichever register leads, and a span seating no voice T sounds whole (the
  planner keys the T seat on the span's START bar -- texture_plan_test);
- refusals: a span with no VM SpanRecipe, a span with no planned texture, a span whose texture seats a sounding
  SECONDARY (no render voices one before S3a; refused before its render), a span that renders a note in a
  voice its texture seats T (never render-and-drop), and a brief without `realizer: vm`;
- the line plan's lines (docs/Tier3_Design/figure_memory.md S6, S7.5): each span's emitted lines are traced flat
  under the `L2s` tag and ride its tally (`SpanTally(voices, lines)`), which the tree's realise leaf prints as its
  children. No companion thread runs: the loop hands `realize_span` the carry alone (a structural read, with a
  must-reject).

`realize_span` and `span_close` are replaced by recorders, so the wiring is what is tested, not the spun engine
(which its own suites cover; the emitted render is spun_emit_test's, the runner-alone plan spun_runner_alone_test's).
"""
import ast
import inspect
import re
from dataclasses import replace
from fractions import Fraction

import pytest

import composition_model.device_schedule_model as device_schedule_model
import composition_model.prelude_arch as prelude_arch
import realizer.span_render_loop as loop
from common.domain import FigurationSpec, GestureCell
from common.domain_span_texture import SeatRole, SpanTexture
from common.testing.dto_builders import (a_brief, a_figuration_spec, a_note, a_plan, a_scoring, a_seat_targets,
                                         a_textured)
from composition_model.device_schedule_vm_route import resolved_plan
from device_schedule.device_schedule_plan_tree_block import _realise_leaf
from realizer.realize_plan import ResolvedPlan
from realizer.seam_carry import empty_carry
from realizer.spun_request import SpunEmit
from register.span_frame import seat_target
from tracer import NULL_TRACER, NullTracer

_BAR: Fraction = Fraction(1)
# A dialogue span carries its drawn cell, as the planner stamps every spun span: the loop's real `span_close` (the
# refusal tests below do not replace it) asserts a spun family's span carries one.
_CELL: GestureCell = GestureCell(intervals=(2, 2), durations=(Fraction(1, 16),) * 3)
_INNER_TARGET: int = 60   # a secondary's seat target: stated, as no selector names an inner part (K4 item 49)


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
    """Stands in for `realize_span` / `span_close`: a note per bar in each voice the span's texture does not seat T
    (voice 0 above voice 1) -- a T span its runner alone, as `realize_spun_delegate` renders it; *leaky*, every voice
    whatever the texture, the render-and-drop S1.4 B1 retired -- with the lines *lines* names for the span's start,
    and the close naming the span that produced it, the voice count it was built over and the voices it saw. It
    records the carry and every other argument each span was handed."""

    def __init__(self, *, leaky: bool = False, lines: dict[int, tuple[str, ...]] | None = None) -> None:
        self.leaky = leaky
        self.lines = lines or {}
        self.rendered: list[int] = []
        self.carry_in: dict[int, object] = {}
        self.kwargs_in: dict[int, frozenset[str]] = {}

    def realize_span(self, *, spec, carry, **kwargs):
        self.rendered.append(spec.start_bar)
        self.carry_in[spec.start_bar] = carry
        self.kwargs_in[spec.start_bar] = frozenset(kwargs)
        resting = frozenset() if self.leaky else spec.texture.tacet_parts
        notes = [a_note(pitch=pitch, onset=(bar - 1) * _BAR, voice=voice)
                 for bar in range(spec.start_bar, spec.start_bar + spec.bars)
                 for voice, pitch in ((0, 72), (1, 48)) if voice not in resting]
        return SpunEmit(notes=tuple(notes), lines=self.lines.get(spec.start_bar, ()))

    @staticmethod
    def span_close(*, notes, spec, voice_count):
        return ("close", spec.start_bar, voice_count, tuple(sorted({n.voice for n in notes})))


class _Lines(NullTracer):
    """A tracer that keeps the flat decision lines."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


def _span(*, start: int, bars: int, lead_part: int = 0, solo: bool = False) -> FigurationSpec:
    """A dialogue span with its planned texture: the runner its lead part and the principal the other, the
    principal seated T on a solo span -- as the texture planner stamps it."""
    spec = replace(a_figuration_spec(start_bar=start, bars=bars, lead_part=lead_part), figure_family="spun_dialogue",
                   spun_cell=_CELL)
    return a_textured(spec=spec, scoring=a_scoring(), tacet=solo)


def _render(monkeypatch, *, figurations, leaky: bool = False, tracer=NULL_TRACER, voice_count: int = 2,
            lines: dict[int, tuple[str, ...]] | None = None):
    rec = _Recorder(leaky=leaky, lines=lines)
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    monkeypatch.setattr(loop, "span_close", rec.span_close)
    plan = a_plan(figurations=figurations, total_bars=10, voice_count=voice_count)
    resolved = ResolvedPlan(span_recipes={f.start_bar: None for f in figurations}, recipes={})
    notes, counts = loop.render_spans(
        plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR, metre=(4, 4), tracer=tracer)
    return rec, notes, counts


@pytest.mark.parametrize("lead_part, figure_voice", [(0, 0), (1, 1)], ids=["soprano", "bass"])
def check_a_solo_span_sounds_its_figure_voice_alone_and_a_sounding_span_is_whole(
        monkeypatch, lead_part: int, figure_voice: int) -> None:
    figurations = [
        _span(start=5, bars=3),                                    # no T seat: sounds whole
        _span(start=3, bars=2, lead_part=lead_part, solo=True),    # a solo span, its principal seated T
        _span(start=1, bars=2),
    ]
    rec, notes, counts = _render(monkeypatch, figurations=figurations)
    assert rec.rendered == [1, 3, 5], "spans render in bar order"
    solo_voices = {n.voice for n in notes if 2 * _BAR <= n.onset < 4 * _BAR}
    assert solo_voices == {figure_voice}, f"a solo led by part {lead_part} sounds the figure voice {figure_voice} alone"
    whole = [n for n in notes if n.onset >= 4 * _BAR]
    assert len(whole) == 6, "a span seating no voice T sounds whole"
    expected_solo = tuple(2 if v == figure_voice else 0 for v in (0, 1))
    assert {start: tally.voices for start, tally in counts.items()} == {1: (2, 2), 3: expected_solo, 5: (3, 3)}


@pytest.mark.parametrize("voice_count", [2, 3])
def check_the_seam_carry_threads_span_to_span_from_the_rendered_notes(monkeypatch, voice_count: int) -> None:
    """The first span is handed the EMPTY carry over the PLAN's voices; span k the close of what span k-1 RENDERED,
    built over the plan's voices -- one carry, which only a pedal span reads (its seam log, seam_carry_test).
    Must-reject (the 3-voice plan): a loop that builds the carry over a fixed two voices."""
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2, lead_part=1, solo=True), _span(start=5, bars=2)]
    rec, _notes, _counts = _render(monkeypatch, figurations=figurations, voice_count=voice_count)
    assert rec.carry_in[1] == empty_carry(voice_count=voice_count)
    assert rec.carry_in[3] == ("close", 1, voice_count, (0, 1))
    assert rec.carry_in[5] == ("close", 3, voice_count, (1,)), (
        "the carry into bar 5 must be built from the notes the solo span RENDERED (its runner, voice 1, alone)")


@pytest.mark.parametrize("lead_part", [0, 1], ids=["soprano", "bass"])
def check_a_span_rendering_a_note_in_a_tacet_voice_is_refused(monkeypatch, lead_part: int) -> None:
    """Must-reject: a stand-in family that renders the pair on a T span (the render-and-drop S1.4 B1 retired) is
    refused by name -- the loop never drops a note, it asserts none lies in a T voice."""
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2, lead_part=lead_part, solo=True)]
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


def _with_secondary(*, start: int, role: str, material: str) -> FigurationSpec:
    """A three-part dialogue span: the runner v0, a secondary v1 seated *role* / *material*, the principal v2, the
    outer seats at their parts' seat targets and the secondary at a stated one (an inner part's derives from its
    drawn home, K7; no reader here)."""
    targets = a_seat_targets(voice_count=3)
    seats = (SeatRole(part=0, role="R", klass="runner", material="figure", cause="spin",
                      target=seat_target(seats=targets, part=0, above_runner=False)),
             SeatRole(part=1, role=role, klass="secondary", material=material, cause="spin", target=_INNER_TARGET),
             SeatRole(part=2, role="C", klass="principal", material="peer", cause="spin",
                      target=seat_target(seats=targets, part=2, above_runner=False)))
    return replace(_span(start=start, bars=2), texture=SpanTexture(
        seats=seats, principal_family="spun_dialogue", strike_rule="runner_strong_onsets_and_drawn_slots",
        runner_above=True))


def check_a_span_seating_a_sounding_secondary_is_refused_before_it_renders(monkeypatch) -> None:
    """Must-reject (nvoice_parts.md, the harvested S2.14): secondaries are planned from T1 and voiced by no render
    before S3a, so a span whose texture seats one sounding (H, held) is refused by name BEFORE its render -- the span
    before it rendered, it did not. The accept half: a T secondary (a structural rest) renders."""
    figurations = [_span(start=1, bars=2), _with_secondary(start=3, role="H", material="held")]
    rec = _Recorder()
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    monkeypatch.setattr(loop, "span_close", rec.span_close)
    with pytest.raises(AssertionError, match=re.escape(
            "the span at bar 3 seats sounding secondaries [1]: secondaries are planned from T1 and rendered from S3a")):
        loop.render_spans(plan=a_plan(figurations=figurations, total_bars=10, voice_count=3),
                          resolved=ResolvedPlan(span_recipes={1: None, 3: None}, recipes={}), scoring=a_scoring(),
                          bar_length=_BAR, metre=(4, 4), tracer=NULL_TRACER)
    assert rec.rendered == [1], "the refused span never reached its render"
    resting = [_span(start=1, bars=2), _with_secondary(start=3, role="T", material="rest")]
    accepted, _notes, _counts = _render(monkeypatch, figurations=resting, voice_count=3)
    assert accepted.rendered == [1, 3]


def check_the_loop_hands_each_span_the_carry_and_no_seed(monkeypatch) -> None:
    """No companion thread runs (figure_memory.md S6 deletes it): every span is handed the carry and the render's
    own arguments, never a seed or a companion state, and a span emitting no line traces nothing flat."""
    tracer = _Lines()
    rec, _notes, _counts = _render(monkeypatch, figurations=[_span(start=1, bars=2), _span(start=3, bars=2)],
                                   tracer=tracer)
    handed = rec.kwargs_in[1] | rec.kwargs_in[3]
    assert handed == {"resolved", "scoring", "bar_length", "metre", "harmonic_grid", "tracer"}, sorted(handed)
    assert tracer.lines == [], "a span emitting no line traces nothing flat"


def check_the_loop_threads_no_companion_seed_into_its_source() -> None:
    """Structural: the loop's source names no companion thread. Must-reject: the same probe on a loop that seeds."""
    def seeds(source: str) -> bool:
        return any(name in source for name in ("companion_seed", "thread_companions", "CompanionState"))

    assert not seeds(inspect.getsource(loop))
    assert seeds("seed = companion_seed(state=companion, spec=fg, scoring=scoring)")


def check_a_brief_without_the_vm_realizer_is_refused() -> None:
    brief = replace(a_brief(), realizer="legacy")
    with pytest.raises(AssertionError, match="composes only under `realizer: vm`"):
        resolved_plan(brief=brief, plan=a_plan())


# ---- the line plan's trace lines (docs/Tier3_Design/figure_memory.md S6, S7.5) -------------------------------------

_PLAN_LINES: dict[int, tuple[str, ...]] = {1: ("plan b1 w0 third+0 s1 9", "plan b2 w0 tail+0"), 3: ()}


def check_a_spans_plan_lines_are_traced_flat_and_ride_its_tally(monkeypatch) -> None:
    """Each span's emitted lines are written flat under the `L2s` tag, in order (the arch's only route: it discards
    the tallies), and kept on its tally (the tree's); a span that emits none writes none and keeps none."""
    tracer = _Lines()
    _rec, _notes, counts = _render(monkeypatch, figurations=[_span(start=1, bars=2), _span(start=3, bars=2)],
                                   tracer=tracer, lines=_PLAN_LINES)
    assert tracer.lines == ["L2s plan b1 w0 third+0 s1 9", "L2s plan b2 w0 tail+0"]
    assert {start: tally.lines for start, tally in counts.items()} == _PLAN_LINES


def check_the_realise_leaf_prints_the_tallys_lines_as_its_children() -> None:
    """Tree mode's route (it replaces the flat dump): the realise leaf's children are its span's lines, in order;
    a tally with none leaves the leaf as it was, childless."""
    spec = _span(start=1, bars=2)
    tally = loop.SpanTally(voices=(4, 2), lines=_PLAN_LINES[1])
    leaf = _realise_leaf(spec=spec, counts={1: tally}, multi=False, voice_count=2)
    assert [child.label for child in leaf.children] == list(_PLAN_LINES[1])
    bare = _realise_leaf(spec=spec, counts={1: replace(tally, lines=())}, multi=False, voice_count=2)
    assert bare.children == () and bare.label == leaf.label
