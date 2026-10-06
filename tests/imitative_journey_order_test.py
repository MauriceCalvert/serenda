"""The woven journey's ORDER by Bach's key-area transitions (``imitative.imitative_journey_order``; plan_fidelity_spec.md
S30). Must-rejects: an order with an unattested step is never kept; a set no order of which is attested is no route;
a malformed transitions artefact is refused."""
from pathlib import Path

import pytest

from imitative.imitative_journey_order import attested_order, load_transitions, woven_transitions

_TABLE: dict[str, dict[str, int]] = {"V": {"vi": 14, "iii": 9, "I": 52}, "vi": {"iii": 8, "V": 17, "I": 13},
                                     "iii": {"vi": 8, "I": 7, "V": 8}}


def check_an_attested_dwell_order_stands() -> None:
    assert attested_order(areas=["vi", "iii"], before="V", tonic="I", table=_TABLE) == ["vi", "iii"]


def check_an_unattested_order_is_reordered_to_the_best_attested_one() -> None:
    # iii -> I attested, but V -> ... ; ["iii", "vi"]: V->iii 9, iii->vi 8, vi->I 13 -> attested, kept as given
    assert attested_order(areas=["iii", "vi"], before="V", tonic="I", table=_TABLE) == ["iii", "vi"]
    table = {"V": {"vi": 14}, "vi": {"iii": 8}, "iii": {"I": 7}}
    assert attested_order(areas=["iii", "vi"], before="V", tonic="I", table=table) == ["vi", "iii"], (
        "V -> iii is unattested here: the only attested order is V -> vi -> iii -> I")


def check_a_set_no_order_of_which_is_attested_is_no_route() -> None:
    assert attested_order(areas=["IV"], before="V", tonic="I", table=_TABLE) is None, "V -> IV: Bach never"


def check_a_repeated_area_costs_no_transition() -> None:
    assert attested_order(areas=["V", "vi"], before="V", tonic="I", table=_TABLE) == ["V", "vi"]


def check_the_mined_artefact_loads_and_names_bachs_moves() -> None:
    table = woven_transitions()["major"]
    assert table["V"]["I"] > 0 and "IV" not in table["V"], "Bach goes from V to I, never to IV"


def check_a_malformed_artefact_is_refused(tmp_path: Path) -> None:
    bad = tmp_path / "t.yaml"
    bad.write_text("schema: journey_transitions/1\ntransitions:\n  major: {V: {I: 0}}\n  minor: {i: {v: 1}}\n",
                   encoding="utf-8")
    with pytest.raises(AssertionError, match="positive counts"):
        load_transitions(bad)
    bad.write_text("schema: other/1\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="schema"):
        load_transitions(bad)
