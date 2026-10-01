"""figure_memory_report_marks -- the dark reporter's PLAN columns beside the runner's (docs/Tier3_Design/
figure_memory.md S7.2, S7.4 item 10, S5, S4.3; A.0 R20, R27), read off the plan and its door:

  handover  the hand-over approach column (R20, A-M13): on every spun_dialogue span whose last bar is a hand-over bar
            (`PeerBarGrammar.handover_bars`, where its peer's final onset aims at today's target, `register_targets`
            of the entry bar: `realizer.spun_dialogue.peer_window`), that target against the PLANNED first runner note
            of the entry bar (the door's), and those more than an octave apart. The arch stamps no hand-over bar and
            the leaping bass has no approach key, so only the device-schedule preludes and 006 count any (S4.2).
  echo      each hand-off (an owner turn whose owner is not the previous turn's) and those marked `echo` (R27: cell
            identity, stamped by `planner.echo_stamp`; reported, never forced).
  line      L's provenance per piece (S4.3, S7.5): principal windows by solver, departures, the members they cure,
            and residuals by the protection that blocked their cure.
"""
from __future__ import annotations

from collections import Counter

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.constants_texture import HANDOFF_MARK_ECHO
from figure_memory_report_plan import PlanContext
from register.span_frame import texture_of


def handover(ctx: PlanContext) -> dict[str, object]:
    """Every hand-over approach's (entry bar, target, planned first runner note), and those over an octave apart."""
    rows: list[tuple[int, int, int]] = []
    for fg in ctx.spans:
        last = fg.start_bar + fg.bars - 1
        if fg.figure_family != FIGURE_FAMILY_DIALOGUE or fg.peer_grammar is None or (
                last not in fg.peer_grammar.handover_bars):
            continue
        entry = ctx.span_at(last + 1)
        assert entry is not None and fg.gait_variant is not None and last < len(fg.gait_variant.register_targets), (
            f"hand-over bar {last} has no planned entry span or target: span_frame.handover_bars marks only a bar "
            f"whose successor spun span exists")
        first = ctx.door[texture_of(spec=entry).runner][(last + 1, 0)].notes[0][2]
        rows.append((last + 1, fg.gait_variant.register_targets[last], first))
    far = [r for r in rows if abs(r[1] - r[2]) > PIECE_OCTAVE_SEMITONES]
    return {"approaches": len(rows), "over_octave": len(far),
            "sites": [f"entry bar {b}: target {t}, planned first runner note {f}" for b, t, f in far]}


def echo(ctx: PlanContext) -> dict[str, object]:
    """The plan's hand-offs and the ones it marks `echo`."""
    owners = ctx.plan.owner_schedule
    assert owners is not None, "a spun-path plan carries its owner schedule (prelude_voices.md S4.4)"
    handoffs = [t for p, t in zip(owners.turns, owners.turns[1:]) if t.owner != p.owner]
    marked = [t.start for t in handoffs if HANDOFF_MARK_ECHO in t.mark]
    return {"handoffs": len(handoffs), "echo": len(marked), "echo_bars": marked}


def line(ctx: PlanContext) -> dict[str, object]:
    """L's departures, cures and residuals over the door's principal windows."""
    plans = [w.line for held in ctx.door.values() for w in held.values() if w.line is not None]
    blocked = Counter(r.blocked_by for p in plans for r in p.residuals)
    return {"windows": dict(sorted(Counter(p.solver for p in plans).items())),
            "departures": sum(len(p.departures) for p in plans),
            "cures": sum(len(d.cures) for p in plans for d in p.departures),
            "residuals": sum(blocked.values()), "blocked_by": dict(sorted(blocked.items()))}
