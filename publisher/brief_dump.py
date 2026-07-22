"""Serialize a resolved brief to a ``.brief`` YAML file.

The resolved brief (``common.domain.ResolvedBrief``, a frozen dataclass) is the
fully defaults-applied form that actually drove the piece -- deterministic per
(brief, seed), so the ``.brief`` is a faithful, reproducible snapshot. No
serializer exists in the engine; this is it.

``dataclasses.asdict`` recurses into the nested frozen dataclasses, but leaves
YAML-hostile leaves: ``Fraction`` (anacrusis, breath_unit) and tuples (metre,
notes_per_bar, instrumentation). A recursive pass converts Fraction->str and
tuple->list, and asserts on any unexpected leaf type -- a defensive tripwire, so
a new non-YAML field surfaces loudly instead of crashing yaml.safe_dump.
"""

import dataclasses
from fractions import Fraction
from pathlib import Path

import yaml

_SCALAR_TYPES: tuple[type, ...] = (str, int, float, bool)


def _yamlify(obj: object) -> object:
    """Recursively coerce an asdict tree into YAML-safe scalars/containers."""
    if obj is None or isinstance(obj, _SCALAR_TYPES):
        return obj
    if isinstance(obj, Fraction):
        return str(obj)                      # "1/8"; round-trips via Fraction(str)
    if isinstance(obj, dict):
        return {k: _yamlify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_yamlify(v) for v in obj]
    raise AssertionError(
        f"brief field of type {type(obj).__name__} ({obj!r}) is not YAML-safe; "
        f"extend _yamlify to handle it"
    )


def dump_brief(brief: object, path: Path) -> Path:
    """Write ``brief`` (a ResolvedBrief) to ``path`` as YAML; returns ``path``."""
    assert dataclasses.is_dataclass(brief), (
        f"dump_brief expects a ResolvedBrief dataclass, got {type(brief).__name__}"
    )
    data: object = _yamlify(dataclasses.asdict(brief))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, default_flow_style=False, allow_unicode=True),
        encoding="utf-8",
    )
    return path
