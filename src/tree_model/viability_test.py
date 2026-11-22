"""Contracts for exact material and the local-execution proof."""
from fractions import Fraction as F
from pathlib import Path

import pytest
import yaml

from .tree_demands import Demand
from .material import Cell, Motif, statement
from .tree_transforms import transform
from .tree_budget import Budget
from .tree_values import Attack, TreeError
from .adapters import exact_events, publish
from .binding import ReferenceResolver
from .loader import ResourceStore
from .tree_values import TreeComposition, TreeRequest
from .quantities import quantity
from .tree_yaml import StrictLoader
from .tree_frame import Frame, coverage
from .schedule import Expansion
from .tree_placement import place
from .tree_tonality import Key, Slot
from .viability import execute, prove


def check_slice_refuses_a_missing_attack() -> None:
    motif = Motif((Cell(F(0), F(1, 8), 0),))
    with pytest.raises(TreeError, match="slice exceeds source"):
        transform(motif, ({"slice": (0, 2)},), "return")


def check_scaled_return_restricts_the_source_contour() -> None:
    key = Key(0, "major")
    harmony = (Slot(F(1), F(5, 4), key, "I"),)
    anchor = {"kind": "diatonic", "degree": 5, "register": (67, 72)}
    for displacement in (3, 4):
        motif = Motif(tuple(Cell(F(index, 8), F(1, 8), degree)
                           for index, degree in enumerate((0, 1, 2, displacement))))
        scaled, _ = transform(motif, ({"scale_time": "1/2"},), "return")
        assert motif.span == F(1, 2) and scaled.span == F(1, 4)
        rows = tuple(statement(scaled, F(1), harmony, (67, 72), anchor, "literal"))
        assert bool(rows) is (displacement == 3)
        if rows:
            assert tuple(row[2][0] for row in rows[0]) == (67, 69, 71, 72)


def check_executor_takes_the_only_viable_successor() -> None:
    demands = (Demand(F(0), F(1, 4), 0, "opening", (60,)),
               Demand(F(1, 4), F(1, 4), 0, "seam", (60, 65)),
               Demand(F(1, 2), F(1, 4), 0, "close", (70,)))
    budget = Budget({"max_steps": 100, "max_states": 100})
    certificate = prove(demands, budget, {(0,): 5})
    assert certificate is not None
    assert [event.pitch for event in execute(certificate, {0: "hand"})] == [60, 65, 70]


def check_ledger_refuses_gap_or_overlap() -> None:
    assert coverage(F(0), F(1), [(F(0), F(1, 2)), (F(1, 2), F(1))])
    assert not coverage(F(0), F(1), [(F(0), F(1, 2)), (F(3, 4), F(1))])
    assert not coverage(F(0), F(1), [(F(0), F(3, 4)), (F(1, 2), F(1))])


def check_raw_yaml_refuses_duplicate_keys_and_tags() -> None:
    with pytest.raises(TreeError, match="duplicate"):
        yaml.load("genre: prelude\ngenre: invention", Loader=StrictLoader)
    with pytest.raises(TreeError, match="explicit tags"):
        yaml.load("seed: !!int 5", Loader=StrictLoader)


def check_time_expression_does_not_treat_attack_count_as_bar_count() -> None:
    with pytest.raises(TreeError, match="has type count"):
        quantity({"bars": {"var": "attacks"}}, {"attacks": 4}, {"attacks": "count"}, F(3, 4),
                 "opening", "time")


def check_standard_writers_reject_an_unrepresentable_time() -> None:
    event = Attack(F(0), F(1, 256), 60, 0, "hand", "opening", "opening/0")
    with pytest.raises(TreeError, match="not representable"):
        exact_events((event,))


def check_forward_span_reference_binds_in_either_order() -> None:
    later = {"ref": {"node": "b", "port": "span", "index": ()}}
    root = placement_case(later, "1/4")
    bound = place(root, (), placement_context())
    first, second = bound.children
    assert (first.start, first.end, second.start, second.end) == (F(0), F(1, 4), F(1, 4), F(1, 2))


def check_coupled_spans_bind_with_an_exact_piece_equation() -> None:
    earlier = {"ref": {"node": "a", "port": "span", "index": ()}}
    later = {"ref": {"node": "b", "port": "span", "index": ()}}
    total = {"ref": {"node": "trial", "port": "span", "index": ()}}
    root = placement_case(later, earlier)
    kwargs = ({"eq": (total, "3/4")},)
    bound = place(root, kwargs, placement_context())
    assert [(node.start, node.end) for node in bound.children] == [(F(0), F(3, 8)), (F(3, 8), F(3, 4))]
    with pytest.raises(TreeError, match="underdetermined placement"):
        place(root, (), placement_context())
    with pytest.raises(TreeError, match="inconsistent placement"):
        place(root, (*kwargs, {"eq": (total, "1")}), placement_context())


def placement_case(first: object, second: object) -> Frame:
    nodes = (Frame("a", "trial/a", F(0), F(0), (0,), "rest", span_expr=first),
             Frame("b", "trial/b", F(0), F(0), (0,), "rest", span_expr=second))
    return Frame("trial", "trial", F(0), F(0), (0,), "piece", children=nodes)


def placement_context() -> Expansion:
    budget = Budget({"max_steps": 100, "max_states": 100, "max_denominator": 256})
    return Expansion(0, {}, {}, F(1), budget, {})


def check_choice_can_export_a_motif_at_its_own_start() -> None:
    source_ref = {"node": "source", "port": "material", "index": ()}
    source = Frame("source", "choose/pick/source", F(0), F(1), (0,), "make_figure",
                   scopes=(("choose", "pick"),))
    owner = Frame("opening", "choose", F(0), F(1), (0,), "choose",
                  args={"theme": {"ref": source_ref}}, children=(source,), output_types={"theme": "Motif"})
    listener = Frame("return", "return", F(1, 2), F(1), (0,), "state")
    resolver = ReferenceResolver((owner, source, listener), {}, F(1), ResourceStore({}, {}), {})
    assert resolver.target(owner, source_ref) is source
    assert resolver.target(listener, {"node": "opening", "port": "theme", "index": ()}) is owner
    with pytest.raises(TreeError, match="must start after"):
        resolver.target(owner, {"node": "opening", "port": "theme", "index": ()})


def check_failed_checker_writes_only_diagnostic_artifacts(tmp_path: Path) -> None:
    target = tmp_path / "failure"
    composition = TreeComposition({"variant": "trial"}, (),
                                  {"diagnostics": ({"severity": "error"},), "error_count": 1})
    request = TreeRequest("trial", 0, "C", "keyboard_2", "harpsichord")
    with pytest.raises(TreeError, match="checker_failure"):
        publish(composition, request, target, plan_only=False)
    assert {file.name for file in target.iterdir()} == {"plan.json", "check.json"}


def check_struck_second_requires_a_contiguous_step() -> None:
    base = (Demand(F(0), F(1, 4), 0, "strike", (62,)),
            Demand(F(0), F(1, 4), 1, "strike", (60,)),
            Demand(F(1, 4), F(1, 4), 1, "finish", (60,)))
    for resolution in (64, 67):
        after = Demand(F(1, 4), F(1, 4), 0, "finish", (resolution,))
        budget = Budget({"max_steps": 100, "max_states": 100})
        assert (prove((*base, after), budget, {}) is not None) is (resolution == 64)


def check_grip_and_line_are_distinct_attacks_with_one_owner() -> None:
    demand = Demand(F(0), F(1, 4), 0, "strike", (60, 64, 67), grip_size=2)
    budget = Budget({"max_steps": 100, "max_states": 100})
    proof = prove((demand,), budget, {})
    assert proof is not None
    grip, line = execute(proof, {0: "right"})
    assert (grip.pitch, line.pitch) == (60, 64)
    assert grip.grip and not line.grip
    assert grip.owner == line.owner == "strike"
    assert grip.identity != line.identity
