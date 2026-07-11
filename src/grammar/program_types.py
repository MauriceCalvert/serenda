"""Frozen record types for a loaded program table (the Form-program YAML layer).

Parsing lives in the program loader, the load-time closure checks in program
validation. Generic across grammars: a program is ranges + parity set + rung
draw/ladders + the ordered part entries.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FieldRange:
    """One stretchable-length field: [field, lo, hi] in program.yaml order
    (the seed-draw order AND the adjustment walk order)."""

    field: str
    lo: int
    hi: int


@dataclass(frozen=True)
class Entry:
    """One ordered segment entry. Exactly one of `recipe` (a name, optionally
    carrying one $field substitution) or `foreach` ("rungs", expanding to the
    ladder with `rung_recipes` naming the launch/major/minor recipes)."""

    kind: str
    recipe: str | None
    key_symbol: str | None
    foreach: str | None
    rung_recipes: tuple[tuple[str, str], ...]   # (slot, recipe) pairs
    params: tuple[tuple[str, object], ...]      # SegmentParams bindings


@dataclass(frozen=True)
class ProgramTable:
    """The whole parsed program: ranges, parity set, rung draw + ladders, and
    the ordered A/B segment entries."""

    ranges: tuple[FieldRange, ...]
    odd_delta: frozenset[str]
    rung_field: str
    rung_choices: tuple[int, ...]
    ladders: tuple[tuple[int, tuple[str, ...]], ...]   # (step, symbols)
    a_entries: tuple[Entry, ...]
    b_entries: tuple[Entry, ...]
