"""The SEARCH that plans a support's inner parts (docs/Tier3_Design/toccata.md S6e.4, S6f): depth-first over the
strikes' head sets (`planner.support_inner`), RANKED, never refusing on a cost. At each strike the head sets are
ordered by their own cost (`head_cost`) and S6e's preferences (least motion for the holding parts, the walking part's
wanted distance, the homes; `planner.support_inner_rank`); they are priced in full (plus the walk's cost and every
checker warning the lines carry, `realizer.support_cost`) in rank order until `BRANCH` pass the hard checks, and those
are tried cheapest first. A support is planned by steps alone wherever it can be; only one no step-only walk can plan
is searched again with the walk's one consonant skip a slot (toccata_implement.md S4h), each strike's sets then in two
TIERS -- those the walking part reaches by steps, then those it reaches only with the skip. Only a
hard failure -- a walk with no path that is not a literal repeat, a moment the hands cannot hold WITH the runner's
lowest note above the alto (S6f.1) -- moves to the next set or back to the strike before. A span after another (T2's
approach, toccata.md S6h.3) ranks its first heads against the parts' last pitches before it (`InnerRequest.before`)
and prices its lines after the notes sounded there (`with_context`), so the seam is a cost like any strike. Split out
of `planner.support_inner` at the M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_support import InnerLine
from planner.support_inner import BRANCH, BUDGET, InnerRequest, head_cost, walk
from planner.support_inner_rank import ranked
from realizer.support_cost import support_cost

_ABOVE_ALL: int = 127           # the lone inner part walks under nothing but the runner's window

Line = list[tuple[Fraction, Fraction, int]]


def lines_of(r: InnerRequest, heads: list[tuple[int, ...]], skip: bool = False) -> tuple[dict[int, Line], int] | None:
    """The support's lines over the strikes *heads* covers -- the bass, the holding parts (a common tone tied inside a
    bar), the walking part (`walk`, its one consonant skip a slot where *skip*) -- and the walks' cost; None where a
    walk has no lawful path."""
    lines: dict[int, Line] = {r.bass_part: [(s.onset, s.duration, s.bass) for s in r.strikes[:len(heads)]]}
    walker: int = len(r.parts) - 1
    bar_lines: set[Fraction] = {r.strikes[0].onset + j * r.bar for j in range(len(r.strikes) + 1)}
    price: int = 0
    for i, part in enumerate(r.parts):
        line: Line = []
        before: tuple[int, ...] = ()
        for k, h in enumerate(heads):
            s = r.strikes[k]
            if i == walker:
                found = walk(r, k=k, head=h[i], nxt=heads[k + 1][i] if k + 1 < len(heads) else None,
                             below=s.bass, above=h[i - 1] if i else _ABOVE_ALL, before=before, skip=skip)
                if found is None:
                    return None
                line.extend(found[0])
                price += found[1]
                before = tuple(p for _o, _d, p in found[0])
            elif line and line[-1][2] == h[i] and line[-1][0] + line[-1][1] == s.onset and s.onset not in bar_lines:
                line[-1] = (line[-1][0], line[-1][1] + s.duration, h[i])
            else:
                line.append((s.onset, s.duration, h[i]))
        lines[part] = line
    return lines, price


def reserve(r: InnerRequest, heads: list[tuple[int, ...]]) -> Line:
    """What the hands must hold with the support at each strike, for the runner above it: ONE note, the runner sounding
    one at a time (toccata_implement.md S4n), at the higher of its floor (the alto + `runner_gap`, S6f.1) and, where the
    request names it, its ROOM (the row's median gap, toccata.md S6h.3) -- so its hand spans from what it holds to the
    top of a run (the floor lies inside that span) and counts the runner once, never twice."""
    top: int = max(r.runner_gap, r.runner_room)
    return [(s.onset, s.duration, max(hh) + top) for s, hh in zip(r.strikes, heads)] if top else []


def with_context(r: InnerRequest, lines: dict[int, Line]) -> dict[int, Line]:
    """*lines* after the notes sounded before the span (the seam's, priced and never emitted)."""
    return {p: list(r.context.get(p, ())) + line for p, line in lines.items()}


def _refusal(r: InnerRequest, *, deep: int, tried: int, why: dict[int, dict[str, int]]) -> str:
    """The refusal: the strike the search could not pass, its basses, and how its sets failed."""
    return (f"support {r.witness}: no inner parts {r.parts} around homes {r.homes} pass the HARD checks past strike "
            f"{deep + 1} of {len(r.strikes)} ({tried} head sets tried). There, over basses "
            f"{[s.bass for s in r.strikes[max(deep - 1, 0):deep + 1]]}: {why.get(deep)} -- 'walkable sets' counts the "
            f"heads the walking part can reach (by steps, or with one consonant skip), 'no step path' the walk (never "
            f"restating its last slot), 'out of reach' the hands with the runner's floor above the alto")


def _priced(r: InnerRequest, *, heads: list[tuple[int, ...]], tier: list[tuple[int, ...]], skip: bool,
            tried: list[int], tally: dict[str, int]) -> list[tuple[int, ...]]:
    """The tier's sets that pass the hard checks after *heads*, cheapest first, priced in rank order until `BRANCH`
    pass: not the first BRANCH ranked -- six failing the hands left 31 walkable sets untried and refused C/1000's
    approach (toccata.md S6l.18). *tried* and *tally* count what was tried and how it failed."""
    k: int = len(heads)
    priced: list[tuple[int, int, tuple[int, ...]]] = []
    for rank, h in enumerate(x for x in tier if len(priced) < BRANCH):
        tried[0] += 1
        built = lines_of(r, heads + [h], skip) if tried[0] <= BUDGET else None
        warn = None if built is None else support_cost(
            with_context(r, built[0]), body=r.body, metre=r.metre, since=r.strikes[max(k - 1, 0)].onset,
            held_with=reserve(r, heads + [h]))
        tally["no step path" if built is None else "out of reach"] += warn is None
        if warn is not None:
            priced.append((head_cost(r, k=k, h=h, prev=heads[-1] if heads else None) + built[1] + warn, rank, h))
    return [h for _price, _rank, h in sorted(priced)]


def plan_inner(r: InnerRequest) -> tuple[InnerLine, ...]:
    """The inner parts, top first (module docstring): by steps alone wherever they can be planned, and only where no
    step-only walk can, searched again with the walk's one consonant skip a slot (S4h); refused, naming the strike
    reached, only where every set at a strike fails a hard check in both."""
    tried: list[int] = [0]
    reached: list[int] = [0]
    why: dict[int, dict[str, int]] = {}         # per strike, how its tried sets failed (the refusal names the deepest)

    def search(heads: list[tuple[int, ...]], skip: bool) -> list[tuple[int, ...]] | None:
        k: int = len(heads)
        if k == len(r.strikes):
            return heads
        reached[0] = max(reached[0], k)
        tiers = ranked(r, k=k, prev=heads[-1] if heads else None, skip=skip)
        tally = why.setdefault(k, {"walkable sets": 0, "no step path": 0, "out of reach": 0})
        tally["walkable sets"] = max(tally["walkable sets"], sum(len(t) for t in tiers))
        for tier in tiers:                      # the steps' tier exhausted before the skip's (S4h)
            for h in _priced(r, heads=heads, tier=tier, skip=skip, tried=tried, tally=tally):
                found = search(heads + [h], skip)
                if found is not None:
                    return found
        return None

    # The skip is the last preference: a support no step-only walk can plan, and only that one, is searched again.
    skip: bool = False
    found = search([], skip)
    if found is None:
        skip, tried[0] = True, 0                # the second search under its own BUDGET
        found = search([], skip)
    assert found is not None, _refusal(r, deep=reached[0], tried=tried[0], why=why)
    lines = lines_of(r, found, skip)[0]
    return tuple(InnerLine(part=p, notes=tuple(lines[p])) for p in r.parts)
