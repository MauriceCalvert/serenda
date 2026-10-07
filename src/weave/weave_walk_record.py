# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The REALISATION RECORD of a body whose episodes WALK (``weave_walk_fill``; docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md
S4): the march notes the walk replaced (by part and onset) leave the record with their edits and their spelling rows, and the walked
episodes enter it -- each episode's notes as DRAWN one spelling row (the survival check re-spells them with the
engine's own call), its notes owned by the episode (``EpisodeOwner``), the body the walked surface, every episode row
read off it.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import FormalPlan, Note
from common.domain_realisation_entry import BlockSpelling, WovenRecord
from weave.weave_record import body_note
from weave.weave_record_body import episode_rows
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed
from weave.weave_walk_fill import WalkFill, Window, walk_episodes


def walked_record(record: WovenRecord, fill: WalkFill, plan: FormalPlan, bar: Fraction) -> WovenRecord:
    """*record* (the rested body's) with the walked episodes in place of the march (module docstring)."""
    kept: list[BlockSpelling] = []
    for block in record.spellings:
        pre = tuple(b for b in block.pre if (b.voice, b.onset) not in fill.replaced)
        if pre:
            kept.append(replace(block, pre=pre))
    walked = tuple(BlockSpelling(start=lo, end=hi, pre=tuple(body_note(p) for p in drawn))
                   for (lo, hi), drawn in zip(fill.windows, fill.drawn))
    surface = list(fill.surface)
    return replace(record, episodes=episode_rows(plan, surface, bar),
                   edits=tuple(e for e in record.edits if (e.voice, e.onset) not in fill.replaced),
                   spellings=tuple(kept) + walked,
                   body=tuple(body_note(p) for p in surface))


def walked_body(*, cx: WeaveComplex, plan: FormalPlan, surface: list[Placed], record: WovenRecord,
                spans: tuple[Window, ...], close: tuple[Note, ...] = ()) -> tuple[list[Placed], WovenRecord] | None:
    """The rested *surface* with every planned episode walked (``weave_walk_fill``) and its *record* to match, or None
    where an episode is PLAN-EMPTY (the weave refuses the subject); *close* the final cadence, the last aim."""
    fill: WalkFill | None = walk_episodes(cx=cx, plan=plan, surface=surface, spans=spans, close=close)
    if fill is None:
        return None
    return list(fill.surface), walked_record(record, fill, plan, Fraction(cx.metre[0], cx.metre[1]))
