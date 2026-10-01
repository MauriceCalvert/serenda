"""End-to-end trace-tree tests for the device-schedule VM (device_schedule_executor.md S12).

Compose the prelude (form: device_schedule) seed 1000 with tracing ON and assert the .trace is a
legended, indented tree: root PIECE line, GRAMMAR/WALK/KEY leaves in order, one block per walked
device, the close block carrying the cadence tells, R.picardy declared but shown INACTIVE in a major
piece, and the FAULTS/SCORES footer that itemizes each fault. D003: the trace explains the run
without the source.
"""
import re
from dataclasses import fields, replace
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

from common.constants_two_voice_contract import CONTRACT_SWAP_DIALOGUE, CONTRACTS_BUILT
from common.domain_breath import BreathSite, PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from common.testing.dto_builders import a_brief
from common.testing.spun_plans import genres_on, plan_prefix
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_model import DeviceScheduleModel
from composition_model.device_schedule_tree import emit_plan_tree
from device_schedule.device_schedule_contract import admits_migration, swap_period
from device_schedule.device_schedule_plan_tree_block import device_gloss
from device_schedule.device_schedule_plan_tree_break import break_node
from device_schedule.device_schedule_plan_tree_breath import breath_nodes, breath_plan_node
from planner.phrase_breath_trace import breath_line, plan_line
from realizer.span_render_loop import SpanTally
from tests.phrase_breath_fixtures import a_site
from theory.tempo_seconds import seconds_of
from tracer import NullTracer
from driver import compose
from planner.break_grammar_vocabulary import BreakGrammar, BreakMember, MemberEvent
from planner.break_plan import BreakPlan, draw_break_plan, dropped_clause
from tracer_faults import Fault
from tracer_tree import TraceNode, TraceTreeSink, legend, render_tree


def _trace(tmp_path, seed=1000, key="C") -> str:
    # The five prelude type-genres were culled to the one `prelude` genre on the shared `preludes`
    # slice (M010); its device-schedule form is reached via form=device_schedule. Seed 1000 is not
    # fault-free -- which is the point of check_footer_itemizes_each_fault; the structural checks
    # below hold whatever the fault count.
    result = compose(
        brief_dict={"genre": "prelude", "form": "device_schedule", "schedule_type": "preludes",
                    "seed": seed, "home_key": key},
        output_dir=tmp_path, trace=True, humanise_profile=None,
    )
    return Path(result.trace_path).read_text(encoding="utf-8")


def check_trace_begins_with_the_legend(tmp_path):
    text = _trace(tmp_path)
    assert text.startswith("# Serenda device-schedule trace")
    assert "# LEGEND" in text


def check_trace_is_an_indented_tree(tmp_path):
    text = _trace(tmp_path)
    assert chr(0x2514) in text or chr(0x251C) in text, "no box-drawing connectors"
    # The root line names the loaded GRAMMAR, which is the mined SLICE. It read `fortspinnung`
    # until 2026-08-03, when the five prelude type files were replaced by the one `preludes`
    # slice the five genres now share -- the name changed, the line's job did not.
    assert "PIECE  preludes  C major" in text


def check_trace_children_are_grammar_walk_key_then_blocks_then_close(tmp_path):
    text = _trace(tmp_path)
    # GRAMMAR/WALK/KEY leaves precede the device blocks, which precede the close. (Device NAMES
    # also appear inside the WALK chain line, so order on the leaf headers, not the names.)
    assert text.index("GRAMMAR") < text.index("WALK") < text.index("KEY")
    assert text.index("KEY") < text.rindex("D.close")
    assert text.index("final PAC (home C)") > text.index("KEY")


def check_trace_has_one_block_per_walked_device(tmp_path):
    """One block per device the walk ACTUALLY took, read off the trace's own WALK chain.

    It used to list the four devices seed 1000 happened to walk under the grammar committed at
    the time (`D.pedal` among them). The grammar is a MINED artefact and a regeneration is free
    to move which devices a seed walks -- #0204's did, dropping `D.pedal` and gaining
    `D.modulate` -- so pinning them tested the artefact rather than the tracer. This is the
    predicate the check's own name states (#0230 pattern), and it is strictly stronger: it
    holds for every device walked, not for four named ones.
    """
    text = _trace(tmp_path)
    walk = next(ln for ln in text.splitlines() if "WALK" in ln)
    walked = re.findall(r"D\.[a-z.]+", walk)
    assert walked, f"the WALK line names no device: {walk}"
    body = text.replace(walk, "")
    for dev in walked:
        assert dev in body, f"{dev} is in the walk chain but has no block in the trace"


def check_close_block_carries_the_cadence_tells(tmp_path):
    """The close block renders its cadence `tells` field (S8.4, D003). WHICH tells a close
    carries is a seed/mined-cadence artefact -- the default running close is a RETRIEVED
    final, whose tells are empty ('(none)') because it draws its gesture from the corpus,
    not a template (cadence-retrieval ffc2cbe4). Pinning 'cadential-trill'/'suspension'
    tested the artefact rather than the tracer; the invariant the check's name states is
    that the tells field surfaces in the close block (#0204/#0230 pattern)."""
    lines = _trace(tmp_path).splitlines()
    close_i = next(i for i, ln in enumerate(lines) if "D.close" in ln)
    assert any("tells" in ln for ln in lines[close_i:]), (
        "the close block renders no tells field")


def check_picardy_declared_but_inactive_in_a_major_piece(tmp_path):
    text = _trace(tmp_path)
    assert "R.picardy{phase:close}" in text
    assert "inactive: major" in text


def check_global_rules_render_with_braces(tmp_path):
    text = _trace(tmp_path)
    assert "R.metricConsonance{global}" in text and "R.noParallels{global}" in text


def check_per_bar_leaf_count_matches_the_body_bars(tmp_path):
    """Every body bar emits exactly one `b<n>  F.<figure>` leaf and the close block emits none,
    so the leaves are CONTIGUOUS and each bar appears once -- whatever the body's length.

    It used to assert a bare 19, which was seed 1000's body under the grammar committed at the
    time. A regenerated grammar walks a different device chain and gives the piece a different
    length (#0204), so the constant tested the artefact rather than the invariant the check's
    own name states. A gap or a duplicate is the real defect and both still fail here.
    """
    text = _trace(tmp_path)
    numbers = [int(n) for n in re.findall(r"b(\d+)  F\.", text)]
    assert numbers, "no per-bar figure leaves at all"
    assert len(numbers) == len(set(numbers)), f"a bar emitted two leaves: {numbers}"
    assert sorted(numbers) == list(range(min(numbers), max(numbers) + 1)), (
        f"the per-bar leaves are not contiguous, so a body bar emitted none: {numbers}")


def check_footer_itemizes_each_fault(tmp_path):
    """End-to-end: the FAULTS footer names its count AND carries exactly one line per fault, so the
    whole compose->check->trace wiring puts the detail in the .trace (S8.4, D003). Robust to a
    regenerated grammar (it asserts count == itemized, whatever the count); the falsifiable >0 case
    is exercised by the unit check below."""
    text = _trace(tmp_path)
    footer = text[text.index("FAULTS"):]
    m = re.search(r"FAULTS  (\d+) error . (\d+) warning", footer)
    assert m, footer.splitlines()[0]
    total = int(m.group(1)) + int(m.group(2))
    itemized = re.findall(r"^  bar \d+( beat \S+)?: \[\w+\] \S+ -- ", footer, re.M)
    assert len(itemized) == total, (
        f"footer names {total} faults but itemizes {len(itemized)} lines:\n{footer}")


def check_footer_lists_one_line_per_fault():
    """Unit (no compose): the sink renders one line per fault under the count. The rejecting fixture
    is the old count-only footer -- these per-fault substrings were absent before S8.4."""
    sink = TraceTreeSink(TraceNode("PIECE  test  C major"), legend(labels=("soprano", "bass")))
    sink.set_faults(faults=[
        Fault(bar=3, beat=Fraction(1), category="parallel_perfect", message="G/D to A/E"),
        Fault(bar=7, beat=Fraction(2), category="unprepared_dissonance", message="m2 v0/v1", severity="warning"),
    ])
    sink.set_scores({"smoothness": 0.5})
    text = sink.render()
    assert f"FAULTS  1 error {chr(0x00B7)} 1 warning" in text
    assert "  bar 3: [error] parallel_perfect -- G/D to A/E" in text
    assert "  bar 7 beat 2: [warning] unprepared_dissonance -- m2 v0/v1" in text


_BLOCKS: tuple[tuple[int, int, str], ...] = (
    (1, 5, "D.trade"), (6, 4, "D.trade"), (10, 6, "D.trade"), (16, 4, "D.imitate"), (20, 2, "D.modulate"))
_SEAMS: frozenset[int] = frozenset(start for start, _bars, _dev in _BLOCKS)


def _grammar_member(work: str, *events: tuple[str, int, int]) -> BreakMember:
    return BreakMember(work=work, bars=20, contract="swap_dialogue", events=tuple(
        MemberEvent(kind=k, lo=lo, hi=hi, fraction=((lo + hi) / 2) / 20) for k, lo, hi in events))


def _break_label(*, plan: BreakPlan, contract: str) -> str:
    """`break_node`'s label for *plan* under *contract*, on the module's blocks (unit: no compose)."""
    inputs = SimpleNamespace(break_plan=plan, brief=a_brief(contract=contract), blocks=_BLOCKS,
                             recipes=recipes(), total_bars=24)
    return break_node(inputs).label


def check_the_break_node_names_every_kept_and_every_dropped_event():
    """Unit (no compose): the BREAK node names each KEPT event's `kind@bN xR`, then ends with the plan's
    `dropped_clause` -- both read off the plan -- and carries no clause when nothing is dropped. Rejects a node
    that prints `flat` alone for a migration-only member under a contract that forbids the migration: the
    drawn run must stay visible (D003)."""
    banning = sorted(c for c in CONTRACTS_BUILT if not admits_migration(contract=c))
    assert banning, "no built contract forbids the migration: nothing to test"
    only = BreakGrammar(members=(_grammar_member("mig", ("migration", 5, 8)),))
    mixed = BreakGrammar(members=(_grammar_member(
        "mixed", ("migration", 5, 8), ("loosening", 9, 12), ("seam", 17, 20)),))
    for contract in banning:
        plan = draw_break_plan(grammar=only, seed=0, contract=contract, total_bars=24, seams=_SEAMS)
        label = _break_label(plan=plan, contract=contract)
        assert label == "BREAK    from mig: flat" + dropped_clause(plan=plan, contract=contract), label
        assert label != "BREAK    from mig: flat" and "migration drawn@b" in label, label
        plan = draw_break_plan(grammar=mixed, seed=0, contract=contract, total_bars=24, seams=_SEAMS)
        label = _break_label(plan=plan, contract=contract)
        assert plan.events and plan.dropped, plan
        assert all(f"{e.kind}@b{e.bar} x{e.run}" in label for e in plan.events), label
        assert label.endswith(dropped_clause(plan=plan, contract=contract)), label
    kept = draw_break_plan(grammar=mixed, seed=0, contract=CONTRACT_SWAP_DIALOGUE, total_bars=24, seams=_SEAMS)
    clean = BreakPlan(member=kept.member, events=kept.events)
    assert "dropped:" not in _break_label(plan=clean, contract=CONTRACT_SWAP_DIALOGUE)


def check_a_swap_device_glosses_a_hand_over_only_where_the_contract_swaps():
    """Unit: a swap device's block header claims the carrier swap ("hands between the voices") only under a
    contract whose `swap_period` runs it; under one that zeroes it the header says the plain run it is. A device
    that never swaps glosses the same under every contract. Rejects a contract-blind gloss, which told every
    fixed-division trace that its figure hands between the voices."""
    trade = recipes().device("D.trade")
    assert trade.swap_period_bars is not None, "D.trade is the vocabulary's swap device"
    for contract in sorted(CONTRACTS_BUILT):
        gloss = device_gloss(device="D.trade", recipe=trade, contract=contract)
        swaps = swap_period(contract=contract, recipe_swap=trade.swap_period_bars) is not None
        assert ("hands between" in gloss) == swaps and ("swaps no carrier" in gloss) == (not swaps), (contract, gloss)
        assert device_gloss(device="D.solo", recipe=recipes().device("D.solo"), contract=contract) == device_gloss(
            device="D.solo", recipe=recipes().device("D.solo"), contract=CONTRACT_SWAP_DIALOGUE)


def check_footer_with_no_faults_lists_none():
    """Unit: a clean piece's footer is the bare count line -- no fault lines between FAULTS and
    SCORES, and no spurious blank line."""
    sink = TraceTreeSink(TraceNode("PIECE  test  C major"), legend(labels=("soprano", "bass")))
    sink.set_faults(faults=[])
    sink.set_scores({"smoothness": 0.5})
    lines = sink.render().splitlines()
    fi = next(i for i, ln in enumerate(lines) if ln.startswith("FAULTS"))
    assert lines[fi].endswith("0 error " + chr(0x00B7) + " 0 warning")
    assert lines[fi + 1].startswith("SCORES"), "a clean piece must have no fault lines"


# ---- the phrase breaths (stage BR): the L2br plan line and the BREATH nodes ------------------------------

_BREATH_SEED: int = 8          # a seed whose device-walk plans breathe (the BR prediction: two, and one)


def _breath_plan(*bars: int) -> BreathPlan:
    """A plan breathing at each of *bars* (4/4, a landing on beat 3 of each), its clock 20 bpm so a landing in
    bar 3 is already 30 s in."""
    sites = [a_site(bar=bar, landing=Fraction(bar) - Fraction(1, 2), tempo_bpm=20) for bar in bars]
    last, breaths = Fraction(0), []
    for site in sites:
        breaths.append(PhraseBreath(**{f.name: getattr(site, f.name) for f in fields(BreathSite)},
                                    motion=seconds_of(duration=site.landing - last, tempo_bpm=20),
                                    preferred_over=None))
        last = site.barline
    ends = tuple(PhraseEndVerdict(bar=s.bar, kinds=s.kinds, chord="I in C", site=s, why=None, verdict="breathes")
                 for s in sites)
    return BreathPlan(tempo_bpm=20, metre=(4, 4), felt=Fraction(1, 4), motion_end=Fraction(20), ends=ends,
                      breaths=tuple(breaths))


def check_a_breath_is_a_breath_node_at_its_bar() -> None:
    """Unit: bar 3 holds the bar-3 breath's node, its line the plan's; bars 2 and 4 hold none."""
    plan = _breath_plan(3)
    assert breath_nodes(plan=plan, bar=3) == (TraceNode(breath_line(plan.breaths[0], plan)),)
    assert breath_nodes(plan=plan, bar=3)[0].label.startswith("L2br Breath b3: plain at beat 3")
    assert breath_nodes(plan=plan, bar=2) == breath_nodes(plan=plan, bar=4) == ()


def check_a_breath_node_outside_its_span_is_refused() -> None:
    """Unit: the plan line is the root's node; a breath in a bar no device block holds is refused."""
    blocks = ((1, 4, "D.trade"), (5, 2, "D.imitate"))
    assert breath_plan_node(SimpleNamespace(blocks=blocks, breath_plan=_breath_plan(3))).label == plan_line(
        _breath_plan(3))
    with pytest.raises(AssertionError, match="lies in no device block"):
        breath_plan_node(SimpleNamespace(blocks=blocks, breath_plan=_breath_plan(3, 9)))


class _Trees(NullTracer):
    def __init__(self) -> None:
        self.trees: list[TraceNode] = []

    def trace_tree(self, root: TraceNode, legend: str) -> None:
        self.trees.append(root)


def check_a_real_device_walk_tree_states_its_breath_plan_and_breaths() -> None:
    """Compose-free real plans (`plan_prefix`) of every live device-walk genre at one seed: the tree carries ONE
    `L2br Breath plan` child of the root, the plan's own line, never its last child (no connector of an existing line
    moves), and each planned breath's line in the one device block holding its bar, right after that bar's leaf --
    never a block's last child. Some plan breathes, so the BREATH check is not vacuous."""
    breathed = 0
    for genre in genres_on(DeviceScheduleModel.name):
        built = plan_prefix(genre=genre, seed=_BREATH_SEED, tracer=NullTracer())
        plan, tracer = built.plan, _Trees()
        assert plan.breath_plan is not None, genre
        counts = {f.start_bar: SpanTally(voices=(0,) * plan.voice_count, lines=()) for f in plan.figurations}
        emit_plan_tree(brief=built.brief, plan=plan, counts=counts, bar_length=plan.bar_length, tracer=tracer,
                       formation=built.scoring.formation)
        root = tracer.trees[0]
        plans = [n for n in root.children if n.label.startswith("L2br Breath plan: ")]
        assert [n.label for n in plans] == [plan_line(plan.breath_plan)] and root.children[-1] != plans[0], genre
        for breath in plan.breath_plan.breaths:
            node = TraceNode(breath_line(breath, plan.breath_plan))
            holders = [n for n in root.children if node in n.children]
            assert len(holders) == 1 and holders[0].label.startswith("b"), (genre, breath.bar)
            first, last = (int(x) for x in holders[0].label.split()[0][1:].split("-"))
            at = holders[0].children.index(node)
            assert first <= breath.bar <= last and holders[0].children[at - 1].label.startswith(f"b{breath.bar}  "), (
                genre, breath.bar, holders[0].label)
            assert at < len(holders[0].children) - 1, (genre, breath.bar)
            breathed += 1
        # BR.0's gate reads a `.trace` that differs ONLY by added L2br lines: the same tree drawn without the breaths
        # is every other line byte for byte.
        still = _Trees()
        emit_plan_tree(brief=built.brief, plan=replace(plan, breath_plan=replace(plan.breath_plan, breaths=())),
                       counts=counts, bar_length=plan.bar_length, tracer=still, formation=built.scoring.formation)
        assert [ln for ln in render_tree(root).splitlines() if "L2br " not in ln] == [
            ln for ln in render_tree(still.trees[0]).splitlines() if "L2br " not in ln], genre
    assert breathed >= 1, "no device-walk plan breathes at the seed: the BREATH node check is vacuous"
