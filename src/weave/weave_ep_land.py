# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""PASS 0 for the LANDING bar: its nodes (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.3, S8.13.4,
his thinning ruling S8.13.17).

One run part RESTS through the landing and the other LANDS: a first-beat CELL (a beat-long window of one line of the
complex, prime or inverted, at a level) sequenced over beats 1-3 a diatonic step a beat in the plan's direction (the
last run bar's copy offsets, as built), then a crotchet APPROACH tone (``weave_run_landing.approach``) -- except where
the lander states the next entry under a `beat` rest, which is its last beat; under a whole-bar rest it cannot land.
The cell is FREE (S8.14.3, X3): the last run's own cell, the shrink S8.13.4 built, is a pairwise preference
(``weave_ep_join``), so the landing bar's nodes do not depend on the last run. Every seat octave in the lander's
compass is a node (transposed, as the run nodes are). The rank: the entering part lands last; an approach by step
before a leap.
"""
from dataclasses import replace
from fractions import Fraction
from itertools import product

from weave.weave_ep_nodes import Node, bar_span, moved, shifts
from weave.weave_ep_spelling import naturals, witnessed
from weave.weave_line import inverted
from weave.weave_note import Placed
from weave.weave_run_admit import harmony_inside
from weave.weave_run_landing import approach
from weave.weave_run_place import heard, place
from weave.weave_run_window import WINDOWS, bar_halves, cut
from weave.weave_walk_frame import DIATONIC, Frame

_CELLS: int = 3                 # the first-beat cell sequenced over three beats
_STEP_MAX: int = 2
_OCTAVE: int = 12
_WHOLE_BAR_RESTS: frozenset[str] = frozenset({"bar", "episode"})


def direction(fr: Frame) -> int:
    """The landing's sequence direction: the last run bar's copy offsets falling or level go down, else up."""
    k_run: list[int] = bar_halves(fr, fr.ep.bars - 2)
    return -1 if fr.offsets[k_run[-1]] - fr.offsets[k_run[0]] <= 0 else 1


def landing_nodes(fr: Frame) -> list[Node]:
    """The landing bar's nodes (module docstring), in enumeration order: the non-entering lander first."""
    u: int = fr.ep.bars - 1
    t0: Fraction = fr.halves[bar_halves(fr, u)[0]]
    step: int = direction(fr)
    out: list[Node] = []
    memo: dict[tuple, tuple] = {}
    for part in sorted(fr.run_parts, key=lambda p: p == fr.entering):
        if part == fr.entering and fr.rest_mode in _WHOLE_BAR_RESTS:
            continue
        for line, w, inv, level in product(range(len(fr.cx.lines)), WINDOWS, (False, True), range(DIATONIC)):
            cell = cut(fr.cx.lines[line], w, fr.beat)
            beats = [(t0 + j * fr.beat, level + j * step) for j in range(_CELLS)]
            base: list[Placed] = place(fr, inverted(cell, 0) if inv else cell, part, 0, beats, "land")
            for s in shifts(fr, part, base):
                out += _toned(fr, u, part, (part, line, w, inv, level), list(moved(tuple(base), {part: s})), memo)
    return out


def _toned(fr: Frame, u: int, part: int, cell: tuple, shrink: list[Placed], memo: dict[tuple, tuple]) -> list[Node]:
    """The lander's nodes over one seated *shrink*: with each approach tone, or alone before its own entry. Spelling,
    R7 and the witness keys move with the octave: *memo* reads them once per placement an octave apart."""
    lo, hi = bar_span(fr, u)
    entering: bool = part == fr.entering
    tones: list[Placed | None] = [None] if entering else list(
        approach(fr, part, shrink[-1].pitch, fr.halves[bar_halves(fr, u)[0]] + _CELLS * fr.beat))
    out: list[Node] = []
    for tone in tones:
        placed: list[Placed] = shrink + ([tone] if tone is not None else [])
        base: int = (min(p.pitch for p in placed) // _OCTAVE) * _OCTAVE
        key: tuple = tuple((p.pitch - base, p.onset) for p in placed)
        if key not in memo:
            notes0 = heard(fr, list(moved(tuple(placed), {part: -base})))
            memo[key] = (notes0, harmony_inside(fr, notes0, lo, hi), witnessed(fr, list(moved(tuple(placed), {part: -base}))),
                         naturals(fr, notes0))
        notes0, (r7, open0), raised, unraised = memo[key]
        notes = list(moved(tuple(notes0), {part: base}))
        open_beats = [(v, t, replace(n, pitch=n.pitch + base)) for v, t, n in open0]
        move: int = 0 if tone is None or abs(tone.pitch - shrink[-1].pitch) <= _STEP_MAX else abs(
            tone.pitch - shrink[-1].pitch)
        out.append(Node(u, None, cell + (None if tone is None else tone.pitch,), tuple(placed), tuple(notes), r7,
                        tuple(open_beats), (int(entering), move), raised, unraised))
    return out
