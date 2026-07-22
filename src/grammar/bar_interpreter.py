"""Bar-program interpreter: data/grammars/ritornello/bar_programs.yaml -> figure calls.

Each recipe's program is an ordered figure script mirroring its skeleton recipe
bar for bar; the interpreter walks a bar cursor and each figure consumes its
span. Arg values are literals, $<field> (a SegmentParams field), or $index
(the 0-based iteration of a step carrying `repeat`). Defensive parse: an
unknown figure or $-reference throws at load naming the file, the program, and
the fix (E007 fixtures in tests/ritornello_tables_test.py); the cursor must
land exactly on the segment's bar count.
"""

from dataclasses import dataclass, fields as dataclass_fields
from functools import cache
from pathlib import Path

import yaml

from common.domain import Note
from grammar.plan_types import SegmentParams
from grammar.emit import Frame
from grammar.registry import known_figures, figure_for

_PROGRAMS_PATH: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "ritornello"
    / "bar_programs.yaml"
)
_INDEX_REF: str = "index"
_PARAM_FIELDS: frozenset[str] = frozenset(
    f.name for f in dataclass_fields(SegmentParams)
)


@dataclass(frozen=True)
class Step:
    figure: str
    args: tuple[tuple[str, object], ...]
    repeat: int | None         # literal repeat (None when param-bound)
    repeat_param: str | None   # SegmentParams field naming the repeat


def parse_programs(*, data: object,
                   source: str) -> dict[str, tuple[Step, ...]]:
    """Parse + validate all programs (testable on raw dicts)."""
    assert isinstance(data, dict) and data, (
        f"{source}: top level must be a non-empty recipe -> steps mapping"
    )
    out: dict[str, tuple[Step, ...]] = {}
    for name, steps in data.items():
        assert isinstance(steps, list) and steps, (
            f"{source}: program {name!r} must be a non-empty step list"
        )
        out[str(name)] = tuple(
            _step(program=str(name), raw=s, source=source) for s in steps
        )
    return out


def _step(*, program: str, raw: object, source: str) -> Step:
    where: str = f"{source}: program {program!r}"
    if isinstance(raw, str):
        figure, args = raw, {}
    else:
        assert isinstance(raw, dict) and len(raw) == 1, (
            f"{where}: a step is a figure name or a one-key {{figure: args}} "
            f"mapping, got {raw!r}"
        )
        figure, args = next(iter(raw.items()))
        assert isinstance(args, dict), (
            f"{where}: {figure} args must be a mapping, got {args!r}"
        )
    assert figure in known_figures(), (
        f"{where}: unknown figure {figure!r}; known: {sorted(known_figures())}"
    )
    repeat: object = args.get("repeat", 1)
    plain: tuple[tuple[str, object], ...] = tuple(
        (str(k), _checked_value(where=where, figure=str(figure), value=v))
        for k, v in args.items() if k != "repeat"
    )
    uses_index: bool = any(v == f"${_INDEX_REF}" for _k, v in plain)
    assert not uses_index or "repeat" in args, (
        f"{where}: {figure} uses $index but has no repeat to iterate"
    )
    if isinstance(repeat, str):
        param: str = _param_ref(where=where, figure=str(figure), value=repeat)
        assert param != _INDEX_REF, f"{where}: repeat cannot be $index"
        return Step(figure=str(figure), args=plain, repeat=None,
                    repeat_param=param)
    assert isinstance(repeat, int) and repeat >= 1, (
        f"{where}: literal repeat must be >= 1, got {repeat!r}"
    )
    return Step(figure=str(figure), args=plain, repeat=repeat, repeat_param=None)


def _checked_value(*, where: str, figure: str, value: object) -> object:
    if isinstance(value, str):
        _param_ref(where=where, figure=figure, value=value)
        return value
    assert isinstance(value, (int, bool)), (
        f"{where}: {figure} arg {value!r} must be an int, bool, or $-reference"
    )
    return value


def _param_ref(*, where: str, figure: str, value: str) -> str:
    assert value.startswith("$") and (
        value[1:] in _PARAM_FIELDS or value[1:] == _INDEX_REF), (
        f"{where}: {figure} reference {value!r} must be $index or a "
        f"$-prefixed SegmentParams field {sorted(_PARAM_FIELDS)}"
    )
    return value[1:]


@cache
def load_bar_programs() -> dict[str, tuple[Step, ...]]:
    assert _PROGRAMS_PATH.exists(), (
        f"ritornello bar programs not found: {_PROGRAMS_PATH}"
    )
    with _PROGRAMS_PATH.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    return parse_programs(data=data, source=_PROGRAMS_PATH.name)


def run_program(notes: list[Note], *, frame: Frame) -> None:
    """Render the frame's segment by walking its recipe's bar program."""
    program: tuple[Step, ...] | None = load_bar_programs().get(
        frame.seg.recipe)
    assert program is not None, (
        f"segment recipe {frame.seg.recipe!r} has no bar program; known: "
        f"{sorted(load_bar_programs())} (data/grammars/ritornello/bar_programs.yaml)"
    )
    cursor: int = 0
    for step in program:
        count: int = step.repeat if step.repeat is not None else getattr(
            frame.seg.params, step.repeat_param or "")
        assert count >= 0, f"{frame.seg.recipe}: repeat {count} is negative"
        for i in range(count):
            args: dict = {
                k: _resolved(value=v, params=frame.seg.params, index=i)
                for k, v in step.args
            }
            cursor += figure_for(step.figure)(notes, frame=frame, cursor=cursor,
                                          args=args)
    assert cursor == frame.seg.bars, (
        f"{frame.seg.kind}/{frame.seg.recipe}: bar program covered {cursor} "
        f"bars but the skeleton spans {frame.seg.bars}; the two must mirror "
        f"bar for bar"
    )


def _resolved(*, value: object, params: SegmentParams, index: int) -> object:
    if not isinstance(value, str):
        return value
    name: str = value[1:]   # $-form validated at load
    return index if name == _INDEX_REF else getattr(params, name)
