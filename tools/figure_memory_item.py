"""figure_memory_item -- the contract every figure-memory M1.0 item module implements (figure_memory.md sec 2.1).

An item module is `tools/figure_memory_<item>.py`, named in `mine_figure_memory.ITEMS` beside the artefact it
stages. It exposes exactly two names the CLI reads:

  DEFINITIONS: Mapping[str, str]    each statistic it stages -> the source (file:line) its definition comes
                                    from, e.g. {"shape carried": "output/nvoice_parts/m1/understand/
                                    corpus_carry_probe.py:106-111"}; provenance.json records it
  measure(*, corpus: Corpus, registration: Mapping[str, object]) -> ItemResult

`registration` is the item's OWN block of `preregistration.yaml` (`items.<item>`), already checked whole by
`figure_memory_registration`: its populations by role (`registration["populations"]["read"]`), its priors and
rules. An item never opens the DB or a population itself: `corpus.population(name)` reads a NAMED population once,
applying that population's registered refusals, and every read is stamped in the provenance.

An `ItemResult` is the item's name, its artefact -- exactly `{summary, rows}`, plain YAML (dicts, lists, str,
int, float, bool, None; never a tuple) -- and its checks. An `ItemCheck` with `stop=True` is a REPRODUCTION (F1 on the
pilot, F4 on the archive): if one fails, the run prints it and writes nothing. A `stop=False` check is reported in
the provenance and never gates anything (a decision rule's outcome, a quoted prior beside its reading).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from typing import Mapping

from figure_memory_corpus import FmMovement, PopulationRead, harmony, read_population
from nvoice_chord_window import ChordWindow

ARTEFACT_KEYS = ("summary", "rows")


@dataclass(frozen=True)
class ItemCheck:
    label: str      # what was compared, e.g. "F1 pilot BWV 846.1 pattern"
    ok: bool
    detail: str     # measured against expected, stated so a failure names its fix
    stop: bool      # a reproduction: failing it stops the run and nothing is written


@dataclass(frozen=True)
class ItemResult:
    name: str                          # the registration's item key, e.g. "f1_carry"
    artefact: Mapping[str, object]     # exactly {summary: mapping, rows: list of mappings}
    checks: tuple[ItemCheck, ...]

    def __post_init__(self) -> None:
        assert isinstance(self.name, str) and self.name, f"ItemResult: an item names itself, got {self.name!r}"
        assert isinstance(self.artefact, dict) and tuple(self.artefact) == ARTEFACT_KEYS, (
            f"{self.name}: the artefact is exactly {list(ARTEFACT_KEYS)}, in that order; got {list(self.artefact)}")
        assert isinstance(self.artefact["summary"], dict), f"{self.name}: `summary` must be a mapping"
        rows = self.artefact["rows"]
        assert isinstance(rows, list) and all(isinstance(r, dict) for r in rows), (
            f"{self.name}: `rows` must be a list of mappings")
        assert isinstance(self.checks, tuple) and all(isinstance(c, ItemCheck) for c in self.checks), (
            f"{self.name}: `checks` must be a tuple of ItemCheck")


@dataclass(frozen=True)
class Corpus:
    """The read-only corpus as items see it: each NAMED population read once, under its registered refusals."""
    conn: sqlite3.Connection
    db_path: str
    refusals: Mapping[str, frozenset[str]]
    read: dict[str, PopulationRead] = field(default_factory=dict)    # every population read, first-read order

    def population(self, name: str) -> PopulationRead:
        assert name in self.refusals, (
            f"population {name!r} registers no refusals in preregistration.yaml `refusals`; name it there "
            f"(and as one of the reading item's `populations`) before an item reads it")
        if name not in self.read:
            self.read[name] = read_population(self.conn, name, refuse=self.refusals[name])
        return self.read[name]

    def harmony(self, movement: FmMovement) -> tuple[ChordWindow, ...]:
        return harmony(self.conn, self.db_path, movement)
