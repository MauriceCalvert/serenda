# Degree convention: 1-based. Duration convention: whole-note units.

"""THE ACCOMPANY STAGE (docs/Tier3_Design/trio_continuo.md S3): every part a formation names outside its `eligible`
set (`PartSpec.accompany`) composed ONCE, after the thematic core's body is rendered and before the breaths and the
checker, by the producer its `accompany` value names (`accompany_producers`: the support, then the walking bass
checked against it).

It reads the finished thematic piece as FIXED layers, which the planner authority permits
(planner_authority_rejected.md S8 refuses only a renderer reading predecessor notes to SEAT itself; a free line
composed against fixed lines is the accompanied canon's own free bass). The core writes nothing into an accompanied
part inside the body -- refused here by name -- and the shared close stamps every part past it. On a formation that
names no accompanied part (every formation but trio_continuo's) it returns nothing and reads nothing.
"""
from collections.abc import Callable
from fractions import Fraction

from common.constants_formation import ACCOMPANY_SUPPORT, ACCOMPANY_WALK
from common.domain import Note
from common.domain_form import FormalPlan
from common.domain_part_homes import PartHomes
from common.domain_scoring import Scoring
from common.imitative_parts import lead_cycle
from tracer import Tracer
from weave.weave_note import Placed, to_notes

from accompany.accompany_frame import key_areas, placed
from accompany.accompany_producers import Context, support, walk

# The producers, in the order they compose: the support first, then the walk checked at every 8th against it
# (accompany_producers ORDER).
_PRODUCERS: dict[str, Callable[[Context, int], list[Placed]]] = {ACCOMPANY_SUPPORT: support, ACCOMPANY_WALK: walk}


def _entered(*, notes: list[Note], thematic: tuple[int, ...], bar_length: Fraction) -> Fraction:
    """The first bar line at or after which every thematic part has sounded: where the continuo enters."""
    firsts: list[Fraction] = [min(n.onset for n in notes if n.voice == part) for part in thematic]
    last: Fraction = max(firsts)
    return -(-last // bar_length) * bar_length


def accompany_parts(*, notes: list[Note], plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
                    homes: PartHomes, tracer: Tracer) -> list[Note]:
    """The accompanied parts' body notes (module docstring); [] on a formation with none. *homes* are the parts'
    drawn homes (`draw_part_homes`, the ones the close seats on): the walking bass anchors on its own."""
    formation = scoring.formation
    assert formation is not None, "the accompany stage reads the parts from the scoring's formation; it has none"
    kinds: dict[int, str] = {i: p.accompany for i, p in enumerate(formation.parts) if p.accompany is not None}
    if not kinds:
        return []
    body_end: Fraction = plan.body_bars * plan.bar_length
    intruders: list[Note] = [n for n in notes if n.voice in kinds and n.onset < body_end]
    assert not intruders, (
        f"the thematic core wrote {len(intruders)} note(s) into accompanied part(s) {sorted({n.voice for n in intruders})} "
        f"inside the body (first at {intruders[0].onset if intruders else None}); only the accompany stage composes "
        f"them -- the core plans the formation's `eligible` parts alone (trio_continuo.md S3)")
    thematic: tuple[int, ...] = lead_cycle(formation)
    ctx = Context(notes=notes, leads=placed([n for n in notes if n.voice in thematic]), produced={},
                  areas=key_areas(grid=plan.harmonic_grid, end=body_end,
                                  start=_entered(notes=notes, thematic=thematic, bar_length=plan.bar_length)),
                  grid=plan.harmonic_grid, metre=metre, body_end=body_end, compass=scoring.voice_compass(),
                  homes=homes, kinds=kinds)
    order: list[int] = sorted(kinds, key=lambda part: (list(_PRODUCERS).index(kinds[part]), part))
    for part in order:
        ctx.produced[part] = _PRODUCERS[kinds[part]](ctx, part)
        tracer.trace_decision(f"L3 Accompany: part {part} ({kinds[part]}) {len(ctx.produced[part])} notes over "
                              f"{len(ctx.areas)} key area(s) from {ctx.areas[0].start}")
    return to_notes([p for part in order for p in ctx.produced[part]], ctx.areas[0].key)
