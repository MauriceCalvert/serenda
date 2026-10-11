"""The PLAN and the EXECUTOR of an Adagio's chordal body (docs/Tier3_Design/plan_execute.md S4.1, S7.2; toccata.md
S6h.3, S6f): no search (the operator, 2026-10-10: plan, execute, the checker verifies once -- a fault is a bug).

PLAN. A half bar whose cell no head set can play even ALONE gives way before execution (`chordal_give_way`: its kind's
next cell, else its struck chord held; S6l.8, S4k.2). The plausibility facts are read before each choice they guard,
inside the choices themselves (`chordal_suspend.head_sets`): a dissonance ends a strike only where the next strike
resolves it (`chordal_lands`), the hands hold every onset (`chordal_keys.strike_holds`), no struck 2nd is left that
neither part can resolve, and no top line loops on its own (`chordal_figure.loops_alone`).

EXECUTE. Strike by strike the choices are RANKED by their own cost (`head_cost`), then by the quota's wish (a choice
holding a suspension first while its part is under its rate: durezze are SOUGHT, never forced; past its rate a
suspension costs one), then by least motion and the homes (the top's arch). In rank order, a batch of `BRANCH` passing
at a time, each choice the hands hold as struck (`_holds`) is priced in full: the lines so far (`planner.chordal_lines`)
with the notes before the body (the seam) carry every checker warning `support_cost` reads, one unit each; HARD, the
only refusals, a moment the hands cannot hold, an ERROR kind and a `literal_repeat` (the checker's own loop reader). The
cheapest of the batch whose next strike can still play (`_next_plays`: a literal repeat is the whole line's, no
strike-local fact reads it) is COMMITTED. Nothing is unwound; a strike with no such choice ASSERTS, counting each hard
check's survivors -- a plausibility fact the plan lacks, fixed at its source.
"""
from __future__ import annotations

from fractions import Fraction

from checker.repetition import find_loops_in_notes
from common.domain_chordal import ChordalPlan, Suspension
from planner.chordal_cost import head_cost
from planner.chordal_heads import TOP, ChordalRequest, Step
from planner.chordal_suspend import head_sets
from planner.chordal_give_way import give_way
from planner.chordal_lines import Notes, build_lines, held_from
from playability.playability_body_reach import body_can_hold
from realizer.support_cost import as_notes, support_cost

BRANCH: int = 6                 # passing choices priced in a batch before the cheapest is committed


def _price(r: ChordalRequest, lines: dict[int, Notes], *, since: Fraction, why: list[str] | None = None) -> int | None:
    """The warnings *lines* carry from *since*, the seam's notes before the body included; None where it fails a hard
    check (the hands, an ERROR kind, a literal repeat), its reason appended to *why* where given."""
    priced: dict[int, Notes] = {p: list(r.context.get(p, ())) + line for p, line in lines.items()}
    warn: int | None = support_cost(priced, body=r.body, metre=r.metre, since=since, why=why)
    if warn is None:
        return None
    notes = [n for line in as_notes(priced).values() for n in line]
    looped: bool = bool(find_loops_in_notes(notes, r.metre, hard=True))
    if looped and why is not None:
        why.append("literal repeat")
    return None if looped else warn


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


def _execute(r: ChordalRequest, *, tried: list[int]) -> tuple[list[Step], int]:
    """The committed steps and what they cost (module docstring, EXECUTE); *tried* counts the choices priced."""
    steps: list[Step] = []
    total: int = 0
    for k in range(len(r.strikes)):
        ranked = _ranked(r, k=k, steps=steps, lines=build_lines(r, steps))
        why: list[str] = []
        held, passed = 0, 0
        chosen: tuple[int, int, Step] | None = None
        batch: list[tuple[int, int, Step]] = []
        for rank, (own, step) in enumerate(ranked + [(0, None)]):
            if step is None or len(batch) >= BRANCH:
                chosen = next((c for c in sorted(batch, key=lambda t: (t[0], t[1]))
                               if _next_plays(r, steps + [c[2]])), None)
                batch = []
                if chosen is not None or step is None:
                    break
            if not _holds(r, k=k, step=step):
                continue
            held += 1
            tried[0] += 1
            warn = _price(r, build_lines(r, steps + [step]), since=r.strikes[max(k - 1, 0)].onset, why=why)
            if warn is not None:
                passed += 1
                batch.append((own + warn, rank, step))
        assert chosen is not None, (
            f"chordal body {r.witness}: strike {k + 1} of {len(r.strikes)} ({r.roles[k].kind}) has no choice -- "
            f"{len(ranked)} head sets > {held} the hands hold as struck > {passed} pass the hard price > 0 leave the "
            f"next strike a choice; refused {({w: why.count(w) for w in sorted(set(why))})}. A plausibility fact the "
            f"plan lacks (plan_execute.md S7.2): find it, never search past it")
        total += chosen[0]
        steps.append(chosen[2])
    return steps, total


def _next_plays(r: ChordalRequest, steps: list[Step]) -> bool:
    """Whether the strike after *steps* offers a choice the hands hold that passes the hard price: the one fact no
    strike-local reading gives, a literal repeat being the whole line's (E/1004 b13: both resolutions of its two
    dissonances completed a loop). Read on the committed lines, first passing choice ends it."""
    k: int = len(steps)
    if k == len(r.strikes):
        return True
    since: Fraction = r.strikes[k - 1].onset
    return any(_holds(r, k=k, step=step) and _price(r, build_lines(r, steps + [step]), since=since) is not None
               for _own, step in _ranked(r, k=k, steps=steps, lines=build_lines(r, steps)))


def plan_chordal(r: ChordalRequest) -> ChordalPlan:
    """The body's plan, executed (module docstring): the half bars that give way first, then the executor, once."""
    tried: list[int] = [0]
    held: list[int] = []
    yielded: list[int] = []
    for k in range(len(r.strikes)):
        while r.roles[k].kind != "held" and not head_sets(r, k=k, held_from=()):
            r = give_way(r, k, held=held, yielded=yielded)
    found, cost = _execute(r, tried=tried)
    lines = build_lines(r, found)
    sus = tuple(Suspension(onset=r.strikes[k].onset, part=r.parts[i], held=s.heads[i], resolution=m)
                for k, s in enumerate(found) for i, m in s.resolves)
    return ChordalPlan(witness=r.witness, strikes=r.strikes, lines={p: tuple(line) for p, line in lines.items()},
                       suspensions=sus, cost=cost, tried=tried[0], fallbacks=tuple(sorted(held)),
                       yielded=tuple(sorted(set(yielded))))
