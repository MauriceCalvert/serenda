"""Parser for the ritornello program table (data/grammars/ritornello/program.yaml).

Defensive parse into program_types records; `load_program` also runs the
load-time closure checks (program_validate): every entry's kind must have a
skeleton recipe AND a bar program for every reachable substitution -- the
validation that replaced plan_types' hard-coded SEGMENT_KINDS set.
"""

from functools import cache
from pathlib import Path

import yaml

from grammar.key_resolver import key_symbols
from grammar.program_types import Entry, FieldRange, ProgramTable
from grammar.program_validate import validate_program

_PROGRAM_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "ritornello" / "program.yaml"
)
_TOP_KEYS: frozenset[str] = frozenset(
    {"ranges", "odd_delta", "rung_step", "ladders", "a_segments", "b_segments"}
)
_RUNG_SLOTS: frozenset[str] = frozenset({"launch", "major", "minor"})


def parse_program(*, data: object, source: str) -> ProgramTable:
    """Parse + structurally validate the table (testable on raw dicts)."""
    assert isinstance(data, dict) and set(data) == _TOP_KEYS, (
        f"{source}: top level must be exactly {sorted(_TOP_KEYS)}"
    )
    ranges: tuple[FieldRange, ...] = _ranges(raw=data["ranges"], source=source)
    fields: set[str] = {r.field for r in ranges}
    odd: frozenset[str] = frozenset(str(f) for f in data["odd_delta"])
    assert odd <= fields, (
        f"{source}: odd_delta fields {sorted(odd - fields)} not in ranges"
    )
    rung: object = data["rung_step"]
    assert isinstance(rung, dict) and set(rung) == {"field", "choices"}, (
        f"{source}: rung_step must be exactly {{field, choices}}"
    )
    choices: tuple[int, ...] = tuple(int(c) for c in rung["choices"])
    assert choices, f"{source}: rung_step.choices must be non-empty"
    ladders: tuple[tuple[int, tuple[str, ...]], ...] = _ladders(
        raw=data["ladders"], choices=choices, source=source,
    )
    return ProgramTable(
        ranges=ranges, odd_delta=odd, rung_field=str(rung["field"]),
        rung_choices=choices, ladders=ladders,
        a_entries=_entries(raw=data["a_segments"], part="a_segments",
                           source=source),
        b_entries=_entries(raw=data["b_segments"], part="b_segments",
                           source=source),
    )


def _ranges(*, raw: object, source: str) -> tuple[FieldRange, ...]:
    assert isinstance(raw, list) and raw, (
        f"{source}: ranges must be a non-empty list of [field, lo, hi]"
    )
    out: list[FieldRange] = []
    for row in raw:
        assert isinstance(row, list) and len(row) == 3, (
            f"{source}: ranges row {row!r} must be [field, lo, hi]"
        )
        lo, hi = int(row[1]), int(row[2])
        assert lo <= hi, f"{source}: range {row[0]}: lo {lo} > hi {hi}"
        out.append(FieldRange(field=str(row[0]), lo=lo, hi=hi))
    assert len({r.field for r in out}) == len(out), (
        f"{source}: duplicate field in ranges"
    )
    return tuple(out)


def _ladders(*, raw: object, choices: tuple[int, ...],
             source: str) -> tuple[tuple[int, tuple[str, ...]], ...]:
    assert isinstance(raw, dict) and set(raw) == set(choices), (
        f"{source}: ladders keys must be exactly the rung_step choices "
        f"{sorted(choices)}"
    )
    out: list[tuple[int, tuple[str, ...]]] = []
    for step, symbols in raw.items():
        assert isinstance(symbols, list) and symbols, (
            f"{source}: ladder {step}: must be a non-empty symbol list"
        )
        for s in symbols:
            assert s in key_symbols(), (
                f"{source}: ladder {step}: unknown key symbol {s!r}; known: "
                f"{sorted(key_symbols())}"
            )
        out.append((int(step), tuple(str(s) for s in symbols)))
    lengths: set[int] = {len(ladder) for _step, ladder in out}
    assert len(lengths) == 1, (
        f"{source}: all ladders must have the same rung count, got {lengths}"
    )
    return tuple(out)


def _entries(*, raw: object, part: str, source: str) -> tuple[Entry, ...]:
    assert isinstance(raw, list) and raw, (
        f"{source}: {part} must be a non-empty entry list"
    )
    return tuple(_entry(raw=e, part=part, source=source) for e in raw)


def _entry(*, raw: object, part: str, source: str) -> Entry:
    where: str = f"{source}: {part} entry {raw!r}"
    assert isinstance(raw, dict) and "kind" in raw, f"{where}: needs a kind"
    allowed: set[str] = {"kind", "recipe", "key", "foreach", "recipes",
                         "params"}
    assert set(raw) <= allowed, (
        f"{where}: unknown keys {sorted(set(raw) - allowed)}"
    )
    params_raw: object = raw.get("params", {})
    assert isinstance(params_raw, dict), f"{where}: params must be a mapping"
    params: tuple[tuple[str, object], ...] = tuple(
        (str(k), v) for k, v in params_raw.items()
    )
    if "foreach" in raw:
        assert raw["foreach"] == "rungs" and set(raw) <= {
            "kind", "foreach", "recipes", "params"}, (
            f"{where}: foreach supports only 'rungs' (no recipe/key fields)"
        )
        rung_recipes: object = raw.get("recipes")
        assert isinstance(rung_recipes, dict) and (
            set(rung_recipes) == _RUNG_SLOTS), (
            f"{where}: foreach recipes must map exactly {sorted(_RUNG_SLOTS)}"
        )
        return Entry(kind=str(raw["kind"]), recipe=None, key_symbol=None,
                     foreach="rungs",
                     rung_recipes=tuple((str(k), str(v))
                                        for k, v in rung_recipes.items()),
                     params=params)
    assert "recipe" in raw and "key" in raw, (
        f"{where}: a plain entry needs recipe and key"
    )
    assert raw["key"] in key_symbols(), (
        f"{where}: unknown key symbol {raw['key']!r}; known: "
        f"{sorted(key_symbols())}"
    )
    return Entry(kind=str(raw["kind"]), recipe=str(raw["recipe"]),
                 key_symbol=str(raw["key"]), foreach=None, rung_recipes=(),
                 params=params)


@cache
def load_program() -> ProgramTable:
    assert _PROGRAM_PATH.exists(), (
        f"ritornello program table not found: {_PROGRAM_PATH}"
    )
    with _PROGRAM_PATH.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    table: ProgramTable = parse_program(data=data, source=_PROGRAM_PATH.name)
    validate_program(table=table, source=_PROGRAM_PATH.name)
    return table
