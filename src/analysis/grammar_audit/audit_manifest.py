"""Read a stamped set of proposed plans and optional whole-movement sections."""
import json
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

from analysis.grammar_audit.audit_types import Claim, Section, Window
from analysis.grammar_audit.audit_witness import read_window


class Material(NamedTuple):
    name: str
    window: Window


class Plan(NamedTuple):
    key: tuple[str, str, int]
    sha256: str
    sections: tuple[Section, ...]
    claims: tuple[Claim, ...]
    material: tuple[Material, ...] = ()


def _plan(row: dict) -> Plan:
    sections = tuple(Section(title, Fraction(start), Fraction(stop))
                     for title, start, stop in row.get("sections", ()))
    bounds = tuple((section.start, section.stop) for section in sections)
    assert all(start < end for start, end in bounds) and (
        not bounds or bounds[0][0] == 0 and all(left[1] == right[0] for left, right in zip(bounds, bounds[1:]))
    ), f"incomplete or overlapping sections for {row['number']}"
    claims = tuple(Claim(claim["name"], claim["operation"], claim) for claim in row["claims"])
    assert claims and len({claim.name for claim in claims}) == len(claims), f"missing or repeated claims for {row['number']}"
    material = tuple(Material(name, read_window(window)) for name, window in row.get("material", ()))
    assert len({item.name for item in material}) == len(material), f"duplicate material in {row['number']}"
    return Plan((row["catalog"], str(row["number"]), row["ordinal"]), row["sha256"], sections, claims, material)


def load_plans(path: Path) -> dict[tuple[str, str, int], Plan]:
    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["version"] == 1, f"unsupported grammar audit manifest in {path}"
    plans = tuple(_plan(row) for row in document["movements"])
    assert len({plan.key for plan in plans}) == len(plans), f"duplicate movement in {path}"
    return {plan.key: plan for plan in plans}
