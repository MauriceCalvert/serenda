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
- the companion thread (S10 S1.5a, R): the loop computes each span's seed from the state the span before it left
  and hands THAT seed to `realize_span` (the recorder captures it); `thread_companions=True` hands span k the state
  span k-1 returned, False the EMPTY state every time; a decision other than NONE is traced flat (`L2c companion`)
  and rides the span's tally for the tree's realise leaf, NONE traces nothing.

`realize_span`, `span_close` and `companion_seed` are replaced by recorders, so the wiring is what is tested,
not the spun engine (which its own suites cover; the runner-alone render is spun_runner_alone_test's, the seed rule
companion_state_test's).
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
from realizer.companion_state import (EMPTY_COMPANION_STATE, NO_SEED, OUT_OF_LANE, CompanionClose, CompanionSeed,
                                      CompanionState)
from realizer.realize_plan import ResolvedPlan
from realizer.seam_carry import empty_carry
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
    """Stands in for `realize_span` / `span_close` / `companion_seed`: a note per bar in each voice the span's
    texture does not seat T (voice 0 above voice 1) -- a T span its runner alone, as `realize_spun_delegate` renders
    it; *leaky*, every voice whatever the texture, the render-and-drop S1.4 B1 retired -- the close naming the span
    that produced it, the voice count it was built over and the voices it saw, and a companion state closing the
    span's principal at its last bar. The seed is the one *seeds* names for the span's start (NONE elsewhere),
    whatever the state it is handed, which it records."""

    def __init__(self, *, leaky: bool = False, seeds: dict[int, CompanionSeed] | None = None) -> None:
        self.leaky = leaky
        self.seeds = seeds or {}
        self.rendered: list[int] = []
        self.carry_in: dict[int, object] = {}
        self.state_in: dict[int, CompanionState] = {}
        self.seed_in: dict[int, CompanionSeed] = {}
        self.state_out: dict[int, CompanionState] = {}

    def realize_span(self, *, spec, carry, seed, **_kwargs):
        self.rendered.append(spec.start_bar)
        self.carry_in[spec.start_bar] = carry
        self.seed_in[spec.start_bar] = seed
        resting = frozenset() if self.leaky else spec.texture.tacet_parts
        notes = [a_note(pitch=pitch, onset=(bar - 1) * _BAR, voice=voice)
                 for bar in range(spec.start_bar, spec.start_bar + spec.bars)
                 for voice, pitch in ((0, 72), (1, 48)) if voice not in resting]
        self.state_out[spec.start_bar] = CompanionState(closes=(CompanionClose(
            voice=spec.texture.principal, klass="principal", bar=spec.start_bar + spec.bars - 1, midi=48),))
        return notes, self.state_out[spec.start_bar]

    @staticmethod
    def span_close(*, notes, spec, voice_count):
        return ("close", spec.start_bar, voice_count, tuple(sorted({n.voice for n in notes})))

    def companion_seed(self, *, state, spec, scoring):
        self.state_in[spec.start_bar] = state
        return self.seeds.get(spec.start_bar, NO_SEED)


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


def _render(monkeypatch, *, figurations, leaky: bool = False, thread: bool = False,
            seeds: dict[int, CompanionSeed] | None = None, tracer=NULL_TRACER, voice_count: int = 2):
    rec = _Recorder(leaky=leaky, seeds=seeds)
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    monkeypatch.setattr(loop, "span_close", rec.span_close)
    monkeypatch.setattr(loop, "companion_seed", rec.companion_seed)
    plan = a_plan(figurations=figurations, total_bars=10, voice_count=voice_count)
    resolved = ResolvedPlan(span_recipes={f.start_bar: None for f in figurations}, recipes={})
    notes, counts = loop.render_spans(
        plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR, metre=(4, 4), tracer=tracer,
        thread_companions=thread)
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
    built over the plan's voices -- one carry, whatever each span's family reads of it (`seam_carry.spun_prior`,
    seam_carry_test). Must-reject (the 3-voice plan): a loop that builds the carry over a fixed two voices."""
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
                          metre=(4, 4), tracer=NULL_TRACER, thread_companions=False)


def check_a_span_with_no_planned_texture_is_refused(monkeypatch) -> None:
    rec = _Recorder()
    monkeypatch.setattr(loop, "realize_span", rec.realize_span)
    figurations = [_span(start=1, bars=2), replace(_span(start=3, bars=2), texture=None)]
    plan = a_plan(figurations=figurations, total_bars=10)
    resolved = ResolvedPlan(span_recipes={1: None, 3: None}, recipes={})
    with pytest.raises(AssertionError, match="span at bar 3 carries no planned texture"):
        loop.render_spans(plan=plan, resolved=resolved, scoring=a_scoring(), bar_length=_BAR,
                          metre=(4, 4), tracer=NULL_TRACER, thread_companions=False)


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
    monkeypatch.setattr(loop, "companion_seed", rec.companion_seed)
    with pytest.raises(AssertionError, match=re.escape(
            "the span at bar 3 seats sounding secondaries [1]: secondaries are planned from T1 and rendered from S3a")):
        loop.render_spans(plan=a_plan(figurations=figurations, total_bars=10, voice_count=3),
                          resolved=ResolvedPlan(span_recipes={1: None, 3: None}, recipes={}), scoring=a_scoring(),
                          bar_length=_BAR, metre=(4, 4), tracer=NULL_TRACER, thread_companions=False)
    assert rec.rendered == [1] and 3 not in rec.state_in, "the refused span reached neither its seed nor its render"
    resting = [_span(start=1, bars=2), _with_secondary(start=3, role="T", material="rest")]
    accepted, _notes, _counts = _render(monkeypatch, figurations=resting, voice_count=3)
    assert accepted.rendered == [1, 3]


@pytest.mark.parametrize("thread", [True, False])
def check_the_companion_state_threads_only_behind_the_gate(monkeypatch, thread: bool) -> None:
    """thread_companions=True hands span k the state span k-1's render returned; False hands every span the EMPTY
    state (production until S1.5a's B). The first span always starts from the EMPTY state."""
    figurations = [_span(start=1, bars=2), _span(start=3, bars=2), _span(start=5, bars=2)]
    rec, _notes, _counts = _render(monkeypatch, figurations=figurations, thread=thread)
    assert rec.state_out[1] != EMPTY_COMPANION_STATE, "the recorder's state must differ from EMPTY, or this is vacuous"
    assert rec.state_in[1] == EMPTY_COMPANION_STATE
    expected = ({3: rec.state_out[1], 5: rec.state_out[3]} if thread
                else {3: EMPTY_COMPANION_STATE, 5: EMPTY_COMPANION_STATE})
    assert {start: rec.state_in[start] for start in (3, 5)} == expected


def check_realize_span_is_handed_the_seed_the_loop_computed_and_the_decision_is_traced(monkeypatch) -> None:
    """The seed companion_seed returns is the one realize_span receives; a decision other than NONE prints one flat
    `L2c companion` line and rides the span's tally (the tree's realise leaf); NONE prints nothing."""
    declined = CompanionSeed(decision=OUT_OF_LANE, pos=None)
    tracer = _Lines()
    rec, _notes, counts = _render(monkeypatch, figurations=[_span(start=1, bars=2), _span(start=3, bars=2)],
                                  seeds={3: declined}, tracer=tracer)
    assert rec.seed_in == {1: NO_SEED, 3: declined}
    assert tracer.lines == ["L2c companion b3 v1 unseeded (out_of_lane)"]
    assert (counts[1].seed, counts[1].companion_label) == (NO_SEED, "")
    assert (counts[3].seed, counts[3].companion_label) == (declined, "v1 unseeded (out_of_lane)")


def check_a_brief_without_the_vm_realizer_is_refused() -> None:
    brief = replace(a_brief(), realizer="legacy")
    with pytest.raises(AssertionError, match="composes only under `realizer: vm`"):
        resolved_plan(brief=brief, plan=a_plan())
