"""Read the slice's promoted FORM ARCHETYPES into `Archetype` records (R10 S9).

`data/grammars/<slice>/archetypes.yaml`, promoted from the mine by a deliberate act and proved
entry by entry against its mined source by `tests/analysis/cello_prelude_grammar_test.py`. Every
number there is the `value` of a sourced entry, so this module reads `value` and nothing else.

It is external data and is treated as such: every leaf is checked for type and arity at the seam, so
a malformed shape throws here with the file and the key in the message rather than surfacing as a
wrong bar several layers down.
"""
from __future__ import annotations

from typing import Any

from common.domain_archetype import Archetype
from composition_model.solo_line_slice import read_grammar

_FILE: str = "archetypes.yaml"
_VALUE: str = "value"


def _leaf(doc: dict, *path: str) -> Any:
    """The `value` of the sourced entry at `path`, the file named in every failure."""
    node: Any = doc
    walked: list[str] = []
    for key in path:
        assert isinstance(node, dict) and key in node, (
            f"{_FILE}: no entry at {walked + [key]}; "
            f"{sorted(node)[:10] if isinstance(node, dict) else type(node).__name__}")
        node = node[key]
        walked.append(key)
    assert isinstance(node, dict) and _VALUE in node, (
        f"{_FILE}: {walked} is not a sourced entry (no `{_VALUE}`)")
    return node[_VALUE]


def _pairs(doc: dict, *path: str) -> tuple[tuple[Any, int], ...]:
    """A `value -> count` mapping as sorted pairs, so the record it goes into stays frozen."""
    found = _leaf(doc, *path)
    assert isinstance(found, dict) and found, f"{_FILE}: {list(path)} must be a non-empty mapping"
    assert all(isinstance(count, int) and count > 0 for count in found.values()), (
        f"{_FILE}: {list(path)} counts what the family wrote, so every count is a positive integer")
    return tuple(sorted(found.items()))


def _band(doc: dict, *path: str) -> tuple:
    found = _leaf(doc, *path)
    assert isinstance(found, list) and len(found) == 2 and found[0] <= found[1], (
        f"{_FILE}: {list(path)} must be an inclusive band [lo, hi], got {found!r}")
    return (found[0], found[1])


def _archetype(doc: dict, name: str) -> Archetype:
    lengths = ("archetypes", name, "phase_lengths")
    return Archetype(
        name=name,
        attested_by=int(_leaf(doc, "archetypes", name, "attested_by")),
        phase_count=_band(doc, "archetypes", name, "phase_count"),
        phase_bars=_band(doc, "archetypes", name, "phase_bars"),
        sequences=int(_leaf(doc, "archetypes", name, "sequences")),
        closes_over=str(_leaf(doc, "archetypes", name, "closes_over")),
        interior=_pairs(doc, "archetypes", name, "interior"),
        opening_lengths=_pairs(doc, *lengths, "opening"),
        interior_lengths=_pairs(doc, *lengths, "interior"),
        close_lengths=_pairs(doc, *lengths, "close"))


def load_archetypes(*, slice_name: str) -> tuple[Archetype, ...]:
    """Every form the slice attests, in name order. A slice with none cannot compose this Form."""
    doc = read_grammar(slice_name=slice_name, name=_FILE)
    shapes = doc.get("archetypes")
    assert isinstance(shapes, dict) and shapes, (
        f"{_FILE}: no archetype at all; a prelude is one of the genre's forms and there are none")
    return tuple(_archetype(doc, name) for name in sorted(shapes))
