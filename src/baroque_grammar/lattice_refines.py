"""The REFINES lattice kind for tonal_plan (doc SS2.2).

A tonal_plan value is a template identified by ``id`` carrying the set of
templates it ``refines`` (its ancestors in the refines poset, reflexively
including itself). The meet of two comparable templates is the FINER one; two
INCOMPARABLE templates are a hard error (no join is authored -- the operator must
pick one lineage). Order: a template that refines another is more-restrictive.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class TonalPlanRef:
    """A tonal-journey template id plus the ids it refines (reflexive)."""

    id: str
    refines: frozenset[str]


def meet(*, a: TonalPlanRef, b: TonalPlanRef) -> TonalPlanRef:
    """The finer of two comparable templates; incomparable templates are fatal."""
    if b.id in a.refines:
        return a
    if a.id in b.refines:
        return b
    assert False, (
        f"tonal_plan templates {a.id!r} and {b.id!r} are INCOMPARABLE -- no meet "
        f"exists; author one to refine the other or pick a single lineage"
    )


def is_empty(*, value: TonalPlanRef) -> bool:
    """A comparable meet always yields a template; incomparable already asserted."""
    return False
