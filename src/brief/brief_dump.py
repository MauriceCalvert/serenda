"""Serialize a resolved brief to a ``.brief`` YAML file.

The resolved brief (``common.domain.ResolvedBrief``, a frozen dataclass) is the
fully defaults-applied form that actually drove the piece -- deterministic per
(brief, seed), so the ``.brief`` is a faithful, reproducible snapshot.

The composition driver writes it (``driver_outputs._write_brief``), twice per compose:
at the subject draw, BEFORE planning and the body can refuse the piece, so a rejected
compose still names the subject it drew and reproduces (D003, finding #0377); and again
after the body, naming the subject that PLAYED (a woven piece's plan walk can take a later
draw than the first, ``driver_weave.plannable``). It lives in the ``brief`` package, beside the resolver whose output it
serialises, and not at the publisher edge: the driver may not import the publisher,
which imports the engine (A009, one import direction).

``dataclasses.asdict`` recurses into the nested frozen dataclasses, but leaves
YAML-hostile leaves: ``Fraction`` (e.g. breath_unit) and tuples (metre,
ground_degrees, deploy_exchange). A recursive pass converts Fraction->str and
tuple->list, and asserts on any unexpected leaf type -- a defensive tripwire, so
a new non-YAML field surfaces loudly instead of crashing yaml.safe_dump.
"""

import dataclasses
from fractions import Fraction
from common.ticks import Ticks
from pathlib import Path

import yaml

from common.subject_stem import stem_names

_SCALAR_TYPES: tuple[type, ...] = (str, int, float, bool)
# Brief fields that GROUP flat input keys (`common.domain_woven_idioms`): written back flat.
_FLAT: frozenset[str] = frozenset({"woven_idioms"})


def _yamlify(obj: object) -> object:
    """Recursively coerce an asdict tree into YAML-safe scalars/containers."""
    if obj is None or isinstance(obj, _SCALAR_TYPES):
        return obj
    if isinstance(obj, (Fraction, Ticks)):
        return str(obj)                      # "1/8"; round-trips via Fraction(str)
    if isinstance(obj, dict):
        return {k: _yamlify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_yamlify(v) for v in obj]
    raise AssertionError(
        f"brief field of type {type(obj).__name__} ({obj!r}) is not YAML-safe; "
        f"extend _yamlify to handle it"
    )


def brief_mapping(brief: object) -> dict:
    """A ResolvedBrief as the `.brief`'s YAML mapping: every field, YAML-safe, and the Form axis
    under its INPUT name.

    The resolved layer still calls the Form `composition_model`; the input layer renamed that field
    to `form:` in the Phase-0 hard migration, and `brief_resolver_genre` refuses the old name. The
    dumper writes a file that is READ AS INPUT, so it speaks the input vocabulary -- before #0506 it
    wrote `composition_model:` and every `.brief` this system produced was refused on its own first
    field. One mapping, because `brief_recorded` compares a re-resolved brief against a written one
    and the two must be the same projection (A007). The GROUPED fields (`_FLAT`: a sub-record the brief
    holds under M008, its keys read flat from the YAML) are written flat, under their input names."""
    assert dataclasses.is_dataclass(brief), (
        f"brief_mapping expects a ResolvedBrief dataclass, got {type(brief).__name__}")
    data: object = _yamlify(dataclasses.asdict(brief))
    assert isinstance(data, dict) and "form" not in data, (
        "a ResolvedBrief field is already called `form`, so the Form axis can no longer be written "
        "under that name without colliding -- rename one of them")
    out: dict = {}
    for key, value in data.items():
        if ((key in {"metric_feint", "subject_prizes_only"} and value is False) or (key == "ornamentation" and value == "plain")
                or (key in {"canon", "playback_tempo_bpm", "variant", "duration_seconds"} and value is None)):
            continue
        if key in _FLAT:
            assert isinstance(value, dict) and not set(value) & set(data), (
                f"the grouped field {key} must be a record whose keys no other brief field takes: {value}")
            out.update(value)
            continue
        out["form" if key == "composition_model" else key] = value
    return out


def dump_brief(brief: object, path: Path, *, drawn_subject: str | None) -> Path:
    """Write ``brief`` (a ResolvedBrief) to ``path`` as YAML; returns ``path``.

    ``drawn_subject`` names the committed library subject the piece PLAYED (the pair's
    ``source_stem``, surfaced as ``ComposeResult.drawn_subject``); None when no library row
    produced the subject (a figuration piece, a subject composed on demand, a brief resolved
    without composing). It is written directly after ``subject_stem``, which keeps its one
    meaning, the pin the brief ASKED for: the brief is the input and cannot know which row an
    unpinned seed draws, so the choice rides beside it, not inside it. A pin names exactly one
    row (ignoring case, `stem_names`), so a pinned brief and the subject it played must agree;
    `subject_stem` keeps the pin as typed and `drawn_subject` the row's own spelling."""
    data: dict = brief_mapping(brief)
    assert "subject_stem" in data and "drawn_subject" not in data, (
        "dump_brief writes `drawn_subject` directly after the brief's `subject_stem`; this brief "
        "has no subject_stem field or already has a drawn_subject one -- a brief field was "
        "renamed or collides with the provenance key, rename one of them"
    )
    pinned: object = data["subject_stem"]
    assert pinned is None or (
        isinstance(pinned, str) and drawn_subject is not None
        and stem_names(pin=pinned, stem=drawn_subject)
    ), (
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
