"""Validate variant structure and its scalar domains."""
from typing import Mapping

from .loader import mapping, named, positive, weighted
from .tree_values import exact, require
from .tree_schedule_schema import validate_node

PHASES = ("exordium", "body", "conclusion")
SCALARS = ("time", "bar_count", "count", "ratio", "semitones", "degrees", "key_area")

def validate_variant(variant: Mapping, address: str, limit: int) -> None:
    mapping(variant, "automatic weight formations metres tempi vars sections constraints", address)
    require(type(variant["automatic"]) is bool, address, "automatic must be boolean")
    positive(variant["weight"], address)
    require(variant["formations"] and variant["sections"], address, "variant needs formations and sections")
    validate_domains(variant, address, limit)
    ids: set[str] = set()
    for name, roles in variant["formations"].items():
        named(name, address)
        for role, part in roles.items():
            named(role, address)
            require(type(part) is int and part >= 0, address, "invalid formation part ID")
    palettes = [set(roles) for roles in variant["formations"].values()]
    for section in variant["sections"]:
        mapping(section, "id phases", address)
        mark_id(section["id"], ids, address)
        require(tuple(phase.get("role") for phase in section["phases"]) == PHASES,
                address, "expected exordium, body and conclusion")
        for phase in section["phases"]:
            mapping(phase, "id role schedule", address)
            mark_id(phase["id"], ids, address)
            validate_node(phase["schedule"], ids, set.intersection(*palettes), address)


def mark_id(key: str, ids: set[str], where: str) -> None:
    named(key, where)
    require(key not in ids, where, f"duplicate ID {key}")
    ids.add(key)


def validate_domains(variant: Mapping, address: str, limit: int) -> None:
    for value, _ in weighted(variant["metres"], address, limit):
        require(isinstance(value, tuple) and len(value) == 2 and all(type(x) is int and x > 0 for x in value)
                and value[1] & (value[1] - 1) == 0, address, "invalid metre")
    for value, _ in weighted(variant["tempi"], address, limit):
        positive(value, address)
    for key, domain in variant["vars"].items():
        named(key, address)
        mapping(domain, "type values", address)
        require(key not in ("home", "metre", "tempo") and domain["type"] in SCALARS, address, "invalid variable")
        for value, _ in weighted(domain["values"], address, limit):
            if domain["type"] in ("count", "bar_count"):
                positive(value, address)
            elif domain["type"] in ("degrees", "semitones"):
                require(type(value) is int, address, "expected signed integer")
            elif domain["type"] in ("time", "ratio"):
                exact(value)
