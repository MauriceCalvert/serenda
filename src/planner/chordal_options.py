"""The plain HEADS a part is offered at a strike of an Adagio's chordal body (docs/Tier3_Design/toccata.md S6h.3,
S6i.3; the rules in `planner.chordal_heads`). Split out of `planner.chordal_heads` at the M008 gate when its readings
were memoised on the request (plan_execute.md S7.2).
"""
from __future__ import annotations

from planner.chordal_clear import resolves_over_bass
from planner.chordal_figure import loops_alone, resolvable, unresolved
from planner.chordal_heads import NEAR, TOP, ChordalRequest

_PITCH_CLASSES: int = 12
_RESOLVE_REACH: int = 4                         # ... or within a third of the dissonance it resolves (`options`)


def options(r: ChordalRequest, *, k: int, i: int, toward: int | None = None) -> list[int]:
    """Part *i*'s plain heads at strike *k*: the chord tones near its home, and those within a third of *toward* (the
    part's last note where it must RESOLVE: the resolution is law, the home a preference -- toccata_implement.md S4f.2,
    C/1000's falling top ended on B3 and its resolution B-flat3 lay under the window); the top's whose line stays in
    range and is no literal loop on its own (`loops_alone`), an inner part's inside its range. Memoised on the
    request (the executor, the landing fact and the arioso's costs ask again)."""
    key: tuple[int, int, int | None] = (k, i, toward)
    if key not in r.opts:
        r.opts[key] = tuple(_options(r, k=k, i=i, toward=toward))
    return list(r.opts[key])


def _options(r: ChordalRequest, *, k: int, i: int, toward: int | None) -> list[int]:
    """`options`, built."""
    home: float = r.home(k=k, i=i)
    near: set[int] = set(range(int(home) - NEAR, int(home) + NEAR + 1))
    if toward is not None:
        lo, hi = r.top_range if i == TOP else r.inner_ranges[i - 1]
        near |= {p for p in range(toward - _RESOLVE_REACH, toward + _RESOLVE_REACH + 1) if lo <= p <= hi}
    heads = sorted(p for p in near if p % _PITCH_CLASSES in r.slots[k].chord_pcs)  # lawcheck: L028 pc
    if i != TOP:
        return heads
    lo, hi = r.top_range
    lines = [(h, r.top_line(k=k, head=h)[0]) for h in heads]
    # The body's LAST strike has no strike after it to hold the next head to a resolution (`chordal_suspend._resolves`);
    # the approach's runner draws its own first head inside a Bach-mined window and need not take the step, so the top's
    # line ends there on a consonance (toccata_implement.md S4x: Dm/1000 b23, E6 held over F and left by a tritone).
    after = None if k == len(r.strikes) - 1 else r.after(k)
    return [h for h, ns in lines if all(lo <= p <= hi for _o, _d, p in ns)
            and not unresolved(notes=ns, head=h, slot=r.slots[k])
            and resolvable(last=ns[-1][2], slot=r.slots[k], after=after) and resolves_over_bass(r, k=k, notes=ns)
            and not loops_alone(ns, r.metre)]
