"""planner.swell_corun_grammar: the mined co-run grammar (A3b.0's `swell_corun.yaml`; design S6.1).

The shipped file loads with the rows the design registered (S0.2, rev 3.1 / 3.2): 821 B B F C with +, 860 C C C F with
+, 863 F B B F against +, 868 C F C C against -, 865 a figure fill, 899 an ornament; the second's SHAPE (A3b.3): 860
an outline, 821, 863 and 868 a line.

MUST REJECT (design S5): a member with no mechanism; a co-run member with no bar classes; a co-run member with no
relation; a co-run member with no second shape, or one outside {line, outline}; a file of another schema; a drawn
member with no row (refused by name).
"""
from pathlib import Path

import pytest
import yaml

from planner.swell_corun_grammar import MECHANISM_CO_RUN, load_swell_corun, swell_corun_path

_CO_RUN = {"mechanism": "co_run", "bar_classes": "FBBF", "relation": "against", "sign": 1, "second_shape": "line"}


def _write(tmp_path: Path, members: dict, schema: str = "swell_corun/1") -> Path:
    path = tmp_path / "swell_corun.yaml"
    path.write_text(yaml.safe_dump({"schema": schema, "members": members}), encoding="utf-8")
    return path


def check_the_shipped_grammar_holds_the_registered_rows() -> None:
    g = load_swell_corun(swell_corun_path(schedule_type="motion_preludes"))
    rows = {w: (m.mechanism, "".join(m.bar_classes), m.relation, m.sign) for w, m in g.members.items()}
    assert rows == {"BWV 821": (MECHANISM_CO_RUN, "BBFC", 1, 1), "BWV 860": (MECHANISM_CO_RUN, "CCCF", 1, 1),
                    "BWV 863": (MECHANISM_CO_RUN, "FBBF", -1, 1), "BWV 868": (MECHANISM_CO_RUN, "CFCC", -1, -1),
                    "BWV 865": ("figure_fill", "", 0, 0), "BWV 899": ("ornament", "", 0, 0)}
    assert {w: m.shape for w, m in g.members.items()} == {
        "BWV 821": "line", "BWV 860": "outline", "BWV 863": "line", "BWV 868": "line", "BWV 865": "", "BWV 899": ""}


def check_a_co_run_with_no_second_shape_is_refused(tmp_path: Path) -> None:
    row = {k: v for k, v in _CO_RUN.items() if k != "second_shape"}
    for bad in (row, {**_CO_RUN, "second_shape": "inv"}):
        with pytest.raises(AssertionError, match="needs its second's shape"):
            load_swell_corun(_write(tmp_path, {"BWV 863": bad}))


def check_a_member_with_no_mechanism_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="no mechanism of"):
        load_swell_corun(_write(tmp_path, {"BWV 863": {"bar_classes": "FBBF"}}))


def check_a_co_run_with_no_bar_classes_is_refused(tmp_path: Path) -> None:
    row = {k: v for k, v in _CO_RUN.items() if k != "bar_classes"}
    with pytest.raises(AssertionError, match="a co-run with no bar classes"):
        load_swell_corun(_write(tmp_path, {"BWV 863": row}))
    with pytest.raises(AssertionError, match="a co-run with no bar classes"):
        load_swell_corun(_write(tmp_path, {"BWV 863": {**_CO_RUN, "bar_classes": "FBXF"}}))


def check_a_co_run_with_no_relation_is_refused(tmp_path: Path) -> None:
    row = {k: v for k, v in _CO_RUN.items() if k != "relation"}
    with pytest.raises(AssertionError, match="needs a relation"):
        load_swell_corun(_write(tmp_path, {"BWV 863": row}))


def check_another_schema_is_refused(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="not a swell_corun/1 file"):
        load_swell_corun(_write(tmp_path, {"BWV 863": _CO_RUN}, schema="swell_corun/0"))


def check_a_drawn_member_with_no_row_is_refused_by_name(tmp_path: Path) -> None:
    g = load_swell_corun(_write(tmp_path, {"BWV 863": _CO_RUN}))
    assert g.member("BWV 863").bar_classes == ("F", "B", "B", "F")
    with pytest.raises(AssertionError, match="'BWV 846' has no row"):
        g.member("BWV 846")
