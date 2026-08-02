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
_REQUIRED_KEYS: frozenset[str] = frozenset(
    {"ranges", "odd_delta", "rung_step", "ladders"}
)
# The two ways a program may name its parts; a file uses exactly one. The A/B pair is
# ritornello's and is kept verbatim so its bytes do not move. `parts` is the general form
# E2 adds -- an ORDERED list of {name, segments}, because a form's parts have an order and
# a mapping does not promise one. `performance` names the parts a repeat sounds twice
# (A004) and is legal under either shape.
_AB_KEYS: frozenset[str] = frozenset({"a_segments", "b_segments"})
_PARTS_KEY: str = "parts"
_PERFORMANCE_KEY: str = "performance"
_RUNG_SLOTS: frozenset[str] = frozenset({"launch", "major", "minor"})


def parse_program(*, data: object, source: str) -> ProgramTable:
    """Parse + structurally validate the table (testable on raw dicts)."""
    assert isinstance(data, dict), f"{source}: top level must be a mapping"
    keys: set[str] = set(data)
    assert _REQUIRED_KEYS <= keys, (
        f"{source}: top level is missing {sorted(_REQUIRED_KEYS - keys)}"
    )
    has_ab, has_parts = _AB_KEYS <= keys, _PARTS_KEY in keys
    assert has_ab != has_parts, (
        f"{source}: name the parts EITHER as {sorted(_AB_KEYS)} (the two-part form) OR as "
        f"a {_PARTS_KEY!r} list of {{name, segments}} (N parts) -- this file has "
        f"{'both' if has_ab and has_parts else 'neither'}"
    )
    extra: set[str] = keys - _REQUIRED_KEYS - _AB_KEYS - {_PARTS_KEY, _PERFORMANCE_KEY}
    assert not extra, f"{source}: unknown top-level keys {sorted(extra)}"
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
    parts: tuple[tuple[str, tuple[Entry, ...]], ...] = _parts(data=data, source=source)
    return ProgramTable(
        ranges=ranges, odd_delta=odd, rung_field=str(rung["field"]),
        rung_choices=choices, ladders=ladders, parts=parts,
        performance=_performance(raw=data.get(_PERFORMANCE_KEY), parts=parts,
                                 source=source),
    )


def _parts(*, data: dict, source: str) -> tuple[tuple[str, tuple[Entry, ...]], ...]:
    """The program's ordered named parts, from whichever surface form the file uses."""
    if _PARTS_KEY not in data:
        return (("a", _entries(raw=data["a_segments"], part="a_segments", source=source)),
                ("b", _entries(raw=data["b_segments"], part="b_segments", source=source)))
    raw: object = data[_PARTS_KEY]
    assert isinstance(raw, list) and raw, (
        f"{source}: {_PARTS_KEY} must be a non-empty ORDERED list of {{name, segments}}"
    )
    out: list[tuple[str, tuple[Entry, ...]]] = []
    for item in raw:
        assert isinstance(item, dict) and set(item) == {"name", "segments"}, (
            f"{source}: each part must be exactly {{name, segments}}, got {item!r}"
        )
        name: str = str(item["name"])
        out.append((name, _entries(raw=item["segments"], part=name, source=source)))
    names: list[str] = [n for n, _e in out]
    assert len(set(names)) == len(names), (
        f"{source}: duplicate part name in {names} -- a part is addressed by name"
    )
    return tuple(out)


def _performance(*, raw: object, parts: tuple[tuple[str, tuple[Entry, ...]], ...],
                 source: str) -> tuple[str, ...]:
    """The parts a performance repeats (A004).

    Every name must be a part this program declares: a repeat of a part that does not
    exist is a typo, and ignoring it silently would drop a repeat the author asked for.
    """
    if raw is None:
        return ()
    assert isinstance(raw, list), (
        f"{source}: {_PERFORMANCE_KEY} must be a list of part names to repeat"
    )
    names: set[str] = {n for n, _e in parts}
    repeats: tuple[str, ...] = tuple(str(n) for n in raw)
    unknown: list[str] = [n for n in repeats if n not in names]
    assert not unknown, (
        f"{source}: {_PERFORMANCE_KEY} names {unknown}, which are not parts of this "
        f"program; it declares {sorted(names)}"
    )
    return repeats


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
