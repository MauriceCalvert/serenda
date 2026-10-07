"""The SEARCH that plans an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3, S6f): depth-first over the
strikes, RANKED, one search across every key area of the body.

At each strike the choices (`planner.chordal_heads.head_sets`) are ordered by their own cost (`head_cost`), then by the
quota's wish (a choice holding a suspension first while its part is under its rate: durezze are SOUGHT, never forced;
past its rate a suspension costs one),
then by least motion and the homes (the top's arch). The first `BRANCH` are priced in full: the lines so far
(`planner.chordal_lines`), with the notes before the body (the seam), carry every checker warning `support_cost` reads,
one unit each. HARD, the only refusals: a moment the hands cannot hold, an ERROR kind, and a `literal_repeat` (the
checker's own loop reader). A dead end backtracks. Past its budget the search COMPLETES GREEDILY (S6i.3, the
critique's M6; S6i.6): the cheapest by its WHOLE cost of the first `BRANCH` ranked choices that pass the hard checks,
no alternatives kept; it refuses only where no choice at a strike passes them.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from checker.repetition import find_loops_in_notes
from common.domain_chordal import ChordalPlan, Suspension
from planner.cell_rows import Line
from planner.chordal_cost import head_cost
from planner.chordal_heads import TOP, ChordalRequest, Step
from planner.chordal_suspend import head_sets
from planner.idea_plan import Role
from planner.chordal_lines import Notes, build_lines, held_from
from realizer.support_cost import as_notes, support_cost

BRANCH: int = 6                 # choices priced at each strike
BUDGET: int = 20000             # choices priced in all


def _price(r: ChordalRequest, lines: dict[int, Notes], *, since: Fraction) -> int | None:
    """The warnings *lines* carry from *since*, the seam's notes before the body included; None where it fails a hard
    check (the hands, an ERROR kind, a literal repeat)."""
    priced: dict[int, Notes] = {p: list(r.context.get(p, ())) + line for p, line in lines.items()}
    warn: int | None = support_cost(priced, body=r.body, metre=r.metre, since=since)
    if warn is None:
        return None
    notes = [n for line in as_notes(priced).values() for n in line]
    return None if find_loops_in_notes(notes, r.metre, hard=True) else warn


def _wanted(r: ChordalRequest, *, k: int, steps: list[Step], step: Step) -> int:
    """How many of *step*'s suspensions fall in a part under its quota (its rate times the bars reached)."""
    bars: float = float((r.strikes[k].onset - r.start) / r.bar) + 1
    done: list[int] = [sum(1 for s in steps if i in s.held) for i in range(len(r.parts))]
    return sum(1 for i in step.held if done[i] < r.rates[i] * bars)


def _ranked(r: ChordalRequest, *, k: int, steps: list[Step], lines: dict[int, Notes]) -> list[tuple[int, Step]]:
    held = held_from(r, steps, lines)
    prev: tuple[int, ...] | None = tuple(m for m, _d in held) if steps else r.before
    sets = head_sets(r, k=k, held_from=held)
    # A suspension past its part's quota costs one, as any rarity does: held, a note dodges a parallel for free, and
    # the first compose held 27 in 15 bars against the row's 12 (toccata.md S6h.6).
    before: Step | None = steps[-1] if steps else None
    return sorted(((head_cost(r, k=k, step=s, prev=prev, before=before) + len(s.held)
                    - _wanted(r, k=k, steps=steps, step=s), s)
                   for s in sets), key=lambda t: (
        t[0], -_wanted(r, k=k, steps=steps, step=t[1]),
        0 if prev is None else sum(abs(a - b) for i, (a, b) in enumerate(zip(t[1].heads, prev)) if i != TOP),
        sum(abs(p - r.home(k=k, i=i)) for i, p in enumerate(t[1].heads)), t[1].heads))


def _priced(r: ChordalRequest, *, k: int, steps: list[Step], greedy: bool,
            tried: list[int]) -> list[tuple[int, int, Step]]:
    """The choices at strike *k* that pass the hard checks, cheapest first by their whole cost (their own and the
    warnings their lines carry). Within the budget the first `BRANCH` ranked are priced; past it, ranked choices are
    priced until `BRANCH` pass -- and leave the next strike a head set (`_open`) -- and only the cheapest is kept
    (S6i.6: greedy by the WHOLE cost, the checker's warnings included -- the first passing choice by its own cost
    alone let a line sink under a held part, D/1004 b22-23)."""
    priced: list[tuple[int, int, Step]] = []
    for rank, (own, step) in enumerate(_ranked(r, k=k, steps=steps, lines=build_lines(r, steps))):
        if (len(priced) if greedy else rank) >= BRANCH:
            break
        tried[0] += 1
        warn = _price(r, build_lines(r, steps + [step]), since=r.strikes[max(k - 1, 0)].onset)
        if warn is not None and (not greedy or _open(r, steps=steps + [step])):
            priced.append((own + warn, rank, step))
    ranked = sorted(priced, key=lambda t: (t[0], t[1]))
    return ranked[:1] if greedy else ranked


def _open(r: ChordalRequest, *, steps: list[Step]) -> bool:
    """Whether *steps* leave the next strike a head set: the greedy completion's one-strike LOOKAHEAD (S6n.4 -- without
    it a choice whose line the next, role-bound head cannot answer was taken, and the dead end held D/1004's half bars
    one after another)."""
    return len(steps) == len(r.strikes) or bool(head_sets(r, k=len(steps), held_from=held_from(r, steps, build_lines(
        r, steps))))


def _search(r: ChordalRequest, *, tried: list[int]) -> tuple[list[Step] | None, int, int | None]:
    """The ranked depth-first search (module docstring): the steps found (None where none), the deepest strike reached
    and the strike the search went greedy at (None where it never did). *tried* counts the choices priced across every
    attempt of the body (S6l.5: one budget, not one an attempt). Past the budget a dead end ENDS the attempt -- no
    backtracking (S6i.3, M6) -- and the dead strike falls back (`plan_chordal`)."""
    reached: list[int] = [0]
    greedy_from: list[int | None] = [None]
    dead: list[bool] = [False]

    def search(steps: list[Step]) -> list[Step] | None:
        k: int = len(steps)
        if k == len(r.strikes):
            return steps
        reached[0] = max(reached[0], k)
        greedy: bool = tried[0] > BUDGET
        if greedy and greedy_from[0] is None:
            greedy_from[0] = k
        for _cost, _rank, step in _priced(r, k=k, steps=steps, greedy=greedy, tried=tried):
            found = search(steps + [step])
            if found is not None or dead[0]:
                return found
        dead[0] = greedy
        return None

    return search([]), reached[0], greedy_from[0]




def _held(role: Role) -> Role:
    """*role* with its top and inner parts holding their heads: the struck chord alone (`plan_chordal` holds the bass)."""
    return Role(replace(role.cell, top=Line((Fraction(0),), (0,)), inner=Line((), ())), "held")


def plan_chordal(r: ChordalRequest) -> ChordalPlan:
    """The body's plan (module docstring). Where no choice at a strike passes the hard checks with its half bar's role,
    that role falls back to the struck chord held, its bass too (`_held`), and the search runs again: a cell is a preference, the
    hands and the ERROR kinds are the law (S6i.4, Dm/1003). The held chord is the half bar's LAST-RANKED choice, not a
    substitute: the cell is preferred wherever any choice plays it. Where the dead strike is held already, the nearest
    earlier half bar playing its cell falls back instead (S6l.5). Refused only where every half bar to the dead strike
    is held. A half bar no head set can play even ALONE (no context: its own range, wrong-note and walk rules) is held
    before the search (S6l.8): found by a failed search it spent the body's budget, and the plan went greedy."""
    tried: list[int] = [0]
    held: list[int] = [k for k in range(len(r.strikes))
                       if r.roles[k].kind != "held" and not head_sets(r, k=k, held_from=())]
    for k in held:
        r = _hold(r, k)
    for _attempt in range(len(r.strikes) + 1):
        found, reached, greedy_from = _search(r, tried=tried)
        if found is not None:
            return _finish(r, found, greedy_from=greedy_from, fallbacks=tuple(sorted(held)))
        # The dead strike, or -- where it is held already, so the dead end lies in the greedy choices before it, which
        # past the budget are not backtracked (S6l.5) -- the nearest earlier half bar still playing its cell.
        k: int = next((j for j in range(reached, -1, -1) if r.roles[j].kind != "held"), -1)
        assert k >= 0, (
            f"chordal body {r.witness}: no plan passes the HARD checks (the hands, an ERROR kind, a literal repeat) past "
            f"strike {reached + 1} of {len(r.strikes)}, every half bar to it held ({tried[0]} choices priced)")
        held.append(k)
        r = _hold(r, k)
    raise AssertionError(f"chordal body {r.witness}: every role fell back and no plan passes")


def _hold(r: ChordalRequest, k: int) -> ChordalRequest:
    """*r* with strike *k*'s role the struck chord held, its bass too (`_held`)."""
    s = r.strikes[k]
    return replace(r, roles=r.roles[:k] + (_held(r.roles[k]),) + r.roles[k + 1:],
                   bass_notes=sorted([n for n in r.bass_notes if not s.onset <= n[0] < s.onset + s.duration]
                                     + [(s.onset, s.duration, s.bass)]))


def _finish(r: ChordalRequest, found: list[Step], *, greedy_from: int | None,
            fallbacks: tuple[int, ...]) -> ChordalPlan:
    """The plan of the chosen steps: its lines, its suspensions and what it costs, re-priced whole, with where the
    search went greedy and how many half bars fell back (traced)."""
    lines = build_lines(r, found)
    total: int = sum(head_cost(r, k=k, step=s, prev=tuple(m for m, _d in held_from(r, found[:k], build_lines(
        r, found[:k]))) if k else r.before, before=found[k - 1] if k else None) for k, s in enumerate(found))
    warn = _price(r, lines, since=r.start)
    assert warn is not None, f"chordal body {r.witness}: the finished plan fails a hard check it passed strike by strike"
    sus = tuple(Suspension(onset=r.strikes[k].onset, part=r.parts[i], held=s.heads[i], resolution=m)
                for k, s in enumerate(found) for i, m in s.resolves)
    return ChordalPlan(witness=r.witness, strikes=r.strikes, lines={p: tuple(line) for p, line in lines.items()},
                       suspensions=sus, cost=total + warn, greedy_from=greedy_from, fallbacks=fallbacks)
