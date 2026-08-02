"""Load-time closure checks for the ritornello program table.

Replaces plan_types' hard-coded SEGMENT_KINDS set: a segment kind is legal
exactly when every recipe name its entry can resolve to -- across the whole
substitution range -- has a skeleton recipe (skeletons.yaml) of that kind AND
a bar program (bar_programs.yaml). Also pins the param closure: every $-ref
resolves, every skeleton repeat-param is bound by its entry, and the rung
recipes are key-free in length (the program fit never sees the home key).
"""

from dataclasses import fields as dataclass_fields
from fractions import Fraction

from grammar.bar_interpreter import load_bar_programs
from grammar.plan_types import SegmentParams
from grammar.program_types import Entry, ProgramTable
from grammar.skeleton_lang import compose, load_skeletons, recipe_kind

# Planner-owned SegmentParams draws: never bindable from the program table.
_PLANNER_OWNED: frozenset[str] = frozenset({"cell_variant", "scalar_bias"})


def validate_program(*, table: ProgramTable, source: str) -> None:
    fields: dict[str, tuple[int, int]] = {
        r.field: (r.lo, r.hi) for r in table.ranges
    }
    for entry in tuple(e for _name, entries in table.parts for e in entries):
        _check_params(entry=entry, fields=fields,
                      rung_field=table.rung_field, source=source)
        if entry.foreach is None:
            for name in _recipe_names(entry=entry, fields=fields,
                                      source=source):
                _check_recipe(name=name, entry=entry, source=source)
            continue
        _check_rungs(entry=entry, source=source)


def _check_params(*, entry: Entry, fields: dict[str, tuple[int, int]],
                  rung_field: str, source: str) -> None:
    where: str = f"{source}: {entry.kind}"
    bindable: frozenset[str] = frozenset(
        f.name for f in dataclass_fields(SegmentParams)
    ) - _PLANNER_OWNED
    for key, value in entry.params:
        assert key in bindable, (
            f"{where}: params key {key!r} is not a bindable SegmentParams "
            f"field; bindable: {sorted(bindable)}"
        )
        if isinstance(value, str):
            assert value.startswith("$") and value[1:] in (
                set(fields) | {rung_field}), (
                f"{where}: params value {value!r} must be an int or a "
                f"$-prefixed fit field"
            )
            continue
        assert isinstance(value, int), (
            f"{where}: params value {value!r} must be an int or a $-reference"
        )


def _recipe_names(*, entry: Entry, fields: dict[str, tuple[int, int]],
                  source: str) -> tuple[str, ...]:
    """Every concrete recipe name the entry's template can resolve to."""
    template: str = entry.recipe or ""
    head, sep, field = template.partition("$")
    if not sep:
        return (template,)
    assert field in fields, (
        f"{source}: {entry.kind}: recipe template {template!r} references "
        f"unknown fit field {field!r}; known: {sorted(fields)}"
    )
    lo, hi = fields[field]
    return tuple(f"{head}{v}" for v in range(lo, hi + 1))


def _check_recipe(*, name: str, entry: Entry, source: str) -> None:
    where: str = f"{source}: {entry.kind}"
    kind: str | None = recipe_kind(recipe=name)
    assert kind is not None, (
        f"{where}: no skeleton recipe {name!r} in skeletons.yaml"
    )
    assert kind == entry.kind, (
        f"{where}: skeleton recipe {name!r} declares kind {kind!r}"
    )
    assert name in load_bar_programs(), (
        f"{where}: recipe {name!r} has no bar program in bar_programs.yaml"
    )
    bound: set[str] = {key for key, _v in entry.params}
    for part in load_skeletons().recipes[name].parts:
        assert part.repeat_param is None or part.repeat_param in bound, (
            f"{where}: recipe {name!r} needs ${part.repeat_param} but the "
            f"entry binds only {sorted(bound)}"
        )


def _check_rungs(*, entry: Entry, source: str) -> None:
    for _slot, name in entry.rung_recipes:
        _check_recipe(name=name, entry=entry, source=source)
        for part in load_skeletons().recipes[name].parts:
            assert part.repeat_param is None, (
                f"{source}: {entry.kind}: rung recipe {name!r} must use "
                f"literal repeats (the program fit is key-free)"
            )
    named: dict[str, str] = dict(entry.rung_recipes)
    major, minor = _bars_of(named["major"]), _bars_of(named["minor"])
    assert major == minor, (
        f"{source}: {entry.kind}: major rung recipe spans {major} bars, "
        f"minor spans {minor} -- they must be equal (the fit is key-free)"
    )


def _bars_of(name: str) -> int:
    total: Fraction = sum(
        (c.span for c in compose(recipe=name, bindings=())), Fraction(0),
    )
    return int(total)
