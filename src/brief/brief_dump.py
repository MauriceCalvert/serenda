"""Serialize a resolved brief to a ``.brief`` YAML file.

The resolved brief (``common.domain.ResolvedBrief``, a frozen dataclass) is the
fully defaults-applied form that actually drove the piece -- deterministic per
(brief, seed), so the ``.brief`` is a faithful, reproducible snapshot.

The composition driver writes it (``driver_outputs._write_brief``), twice per compose:
at the subject draw, BEFORE planning and the body can refuse the piece, so a rejected
compose still names the subject it drew and reproduces (D003, finding #0377); and again
after the body, naming the subject that PLAYED (the weave's substitute-on-refuse can
change it). It lives in the ``brief`` package, beside the resolver whose output it
serialises, and not at the publisher edge: the driver may not import the publisher,
which imports the engine (A009, one import direction).

``dataclasses.asdict`` recurses into the nested frozen dataclasses, but leaves
YAML-hostile leaves: ``Fraction`` (e.g. breath_unit) and tuples (metre,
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


def dump_brief(brief: object, path: Path, *, drawn_subject: str | None) -> Path:
    """Write ``brief`` (a ResolvedBrief) to ``path`` as YAML; returns ``path``.

    ``drawn_subject`` names the committed library subject the piece PLAYED (the pair's
    ``source_stem``, surfaced as ``ComposeResult.drawn_subject``); None when no library row
    produced the subject (a figuration piece, a subject composed on demand, a brief resolved
    without composing). It is written directly after ``subject_stem``, which keeps its one
    meaning, the pin the brief ASKED for: the brief is the input and cannot know which row an
    unpinned seed draws, so the choice rides beside it, not inside it. A pin names exactly one
    row, so a pinned brief and the subject it played must agree."""
    assert dataclasses.is_dataclass(brief), (
        f"dump_brief expects a ResolvedBrief dataclass, got {type(brief).__name__}"
    )
    data: object = _yamlify(dataclasses.asdict(brief))
    assert isinstance(data, dict) and "subject_stem" in data and "drawn_subject" not in data, (
        f"dump_brief writes `drawn_subject` directly after the brief's `subject_stem`; this brief "
        f"has no subject_stem field or already has a drawn_subject one -- a brief field was "
        f"renamed or collides with the provenance key, rename one of them"
    )
    pinned: object = data["subject_stem"]
    assert pinned is None or pinned == drawn_subject, (
        f"the brief pins subject {pinned!r} but the piece played {drawn_subject!r}: a pin names "
        f"exactly one library row, so the two cannot differ -- the draw did not honour the pin"
    )
    ordered: dict = {}
    for key, value in data.items():
        ordered[key] = value
        if key == "subject_stem":
            ordered["drawn_subject"] = drawn_subject
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(ordered, sort_keys=False, default_flow_style=False, allow_unicode=True),
        encoding="utf-8",
    )
    return path
