"""Exact time, stream identity, and annotation boundaries for the audit."""
from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple


class Attack(NamedTuple):
    part: int
    at: Fraction
    pitch: int


class Note(NamedTuple):
    attack: Attack
    end: Fraction
    release_doubt: bool
    bar: int | None


class Movement(NamedTuple):
    id: int
    catalog: str
    number: str
    ordinal: int
    source: str
    sha256: str
    origin: int
    ppq: int
    numerator: int | None
    denominator: int | None

    @property
    def key(self) -> tuple[str, str, int]:
        return self.catalog, self.number, self.ordinal


class MetreChange(NamedTuple):
    at: Fraction
    numerator: int
    denominator: int


@dataclass(frozen=True)
class Score:
    movement: Movement
    notes: tuple[Note, ...]
    metre_changes: tuple[MetreChange, ...]


class Window(NamedTuple):
    part: int
    start: Fraction
    stop: Fraction

    def contains(self, attack: Attack) -> bool:
        return attack.part == self.part and self.start <= attack.at < self.stop


class Section(NamedTuple):
    title: str
    start: Fraction
    stop: Fraction


class Claim(NamedTuple):
    name: str
    operation: str
    data: dict[str, object]
