"""The promoted part homes loader (stage O: output/nvoice_parts/o/design.md S4; nvoice_parts.md S3.1).

Falsifiers: the shipped two_manual artefact loads (22 movements, its three parts and pairs; the manuals' gap p90 10).
REJECT, each a mutation of that file: a missing key, an extra key, a schema mismatch, a class read under another
name, a position outside [0, 1], a population under the floor, a gap keyed on a pair the class lacks, a tenure under
the class's tenure_bars, a mark counted on more hand-offs than the movement has, a class name that is a path.
"""
import copy
import math

import pytest
import yaml

from planner.part_homes_load import PART_HOMES_DIR, load_part_homes, parse_part_homes

_CLASS = "two_manual"


def _raw() -> dict:
    return yaml.safe_load((PART_HOMES_DIR / f"{_CLASS}.yaml").read_text(encoding="utf-8"))


def _parse(raw: dict):
    return parse_part_homes(text=yaml.safe_dump(raw, sort_keys=False), cls=_CLASS, source="fixture")


def check_the_shipped_two_manual_artefact_loads() -> None:
    art = load_part_homes(_CLASS)
    assert art.parts == ("manual_1", "manual_2", "pedal") and len(art.movements) == 22
    gaps = sorted(art.gaps("manual_1~manual_2"))
    assert gaps[math.ceil(0.9 * len(gaps)) - 1] == 10
    assert all(0.0 <= p <= 1.0 for part in art.parts for p in art.positions(part))


def _mutated(edit) -> dict:
    raw = copy.deepcopy(_raw())
    edit(raw)
    return raw


@pytest.mark.parametrize("edit, match", [
    (lambda r: r.pop("composer"), "keys"),
    (lambda r: r.update(extra=1), "keys"),
    (lambda r: r.update(schema="part_homes/0"), "schema"),
    (lambda r: r.update({"class": "trio"}), "holds class"),
    (lambda r: r["movements"][0]["homes"]["pedal"].update(position=1.2), "outside"),
    (lambda r: r.update(movements=r["movements"][:15]), "HULL_MIN_POPULATION"),
    (lambda r: r["movements"][3]["gaps"].update({"manual_1~bass": 4.0}), "keys"),
    (lambda r: r["movements"][0]["tenures"].append(1), "tenure under"),
    (lambda r: r["movements"][0]["marks"].update(echo=r["movements"][0]["handoffs"] + 1), "more than"),
])
def check_a_faulty_artefact_is_refused(edit, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _parse(_mutated(edit))


@pytest.mark.parametrize("cls", ["../two_manual", "a/b", "a\\b", "..", "."])
def check_a_class_name_that_is_a_path_is_refused(cls: str) -> None:
    with pytest.raises(AssertionError, match="not a class name"):
        load_part_homes(cls)
