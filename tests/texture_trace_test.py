"""The planned TEXTURE, stated in the trace (prelude_voices.md S4.4 Trace, S10 S1.0 C5; D003): one line per
owner turn, `turn b<s>-<e>  runner v<R> (<cause>) | v<P> <principal> principal`. The cause and the bars are
the TURN's; the principal is stated off every span the turn covers, clipped to the turn -- one material when
one holds throughout, else each run of adjacent spans of one material with its bars (`held b20-23, shadow
b24, suspension b25-27`). The device walk
states its turns as the tree's TEXTURE node (tree mode drops flat lines); prelude_arch states them as flat
`L2p Texture` decisions.

Every expected line here is written by hand from the fixture (or, on real plans, from the plan's own owner
turns and figure families through the hand-written N=2 seat and material tables below) -- never produced by
`turn_line`, the code under test. The fixtures' textures are seated from `PRINCIPAL_BY_FAMILY` (the data the
planner stamps from), never by `plan_texture`. The real plans are compose-free (`common.testing.spun_plans`):
compose's plan prefix, nothing rendered.
"""
import re
from types import SimpleNamespace

import pytest

from common.constants_texture import PRINCIPAL_BY_FAMILY
from common.domain import FigurationSpec, FormalPlan, ResolvedBrief
from common.domain_formation import Formation
from common.domain_span_texture import SeatRole, SpanTexture
from common.domain_owner_schedule import OwnerSchedule, OwnerTurn
from common.testing.dto_builders import a_seat_targets
from common.testing.spun_plans import genres_on, plan_prefix
from composition_model import MODELS
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.device_schedule_tree import emit_plan_tree
from composition_model.prelude_arch import PreludeArchModel, _trace_turns
from device_schedule.device_schedule_plan_tree_texture import texture_node
from planner.texture_plan import turn_line
from realizer.span_render_loop import SpanTally
from register.span_frame import seat_target
from tracer import NullTracer
from tracer_tree import TraceNode

# A span's lead PART and an owner turn's owner are one part (formation part order, K2/K3): the first part
# (the soprano) and, at N=2, the foundation (the bass).
_S: int = 0
_B: int = 1

# At N=2 the owner part IS the runner's voice: the soprano runs v0 over a v1 principal, the bass runs v1
# under a v0 principal (v0 is the upper voice, L004).
_N2_RUNNER_PRINCIPAL: dict[int, tuple[int, int]] = {_S: (0, 1), _B: (1, 0)}
# A D.solo span's principal (S1.0 C7): T, resting -- not rendered (S1.4 B1).
_REST: str = "rest"
# The principal's material per span family (S4.6), written out by hand.
_MATERIAL_OF_FAMILY: dict[str, str] = {
    "spun_corun": "corun",
    "spun_dialogue": "peer", "spun_gesture": "held", "spun_suspension": "suspension",
    "spun_parallel": "shadow", "spun_leapbass": "leap", "pedal": "pedal_holder",
}


# ---- fixtures -----------------------------------------------------------------------------------

def _span(*, start: int, bars: int, lead: int, family: str, texture: SpanTexture | None) -> FigurationSpec:
    return FigurationSpec(start_bar=start, bars=bars, from_key="C", progression=(1,) * bars,
                          lead_part=lead, figure_family=family, texture=texture)


def _textured(*, start: int, bars: int, lead: int, family: str, cause: str) -> FigurationSpec:
    """A span of *family* led by part *lead* with its N=2 texture: the runner on the lead's voice, the family's
    principal on the other, in voice order, the runner above its principal exactly when it leads from the first
    part, every seat carrying *cause* and its part's seat target (K4, the principal lifted above a runner below it,
    K5); a pedal span also a walking holder per bar at phrase index 0 (neither is what a turn line states)."""
    role, material, strike = PRINCIPAL_BY_FAMILY[family]
    runner_voice, principal_voice = _N2_RUNNER_PRINCIPAL[lead]
    runner_above: bool = lead == _S
    seats = a_seat_targets()
    runner = SeatRole(part=runner_voice, role="R", klass="runner", material="figure", cause=cause,
                      target=seat_target(seats=seats, part=runner_voice, above_runner=False))
    principal = SeatRole(part=principal_voice, role=role, klass="principal", material=material, cause=cause,
                         target=seat_target(seats=seats, part=principal_voice, above_runner=not runner_above))
    seats = (runner, principal) if lead == _S else (principal, runner)
    return _span(start=start, bars=bars, lead=lead, family=family,
                 texture=SpanTexture(seats=seats, principal_family=family, strike_rule=strike,
                                     runner_above=runner_above,
                                     holder_by_bar=("walk",) * bars if family == "pedal" else (),
                                     phrase_index=0 if family == "pedal" else None,
                                     drawn_at_bar=start if family == "pedal" else None))


class _Recorder(NullTracer):
    """A tracer that keeps what it is told: the flat decision lines and the trees, in order."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.trees: list[TraceNode] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)

    def trace_tree(self, root: TraceNode, legend: str) -> None:
        self.trees.append(root)


# ---- turn_line ----------------------------------------------------------------------------------

def check_turn_line_states_a_soprano_led_turn() -> None:
    """Soprano-led: the runner is v0, the principal v1 with its material, the turn's bars and cause."""
    turn = OwnerTurn(start=9, bars=2, owner=_S, cause="swap_turn")
    spans = [_textured(start=9, bars=2, lead=_S, family="spun_dialogue", cause="swap_turn")]
    assert turn_line(turn=turn, spans=spans) == "turn b9-10  runner v0 (swap_turn) | v1 peer principal"


def check_turn_line_states_a_bass_led_turn() -> None:
    """Bass-led: the runner is v1 and the principal v0 -- the seats are read, not assumed from voice 0."""
    turn = OwnerTurn(start=12, bars=4, owner=_B, cause="migration")
    spans = [_textured(start=12, bars=4, lead=_B, family="spun_suspension", cause="migration")]
    assert turn_line(turn=turn, spans=spans) == "turn b12-15  runner v1 (migration) | v0 suspension principal"


def check_turn_line_states_the_turns_cause_and_bars_not_the_spans() -> None:
    """A turn that starts inside a span prints ITS cause and bars; the seats keep the cause of the turn the
    span starts in."""
    turn = OwnerTurn(start=7, bars=2, owner=_S, cause="develop")
    spans = [_textured(start=5, bars=4, lead=_S, family="spun_dialogue", cause="spin")]
    assert turn_line(turn=turn, spans=spans) == "turn b7-8  runner v0 (develop) | v1 peer principal"


def check_turn_line_prints_the_hand_off_marks_after_the_cause() -> None:
    """figure_memory.md S5, S7.5: the marks of the hand-off INTO the turn follow its cause, sorted; the census's turn
    regex (`tools/nvoice_parts_ours.py`) reads up to the cause's parenthesis, so it still matches."""
    turn = OwnerTurn(start=9, bars=2, owner=_B, cause="phase", mark=frozenset({"echo"}))
    spans = [_textured(start=9, bars=2, lead=_B, family="spun_dialogue", cause="phase")]
    line = turn_line(turn=turn, spans=spans)
    assert line == "turn b9-10  runner v1 (phase) mark echo | v0 peer principal"
    assert re.match(r"turn b(\d+)-(\d+)\s+runner v(\d+) \((\w+)\)", line)
    several = OwnerTurn(start=9, bars=2, owner=_B, cause="phase", mark=frozenset({"yield", "echo"}))
    assert turn_line(turn=several, spans=spans) == "turn b9-10  runner v1 (phase) mark echo yield | v0 peer principal"


def check_turn_line_states_one_material_once_over_several_spans() -> None:
    """Two dialogue spans under one turn: one material holds throughout, so it is stated once, with no bars."""
    turn = OwnerTurn(start=1, bars=4, owner=_S, cause="spin")
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin"),
             _textured(start=3, bars=2, lead=_S, family="spun_dialogue", cause="spin")]
    assert turn_line(turn=turn, spans=spans) == "turn b1-4  runner v0 (spin) | v1 peer principal"


def check_turn_line_states_each_family_of_a_crossing_turn_clipped_to_the_turn() -> None:
    """A soprano develop turn b2-5 over held b1-2, shadow b3-4 and suspension b5-6: each span's material with
    its bars CLIPPED to the turn, a one-bar part stated by its one bar. The spans come unsorted, and a bass
    span b7-8 outside the turn is not read."""
    turn = OwnerTurn(start=2, bars=4, owner=_S, cause="develop")
    spans = [_textured(start=7, bars=2, lead=_B, family="spun_dialogue", cause="swap_turn"),
             _textured(start=3, bars=2, lead=_S, family="spun_parallel", cause="develop"),
             _textured(start=1, bars=2, lead=_S, family="spun_gesture", cause="spin"),
             _textured(start=5, bars=2, lead=_S, family="spun_suspension", cause="develop")]
    assert turn_line(turn=turn, spans=spans) == (
        "turn b2-5  runner v0 (develop) | v1 held b2, shadow b3-4, suspension b5 principal")


def check_turn_line_states_adjacent_spans_of_one_material_as_one_part() -> None:
    """Held b1-2 and held b3-4, then shadow b5-6: the two held spans are one part, b1-4."""
    turn = OwnerTurn(start=1, bars=6, owner=_S, cause="develop")
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_gesture", cause="develop"),
             _textured(start=3, bars=2, lead=_S, family="spun_gesture", cause="develop"),
             _textured(start=5, bars=2, lead=_S, family="spun_parallel", cause="develop")]
    assert turn_line(turn=turn, spans=spans) == (
        "turn b1-6  runner v0 (develop) | v1 held b1-4, shadow b5-6 principal")


def check_turn_line_restates_a_recurring_material_span_by_span() -> None:
    """Held, shadow, held again: the held spans are not adjacent, so every span is stated -- held twice."""
    turn = OwnerTurn(start=1, bars=6, owner=_S, cause="develop")
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_gesture", cause="develop"),
             _textured(start=3, bars=2, lead=_S, family="spun_parallel", cause="develop"),
             _textured(start=5, bars=2, lead=_S, family="spun_gesture", cause="develop")]
    assert turn_line(turn=turn, spans=spans) == (
        "turn b1-6  runner v0 (develop) | v1 held b1-2, shadow b3-4, held b5-6 principal")


def check_turn_line_does_not_read_a_bare_span_outside_the_turn() -> None:
    """Only a COVERED span must carry a texture: an untextured span after the turn is never read."""
    turn = OwnerTurn(start=1, bars=2, owner=_S, cause="spin")
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin"),
             _span(start=3, bars=2, lead=_S, family="spun_dialogue", texture=None)]
    assert turn_line(turn=turn, spans=spans) == "turn b1-2  runner v0 (spin) | v1 peer principal"


def check_turn_line_refuses_a_covered_span_with_no_texture() -> None:
    bare = _span(start=3, bars=2, lead=_S, family="spun_dialogue", texture=None)
    with pytest.raises(AssertionError, match="the span at bar 3 carries no planned texture to trace"):
        turn_line(turn=OwnerTurn(start=3, bars=2, owner=_S, cause="spin"), spans=[bare])


def check_turn_line_refuses_a_turn_with_an_uncovered_bar() -> None:
    """The turn owns b1-4; the one span covers b1-2."""
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin")]
    with pytest.raises(AssertionError, match=re.escape("the owner turn b1-4 is not covered by the spans it states")):
        turn_line(turn=OwnerTurn(start=1, bars=4, owner=_S, cause="spin"), spans=spans)


def check_turn_line_refuses_a_turn_no_span_covers() -> None:
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin")]
    with pytest.raises(AssertionError, match=re.escape("the owner turn b5-6 is not covered by the spans it states")):
        turn_line(turn=OwnerTurn(start=5, bars=2, owner=_S, cause="spin"), spans=spans)


def check_turn_line_refuses_a_turn_its_spans_cover_twice() -> None:
    """The spans b1-2 and b2-4 both cover bar 2: the turn's four bars are stated as five."""
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin"),
             _textured(start=2, bars=3, lead=_S, family="spun_dialogue", cause="spin")]
    with pytest.raises(AssertionError, match=re.escape("the owner turn b1-4 is not covered by the spans it states")):
        turn_line(turn=OwnerTurn(start=1, bars=4, owner=_S, cause="spin"), spans=spans)


def check_turn_line_refuses_an_overlap_that_hides_a_gap() -> None:
    """The spans b1-2 and b2-3 state four bars for the turn b1-4 -- bar 2 twice and bar 4 never: a count
    of the bars would pass it, so the turn must be TILED."""
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="spin"),
             _textured(start=2, bars=2, lead=_S, family="spun_dialogue", cause="spin")]
    with pytest.raises(AssertionError, match=re.escape("the owner turn b1-4 is not covered by the spans it states")):
        turn_line(turn=OwnerTurn(start=1, bars=4, owner=_S, cause="spin"), spans=spans)


# ---- the TEXTURE tree node ----------------------------------------------------------------------

def _schedule() -> OwnerSchedule:
    """Bars 1-6: a spin, then a develop turn that starts MID-span (b3, inside the b1-4 span), then a
    bass-led migration run over its own span."""
    return OwnerSchedule(turns=(
        OwnerTurn(start=1, bars=2, owner=_S, cause="spin"),
        OwnerTurn(start=3, bars=2, owner=_S, cause="develop"),
        OwnerTurn(start=5, bars=2, owner=_B, cause="migration"),
    ))


def _tree_inputs(*, owner_schedule: OwnerSchedule | None) -> SimpleNamespace:
    """The three TreeInputs fields texture_node reads. The spans are given LAST-FIRST so a node that took
    the i-th span, rather than the spans covering each turn, reads the wrong one."""
    return SimpleNamespace(
        brief=SimpleNamespace(texture="texture_fixture"),
        figurations=(_textured(start=5, bars=2, lead=_B, family="spun_suspension", cause="migration"),
                     _textured(start=1, bars=4, lead=_S, family="spun_dialogue", cause="spin")),
        owner_schedule=owner_schedule)


def check_texture_node_states_one_child_per_owner_turn() -> None:
    """The label names the preset and the turn count; each child is that turn's line off the spans it
    covers, the mid-span develop turn read off the b1-4 span with its own cause and bars."""
    node = texture_node(_tree_inputs(owner_schedule=_schedule()))
    assert node.label == "TEXTURE  texture_fixture  3 owner turns"
    assert [c.label for c in node.children] == [
        "turn b1-2  runner v0 (spin) | v1 peer principal",
        "turn b3-4  runner v0 (develop) | v1 peer principal",
        "turn b5-6  runner v1 (migration) | v0 suspension principal",
    ]
    assert all(c.children == () for c in node.children), "a turn line is a leaf"


def check_texture_node_refuses_a_plan_with_no_owner_schedule() -> None:
    with pytest.raises(AssertionError, match="a device_schedule plan carries its owner schedule"):
        texture_node(_tree_inputs(owner_schedule=None))


# ---- prelude_arch's flat trace ------------------------------------------------------------------

def check_the_arch_traces_one_texture_line_per_owner_turn_in_order() -> None:
    """Four turns over four spans. The b3-6 bass span holds two turns, the second (b5-6) starting mid-span.
    The last turn covers the gather and the tonic spans, given DIFFERENT families here, so it is stated span
    by span -- a line read off only one of them names the wrong principal. (`develop` is not an arch cause:
    OwnerSchedule refuses two adjacent turns of one (owner, cause), so a turn can start inside a span only
    on a cause change.)"""
    spans = [_textured(start=1, bars=2, lead=_S, family="spun_dialogue", cause="phase"),
             _textured(start=3, bars=4, lead=_B, family="spun_dialogue", cause="phase"),
             _textured(start=7, bars=2, lead=_S, family="pedal", cause="phase"),
             _textured(start=9, bars=2, lead=_S, family="spun_gesture", cause="phase")]
    owners = OwnerSchedule(turns=(
        OwnerTurn(start=1, bars=2, owner=_S, cause="phase"),
        OwnerTurn(start=3, bars=2, owner=_B, cause="phase"),
        OwnerTurn(start=5, bars=2, owner=_B, cause="develop"),
        OwnerTurn(start=7, bars=4, owner=_S, cause="phase"),
    ))
    tracer = _Recorder()
    _trace_turns(spans=spans, owners=owners, tracer=tracer)
    assert tracer.lines == [
        "L2p Texture turn b1-2  runner v0 (phase) | v1 peer principal",
        "L2p Texture turn b3-4  runner v1 (phase) | v0 peer principal",
        "L2p Texture turn b5-6  runner v1 (develop) | v0 peer principal",
        "L2p Texture turn b7-10  runner v0 (phase) | v1 pedal_holder b7-8, held b9-10 principal",
    ]
    assert tracer.trees == [], "the arch states its turns as flat lines, never a tree"


# ---- real plans, both spun-path Forms -----------------------------------------------------------

# Compose-free: compose's plan prefix (common.testing.spun_plans), one seed, every live genre on each Form
# that requires a texture -- chosen by Form from data/genres, never named (M010).
_SEED: int = 1


def _traced_plan(genre: str, seed: int, tracer: _Recorder) -> tuple[ResolvedBrief, FormalPlan, Formation]:
    """The plan prefix with *tracer* wired into the plan, so the model's flat decisions are kept, and the
    formation its scoring carries (the tree names the parts by its words)."""
    built = plan_prefix(genre=genre, seed=seed, tracer=tracer)
    assert built.scoring.formation is not None, (genre, seed)
    return built.brief, built.plan, built.scoring.formation


def _material_runs(plan: FormalPlan, turn: OwnerTurn) -> list[tuple[int, int, str]]:
    """The turn's bars, each given the material of the family of the one span covering it (hand table) --
    `rest` where the span's texture seats its principal T (a D.solo span, S1.0 C7; S1.4 B1) -- run-
    length encoded: (first bar, last bar, material) per maximal run of one material."""
    runs: list[tuple[int, int, str]] = []
    for bar in range(turn.start, turn.start + turn.bars):
        covering = [f for f in plan.figurations if f.start_bar <= bar < f.start_bar + f.bars]
        assert len(covering) == 1, (bar, [f.start_bar for f in covering])
        texture = covering[0].texture
        assert texture is not None, (bar, covering[0].start_bar)
        material = (_REST if texture.tacet_parts else _MATERIAL_OF_FAMILY[str(covering[0].figure_family)])
        if runs and runs[-1][2] == material:
            runs[-1] = (runs[-1][0], bar, material)
            continue
        runs.append((bar, bar, material))
    return runs


def _expected_lines(plan: FormalPlan) -> list[str]:
    """Each owner turn's line, derived by hand, bar by bar: the N=2 seats of its owner, its cause and bars, the
    hand-off marks the echo stamp set on it (figure_memory.md S5, sorted; none on an unmarked turn), and its runs of
    one principal material -- one run stated as its material alone, several as each run's material and bars
    (`b<first>` for a one-bar run)."""
    lines: list[str] = []
    for t in plan.owner_schedule.turns:
        runner, principal = _N2_RUNNER_PRINCIPAL[t.owner]
        runs = _material_runs(plan, t)
        materials = (runs[0][2] if len(runs) == 1
                     else ", ".join(f"{m} b{a}" + (f"-{z}" if z > a else "") for a, z, m in runs))
        marks = f" mark {' '.join(sorted(t.mark))}" if t.mark else ""
        marks += "" if t.co_owner is None else f" co v{t.co_owner}"   # a co-run turn names its co-owner (A3b)
        lines.append(f"turn b{t.start}-{t.start + t.bars - 1}  runner v{runner} ({t.cause}){marks} | "
                     f"v{principal} {materials} principal")
    return lines


def _nodes(node: TraceNode) -> list[TraceNode]:
    return [node, *(n for c in node.children for n in _nodes(c))]


def check_the_texture_forms_are_the_two_spun_path_forms() -> None:
    """The Forms that require a texture are the device walk (tree) and the arch (flat lines): a third one
    joining must decide where its turns are traced, so it fails here first."""
    assert {m.name for m in MODELS.values() if m.requires_texture} == {
        DeviceScheduleModel.name, PreludeArchModel.name}


def check_a_real_device_schedule_plan_tree_has_one_texture_node_per_owner_turn() -> None:
    """On every live device-walk genre: the tree emit_plan_tree hands the tracer has exactly ONE TEXTURE
    node, a child of the root, with one child line per owner turn in order. Some plan hands the figure over, some
    turn crosses principal materials, and some hand-off carries an echo mark, so no statement is passed vacuously."""
    turn_counts: list[int] = []
    crossing: int = 0
    marked: int = 0
    for genre in genres_on(DeviceScheduleModel.name):
        brief, plan, formation = _traced_plan(genre, _SEED, _Recorder())
        where = (genre, _SEED)
        assert plan.voice_count == 2 and plan.owner_schedule is not None, where
        # The render tally feeds only the block leaves; the TEXTURE node reads none of it, so a zero
        # tally per span (no note, no line-plan line) stands in for the render that did not run.
        counts = {f.start_bar: SpanTally(voices=(0,) * plan.voice_count, lines=()) for f in plan.figurations}
        tracer = _Recorder()
        emit_plan_tree(brief=brief, plan=plan, counts=counts, bar_length=plan.bar_length, tracer=tracer,
                       formation=formation)
        assert len(tracer.trees) == 1, where
        root = tracer.trees[0]
        textures = [n for n in _nodes(root) if n.label.startswith("TEXTURE  ")]
        assert len(textures) == 1 and textures[0] in root.children, (where, [n.label for n in textures])
        turns = plan.owner_schedule.turns
        assert textures[0].label == f"TEXTURE  {brief.texture}  {len(turns)} owner turns", where
        assert len(textures[0].children) == len(turns), where
        assert [c.label for c in textures[0].children] == _expected_lines(plan), where
        turn_counts.append(len(turns))
        crossing += sum(len(_material_runs(plan, t)) > 1 for t in turns)
        marked += sum(bool(t.mark) for t in turns)
    assert max(turn_counts) >= 2, f"no plan hands the figure over; the per-turn check is vacuous: {turn_counts}"
    assert crossing >= 1, "no turn crosses principal materials; the per-run statement is untested on real plans"
    assert marked >= 1, "no hand-off carries a mark; the marked line is untested on real plans"


def check_a_real_arch_plan_traces_one_texture_line_per_owner_turn() -> None:
    """On every live arch genre: planning traces one `L2p Texture` line per owner turn, in turn order, and
    the carrier-swapped SPIN gives it more than one turn. No crossing floor: the last turn runs from the SPIN
    into the pedals only when the SPIN ends soprano-led, and at seed 1 it ends bass-led."""
    for genre in genres_on(PreludeArchModel.name):
        tracer = _Recorder()
        _brief, plan, _formation = _traced_plan(genre, _SEED, tracer)
        where = (genre, _SEED)
        assert plan.voice_count == 2 and plan.owner_schedule is not None, where
        texture_lines = [line for line in tracer.lines if line.startswith("L2p Texture ")]
        assert texture_lines == ["L2p Texture " + line for line in _expected_lines(plan)], where
        assert len(plan.owner_schedule.turns) >= 2, (where, plan.owner_schedule.turns)
