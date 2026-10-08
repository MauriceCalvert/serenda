# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A drawn part's HOME held (his R16, 2026-10-05: "a part's median held within a measured tolerance of its home";
docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S27).

A part's body median is the census's own home measure, the TIME-WEIGHTED median of what it sounds
(`common.time_weighted`), and its tolerance is its drawn home WINDOW (`PartHome.window`, the centre +- the formation's
authored half-width: "a fourth each side", set from Bach's spread). Measured on the trio census, 113 of 117 drawn
parts already sit inside it. The weave refuses a body that leaves it (`weave_realise.realise_notes`, the honest
refuse: the driver draws the next subject), and the plan-fidelity P4 check reads the same function on the final notes
(`body_outliers`, the one entry both call).

**A WALKED body is judged outside its episodes** (his "b1", 2026-10-08; docs/Tier3_Design/toccata/toccata_implement.md
D1). Where a plan's episodes walk (`FormalPlan.episode_idiom`), the notes attacking inside a planned episode
(`weave_walk_frame.episode_window`, the walk's own span) are not counted: the walk's runs travel and rank their own
register, and the home is the register a part states its material in. Measured on the same subject and homes, march
against walk: the walk lifts the inner parts' whole-body medians by 3-7 semitones, and outside the episodes every part
sits within 4 of its centre. A marched body is judged whole, as before.
"""
from collections.abc import Sequence
from fractions import Fraction
from typing import Protocol

from common.domain import FormalPlan
from common.domain_part_homes import PartHomes
from common.time_weighted import weighted_quantile
from weave.weave_walk_frame import episode_window

_MEDIAN: float = 0.5
Span = tuple[Fraction, Fraction]


class _Sounding(Protocol):
    voice: int
    pitch: int
    onset: Fraction
    duration: Fraction


def body_outliers(*, notes: Sequence[_Sounding], plan: FormalPlan, homes: PartHomes, bar: Fraction
                  ) -> tuple[tuple[int, float, tuple[int, int]], ...]:
    """`home_outliers` over *plan*'s body (its `body_bars` of *bar*), a walked plan's episodes left out (module
    docstring): the R16 refusal and the P4 check both read it."""
    exempt: tuple[Span, ...] = (tuple(episode_window(ep, bar) for ep in plan.episodes) if plan.episode_idiom else ())
    return home_outliers(notes=notes, homes=homes, end=plan.body_bars * bar, exempt=exempt)


def home_outliers(*, notes: Sequence[_Sounding], homes: PartHomes, end: Fraction, exempt: tuple[Span, ...] = ()
                  ) -> tuple[tuple[int, float, tuple[int, int]], ...]:
    """(part, its time-weighted body median, its home window) for every drawn part whose median over the notes
    attacking before *end* (the body), and inside no *exempt* span [start, end), lies outside its window; empty when
    every drawn part is at home, or nothing is drawn."""
    out: list[tuple[int, float, tuple[int, int]]] = []
    for home in homes.homes:
        pairs: list[tuple[int, float]] = [(n.pitch, float(n.duration)) for n in notes
                                          if n.voice == home.part and n.onset < end
                                          and not any(lo <= n.onset < hi for lo, hi in exempt)]
        if not pairs:
            continue
        median: float = weighted_quantile(pairs, _MEDIAN)
        lo, hi = home.window
        if not lo <= median <= hi:
            out.append((home.part, median, home.window))
    return tuple(out)
