# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Pass 1's PAIR terms, batched (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14.9 item 2): for every
(previous content, content) pair sharing a seat, the terms that read both -- the BATCH FORM of the scalar laws
(``weave_walk_contour``, ``weave_walk_somewhere``, as ``weave_ep_trans.step`` reads them), held equal to them by a
fixture. The line is the previous content's four notes then the content's seat, quavers and arrival (indices 0-8, the
seat at 4); each law reaches at most four notes back:
- the step-step TURN at the seat; the CIRCLES closing on the content's connector quavers (a return to a pitch within
  five quavers, every note between within a third); N2's two windows straddling the seat;
- R6 (the half bar repeating the previous one's pitches); GS2 (the bar seats a bar apart: the previous content's seat
  and this one's arrival, where the two share a bar); GS3 (a chord held over the two half bars crossed in one
  direction); LAPPED (the second half bar's figure the first's: rank, and its circles a breach each);
- the figure family against the previous one's; and, where the pair closes its bar, the bitsets' AND: refused where
  no node is admitted, else the bar's lower bound and its spacing preference.
"""
from dataclasses import dataclass

import numpy as np

from weave.weave_ep_layer import NOTES, Layer
from weave.weave_ep_sets import Sets
from weave.weave_ep_trans import BAR_QUAVERS, PITCH_BITS, WIDTH
from weave.weave_walk_frame import Frame

_CIRCLE_SPAN: int = 4
_BAR_MOVE: int = 3
_AIM_FAR: int = 7
_LEAP_STEPS: int = 3
_REAL: int = -1_000             # a pitch or position above this is a real note, below it a sentinel


@dataclass(frozen=True)
class Pairs:
    vec: np.ndarray             # (P, C, WIDTH) int64: the pair's terms
    counts: np.ndarray          # (P, C, 3): its half bar's spread events from the pair (and the previous's arrival)
    ok: np.ndarray              # (P, C) bool: lawful (the bitsets meet where the pair closes its bar)


def _line(prev: Layer, cur: Layer, ps: np.ndarray, cs: np.ndarray, what: str) -> np.ndarray:
    a: np.ndarray = getattr(prev, what)[ps][:, None, :4]
    b: np.ndarray = getattr(cur, what)[cs][None, :, :]
    return np.concatenate([np.broadcast_to(a, (len(ps), len(cs), 4)), np.broadcast_to(b, (len(ps), len(cs), NOTES))],
                          axis=2)


def _circle(L: np.ndarray, j: int) -> np.ndarray:
    hit: np.ndarray = np.zeros(L.shape[:2], dtype=bool)
    for i in range(j - 4, j - 1):
        near: np.ndarray = L[..., i] == L[..., j]
        for m in range(i + 1, j):
            near &= np.abs(L[..., m] - L[..., i]) <= _CIRCLE_SPAN
        hit |= near
    return hit


def _n2(P: np.ndarray, s: int) -> np.ndarray:
    first: np.ndarray = (P[..., s] == P[..., s + 2]) & (P[..., s + 1] == P[..., s + 3])
    second: np.ndarray = (P[..., s] == P[..., s + 2]) & (np.abs(P[..., s + 1] - P[..., s]) == 1) & (
        np.abs(P[..., s + 3] - P[..., s + 2]) < _LEAP_STEPS)
    return first.astype(np.int64) + second.astype(np.int64)


def _gs2(fr: Frame, L: np.ndarray) -> np.ndarray:
    move: np.ndarray = L[..., 8] - L[..., 0]
    out: np.ndarray = (np.abs(move) < _BAR_MOVE) | (move % 12 == 0)  # lawcheck: L028 an octave return is no move
    aim: int | None = fr.aim.get(fr.foundation)
    if aim is not None:
        out |= (np.abs(aim - L[..., 0]) > _AIM_FAR) & (move * (aim - L[..., 0]) < 0)
    return out & (L[..., 8] > _REAL)


def _gs3(L: np.ndarray) -> np.ndarray:
    d: np.ndarray = L[..., 1:] - L[..., :-1]
    real: np.ndarray = (L[..., 1:] > _REAL) & (L[..., :-1] > _REAL)
    return ((d > 0) & real).any(axis=2) & ((d < 0) & real).any(axis=2)


def _repeats(L: np.ndarray, full: np.ndarray, walked: frozenset[int]) -> np.ndarray:
    """A full bar (the previous content's four notes and this one's) repeating a bar an earlier episode walked."""
    code: np.ndarray = sum(L[..., i] << (PITCH_BITS * i) for i in range(BAR_QUAVERS))
    return (np.isin(code, np.array(sorted(walked), dtype=np.int64)) & full).astype(np.int64)


def pairs(fr: Frame, sets: Sets, prev: Layer, cur: Layer, ps: np.ndarray, cs: np.ndarray, le: list[np.ndarray]
          ) -> Pairs:
    """The pair terms of contents *ps* of *prev* against *cs* of *cur* (module docstring); *le* the closing bar's R7
    masks as words, or empty where the pair does not close its bar."""
    L, Pp = _line(prev, cur, ps, cs, "pitch"), _line(prev, cur, ps, cs, "pos")
    k: int = cur.k
    same: bool = fr.bar_index(fr.halves[k - 1]) == fr.bar_index(fr.halves[k])
    iv_a, iv_b = Pp[..., 4] - Pp[..., 3], Pp[..., 5] - Pp[..., 4]
    turn: np.ndarray = (np.abs(iv_a) == 1) & (np.abs(iv_b) == 1) & (iv_a * iv_b < 0)
    rings: np.ndarray = sum(_circle(L, j).astype(np.int64) for j in (5, 6, 7))
    counts = np.stack([turn.astype(np.int64), rings, np.zeros_like(rings)], axis=2) + prev.pend[ps][:, None, :]
    prefs: np.ndarray = _n2(Pp, 2) + _n2(Pp, 3)
    prefs += (prev.four[ps][:, None] & cur.four[cs][None, :] & (L[..., :4] == L[..., 4:8]).all(axis=2))
    if same:
        prefs += _gs2(fr, L) & cur.arrives[cs][None, :]
    if fr.slots[k].chord_pcs == fr.slots[k - 1].chord_pcs:
        prefs += _gs3(L)
    lapped: np.ndarray = (prev.offs[ps][:, None] == cur.offs[cs][None, :]) & same
    prefs += np.where(lapped, counts[..., 1], 0)
    if same and sets.walked:
        prefs += _repeats(L, prev.four[ps][:, None] & cur.four[cs][None, :], sets.walked)
    fam = np.where(cur.arrives[cs][None, :], prev.fam_full[ps][:, None], prev.fam_short[ps][:, None])
    vec: np.ndarray = np.zeros(L.shape[:2] + (WIDTH,), dtype=np.int64)
    vec[..., 1] = prefs
    vec[..., 2] = (~lapped & same).astype(np.int64)
    vec[..., 6] = (fam == cur.fam_own[cs][None, :]).astype(np.int64)
    ok: np.ndarray = np.ones(L.shape[:2], dtype=bool)
    if le:
        ok = _close(prev, cur, ps, cs, le, vec)
    return Pairs(vec, counts, ok)


def _close(prev: Layer, cur: Layer, ps: np.ndarray, cs: np.ndarray, le: list[np.ndarray], vec: np.ndarray
           ) -> np.ndarray:
    """The bitsets' AND of a pair closing its bar: lawful where non-empty; the bound into *vec*'s cost, the spacing
    preference into its preferences."""
    both: np.ndarray = prev.bits[ps][:, None, :, :] & cur.bits[cs][None, :, :, :]     # (P, C, 3, W)
    admit, clean, spaced = both[..., 0, :], both[..., 0, :] & both[..., 1, :], both[..., 0, :] & both[..., 2, :]
    ok: np.ndarray = (admit != 0).any(axis=2)
    worst: int = len(le)
    cheapest = np.full(ok.shape, worst, dtype=np.int64)
    cleanest = np.full(ok.shape, worst + 1, dtype=np.int64)
    for v in range(worst - 1, -1, -1):
        cheapest = np.where((admit & le[v] != 0).any(axis=2), v, cheapest)
        cleanest = np.where((clean & le[v] != 0).any(axis=2), v, cleanest)
    vec[..., 0] += np.minimum(cheapest + 1, cleanest)
    vec[..., 1] += ~(spaced != 0).any(axis=2)
    return ok
