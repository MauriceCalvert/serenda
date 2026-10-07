"""The SEARCH that plans a support's inner parts (docs/Tier3_Design/toccata.md S6e.4, S6f): depth-first over the
strikes' head sets (`planner.support_inner`), RANKED, never refusing on a cost. At each strike the head sets are
ordered by their own cost (`head_cost`) and S6e's preferences (least motion for the holding parts, the walking part's
wanted distance, the homes); they are priced in full (plus the walk's cost and every checker warning the lines carry,
`realizer.support_cost`) in rank order until `BRANCH` pass the hard checks, and those are tried cheapest first. Only a hard failure -- a walk with no path that is not a
literal repeat, a moment the hands cannot hold WITH the runner's lowest note above the alto (S6f.1) -- moves to the
next set or back to the strike before. A span after another (T2's approach, toccata.md S6h.3) ranks its first heads
against the parts' last pitches before it (`InnerRequest.before`) and prices its lines after the notes sounded there
(`with_context`), so the seam is a cost like any strike. Split out of `planner.support_inner` at the M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_support import InnerLine
from planner.support_inner import BRANCH, BUDGET, InnerRequest, head_cost, head_sets, walk, want
from realizer.line_steps import pos_sounding
from realizer.support_cost import support_cost
from register.skeleton import key_pos_midi

_ABOVE_ALL: int = 127           # the lone inner part walks under nothing but the runner's window

Line = list[tuple[Fraction, Fraction, int]]


def lines_of(r: InnerRequest, heads: list[tuple[int, ...]]) -> tuple[dict[int, Line], int] | None:
    """The support's lines over the strikes *heads* covers -- the bass, the holding parts (a common tone tied inside a
    bar), the walking part (`walk`) -- and the walks' cost; None where a walk has no lawful path."""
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
                             below=s.bass, above=h[i - 1] if i else _ABOVE_ALL, before=before)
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


def _ranked(r: InnerRequest, *, k: int, prev: tuple[int, ...] | None) -> list[tuple[int, ...]]:
    """Strike *k*'s head sets by their own cost, then S6e's preferences (module docstring)."""
    walker: int = len(r.parts) - 1
    if prev is None:
        return sorted(head_sets(r, k=k), key=lambda h: (
            head_cost(r, k=k, h=h, prev=r.before), _seam(r, h), _home(r, h), h))
    pm = key_pos_midi(key=r.key)
    p0: int = pos_sounding(pm=pm, slot=r.slots[k - 1], midi=prev[walker])
    aim: int = want(r, k=k - 1)
    moves: int = int(r.strikes[k - 1].duration / r.value)
    walkable = [h for h in head_sets(r, k=k) if moves < 2 or _steps_reach(
        abs(pos_sounding(pm=pm, slot=r.slots[k], midi=h[walker]) - p0), moves)]
    return sorted(walkable, key=lambda h: (
        head_cost(r, k=k, h=h, prev=prev), sum(abs(a - b) for i, (a, b) in enumerate(zip(h, prev)) if i != walker),
        abs(abs(pos_sounding(pm=pm, slot=r.slots[k], midi=h[walker]) - p0) - aim), _home(r, h), h))


def _steps_reach(distance: int, moves: int) -> bool:
    """Whether *moves* diatonic steps (each one up or down, S6f.2) can travel *distance*: within reach, same parity."""
    return distance <= moves and (moves - distance) % 2 == 0  # lawcheck: L028 a parity of step counts


def _seam(r: InnerRequest, h: tuple[int, ...]) -> int:
    """How far a first head set moves from the parts' last pitches before the span (the seam), in semitones."""
    return 0 if r.before is None else sum(abs(a - b) for a, b in zip(h, r.before))


def reserve(r: InnerRequest, heads: list[tuple[int, ...]]) -> Line:
    """What the hands must hold with the support at each strike, for the runner above it (S6f.1): its lowest note, the
    alto + `runner_gap`; and, where the request names its ROOM (T2's approach, toccata.md S6h.3), its note at the row's
    median gap too, sounding with it -- so a run has room, not a single playable key."""
    out: Line = []
    for s, hh in zip(r.strikes, heads):
        out += [(s.onset, s.duration, max(hh) + gap) for gap in (r.runner_gap, r.runner_room) if gap]
    return out


def with_context(r: InnerRequest, lines: dict[int, Line]) -> dict[int, Line]:
    """*lines* after the notes sounded before the span (the seam's, priced and never emitted)."""
    return {p: list(r.context.get(p, ())) + line for p, line in lines.items()}


def _home(r: InnerRequest, h: tuple[int, ...]) -> int:
    """How far a head set lies from the parts' drawn homes, in semitones."""
    return sum(abs(p - c) for p, c in zip(h, r.homes))


def _refusal(r: InnerRequest, *, deep: int, tried: int, why: dict[int, dict[str, int]]) -> str:
    """The refusal: the strike the search could not pass, its basses, and how its sets failed."""
    return (f"support {r.witness}: no inner parts {r.parts} around homes {r.homes} pass the HARD checks past strike "
            f"{deep + 1} of {len(r.strikes)} ({tried} head sets tried). There, over basses "
            f"{[s.bass for s in r.strikes[max(deep - 1, 0):deep + 1]]}: {why.get(deep)} -- 'walkable sets' counts the "
            f"heads the walking part can step to, 'no step path' the walk (step-only, never restating its last "
            f"slot), 'out of reach' the hands with the runner's floor above the alto")


def plan_inner(r: InnerRequest) -> tuple[InnerLine, ...]:
    """The inner parts, top first (module docstring); refused, naming the strike reached, only where every set at a
    strike fails a hard check."""
    tried: list[int] = [0]
    reached: list[int] = [0]
    why: dict[int, dict[str, int]] = {}         # per strike, how its tried sets failed (the refusal names the deepest)

    def search(heads: list[tuple[int, ...]]) -> list[tuple[int, ...]] | None:
        k: int = len(heads)
        if k == len(r.strikes):
            return heads
        reached[0] = max(reached[0], k)
        priced: list[tuple[int, int, tuple[int, ...]]] = []
        ranked = _ranked(r, k=k, prev=heads[-1] if heads else None)
        tally = why.setdefault(k, {"walkable sets": 0, "no step path": 0, "out of reach": 0})
        tally["walkable sets"] = max(tally["walkable sets"], len(ranked))
        # Ranked sets are priced until BRANCH PASS the hard checks, not the first BRANCH ranked: six failing the hands
        # left 31 walkable sets untried and refused C/1000's approach (toccata.md S6l.18).
        for rank, h in enumerate(x for x in ranked if len(priced) < BRANCH):
            tried[0] += 1
            built = lines_of(r, heads + [h]) if tried[0] <= BUDGET else None
            floor: Line = reserve(r, heads + [h])
            warn = None if built is None else support_cost(with_context(r, built[0]), body=r.body, metre=r.metre,
                                                           since=r.strikes[max(k - 1, 0)].onset, held_with=floor)
            tally["no step path" if built is None else "out of reach"] += warn is None
            if warn is not None:
                priced.append((head_cost(r, k=k, h=h, prev=heads[-1] if heads else None) + built[1] + warn, rank, h))
        for _price, _rank, h in sorted(priced):
            found = search(heads + [h])
            if found is not None:
                return found
        return None

    found = search([])
    assert found is not None, _refusal(r, deep=reached[0], tried=tried[0], why=why)
    lines = lines_of(r, found)[0]
    return tuple(InnerLine(part=p, notes=tuple(lines[p])) for p in r.parts)
