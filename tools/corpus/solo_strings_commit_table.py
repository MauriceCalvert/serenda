"""The commit table (`tools/corpus/solo_strings_commit.yaml`): read, validated, typed.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5). The table decides which notes
enter the committed source of BWV 1001-1012, so it is external data read defensively: every
movement names its catalogue triple, its committed file (the `bwvNNNN_OO.mid` form `source_names`
parses, checked against the triple and refused if it holds a path component), its source with the
sha256 the source must still have, and its repairs, ornament reductions, marks and fold sections.
The repair and ornament operations are checked per kind by `solo_strings_commit_ops`; the prose a
row carries for the manifest (`record`) is passed through untouched.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

import yaml

from solo_strings_commit_ops import parse_ops

_FILE = re.compile(r"^bwv(\d{4})_(\d{2})\.mid$")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_METRE = re.compile(r"^(\d+)/(\d+)$")
_INSTRUMENTS: dict[str, int | None] = {"violin": 40, "cello": 42, "none": None}   # GM programs
_FOLD_STATES = ("folded", "none", "volta", "reprise")


@dataclass(frozen=True)
class Section:
    label: str
    start: int                     # played tick where pass 1 begins (at or before its first onset)
    lag: int                       # ticks from pass 1 to pass 2


@dataclass(frozen=True)
class MovementPlan:
    catalog: str
    number: str
    ordinal: int
    title: str
    file: str
    instrument: str
    program: int | None
    source: dict                   # {path, sha256} or {suite, sha256, superseded: {path, sha256}}
    metre: tuple[int, int]         # the signature the committed file states at tick 0
    pickup: Fraction               # quarters of upbeat before bar 2's downbeat; 0 = none
    repairs: tuple[dict, ...]
    reduce: tuple[dict, ...]
    marks: tuple[dict, ...]
    fold_state: str
    sections: tuple[Section, ...]
    expect: tuple[int, ...]        # played bars where the comparator must still disagree
    record: dict

    def label(self) -> str:
        return f"{self.catalog} {self.number}/{self.ordinal}"


def _file(raw: object, number: str, ordinal: int) -> str:
    assert isinstance(raw, str) and not any(p in raw for p in ("/", "\\")) and raw not in (".", ".."), (
        f"BWV {number}/{ordinal}: file {raw!r} must be a bare file name")
    found = _FILE.match(raw)
    assert found and (found.group(1), int(found.group(2))) == (number, ordinal), (
        f"BWV {number}/{ordinal}: file {raw!r} must read bwv{number}_{ordinal:02d}.mid")
    return raw


def _source(raw: object, where: str) -> dict:
    assert isinstance(raw, dict) and _SHA.match(str(raw.get("sha256", ""))), (
        f"{where}: source must be a mapping with a 64-hex sha256, got {raw!r}")
    assert ("path" in raw) != ("suite" in raw), f"{where}: source names a path OR a suite, not {raw!r}"
    superseded = raw.get("superseded") if "suite" in raw else raw        # a path source supersedes itself
    assert isinstance(superseded, dict) and superseded.get("path") and _SHA.match(str(superseded.get("sha256", ""))), (
        f"{where}: a suite source must name the corpus split file it supersedes, with its sha256: {raw!r}")
    return raw


def _sections(raw: object, state: str, where: str) -> tuple[Section, ...]:
    assert isinstance(raw, list), f"{where}: fold sections must be a list, got {raw!r}"
    sections = tuple(Section(str(s["label"]), int(s["start"]), int(s["lag"])) for s in raw)
    assert bool(sections) == (state == "folded"), f"{where}: fold state {state!r} with {len(sections)} sections"
    ends = [0] + [s.start + 2 * s.lag for s in sections]
    assert all(s.lag > 0 and s.start >= end for s, end in zip(sections, ends)), (
        f"{where}: fold sections must be in order and must not overlap: {sections}")
    return sections


def _movement(raw: dict) -> MovementPlan:
    triple = raw["triple"]
    catalog, number, ordinal = str(triple["catalog"]), str(triple["number"]), int(triple["ordinal"])
    where = f"{catalog} {number}/{ordinal}"
    assert catalog == "BWV", f"{where}: the committed folder holds BWV works only"
    metre = _METRE.match(str(raw["metre"]))
    assert metre, f"{where}: metre {raw['metre']!r} must read N/D, the signature the committed file states"
    num, den = int(metre.group(1)), int(metre.group(2))
    fold = raw["fold"]
    assert fold["state"] in _FOLD_STATES, f"{where}: fold state {fold['state']!r} not in {_FOLD_STATES}"
    assert raw["instrument"] in _INSTRUMENTS, f"{where}: instrument {raw['instrument']!r} not in {_INSTRUMENTS}"
    expect = tuple(int(b) for b in raw.get("expect_disagreements", []))
    return MovementPlan(
        catalog=catalog, number=number, ordinal=ordinal, title=str(raw["title"]),
        file=_file(raw["file"], number, ordinal), instrument=raw["instrument"],
        program=_INSTRUMENTS[raw["instrument"]], source=_source(raw["source"], where), metre=(num, den),
        pickup=Fraction(str(raw["pickup_quarters"])), repairs=parse_ops(raw.get("repairs", []), where),
        reduce=parse_ops(raw.get("reduce", []), where), marks=parse_ops(raw.get("marks", []), where),
        fold_state=fold["state"], sections=_sections(fold.get("sections", []), fold["state"], where),
        expect=expect, record=dict(raw.get("record", {})))


def load_commit_table(path: str) -> tuple[dict, tuple[MovementPlan, ...]]:
    """(the table's header, one plan per movement); refuses a duplicate triple or file."""
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("movements"), list) and raw["movements"], (
        f"{path}: expected a mapping with a non-empty 'movements' list")
    plans = tuple(_movement(m) for m in raw["movements"])
    files = [p.file for p in plans]
    assert len(set(files)) == len(files), f"{path}: a committed file is named twice"
    header = {k: v for k, v in raw.items() if k != "movements"}
    return header, plans
