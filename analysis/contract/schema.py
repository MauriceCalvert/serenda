"""The analysis-output contract (analysis_harness.md move D): load a workflow result
into typed, validated dataclasses. Two families (opening / form) share section names
but carry incompatible fields, discriminated by run-kind. Round-trips the committed
Telemann JSON losslessly (asdict(load(kind, data)) == data) and REJECTS a result
missing any required field -- so every future analysis emits one checkable format.
"""
from __future__ import annotations

import json
from dataclasses import fields, is_dataclass
from typing import Any, get_args, get_origin, get_type_hints

from analysis.contract.schema_form import FormResult
from analysis.contract.schema_opening import OpeningResult

RESULT_CLASSES = {"opening": OpeningResult, "form": FormResult}


def _build(tp: Any, value: Any) -> Any:
    """Recursively build a (possibly nested) frozen dataclass from a plain dict,
    asserting every required field is present (external data is assumed faulty)."""
    if is_dataclass(tp):
        assert isinstance(value, dict), \
            f"{tp.__name__}: expected an object, got {type(value).__name__}"
        hints = get_type_hints(tp)
        for field in fields(tp):
            assert field.name in value, f"{tp.__name__}: missing field {field.name!r}"
        return tp(**{f.name: _build(hints[f.name], value[f.name]) for f in fields(tp)})
    if get_origin(tp) is list:
        (item,) = get_args(tp)
        return [_build(item, v) for v in value]
    return value


def load(kind: str, data: dict) -> Any:
    """Validate a result dict against its family and return the typed dataclass."""
    cls = RESULT_CLASSES.get(kind)
    assert cls, f"unknown run kind {kind!r}; known: {sorted(RESULT_CLASSES)}"
    return _build(cls, data)


def load_file(kind: str, path: str) -> Any:
    with open(path, encoding="utf-8") as handle:
        return load(kind, json.load(handle))
