"""The device-schedule walk: full-empirical start/transitions + the length knob R + the
fidelity dial lambda (operator 2026-07-14).

Produces a device PLAN (a sequence of devices ending in D.close). Deterministic given the RNG
(A005: the planner owns the RNG; realisation is a pure function of the frozen plan).

Length knob R in [0,1): at each transition the running chance to keep developing is multiplied
by R (continue-probability = R^k after k transitions); when the walk stops continuing it goes to
D.close. R->0 short, R->1 long, R=1 forbidden.

Fidelity dial lambda in [0,1] (needs a mold_piece): interpolate a member's DEGENERATE schedule
(each transition seen once -> a deterministic path = that piece's form) with the type aggregate,
per row, on NORMALISED distributions: P(lambda) = (1-lambda)*P_piece + lambda*P_type. lambda=0 =
"mold of BWV X" (form only); lambda=1 = full type variety (the aggregate alone).
"""
from __future__ import annotations

import collections
import random
from typing import Callable

from device_schedule.device_schedule_grammar_load import Member, ScheduleGrammar

_TERMINAL: frozenset[str] = frozenset({"D.close", "END"})
MAX_DEVICES = 100          # defensive bound; R<1 makes the continue-prob R^k vanish long before


def _degenerate(member: Member) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    """A single member's path -> its degenerate (count-1) start + transition tables."""
    seq = list(member.path) + ["END"]
    start = {seq[0]: 1}
    trans: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for a, b in zip(seq, seq[1:]):
        trans[a][b] += 1
    return start, {a: dict(c) for a, c in trans.items()}


def _normalise(row: dict[str, float]) -> dict[str, float]:
    total = sum(row.values())
    return {k: v / total for k, v in row.items()} if total > 0 else {}


def _mix(piece_row: dict[str, int], type_row: dict[str, int], lam: float) -> dict[str, float]:
    """(1-lam)*P_piece + lam*P_type over normalised rows (lam=1 -> pure type; lam=0 -> pure piece).

    Zero-weight keys are dropped so the result is a clean support (a lam=0 mix keeps only the
    piece's own edges, a lam=1 mix only the type's)."""
    p, t = _normalise(dict(piece_row)), _normalise(dict(type_row))
    mixed = {k: (1.0 - lam) * p.get(k, 0.0) + lam * t.get(k, 0.0) for k in set(p) | set(t)}
    return {k: w for k, w in mixed.items() if w > 0.0}


def _sample(rng: random.Random, dist: dict[str, float]) -> str:
    """Weighted draw over a (possibly unnormalised) distribution; deterministic key order."""
    items = sorted(dist.items())
    total = sum(w for _k, w in items)
    assert total > 0, "cannot sample an empty distribution"
    r = rng.random() * total
    acc = 0.0
    for k, w in items:
        acc += w
        if r <= acc:
            return k
    return items[-1][0]


def _walk_by_r(
    *,
    rng: random.Random,
    r: float,
    start_dist: Callable[[], dict[str, float]],
    succ_dist: Callable[[str], dict[str, float]],
) -> list[str]:
    """The EMERGENT-length walk: keep developing with continue-probability R^k (multiplied by R at
    each transition), else cadence. Length falls out of the seed's own tour -- the pre-target
    behaviour, kept for genres that state no --bars request."""
    cur: str = _sample(rng, start_dist())
    plan: list[str] = []
    m: float = 1.0
    while cur not in _TERMINAL and len(plan) < MAX_DEVICES:
        plan.append(cur)
        m *= r
        develop = {k: v for k, v in succ_dist(cur).items() if k not in _TERMINAL}
        cur = _sample(rng, develop) if (develop and rng.random() < m) else "D.close"
    plan.append("D.close")
    return plan


def _walk_to_length(
    *,
    rng: random.Random,
    target_bars: int,
    bars_of: Callable[[str], int],
    start_dist: Callable[[], dict[str, float]],
    succ_dist: Callable[[str], dict[str, float]],
    max_devices: int = MAX_DEVICES,
    fits_prefix: Callable[[tuple[str, ...]], bool] | None = None,
) -> list[str]:
    """Length-TARGETED walk: draw mined devices (the seed varies WHICH, from the real transitions)
    until their spans fill ~*target_bars* -- the BODY the walk is asked for -- then cadence. The
    terminal D.close is the close engine's, APPENDED past the body (close_append), so its span does
    not count toward the target. The seed shapes the CONTENT and the request fixes the LENGTH, so
    any seed yields ~target_bars of body. Because the mined transitions naturally pass through
    sequence/pedal/modulate, a long-enough walk travels and varies without a template (the
    fortspinnung grammar's own bigram structure)."""
    cur: str = _sample(rng, start_dist())
    plan: list[str] = []
    acc: int = 0
    while cur not in _TERMINAL and len(plan) < max_devices:
        if fits_prefix is not None and not fits_prefix((*plan, cur)):
            break
        plan.append(cur)
        acc += bars_of(cur)
        develop = {k: v for k, v in succ_dist(cur).items() if k not in _TERMINAL}
        if not develop or acc >= target_bars:
            break
        cur = _sample(rng, develop)
    plan.append("D.close")
    return plan


def walk_schedule(
    grammar: ScheduleGrammar,
    *,
    rng: random.Random,
    r: float | None = None,
    lam: float = 1.0,
    mold_piece: int | None = None,
    target_bars: int | None = None,
    bars_of: Callable[[str], int] | None = None,
    forbid_start: frozenset[str] = frozenset(),
    max_devices: int = MAX_DEVICES,
    fits_prefix: Callable[[tuple[str, ...]], bool] | None = None,
) -> list[str]:
    """Walk the schedule -> a device plan (list of devices, terminated by D.close).

    *target_bars* (with *bars_of*, a device span-cost) selects the LENGTH-TARGETED walk: the plan is
    drawn to fill ~target_bars regardless of R, so length is a request the seed fills (any seed ->
    ~target_bars). Omit it and length is EMERGENT from R (the per-seed spun-tour length).

    *max_devices* caps how many devices the LENGTH-TARGETED walk may draw, for a caller whose
    consumer cannot lay out an arbitrary number of them: the imitative development charges every
    block a whole subject statement plus an episode, so past a certain count no layout exists and
    filling the target would draw a walk that is refused every time
    (`planner.development_walk.affordable_devices`). It defaults to the defensive bound, so every
    caller that does not pass it -- the prelude's own schedule among them -- is byte-identical.
    Capping the DRAW is not shortening a block (L021): the walk stops, it is never trimmed.
    A caller may also bound a proposed extension with *fits_prefix*.

    *forbid_start* names devices that may NOT be the FIRST device: their mass is dropped from the
    start distribution and it is renormalised (the transition tables are untouched, so a forbidden
    device still appears mid-walk). The caller uses this to bar an opening a device cannot support --
    a non-tonic pedal as the opener plants an inverted arrival (I over 5^, finding 0320's two-voice
    case). Default empty leaves the start distribution byte-identical."""
    r = grammar.r_default if r is None else r
    assert 0.0 <= r < 1.0, f"R must be in [0,1) (R=1 never terminates), got {r}"
    assert 0.0 <= lam <= 1.0, f"lambda must be in [0,1], got {lam}"
    if lam < 1.0:
        assert mold_piece is not None, "lambda<1 needs a mold_piece (which BWV form to lean toward)"

    if lam == 0.0:
        # Max fidelity: reproduce the member's exact device PATH (its form). R is a
        # variety-regime knob and does not truncate at exact fidelity; ensure it cadences.
        path = list(grammar.member(mold_piece).path)
        if not path or path[-1] != "D.close":
            path.append("D.close")
        return path

    mixing = lam < 1.0
    p_start, p_trans = _degenerate(grammar.member(mold_piece)) if mixing else ({}, {})

    def start_dist() -> dict[str, float]:
        raw: dict[str, float] = (
            _mix(p_start, grammar.start, lam) if mixing
            else {k: float(v) for k, v in grammar.start.items()})
        allowed: dict[str, float] = {k: v for k, v in raw.items() if k not in forbid_start}
        assert allowed, (
            f"every start device {sorted(raw)} is forbidden ({sorted(forbid_start)}); the walk has "
            f"no legal opener. Widen the grammar's start distribution or the forbid set")
        return allowed

    def succ_dist(dev: str) -> dict[str, float]:
        t = grammar.transitions.get(dev, {})
        return _mix(p_trans.get(dev, {}), t, lam) if mixing else {k: float(v) for k, v in t.items()}

    if target_bars is not None:
        assert bars_of is not None, (
            "walk_schedule(target_bars=...) needs bars_of (a device -> span-bars cost) to know when "
            "the drawn devices have filled the target")
        return _walk_to_length(
            rng=rng, target_bars=target_bars, bars_of=bars_of,
            start_dist=start_dist, succ_dist=succ_dist, max_devices=max_devices, fits_prefix=fits_prefix)
    return _walk_by_r(rng=rng, r=r, start_dist=start_dist, succ_dist=succ_dist)
