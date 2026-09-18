"""Exact-key YAML reading for the N-voice selection data (`data/selection/`).

The one place the S0 loaders say what a well-formed block is, so `families.yaml` and
`populations.yaml` cannot drift into two dialects of "missing key" (A007). External data is
faulty until proven otherwise: every refusal names the FILE, the key and what was legal, and
nothing is imputed -- there is no default for an absent field and no `try` anywhere on the
path (L001; a malformed data file is unrecoverable input, D015).

`exact` refuses an unknown key as loudly as a missing one, which is the closed-key-set ruling
(#0380/#0397): a misspelt `numbers_not_in:` must not read as "no exclusion".
"""
from __future__ import annotations

from pathlib import Path
from typing import Mapping, Sequence

import yaml

from common.constants_root import _ROOT

# Only tools read this folder today, so the path is module-private rather than a
# `common.constants` export (the `counterpoint.span_draw` idiom); it moves to the facade
# the day src/ reads it.
SELECTION_DIR: Path = _ROOT / "data" / "selection"


def read_yaml(path: Path, *, schema: str) -> Mapping[str, object]:
    """Parse one `data/selection/` file and check the schema tag it declares."""
    assert path.exists(), f"{path} is missing; the N-voice selection data lives in {SELECTION_DIR}"
    data: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path}: expected a mapping at the top level, got {type(data).__name__}"
    assert data.get("schema") == schema, f"{path}: schema is {data.get('schema')!r}, this reader reads {schema!r}"
    return data


def exact(raw: object, keys: frozenset[str], *, source: str, optional: frozenset[str] = frozenset()) -> dict:
    """A mapping whose keys are exactly `keys`, plus any of `optional`."""
    assert isinstance(raw, dict), f"{source}: expected a mapping, got {type(raw).__name__}"
    missing, unknown = sorted(keys - set(raw)), sorted(set(raw) - keys - optional)
    assert not missing, f"{source}: missing key(s) {missing}; required {sorted(keys)}"
    assert not unknown, f"{source}: unknown key(s) {unknown}; legal {sorted(keys | optional)}"
    return raw


def number(raw: object, *, source: str) -> float:
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool), (
        f"{source}: expected a number, got {raw!r}")
    return float(raw)


def counting(raw: object, *, source: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0, (
        f"{source}: expected a count (an int >= 0), got {raw!r}")
    return raw


def text(raw: object, *, source: str) -> str:
    assert isinstance(raw, str) and raw, f"{source}: expected a non-empty string, got {raw!r}"
    return raw


def texts(raw: object, *, source: str) -> tuple[str, ...]:
    assert isinstance(raw, list), f"{source}: expected a list of strings, got {type(raw).__name__}"
    values = tuple(text(v, source=f"{source}[{i}]") for i, v in enumerate(raw))
    assert len(set(values)) == len(values), f"{source}: duplicate entries in {list(values)}"
    return values


def one_of(raw: object, legal: Sequence[str], *, source: str) -> str:
    value = text(raw, source=source)
    assert value in legal, f"{source}: {value!r} is not one of {sorted(legal)}"
    return value
