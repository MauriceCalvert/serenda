"""Contracts for exact material and the local-execution proof."""
from fractions import Fraction as F

import pytest
import yaml

from .tree_demands import Demand
from .material import Cell, Motif, statement
from .tree_transforms import transform
from .tree_values import Attack, Budget, TreeError
from .adapters import exact_events
from .quantities import quantity
from .tree_yaml import StrictLoader
from .tree_frame import coverage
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
