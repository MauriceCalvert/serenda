"""What a line forms against the parts around it: the UNITS that L's relational protections, its CLASS
objective and its final assert read (docs/Tier3_Design/figure_memory.md S4.3).

A unit is one place where an instance can form:
- two consecutive common-offset verticals: D013 (`d013`), and item 9's direct octave (`direct`) where the
  second is a beat-grid point;
- two common-offset verticals at most two beats apart: item 8's near succession (`near`);
- two grid points one beat or one subdivision apart: the metric class (`class`), keyed by its ARRIVAL,
  the two notes sounding at the second point (the checker's member identity, `_members`);
- four consecutive notes of a line part: items 10 and 11 (`xyxy`, `circle`);
- a line note on its window chord's seventh and the part's next note: item 12 (`seventh`).

Which notes form a unit reads only onsets and durations, and the walks are the checker's own
(`verticals_for_pair`, `grid_verticals_for_pair`), so a unit found on G's surface is the same unit on every
line over the same onsets (S4.3: "the common offsets and the grid points are pitch-independent"). Only a
unit's test reads pitches. The pairs are the checker's part-indexed ones, so across a carrier swap each
part meets itself.
"""
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import partial
from itertools import takewhile

from checker.piece_checker_applicator import verticals_for_pair
from checker.piece_checker_beat_octaves import grid_verticals_for_pair, is_metric_parallel_pair
from checker.piece_checker_faults import VerticalPair
from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.domain import Note
from planner.line_kernel import Layer
from planner.line_kernel_predicates import is_circle, is_direct_octave, is_xyxy, leaves_seventh
from theory.metre import beat_length
from theory.metre_beats import grid_onsets_in_range, subdivision_length

# Item 8 reads verticals at most TWO beats apart; a run of departures is attributed the members it removes as near.
NEAR_BEATS: int = 2
# Items 10 and 11 read four consecutive notes of a part.
_RUN: int = 4

Pitches = tuple[int, ...]
# A note's pitch-free identity: (part, onset). A part sounds one note per onset.
NoteId = tuple[int, Fraction]
# An instance (FM S4.3 "Instances"): its kind and the (part, onset, pitch) of every note forming it.
Instance = tuple[str, tuple[tuple[int, Fraction, int], ...]]
# A metric-class ARRIVAL: the two notes sounding at a grid pair's second point, pitch-free (the checker's member key).
Arrival = tuple[NoteId, NoteId]


@dataclass(frozen=True)
class Unit:
    """One place an instance can form: its kind, its notes in the test's order, and the test."""
    kind: str
    notes: tuple[Note, ...]
    test: Callable[[Pitches], bool]


def _parallel(p: Pitches) -> bool:
    return is_parallel_perfect_pair(a1=p[0], b1=p[1], a2=p[2], b2=p[3])


def _metric(p: Pitches) -> bool:
    return is_metric_parallel_pair(a1=p[0], b1=p[1], a2=p[2], b2=p[3])


def _direct(p: Pitches) -> bool:
    return is_direct_octave(a1=p[0], b1=p[1], a2=p[2], b2=p[3])


def _xyxy(p: Pitches) -> bool:
    return is_xyxy(p0=p[0], p1=p[1], p2=p[2], p3=p[3])


def _circle(p: Pitches) -> bool:
    return is_circle(p0=p[0], p1=p[1], p2=p[2], p3=p[3])


def _seventh(p: Pitches, *, seventh: int) -> bool:
    return leaves_seventh(p1=p[0], p2=p[1], seventh=seventh)


def _four(v: VerticalPair, w: VerticalPair) -> tuple[Note, ...]:
    return (v.na, v.nb, w.na, w.nb)


def surface(*, layers: Sequence[Layer], fixed: Mapping[int, Sequence[Note]],
            midis: Sequence[int]) -> dict[int, list[Note]]:
    """Every part's notes in time order: the fixed notes in view, plus one line note per layer at *midis*."""
    assert len(midis) == len(layers), f"surface: {len(midis)} pitches for {len(layers)} layers"
    parts: dict[int, list[Note]] = {part: list(notes) for part, notes in fixed.items()}
    for layer, midi in zip(layers, midis):
        place = layer.place
        parts.setdefault(place.part, []).append(Note(pitch=midi, onset=place.onset, duration=place.end - place.onset,
                                                     voice=place.part, degree=0))
    for part, notes in parts.items():
        notes.sort(key=lambda n: n.onset)
        assert all(n.voice == part for n in notes), f"surface: a note filed under part {part} names another voice"
        assert len({n.onset for n in notes}) == len(notes), (
            f"surface: part {part} attacks two notes at one onset -- the fixed context overlaps the line")
    return parts


def line_sevenths(layers: Sequence[Layer]) -> dict[NoteId, int]:
    """Item 12's reading: each line note whose window chord has a seventh, with that pitch class."""
    return {(lay.place.part, lay.place.onset): lay.place.seventh for lay in layers if lay.place.seventh is not None}


def line_pairs(parts: Sequence[int], lines: frozenset[int]) -> list[tuple[int, int]]:
    """The part pairs a line can change: every pair, higher index second, that holds a line part."""
    return [(pa, pb) for i, pa in enumerate(parts) for pb in parts[i + 1:] if pa in lines or pb in lines]


def _common_units(*, pa: int, pb: int, a: list[Note], b: list[Note], metre: tuple[int, int]) -> list[Unit]:
    """D013, item 8 and item 9 over one pair's common-offset walk."""
    walk: list[VerticalPair] = verticals_for_pair(va=pa, vb=pb, a_notes=a, b_notes=b)
    if not walk:
        return []
    beat: Fraction = beat_length(metre=metre)
    beats: frozenset[Fraction] = frozenset(grid_onsets_in_range(start=walk[0].t, end=walk[-1].t + beat,
                                                                metre=metre, step=beat))
    units: list[Unit] = []
    for i, v in enumerate(walk):
        near = takewhile(lambda w: w.t - v.t <= NEAR_BEATS * beat, walk[i + 1:])
        units.extend(Unit(kind="near", notes=_four(v, w), test=_metric) for w in near)
        units.extend(Unit(kind="d013", notes=_four(v, w), test=_parallel) for w in walk[i + 1:i + 2])
        units.extend(Unit(kind="direct", notes=_four(v, w), test=_direct) for w in walk[i + 1:i + 2] if w.t in beats)
    return units


def _class_units(*, pa: int, pb: int, a: list[Note], b: list[Note],
                 metre: tuple[int, int]) -> list[tuple[Arrival, Unit]]:
    """The metric class's grid pairs over one voice pair, each keyed by its arrival (FM S4.3, CLASS)."""
    out: list[tuple[Arrival, Unit]] = []
    for step in (beat_length(metre=metre), subdivision_length(metre=metre)):
        walk: list[VerticalPair] = grid_verticals_for_pair(va=pa, vb=pb, a_notes=a, b_notes=b, metre=metre, step=step)
        out.extend((((w.na.voice, w.na.onset), (w.nb.voice, w.nb.onset)), Unit(kind="class", notes=_four(v, w),
                                                                              test=_metric))
                   for v, w in zip(walk, walk[1:]) if w.t - v.t == step)
    return out


def _part_units(notes: list[Note], *, sevenths: Mapping[NoteId, int]) -> list[Unit]:
    """Items 10-12 over one part's notes in time order."""
    runs: list[tuple[Note, ...]] = [tuple(notes[i:i + _RUN]) for i in range(len(notes) - _RUN + 1)]
    units: list[Unit] = [Unit(kind=kind, notes=run, test=test)
                         for run in runs for kind, test in (("xyxy", _xyxy), ("circle", _circle))]
    units.extend(Unit(kind="seventh", notes=(n1, n2), test=partial(_seventh, seventh=sevenths[(n1.voice, n1.onset)]))
                 for n1, n2 in zip(notes, notes[1:]) if (n1.voice, n1.onset) in sevenths)
    return units


def surface_units(*, notes: Mapping[int, list[Note]], lines: frozenset[int], sevenths: Mapping[NoteId, int],
                  metre: tuple[int, int]) -> tuple[list[Unit], list[tuple[Arrival, Unit]]]:
    """Every relational unit and every keyed class unit a line part can change on this surface."""
    parts: list[int] = sorted(part for part, sounding in notes.items() if sounding)
    units: list[Unit] = []
    arrivals: list[tuple[Arrival, Unit]] = []
    for pa, pb in line_pairs(parts, lines):
        units.extend(_common_units(pa=pa, pb=pb, a=notes[pa], b=notes[pb], metre=metre))
        arrivals.extend(_class_units(pa=pa, pb=pb, a=notes[pa], b=notes[pb], metre=metre))
    for part in sorted(lines & frozenset(parts)):
        units.extend(_part_units(notes[part], sevenths=sevenths))
    return units, arrivals


def instances(*, notes: Mapping[int, list[Note]], lines: frozenset[int], sevenths: Mapping[NoteId, int],
              metre: tuple[int, int]) -> frozenset[Instance]:
    """Every relational instance on a finished surface, recomputed whole (the final assert's third read)."""
    units, _arrivals = surface_units(notes=notes, lines=lines, sevenths=sevenths, metre=metre)
    return frozenset((unit.kind, tuple((n.voice, n.onset, n.pitch) for n in unit.notes))
                     for unit in units if unit.test(tuple(n.pitch for n in unit.notes)))
