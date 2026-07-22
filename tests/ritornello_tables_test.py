"""Ritornello dialect-table loader tests (E007): every load-time validator is
falsifiable -- each negative check doctors the REAL data/grammars/ritornello/ file and
asserts the throw -- plus a good-load sanity pass over the shipped tables.
"""

from pathlib import Path

import pytest
import yaml

import grammar.figures.ritornello.figure_registry  # noqa: F401 (registers the ritornello figures the bar-program validator checks against)
from grammar.bar_interpreter import load_bar_programs, parse_programs
from grammar.program_loader import load_program, parse_program
from grammar.skeleton_lang import compose, parse_skeletons
from grammar.tables import cell_rows, parse_cells

_DATA_DIR: Path = Path(__file__).resolve().parents[1] / "data" / "grammars" / "ritornello"


def _raw(name: str) -> dict:
    with (_DATA_DIR / name).open(encoding="ascii") as fh:
        return yaml.safe_load(fh)


# --- positive: the shipped tables load and cross-validate --------------------

def check_real_tables_load() -> None:
    assert len(cell_rows("turn_variants")) == 4
    load_program()   # runs the full recipe/bar-program closure validation
    assert len(compose(recipe="r1_c1", bindings=())) > 0
    assert "b7_3" in load_bar_programs()


# --- cells.yaml: wrong arity ------------------------------------------------

def check_wrong_arity_cell_rejected() -> None:
    data: dict = _raw("cells.yaml")
    data["turn_variants"][0] = data["turn_variants"][0][:15]   # 15-slot turn
    with pytest.raises(AssertionError, match="exactly 16"):
        parse_cells(data=data, source="doctored")


def check_missing_cell_table_rejected() -> None:
    data: dict = _raw("cells.yaml")
    del data["spin_shapes"]
    with pytest.raises(AssertionError, match="spin_shapes"):
        parse_cells(data=data, source="doctored")


# --- skeletons.yaml: spans, quality, degree ----------------------------------

def check_partial_bar_fragment_rejected() -> None:
    data: dict = _raw("skeletons.yaml")
    data["fragments"]["tonic_bar"] = [[1, "maj", "1/2"], [1, "maj", "1/4"]]
    with pytest.raises(AssertionError, match="whole"):
        parse_skeletons(data=data, source="doctored")


def check_unknown_quality_rejected() -> None:
    data: dict = _raw("skeletons.yaml")
    data["fragments"]["tonic_bar"] = [[1, "aug", "1"]]
    with pytest.raises(AssertionError, match="quality"):
        parse_skeletons(data=data, source="doctored")


def check_unknown_degree_rejected() -> None:
    data: dict = _raw("skeletons.yaml")
    data["fragments"]["tonic_bar"] = [[9, "maj", "1"]]
    with pytest.raises(AssertionError, match="degree"):
        parse_skeletons(data=data, source="doctored")


def check_unknown_fragment_in_recipe_rejected() -> None:
    data: dict = _raw("skeletons.yaml")
    data["recipes"]["b1"] = {"kind": "B1", "parts": ["no_such_fragment"]}
    with pytest.raises(AssertionError, match="no_such_fragment"):
        parse_skeletons(data=data, source="doctored")


# --- program.yaml: key symbols, param refs -----------------------------------

def check_unknown_key_symbol_rejected() -> None:
    data: dict = _raw("program.yaml")
    data["a_segments"][0]["key"] = "parallel_minor"
    with pytest.raises(AssertionError, match="key symbol"):
        parse_program(data=data, source="doctored")


def check_unknown_range_field_in_odd_delta_rejected() -> None:
    data: dict = _raw("program.yaml")
    data["odd_delta"] = ["no_such_field"]
    with pytest.raises(AssertionError, match="no_such_field"):
        parse_program(data=data, source="doctored")


# --- bar_programs.yaml: figure registry, $-references --------------------------

def check_unknown_figure_rejected() -> None:
    data: dict = _raw("bar_programs.yaml")
    data["r1_c1"][0] = "explode"
    with pytest.raises(AssertionError, match="unknown figure"):
        parse_programs(data=data, source="doctored")


def check_unknown_param_reference_rejected() -> None:
    data: dict = _raw("bar_programs.yaml")
    data["r1_c1"][0] = {"hammer": {"inversion": "$no_such_param"}}
    with pytest.raises(AssertionError, match="no_such_param"):
        parse_programs(data=data, source="doctored")


def check_index_without_repeat_rejected() -> None:
    data: dict = _raw("bar_programs.yaml")
    data["r1_c1"][0] = {"hammer": {"inversion": "$index"}}
    with pytest.raises(AssertionError, match="repeat"):
        parse_programs(data=data, source="doctored")


# --- skeleton composer: unbound repeat params --------------------------------

def check_unbound_repeat_param_rejected() -> None:
    with pytest.raises(AssertionError, match="plateau_bars"):
        compose(recipe="e2", bindings=())
