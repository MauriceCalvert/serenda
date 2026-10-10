"""The SEARCH that plans an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3, S6f): depth-first over the
strikes, RANKED, one search across every key area of the body.

At each strike the choices (`planner.chordal_heads.head_sets`) are ordered by their own cost (`head_cost`), then by the
quota's wish (a choice holding a suspension first while its part is under its rate: durezze are SOUGHT, never forced;
past its rate a suspension costs one),
then by least motion and the homes (the top's arch). A choice the hands cannot hold is skipped BEFORE the cut
(`_holds`, toccata_implement.md S4f.2), and the first `BRANCH` that remain are priced in full: the lines so far
(`planner.chordal_lines`), with the notes before the body (the seam), carry every checker warning `support_cost` reads,
one unit each. HARD, the only refusals: a moment the hands cannot hold, an ERROR kind, and a `literal_repeat` (the
checker's own loop reader).

A dead end unwinds at most `UNWIND` strikes (`_search`); where that finds no way on and the half bar would be HELD
(not passed to another cell), the search runs again unwinding one strike deeper, to `UNWIND_DEEPEST` (toccata.md S6ll:
the held chord is the last-ranked choice, S4k.2, and C/1000's dead end under S6kk lay four strikes back). Only then
does a strike no choice can pass fall back to its struck chord held (`plan_chordal`), traced. There is NO budget and
NO greedy completion (the operator, 2026-10-08: *"greedy is a fallback, which is illegal ... remove greedy
completion"*, after Gm/1005's arioso priced 20,000 choices in 11 minutes to reach a dead end two cuts had made: S4f.2).
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition import find_loops_in_notes
from common.domain_chordal import ChordalPlan, Suspension
from planner.chordal_cost import head_cost
from planner.chordal_heads import TOP, ChordalRequest, Step
from planner.chordal_suspend import head_sets
from planner.chordal_give_way import give_way, giver, yields
from planner.chordal_lines import Notes, build_lines, held_from
from playability.playability_body_reach import body_can_hold
from realizer.support_cost import as_notes, support_cost

BRANCH: int = 6                 # choices priced at each strike
UNWIND: int = 3                 # strikes a dead end unwinds, at most (BRANCH ** 3 paths: seconds, S4f.2)
UNWIND_DEEPEST: int = 5         # how deep a dead end is searched again before its half bar gives way (S6ll)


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


def _holds(r: ChordalRequest, *, k: int, step: Step) -> bool:
    """Whether the hands hold strike *k*'s struck chord, its heads over its bass: the cheap HARD check, read before the
    cut to `BRANCH` (toccata_implement.md S4f.2: ranked without it, Gm/1005 b13's six best voicings all spanned past both
    hands over a low A2 while playable ones ranked lower, and the strike read as a dead end)."""
    return body_can_hold(tuple(sorted(step.heads + (r.strikes[k].bass,))), r.body.reach)


def _priced(r: ChordalRequest, *, k: int, steps: list[Step], tried: list[int]) -> list[tuple[int, int, Step]]:
    """The first `BRANCH` ranked choices at strike *k* that pass the hard checks, cheapest first by their whole cost
    (their own and the warnings their lines carry): a choice the hands cannot hold is skipped before it is priced, and
    the ranking walks on until `BRANCH` pass or none is left."""
    priced: list[tuple[int, int, Step]] = []
    for rank, (own, step) in enumerate(_ranked(r, k=k, steps=steps, lines=build_lines(r, steps))):
        if len(priced) >= BRANCH:
            break
        if not _holds(r, k=k, step=step):
            continue
        tried[0] += 1
        warn = _price(r, build_lines(r, steps + [step]), since=r.strikes[max(k - 1, 0)].onset)
        if warn is not None:
            priced.append((own + warn, rank, step))
    return sorted(priced, key=lambda t: (t[0], t[1]))


def _search(r: ChordalRequest, *, tried: list[int], unwind: int = UNWIND) -> tuple[list[Step] | None, int]:
    """The ranked depth-first search (module docstring): the steps found (None where none) and the DEAD strike (the
    last where no choice passed). A dead end unwinds at most *unwind* strikes: those before it try their other choices,
    and where none reaches past it the search ends there (S4f.2: unwound through every strike before it, Gm/1005's cost
    20,000 choices and 11 minutes, then finished greedily; one strike was too shallow for C/1000, whose top's register two
    strikes back decided a resolution). *tried* counts the choices priced, traced."""
    dead: list[int] = [-1]

    def search(steps: list[Step]) -> list[Step] | None:
        k: int = len(steps)
        if k == len(r.strikes):
            return steps
        choices = _priced(r, k=k, steps=steps, tried=tried)
        if not choices:
            dead[0] = k
        for _cost, _rank, step in choices:
            found = search(steps + [step])
            if found is not None or dead[0] > k + unwind:
                return found
        return None

    return search([]), dead[0]


def _deeper(r: ChordalRequest, *, tried: list[int], dead: int) -> tuple[list[Step] | None, int]:
    """Before a half bar's chord is held, the search again, unwinding one strike deeper each time up to
    `UNWIND_DEEPEST` (S6ll: C/1000's dead end under S6kk lay four strikes back)."""
    for unwind in range(UNWIND + 1, UNWIND_DEEPEST + 1):
        found, dead = _search(r, tried=tried, unwind=unwind)
        if found is not None:
            return found, dead
    return None, dead


def plan_chordal(r: ChordalRequest) -> ChordalPlan:
    """The body's plan (module docstring). Where no choice at a strike passes the hard checks with its half bar's role,
    that role GIVES WAY (`chordal_give_way.give_way`: its kind's next cell, else the struck chord held, its bass too)
    and the search runs again (S4k.2): a cell is a
    preference, the hands and the ERROR kinds are the law (S6i.4, Dm/1003). The held chord is the half bar's
    LAST-RANKED choice, not a substitute: the cell is preferred wherever any choice plays it. Where the dead strike is
    held already, the nearest earlier half bar playing its cell falls back instead (S6l.5). Refused only where every
    half bar to the dead strike is held. A half bar no head set can play even ALONE (no context: its own range,
    wrong-note and walk rules) is held before the search (S6l.8)."""
    tried: list[int] = [0]
    held: list[int] = []
    yielded: list[int] = []
    for k in range(len(r.strikes)):
        while r.roles[k].kind != "held" and not head_sets(r, k=k, held_from=()):
            r = give_way(r, k, held=held, yielded=yielded)
    for _attempt in range(len(r.strikes) * (1 + max(len(role.alternates) for role in r.roles)) + 1):
        found, dead = _search(r, tried=tried)
        if found is None and not yields(r, dead):
            found, dead = _deeper(r, tried=tried, dead=dead)
        if found is not None:
            return _finish(r, found, tried=tried[0], fallbacks=tuple(sorted(held)),
                           yielded=tuple(sorted(set(yielded))))
        # The dead strike, or -- where it is held already -- the nearest earlier half bar still playing its cell.
        k: int = giver(r, dead)
        assert k >= 0, (
            f"chordal body {r.witness}: no plan passes the HARD checks (the hands, an ERROR kind, a literal repeat) at "
            f"strike {dead + 1} of {len(r.strikes)}, every half bar to it held ({tried[0]} choices priced)")
        r = give_way(r, k, held=held, yielded=yielded)
    raise AssertionError(f"chordal body {r.witness}: every role fell back and no plan passes")


def _finish(r: ChordalRequest, found: list[Step], *, tried: int, fallbacks: tuple[int, ...],
            yielded: tuple[int, ...]) -> ChordalPlan:
    """The plan of the chosen steps: its lines, its suspensions and what it costs, re-priced whole, with how many
    choices were priced and how many half bars fell back (traced)."""
    lines = build_lines(r, found)
    total: int = sum(head_cost(r, k=k, step=s, prev=tuple(m for m, _d in held_from(r, found[:k], build_lines(
        r, found[:k]))) if k else r.before, before=found[k - 1] if k else None) for k, s in enumerate(found))
    warn = _price(r, lines, since=r.start)
    assert warn is not None, f"chordal body {r.witness}: the finished plan fails a hard check it passed strike by strike"
    sus = tuple(Suspension(onset=r.strikes[k].onset, part=r.parts[i], held=s.heads[i], resolution=m)
                for k, s in enumerate(found) for i, m in s.resolves)
    return ChordalPlan(witness=r.witness, strikes=r.strikes, lines={p: tuple(line) for p, line in lines.items()},
                       suspensions=sus, cost=total + warn, tried=tried, fallbacks=fallbacks, yielded=yielded)
