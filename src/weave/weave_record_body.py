# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The woven body's whole REALISATION RECORD (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S4), assembled once the rest
pass has breathed the surface (``weave_realise.realise_notes``): the search's rows, the demud's lifts and the rest
pass's clips as edits, one row per planned episode, and the body itself as the record's notes.
"""
from fractions import Fraction

from common.domain import FormalPlan
from common.domain_realisation import EditKind
from common.domain_realisation_entry import EpisodeRealisation, WovenRecord
from weave.weave_deployed import WovenBody
from weave.weave_note import Placed
from weave.weave_record import body_note, stage_edits


def episode_rows(plan: FormalPlan, surface: list[Placed], bar: Fraction) -> tuple[EpisodeRealisation, ...]:
    """One row per planned episode: its window [start, end) from the plan, the notes held over its start, and how many
    notes attack inside it."""
    rows: list[EpisodeRealisation] = []
    for index, ep in enumerate(plan.episodes):
        start: Fraction = (ep.start_bar - 1) * bar + ep.start_offset
        end: Fraction = (ep.start_bar - 1 + ep.bars) * bar
        held = tuple(body_note(p) for p in surface if p.onset < start < p.off)
        rows.append(EpisodeRealisation(index=index, start=start, end=end, key=ep.from_key, held=held,
                                       sounded=sum(1 for p in surface if start <= p.onset < end), deviations=()))
    return tuple(rows)


def woven_record(*, body: WovenBody, rested: list[Placed], plan: FormalPlan, bar: Fraction) -> WovenRecord:
    """The record of *body* once the rest pass left it *rested* (module docstring)."""
    return WovenRecord(entries=body.entries, stamps=body.stamps, episodes=episode_rows(plan, rested, bar),
                       edits=body.edits + stage_edits(body.surface, rested, EditKind.CLIP), spellings=body.spellings,
                       body=tuple(body_note(p) for p in rested), variations=body.variations)
