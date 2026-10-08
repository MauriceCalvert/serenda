"""Read one DCML-corpus movement (measures, notes, harmony labels) and lay it on a played timeline.

The DCML corpora (github.com/DCMLab/dcml_corpora) ship each movement as TSV tables extracted from
an edited MuseScore score. They are EXTERNAL data, never committed here (CC BY-NC-SA 4.0): the
agreement tool is given the corpus root, the way `solo_strings_audit` is given its comparator.

Positions are kept as the score keeps them -- a measure count `mc` and an onset inside it in WHOLE
NOTES (`mc_onset`) -- and never turned into one continuous axis here: where each measure falls on
a MIDI rendering is measured, not computed (`dcml_align`). `act_dur` is the measure's ACTUAL
length (a 6/8 pickup holds 1/8), `played_order` the measure sequence with the repeats taken.

Columns are read BY NAME: the files of one corpus do not share a column order (a `volta` or
`gracenote` column appears only where the score needs one).
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from dcml_key_spell import Key, fifths_to_pc, local_key

_END = -1                       # the `next` value that ends the piece
_ONSET_TIES = ("", "1")         # `tied`: empty = untied, 1 = a tie starts; 0 / -1 continue one


@dataclass(frozen=True)
class DcmlMeasure:
    mc: int
    act_dur: Fraction           # whole notes actually held
    bar_len: Fraction           # the time signature's nominal bar
    next: tuple[int, ...]       # successors in played order; -1 ends the piece


@dataclass(frozen=True)
class DcmlEvent:
    mc: int
    onset: Fraction             # whole notes from the measure's start
    midi: int                   # a note's pitch; -1 on a label


@dataclass(frozen=True)
class DcmlLabel:
    at: DcmlEvent
    key: Key                    # absolute local key
    root_pc: int | None         # None on a label carrying no chord (a bare phrase mark)
    bass_pc: int | None
    chord_type: str             # DCML: M m o + Mm7 mm7 MM7 mM7 o7 %7 ...
    cadence: str                # PAC IAC HC DC EC PC, or ''


@dataclass(frozen=True)
class DcmlMovement:
    name: str
    measures: dict[int, DcmlMeasure]
    notes: tuple[DcmlEvent, ...]
    labels: tuple[DcmlLabel, ...]


def read_movement(root: Path, name: str) -> DcmlMovement:
    """The movement `name` (e.g. `BWV806_01_Prelude`) of the corpus at `root`."""
    measures = {m.mc: m for m in map(_measure, _rows(root / "measures" / f"{name}.measures.tsv"))}
    notes = tuple(_note(r) for r in _rows(root / "notes" / f"{name}.notes.tsv")
                  if r["tied"] in _ONSET_TIES and not r.get("gracenote"))
    labels = tuple(map(_label, _rows(root / "harmonies" / f"{name}.harmonies.tsv")))
    assert measures and notes and labels, f"{name}: a DCML table is empty under {root}"
    return DcmlMovement(name=name, measures=measures, notes=notes, labels=labels)


def played_order(measures: dict[int, DcmlMeasure]) -> list[int]:
    """The measures in played order, repeats taken: a measure visited for the k-th time leaves by
    its k-th `next`, the last one reused."""
    visits: dict[int, int] = {}
    order: list[int] = []
    mc = min(measures)
    while mc != _END:
        assert mc in measures, f"DCML `next` names measure {mc}, which the table does not hold"
        assert len(order) <= 10 * len(measures), "DCML `next` chain does not terminate"
        order.append(mc)
        visits[mc] = visits.get(mc, 0) + 1
        successors = measures[mc].next
        mc = successors[min(visits[mc], len(successors)) - 1]
    return order


def _rows(path: Path) -> list[dict[str, str]]:
    assert path.is_file(), f"no DCML table at {path}: is --dcml the corpus root (holding notes/)?"
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def _measure(row: dict[str, str]) -> DcmlMeasure:
    successors = tuple(int(s) for s in row["next"].split(",") if s.strip())
    assert successors, f"DCML measure {row['mc']} has no `next`: the repeat structure is unreadable"
    return DcmlMeasure(mc=int(row["mc"]), act_dur=Fraction(row["act_dur"]),
                       bar_len=Fraction(row["timesig"]), next=successors)


def _note(row: dict[str, str]) -> DcmlEvent:
    return DcmlEvent(mc=int(row["mc"]), onset=Fraction(row["mc_onset"]), midi=int(row["midi"]))


def _label(row: dict[str, str]) -> DcmlLabel:
    key = local_key(row["globalkey"], row["localkey"])
    chorded = bool(row["chord"]) and bool(row["root"])
    return DcmlLabel(
        at=DcmlEvent(mc=int(row["mc"]), onset=Fraction(row["mc_onset"]), midi=-1), key=key,
        root_pc=fifths_to_pc(key[0], int(row["root"])) if chorded else None,
        bass_pc=fifths_to_pc(key[0], int(row["bass_note"])) if chorded else None,
        chord_type=row["chord_type"] if chorded else "", cadence=row["cadence"])
