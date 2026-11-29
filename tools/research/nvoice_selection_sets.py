"""The named SETS a population's recipe refers to, and the readers that hydrate them.

A number set, a movement set, a duplicate source and a base are each a small named thing with a
`why:` beside it. They live together, with their own readers, because they are read together and
because a type and a four-line reader do not earn two modules (M008 forces the cohesion; it does not
ask for ceremony).

Every value is checked field by field: external data is faulty until proven otherwise, and a refusal
names the file, the key and what was legal.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import nvoice_data_read as rd
from nvoice_movement_key import MovementKey, key_from_triple, keys_from_triples

BASE_GENRE_SLICE = "genre_slice"
BASE_LINES_SCOPE = "lines_scope"
BASE_KINDS = (BASE_GENRE_SLICE, BASE_LINES_SCOPE)
_NUMBER_SET_KEYS = frozenset({"why"})
_NUMBER_SET_OPTIONAL = frozenset({"reject_reason"})
_NUMBER_SET_SHAPES = (frozenset({"numbers"}), frozenset({"staged_slice", "field"}))
_MOVEMENT_SET_KEYS = frozenset({"why", "members"})
_DUPLICATE_KEYS = frozenset({"movement", "why"})
_BASE_KEYS: Mapping[str, frozenset[str]] = {
    BASE_GENRE_SLICE: frozenset({"kind", "slice", "corpus_genre"}),
    BASE_LINES_SCOPE: frozenset({"kind", "why", "sections", "scorings", "corpus_genre",
                                 "max_actuators", "min_sounding_actuators"})}
_BASE_OPTIONAL = frozenset({"max_actuators", "why", "staged_slice"})


@dataclass(frozen=True)
class NumberSet:
    """Catalogue NUMBERS (every ordinal of those works), stated or read off a committed slice."""
    name: str
    why: str
    reject_reason: str          # the words a family's refusal stands against a member; "" when never refused
    numbers: tuple[str, ...]
    staged_slice: str
    staged_field: str

    def __post_init__(self) -> None:
        assert bool(self.numbers) != bool(self.staged_slice), (
            f"number_set {self.name}: state `numbers:` or `staged_slice:`, never both and never neither")


@dataclass(frozen=True)
class MovementSet:
    """A named set of movements, with the reason it is named: dropped by `without:`, kept by `only:`."""
    name: str
    why: str
    members: tuple[MovementKey, ...]


@dataclass(frozen=True)
class DuplicateSource:
    """One piece of music encoded twice in the catalogue."""
    movement: MovementKey
    why: str


@dataclass(frozen=True)
class Base:
    """Where a derivation starts, before any selection runs."""
    name: str
    kind: str
    why: str
    slice_name: str
    staged_slice: str           # the committed mined slice this base is also read against; "" when none
    corpus_genre: str
    max_actuators: int
    sections: tuple[str, ...]
    scorings: tuple[str, ...]
    min_sounding_actuators: int

    def __post_init__(self) -> None:
        assert self.kind in BASE_KINDS, f"base {self.name}: kind {self.kind!r} is not one of {list(BASE_KINDS)}"
        assert self.kind == BASE_LINES_SCOPE or not (self.sections or self.scorings), (
            f"base {self.name}: sections and scorings belong to a {BASE_LINES_SCOPE} base")


def read_number_set(name: str, raw: object, *, source: str) -> NumberSet:
    where = f"{source}: number_sets.{name}"
    assert isinstance(raw, dict), f"{where}: expected a mapping, got {type(raw).__name__}"
    shape = [s for s in _NUMBER_SET_SHAPES if s <= set(raw)]
    assert len(shape) == 1, f"{where}: state exactly one of {[sorted(s) for s in _NUMBER_SET_SHAPES]}, got {sorted(raw)}"
    block = rd.exact(raw, _NUMBER_SET_KEYS | shape[0], source=where, optional=_NUMBER_SET_OPTIONAL)
    numbers = rd.texts(block["numbers"], source=f"{where}.numbers") if "numbers" in block else ()
    return NumberSet(name=name, why=rd.text(block["why"], source=f"{where}.why"), numbers=numbers,
                     reject_reason=rd.text(block["reject_reason"], source=f"{where}.reject_reason") if "reject_reason" in block else "",
                     staged_slice=rd.text(block["staged_slice"], source=f"{where}.staged_slice") if not numbers else "",
                     staged_field=rd.text(block["field"], source=f"{where}.field") if not numbers else "")


def read_movement_set(name: str, raw: object, *, source: str) -> MovementSet:
    where = f"{source}: movement_sets.{name}"
    block = rd.exact(raw, _MOVEMENT_SET_KEYS, source=where)
    return MovementSet(name=name, why=rd.text(block["why"], source=f"{where}.why"),
                        members=keys_from_triples(block["members"], source=f"{where}.members"))


def read_duplicate(index: int, raw: object, *, source: str) -> DuplicateSource:
    where = f"{source}: duplicate_sources[{index}]"
    block = rd.exact(raw, _DUPLICATE_KEYS, source=where)
    return DuplicateSource(movement=key_from_triple(block["movement"], source=f"{where}.movement"),
                           why=rd.text(block["why"], source=f"{where}.why"))


def read_base(name: str, raw: object, *, source: str) -> Base:
    where = f"{source}: bases.{name}"
    assert isinstance(raw, dict), f"{where}: expected a mapping, got {type(raw).__name__}"
    kind = rd.one_of(raw.get("kind"), tuple(_BASE_KEYS), source=f"{where}.kind")
    block = rd.exact(raw, _BASE_KEYS[kind], source=where, optional=_BASE_OPTIONAL)
    lines = kind == BASE_LINES_SCOPE
    return Base(name=name, kind=kind, why=rd.text(block["why"], source=f"{where}.why") if "why" in block else "",
                slice_name=rd.text(block["slice"], source=f"{where}.slice") if not lines else "",
                staged_slice=rd.text(block["staged_slice"], source=f"{where}.staged_slice") if "staged_slice" in block else "",
                corpus_genre=rd.text(block["corpus_genre"], source=f"{where}.corpus_genre"),
                max_actuators=rd.counting(block.get("max_actuators", 0), source=f"{where}.max_actuators"),
                sections=rd.texts(block["sections"], source=f"{where}.sections") if lines else (),
                scorings=rd.texts(block["scorings"], source=f"{where}.scorings") if lines else (),
                min_sounding_actuators=rd.counting(block["min_sounding_actuators"],
                                                   source=f"{where}.min_sounding_actuators") if lines else 0)


