# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""PASS 0: a lapped bar's run NODES and what each holds walk-blind (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3, its folds S8.14.8-S8.14.10).

A node is a run -- window x ordered line pair x prime or inverted x level 0..6 -- laid at the bar's two half-bar lines
(two laps at the plan's copy offsets, ``weave_run_place.place``), at EVERY seat octave per run part whose placement fits
the part's compass (the join to the previous bar is a pairwise term, X3), the first run part's line above the second's
and no literal repeat of the piece's memory (as S8.13 built them). Per node, once: its notes as the plan spells them
alone (``weave_run_place.heard``); R7 read inside it (``weave_run_admit.harmony_inside``: a beat whose note is its line's
last waits for the next node); and its unary RANK: the memory (NEW before RETURN, the first bar only), the material,
prime first, the complement with the bass, the planned band, and how far it departs from the AUTHORED plan (a bar
whose second lap the plan varies is offered varied and plain; a planned return; ``weave_ep_authored``). A seat octave transposes a part by twelve semitones,
which the spelling (pitch-class reads only) and R7 (chord pitch classes and step sizes) leave as they were: each run
is placed, spelled and read ONCE, and its other seatings are those notes transposed.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import permutations, product

from common.domain import Note
from weave.weave_ep_authored import Lap, authored, bar_laps, lapped, returning
from weave.weave_note import Placed
from weave.weave_run_admit import complement, harmony_inside
from weave.weave_run_place import heard, place
from weave.weave_run_rank import RunMemory, literal, memory_rank
from weave.weave_run_window import MATERIAL, WINDOWS, RunSpec, bar_halves, window_lines
from weave.weave_ep_spelling import naturals, witnessed
from weave.weave_walk_frame import DIATONIC, Frame

_SEAT_OCTAVES: int = 11         # every octave a MIDI compass can seat a line's reference in
_OCTAVE: int = 12
_PERCENT: int = 100


@dataclass(frozen=True)
class Seating:
    """A run's (or a lander's) notes at ONE reference seating, shared by every node that seats it an octave apart."""
    placed: tuple[Placed, ...]
    notes: tuple[Note, ...]             # as the plan spells the node alone
    open_beats: tuple[tuple[int, Fraction, Note], ...]  # (part, beat, note): R7 waits for the next node
    lines: tuple[tuple[Note, ...], ...]  # *notes* per run part (``Frame.run_parts`` order), in onset order


def seating(fr: Frame, placed: tuple[Placed, ...], notes: tuple[Note, ...], open_beats: tuple) -> Seating:
    lines = tuple(tuple(sorted((n for n in notes if n.voice == v), key=lambda n: n.onset.ticks)) for v in fr.run_parts)
    return Seating(placed, notes, open_beats, lines)


@dataclass(frozen=True)
class Node:
    """A node is its seating moved by whole octaves per part (*by*: (part, semitones)): the transposed notes are built
    only where they are read -- the bitsets read the seating's pitch classes and step sizes, which an octave leaves."""
    bar: int                            # the episode bar
    spec: RunSpec | None                # a run's; None for a landing node
    cell: tuple | None                  # a landing node's (lander part, line, window, inv, level, tone pitch or None)
    base: Seating
    by: tuple[tuple[int, int], ...]     # per part, the octaves (in semitones) the node lies from its seating
    r7: int                             # R7 breaches inside the node
    rank: tuple[int, ...]               # its unary rank terms
    raised: frozenset[tuple[Fraction, int]] = frozenset()   # (slot start, pitch class) a walk note would witness
    naturals: frozenset[tuple[Fraction, int]] = frozenset()  # (slot start, natural pitch class of a raised degree) it sounds

    @property
    def placed(self) -> tuple[Placed, ...]:
        return moved(self.base.placed, dict(self.by))

    @property
    def notes(self) -> tuple[Note, ...]:
        return moved(self.base.notes, dict(self.by))

    @property
    def open_beats(self) -> tuple[tuple[int, Fraction, Note], ...]:
        by: dict[int, int] = dict(self.by)
        return tuple((v, t, replace(n, pitch=n.pitch + by.get(v, 0))) for v, t, n in self.base.open_beats)


def bar_span(fr: Frame, u: int) -> tuple[Fraction, Fraction]:
    """Episode bar *u*'s span over the frame's half bars."""
    ks: list[int] = bar_halves(fr, u)
    return max(fr.halves[ks[0]], fr.start), fr.halves[ks[-1]] + fr.half


def shifts(fr: Frame, part: int, notes: list[Placed]) -> list[int]:
    """The octave transpositions of *notes* (placed at seat octave 0) lying wholly in *part*'s compass."""
    lo, hi = fr.cx.compass[part]
    if not notes:
        return []
    return [s * _OCTAVE for s in range(_SEAT_OCTAVES)
            if lo <= min(n.pitch for n in notes) + s * _OCTAVE and max(n.pitch for n in notes) + s * _OCTAVE <= hi]


def moved(items: tuple, by: dict[int, int]) -> tuple:
    """*items* (placed or sounded notes) with each part's pitches transposed by *by* semitones."""
    return tuple(replace(n, pitch=n.pitch + by.get(n.voice, 0)) for n in items)


def run_nodes(fr: Frame, u: int, memory: RunMemory) -> list[Node]:
    """Lapped bar *u*'s nodes (module docstring), in enumeration order."""
    ks: list[int] = bar_halves(fr, u)
    out: list[Node] = []
    for w, lines, inv in product(WINDOWS, permutations(range(len(fr.cx.lines)), 2), (False, True)):
        for level in range(DIATONIC):
            spec = RunSpec(w, lines, inv, level)
            if literal(fr, spec) not in memory.literal:
                out += [n for lap in bar_laps(fr, u) for n in _seated(fr, u, spec, memory, ks, lap)]
    return out


def _seated(fr: Frame, u: int, spec: RunSpec, memory: RunMemory, ks: list[int], lap: Lap | None) -> list[Node]:
    """One run's nodes, one per lawful pair of seat octaves (module docstring); its first line's second lap varied by
    *lap* (``weave_ep_authored``)."""
    wl = window_lines(fr, spec, fr.half)
    onsets = [(fr.halves[k], spec.level + fr.offsets[k] - fr.offsets[ks[0]]) for k in ks]
    base: list[list[Placed]] = [place(fr, wl[i], part, 0, onsets, f"run{u}", lap2=lapped(wl[i], lap) if lap and not i
                                      else None) for i, part in enumerate(fr.run_parts)]
    options: list[list[int]] = [shifts(fr, part, base[i]) for i, part in enumerate(fr.run_parts)]
    if not all(options):
        return []
    a, b = fr.run_parts
    first: tuple[Placed, ...] = moved(tuple(base[0] + base[1]), {a: options[0][0], b: options[1][0]})
    notes: tuple[Note, ...] = tuple(heard(fr, list(first)))
    lo, hi = bar_span(fr, u)
    r7, open_beats = harmony_inside(fr, list(notes), lo, hi)
    sustain, oblique = complement(fr, list(notes), lo, hi)
    head: tuple = memory_rank(fr, spec, memory) if u == 0 and not returning(fr) else (False, 0, -1)
    plan: int = authored(fr, u, spec, memory, lap)
    raised: frozenset[tuple[Fraction, int]] = witnessed(fr, list(first))
    unraised: frozenset[tuple[Fraction, int]] = naturals(fr, list(notes))
    seat: Seating = seating(fr, first, notes, tuple(open_beats))
    sums: tuple[int, int] = (sum(p.pitch for p in first if p.voice == a), sum(p.pitch for p in first if p.voice == b))
    out: list[Node] = []
    for sa, sb in product(*options):
        da, db = sa - options[0][0], sb - options[1][0]
        if (sums[0] + da * len(base[0])) / len(base[0]) <= (sums[1] + db * len(base[1])) / len(base[1]):
            continue
        by: dict[int, int] = {a: da, b: db}
        rank = (int(head[0]), head[1], head[2], MATERIAL[spec.window], int(spec.inv), -round(sustain * _PERCENT),
                -round(oblique * _PERCENT), _band(fr, first, by), plan)
        out.append(Node(u, spec, None, seat, ((a, da), (b, db)), r7, rank, raised, unraised))
    return out


def _band(fr: Frame, placed: tuple[Placed, ...], by: dict[int, int]) -> int:
    """The notes of *placed* moved *by* that lie outside the plan's register band for their part (a rank)."""
    reg = fr.ep.register
    if not all(v in reg for v in fr.run_parts):
        return 0
    return sum(1 for p in placed if not reg[p.voice][0] <= p.pitch + by.get(p.voice, 0) <= reg[p.voice][1])
