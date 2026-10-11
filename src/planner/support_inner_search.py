"""The EXECUTOR of a struck support's inner parts (docs/Tier3_Design/plan_execute.md S4.1, S7.2; toccata.md S6e.4,
S6f): no search. The plan (`planner.support_inner_plan`) names each strike's plausible head sets first -- the hands
hold them with the runner's reserve, and the walk from each arrives at a plausible set after it. Then, strike by
strike, the plausible sets are ranked by their own cost (`head_cost`) and S6e's preferences (least motion for the
holding parts, the walking part's wanted distance, the homes; `planner.support_inner_rank`), the sets the walking part
reaches by STEPS before those it reaches only with its one consonant SKIP (toccata_implement.md S4h), and each is
priced in full (plus the walk's cost and every checker warning the lines carry, `realizer.support_cost`); the cheapest
that passes the hard checks -- a walk with a lawful path, a moment the hands can hold WITH the runner's lowest note
above the alto (S6f.1), no ERROR kind -- and whose walk can go on without restating itself
(`support_inner_plan.continues`) is COMMITTED. A span after another (T2's approach, toccata.md S6h.3) ranks its first
heads against the parts' last pitches before it (`InnerRequest.before`) and prices its lines after the notes sounded
there (`with_context`), so the seam is a cost like any strike. A strike with no such set ASSERTS: a plausibility fact
the plan lacks.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_support import InnerLine
from planner.support_inner import ABOVE_ALL, InnerRequest, head_cost, walk
from planner.support_inner_plan import continues, plausible
from planner.support_inner_rank import ranked
from planner.support_reserve import reserve
from realizer.support_cost import support_cost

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
                             below=s.bass, above=h[i - 1] if i else ABOVE_ALL, before=before, skip=skip)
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


def with_context(r: InnerRequest, lines: dict[int, Line]) -> dict[int, Line]:
    """*lines* after the notes sounded before the span (the seam's, priced and never emitted)."""
    return {p: list(r.context.get(p, ())) + line for p, line in lines.items()}


def plan_inner(r: InnerRequest) -> tuple[InnerLine, ...]:
    """The inner parts, top first, executed (module docstring)."""
    heads: list[tuple[int, ...]] = []
    plan = plausible(r)
    for k in range(len(r.strikes)):
        tiers = tuple([h for h in tier if h in plan[k]]
                      for tier in ranked(r, k=k, prev=heads[-1] if heads else None, skip=True))
        tally: dict[str, int] = {"walkable sets": sum(len(t) for t in tiers), "no step path": 0}
        why: list[str] = []
        best: tuple[int, int, tuple[int, ...]] | None = None
        for tier in tiers:                      # the steps' tier before the skip's (S4h)
            for rank, h in enumerate(tier):
                built = lines_of(r, heads + [h], True)
                if built is None:
                    tally["no step path"] += 1
                    continue
                walked = tuple(m for o, _d, m in built[0][r.parts[-1]] if k and r.strikes[k - 1].onset <= o < r.strikes[k].onset)
                if not continues(r, k=k, h=h, before=walked, plan=plan):
                    tally["walks on"] = tally.get("walks on", 0) + 1
                    continue
                warn = support_cost(with_context(r, built[0]), body=r.body, metre=r.metre,
                                    since=r.strikes[max(k - 1, 0)].onset, held_with=reserve(r, heads + [h]), why=why)
                if warn is None:
                    continue
                cost = (head_cost(r, k=k, h=h, prev=heads[-1] if heads else None) + built[1] + warn, rank, h)
                best = cost if best is None or cost[:2] < best[:2] else best
            if best is not None:
                break
        assert best is not None, (
            f"support {r.witness}: inner parts {r.parts} around homes {r.homes} have no set at strike {k + 1} of "
            f"{len(r.strikes)} over basses {[x.bass for x in r.strikes[max(k - 1, 0):k + 1]]}: {tally}; refused "
            f"{({w: why.count(w) for w in sorted(set(why))})}. A plausibility fact the plan lacks (plan_execute.md "
            f"S7.2): find it, never search past it")
        heads.append(best[2])
    lines = lines_of(r, heads, True)[0]
    return tuple(InnerLine(part=p, notes=tuple(lines[p])) for p in r.parts)
