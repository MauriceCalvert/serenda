"""L's units over ONE line part's notes (docs/Tier3_Design/figure_memory.md S4.3 items 10-12; stage M1w's `licence`
and `apex_leap`), out of `planner.line_kernel_view`, which reads them.

- four consecutive notes: items 10 and 11 (`xyxy`, `circle`);
- a line note on its window chord's seventh and the part's next note: item 12 (`seventh`);
- a SOLVED line's fill note with its neighbours: `licence` (R3/W6, `line_kernel_predicates.is_unlicensed`) -- L may
  carry an unlicensed fill note only where G has one;
- G's window apex on a solved peer and the part's next note: `apex_leap` (R37's exception,
  `line_kernel_predicates.leaps_from_apex`).

What each unit reads besides pitches is a fact of the layer's `Place` (`line_marks`): the window chord's seventh, a
solved fill note's chord tones and figure note, G's apex.
"""
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import partial

from common.domain import Note
from planner.line_kernel import Layer
from planner.line_kernel_predicates import is_circle, is_unlicensed, is_xyxy, leaves_seventh, leaps_from_apex

# Items 10 and 11 read four consecutive notes of a part.
_RUN: int = 4

Pitches = tuple[int, ...]
NoteId = tuple[int, Fraction]


@dataclass(frozen=True)
class Unit:
    """One place an instance can form on a part: its kind, its notes in the test's order, and the test."""
    kind: str
    notes: tuple[Note, ...]
    test: Callable[[Pitches], bool]


@dataclass(frozen=True)
class LineMarks:
    """The per-note facts the part units read (module docstring), keyed by (part, onset)."""
    sevenths: Mapping[NoteId, int]
    fills: Mapping[NoteId, tuple[frozenset[int], int]]
    apexes: frozenset[NoteId]


def line_marks(layers: Sequence[Layer]) -> LineMarks:
    """The marks of a segment's layers (their `Place`s)."""
    def key(lay: Layer) -> NoteId:
        return lay.place.part, lay.place.onset
    return LineMarks(sevenths={key(lay): lay.place.seventh for lay in layers if lay.place.seventh is not None},
                     fills={key(lay): lay.place.fill for lay in layers if lay.place.fill is not None},
                     apexes=frozenset(key(lay) for lay in layers if lay.place.apex))


def _xyxy(p: Pitches) -> bool:
    return is_xyxy(p0=p[0], p1=p[1], p2=p[2], p3=p[3])


def _circle(p: Pitches) -> bool:
    return is_circle(p0=p[0], p1=p[1], p2=p[2], p3=p[3])


def _seventh(p: Pitches, *, seventh: int) -> bool:
    return leaves_seventh(p1=p[0], p2=p[1], seventh=seventh)


def _licence(p: Pitches, *, before: bool, after: bool, chord: frozenset[int], fig: int) -> bool:
    """The fill note's licence over its shape: (p0?, p1, p2?) as its neighbours exist."""
    p1: int = p[1] if before else p[0]
    return is_unlicensed(p0=p[0] if before else None, p1=p1, p2=p[-1] if after else None, chord=chord, fig=fig)


def _apex_leap(p: Pitches) -> bool:
    return leaps_from_apex(p0=p[0], p1=p[1])


def _solved_units(notes: list[Note], *, marks: LineMarks) -> list[Unit]:
    units: list[Unit] = []
    for i, note in enumerate(notes):
        nid: NoteId = (note.voice, note.onset)
        if nid in marks.fills:
            chord, fig = marks.fills[nid]
            before, after = i > 0, i + 1 < len(notes)
            shape = tuple(notes[max(0, i - 1):i + 2])
            units.append(Unit(kind="licence", notes=shape,
                                  test=partial(_licence, before=before, after=after, chord=chord, fig=fig)))
        if nid in marks.apexes and i + 1 < len(notes):
            units.append(Unit(kind="apex_leap", notes=(note, notes[i + 1]), test=_apex_leap))
    return units


def part_units(notes: list[Note], *, marks: LineMarks) -> list[Unit]:
    """Items 10-12, `licence` and `apex_leap` over one part's notes in time order (module docstring)."""
    runs: list[tuple[Note, ...]] = [tuple(notes[i:i + _RUN]) for i in range(len(notes) - _RUN + 1)]
    units: list[Unit] = [Unit(kind=kind, notes=run, test=test)
                             for run in runs for kind, test in (("xyxy", _xyxy), ("circle", _circle))]
    units.extend(Unit(kind="seventh", notes=(n1, n2), test=partial(_seventh, seventh=marks.sevenths[(n1.voice, n1.onset)]))
                 for n1, n2 in zip(notes, notes[1:]) if (n1.voice, n1.onset) in marks.sevenths)
    return units + _solved_units(notes, marks=marks)
