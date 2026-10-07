# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A minor D slot's leading tone, and the slots a surface leaves without it (his R23, 2026-10-05: "MUST RAISE IT";
docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S23).

A MINOR D SLOT is a grid slot whose chord's leading tone (``grid_harmony_spelling.leading_tone_pc``) is a RAISED
natural of its key (the natural one semitone below it is in ``raised_natural_pcs``) and whose target is minor: ``V``
in a minor key, or a secondary dominant of a minor degree (``V/vi``, ``V/v``, ``V/iii`` -- the planner writes a
minor target lower-case, ``harmonic_planner_seam_grade``). ``V/V`` in a major key is not one: R23 rules the
dominant of a minor key.

A slot DROPS its leading tone when the notes attacking inside it attack the natural pc and never the raised one -- the
case OD-3's one-mode-per-slot suppression produces when one line falls from the 7th by step (L007's natural in
descent). The weave's window gate refuses a block that adds such a slot (``weaver_search``); the plan-fidelity H2
check reports any left on the final notes as LEADING_TONE_DROPPED (``weave_fidelity_spelling``). One definition for
both (L017).
"""
from collections.abc import Sequence
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot, Note
from theory.grid_harmony import leading_tone_pc

_PCS: int = 12
# A dropped leading tone's fault key: (kind, the slot's start), the window gate's (kind, ...) convention.
DROPPED_KIND: str = "leading_tone_dropped"


def minor_dominant_natural(slot: HarmonicSlot) -> int | None:
    """The NATURAL pitch class whose raise is *slot*'s leading tone when *slot* is a minor D slot (module docstring),
    else None."""
    leading: int | None = leading_tone_pc(slot=slot)
    if leading is None:
        return None
    natural: int = (leading - 1) % _PCS  # lawcheck: L028 pitch-class wrap
    if natural not in slot.raised_natural_pcs:
        return None
    target: str = slot.numeral.split("/")[-1] if "/" in slot.numeral else ""
    minor: bool = target[:1].islower() if target else slot.local_key.endswith("m")
    return natural if minor else None


def dropped(slot: HarmonicSlot, attacks: Sequence[Note]) -> bool:
    """Does *slot*, a minor D slot, attack its leading tone's natural and never the leading tone itself? False for
    any other slot."""
    natural: int | None = minor_dominant_natural(slot)
    if natural is None:
        return False
    heard: set[int] = {n.pitch % _PCS for n in attacks}  # lawcheck: L028 midi -> pitch class
    return natural in heard and (natural + 1) % _PCS not in heard  # lawcheck: L028 pitch-class wrap


def dropped_slots(*, notes: Sequence[Note], grid: HarmonicGrid | None) -> frozenset[tuple[str, Fraction]]:
    """The minor D slots *notes* attack in that drop their leading tone, keyed ``(DROPPED_KIND, slot start)``; empty
    with no grid (the grid-free frame path)."""
    if grid is None or not notes:
        return frozenset()
    first, last = min(n.onset for n in notes), max(n.onset for n in notes)
    found: set[tuple[str, Fraction]] = set()
    for slot in grid.slots:
        if slot.end <= first or slot.start > last:
            continue
        if dropped(slot, [n for n in notes if slot.start <= n.onset < slot.end]):
            found.add((DROPPED_KIND, slot.start))
    return frozenset(found)
