"""The trio's HAND-OFF MARK draw and the `entry` mark's rest (T1d.2e, output/nvoice_parts/t2/design_t1d2e.md; nvoice_parts.md
S4.3, S4.7; ruling (B) 2026-10-02: draw from Bach's own trio shares, otherwise seamless).

The formation states the shares (`Formation.handoff_marks`, the parts census's). On the WOVEN rotation Form only
`entry` is DRAWN, because only it changes what sounds and can be realised (T1 design F11, the critique's fold):
- `echo` is structural there -- a rotation turn opens with the incoming part stating the subject the outgoing part's
  turn opened with -- so it is REPORTED by the census ruler (`tools/research/nvoice_parts_ours.py`), never stamped at 15% of an
  almost-always fact;
- `yield` cannot be realised at an entry turn (the outgoing part carries a countersubject through the incoming's
  first bar; thinning it is #0107's refused move). KB3.3's held yield is the spun keyboard's, not the weave's.
One uniform draw per hand-off -- every turn whose owner is not the previous turn's -- on its own stream
(`SEED_HANDOFF_MARK_SALT`), so the draw is deterministic per seed (A005) and perturbs no other stream. A turn of the
previous turn's owner hands nothing over (the four-part showcase seats one part's episode turn then its entry turn;
the trio rotation never does) and consumes no draw, so every hand-off draws what it drew before. A drawn `entry` stamps the mark on the turn and
plans a `PresenceRest`: the incoming owner silent for the beat before the turn's first bar. A formation with no
`entry` share draws nothing, and nothing is traced: every other schedule is unchanged.
"""
import random
from dataclasses import replace
from fractions import Fraction

from common.constants_form import SEED_HANDOFF_MARK_SALT
from common.constants_texture import HANDOFF_MARK_ENTRY
from common.domain_formation import Formation
from common.domain_owner_schedule import OwnerSchedule
from common.domain_presence import PRESENCE_CAUSE_ENTRY, PresenceRest
from theory.metre import bar_length, beat_length
from tracer import Tracer


def draw_entry_rests(*, schedule: OwnerSchedule, formation: Formation, seed: int, metre: tuple[int, int],
                     tracer: Tracer) -> tuple[OwnerSchedule, tuple[PresenceRest, ...]]:
    """*schedule* with each drawn `entry` mark stamped, and the rests they plan (module docstring)."""
    share: float = dict(formation.handoff_marks).get(HANDOFF_MARK_ENTRY, 0.0)
    if share == 0.0:
        return schedule, ()
    rng = random.Random(seed + SEED_HANDOFF_MARK_SALT)
    bar, beat = bar_length(metre=metre), beat_length(metre=metre)
    turns = list(schedule.turns)
    rests: list[PresenceRest] = []
    for i in range(1, len(turns)):
        if turns[i].owner == turns[i - 1].owner or rng.random() >= share:
            continue
        turn = turns[i]
        turns[i] = replace(turn, mark=turn.mark | {HANDOFF_MARK_ENTRY})
        start: Fraction = (turn.start - 1) * bar
        rests.append(PresenceRest(part=turn.owner, start=start - beat, end=start, cause=PRESENCE_CAUSE_ENTRY))
        tracer.trace_decision(f"L2 Mark bar {turn.start}: entry -- part {turn.owner} rests the beat before its turn "
                              f"(Bach's trio share {share})")
    return replace(schedule, turns=tuple(turns)), tuple(rests)
