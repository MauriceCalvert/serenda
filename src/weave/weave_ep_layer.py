# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One walking half bar's contents as ARRAYS for pass 1's batch (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.14.9 item 2): per content its four notes and arrival (pitch and diatonic position; a missing note is a SENTINEL no
comparison can meet), seat, next seat, figure, family codes, its bitsets as 64-bit words, and every term that reads
the content ALONE -- read once here, exactly, by the scalar laws:
- the spread laws' events wholly inside it that belong to its own half bar (turns at its three connector quavers --
  their neighbours are its seat, its quavers and its arrival --, octave leaps between its own notes) and those its
  ARRIVAL closes, which belong to the next half bar (a circle closing on the arrival, the octave into it);
- N2 on its own two windows, GS1, the arrival into the aim, its rank (``weave_ep_trans.rank_of``), its own cost
  against the planned context (*own*), and -- where it closes its bar alone -- the bar's bound and spacing.
"""
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from weave.weave_ep_content import Content
from weave.weave_ep_sets import Sets
from weave.weave_ep_trans import WIDTH, arrival_pref, rank_of
from weave.weave_walk_contour import aba_breaches, circles, shape, step_turns
from weave.weave_walk_frame import Frame

NOTES: int = 5                  # the seat, three connector quavers, the arrival
_SENTINEL: int = -10_000        # a missing note: far from every pitch and from every other missing note
_OCTAVE: int = 12
_WORD: int = 64
_SHAPES: dict[str, int] = {}


def code(s: str) -> int:
    """A figure family's (or a figure's) integer code, stable within the process."""
    return _SHAPES.setdefault(s, len(_SHAPES))


def words(bits: int, n: int) -> np.ndarray:
    """*bits* as *n* 64-bit words, the lowest first."""
    mask: int = (1 << _WORD) - 1
    return np.array([(bits >> (_WORD * i)) & mask for i in range(n)], dtype=np.uint64)


@dataclass(frozen=True)
class Layer:
    k: int
    cands: list[Content]
    pitch: np.ndarray           # (C, 5) int64
    pos: np.ndarray             # (C, 5) int64
    four: np.ndarray            # (C,) bool: four notes (not a breath)
    arrives: np.ndarray         # (C,) bool: an arrival
    seat: np.ndarray            # (C,) int64
    offs: np.ndarray            # (C,) int64 figure id
    fam_full: np.ndarray        # (C,) its notes and arrival's family (as a predecessor of a half bar with an arrival)
    fam_short: np.ndarray       # (C,) its notes' family
    fam_own: np.ndarray         # (C,) its own family as a successor
    local: np.ndarray           # (C, WIDTH) int64
    counts: np.ndarray          # (C, 3) its own half bar's spread events
    pend: np.ndarray            # (C, 3) the next half bar's, closed by its arrival
    bits: np.ndarray            # (C, 3, W) uint64: admitted, clean, spaced in its own bar


def _row(c: Content) -> tuple[list[int], list[int]]:
    notes = list(c.notes + c.arrival)
    pitch = [n.pitch for n in notes] + [_SENTINEL - 100 * j for j in range(len(notes), NOTES)]
    pos = [n.pos for n in notes] + [_SENTINEL - 100 * j for j in range(len(notes), NOTES)]
    return pitch, pos


def _locals(fr: Frame, c: Content, sets: Sets, own: int, first: int, alone: bool) -> tuple[list[int], list[int],
                                                                                           list[int]]:
    """The content-alone vector, own-half-bar counts and pending counts (module docstring)."""
    line = list(c.notes + c.arrival)
    pos, pitches = [n.pos for n in line], [n.pitch for n in line]
    octaves: int = sum(1 for i in range(1, len(c.notes)) if abs(pitches[i] - pitches[i - 1]) == _OCTAVE)
    counts: list[int] = [len(step_turns(pos)), 0, octaves]
    pend: list[int] = [0, int(bool(c.arrival) and len(line) - 1 in circles(pitches)),
                       int(bool(c.arrival) and abs(pitches[-1] - pitches[-2]) == _OCTAVE)]
    prefs: int = aba_breaches(pos) + arrival_pref(fr, c)
    prefs += int(bool(c.arrival) and len(set(pitches)) < len(c.notes) + 1)
    cost: int = own
    if alone:
        admit, clean, spaced = sets.of(c)[fr.bar_index(fr.halves[c.k])]
        cost += sets.bound(fr.bar_index(fr.halves[c.k]), admit, clean)
        prefs += sets.unspaced(admit, spaced)
    return [cost, prefs] + list(rank_of(fr, None, c, first, 0)), counts, pend


def layer(fr: Frame, k: int, cands: list[Content], sets: Sets, own: Callable[[Content], int], first: int,
          alone: bool) -> Layer:
    """Half bar *k*'s arrays (module docstring); *alone* where it closes its bar with no other walked half."""
    rows = [_row(c) for c in cands]
    bar: int = fr.bar_index(fr.halves[k])
    n_words: int = max(1, -(-len(sets.bars[bar].nodes) // _WORD))
    loc = [_locals(fr, c, sets, own(c), first, alone) for c in cands]
    fams = [(code(shape([n.pos for n in c.notes + c.arrival])), code(shape([n.pos for n in c.notes]))) for c in cands]
    return Layer(
        k=k, cands=cands, pitch=np.array([r[0] for r in rows], dtype=np.int64).reshape(-1, NOTES),
        pos=np.array([r[1] for r in rows], dtype=np.int64).reshape(-1, NOTES),
        four=np.array([len(c.notes) == 4 for c in cands], dtype=bool),
        arrives=np.array([bool(c.arrival) for c in cands], dtype=bool),
        seat=np.array([c.seat for c in cands], dtype=np.int64),
        offs=np.array([code(repr(tuple(c.offs))) for c in cands], dtype=np.int64),
        fam_full=np.array([f[0] for f in fams], dtype=np.int64), fam_short=np.array([f[1] for f in fams], dtype=np.int64),
        fam_own=np.array([f[0] for f in fams], dtype=np.int64),
        local=np.array([v for v, _c, _p in loc], dtype=np.int64).reshape(-1, WIDTH),
        counts=np.array([cn for _v, cn, _p in loc], dtype=np.int64).reshape(-1, 3),
        pend=np.array([p for _v, _c, p in loc], dtype=np.int64).reshape(-1, 3),
        bits=np.array([[words(b, n_words) for b in sets.of(c)[bar]] for c in cands],
                      dtype=np.uint64).reshape(-1, 3, n_words))
