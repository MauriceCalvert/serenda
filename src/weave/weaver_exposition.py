# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The staggered fugal exposition, gate-repaired step by step (design weaver_implementation_plan).

The exposition migrates the subject into a new voice each bar while the earlier-entered voices trail
the countersubjects (CS1, CS2, ...) at home level 0 -- the dovetail is the one-bar stagger, refined
by the rest-grammar breaths. Each step is a STATION with breath candidates, gate-repaired like every
other block (Step 3 applies to the exposition too): a raw stagger can seam-fault, and the design's
Example-A exposition breathes exactly here (bar 8: "v2 breathes then enters"), so the exposition is
NOT placed unconditionally -- the global gate-repair walks its breath candidates.

THE STEP SOUNDS IN ITS OWN ENTRY'S KEY. ``cx`` arrives already transported to ``entries[k].local_key``
by ``weaver_search`` through ``weave_station_key.station_at_key`` -- the ENTRY's key, not the grid
slot beneath it (the tonal-answer octave copy, 2026-09-22). That is why ``level`` is 0 here and means it: the transport is the station,
and the level would be a diatonic rotation of the home scale, which #0411 retired. A block is one
station, so the answer and the countersubjects trailing it all sound in the answer's key, which is
where Bach's exposition puts them.
"""
from fractions import Fraction

from common.domain import EntrySpec
from weave.weave_complex import FREE, WeaveComplex
from weave.weave_expo_seat import joint_applies, joint_seats
from weave.weave_line import WeaveLine
from weave.weaver_key import clashing_heads
from weave.weave_note import Placed
from weave.weave_free import fewest_collisions_first, free_support
from weave.weave_place import can_seat, realize_line, seat


def _exp_breaths(trailing: list[int], clashing: frozenset[int] = frozenset()):
    """The exposition-step breath candidates in fixed order: no breath, then a head-rest on each
    trailing countersubject (it enters after the subject -- the staggered dovetail), then all. Where a trailing
    countersubject's head clashes with the subject's (``weaver_key.clashing_heads``: line ``i`` trails in
    ``trailing[i - 1]``), its head-rest comes FIRST (toccata_implement.md S4p)."""
    rested: dict[int, tuple[int, int]] = {v: (1, 0) for i, v in enumerate(trailing, start=1) if i in clashing}
    if rested:
        yield rested
    yield {}
    for voice in trailing:
        yield {voice: (1, 0)}
    if len(trailing) > 1:
        yield {voice: (1, 0) for voice in trailing}


def _exp_step(cx: WeaveComplex, entries: list[EntrySpec], k: int, onset: Fraction,
              breaths: dict, last: dict[int, int]) -> list[Placed] | None:
    """Realise exposition step ``k``: the subject (line 0) enters in ``entries[k]``'s lead voice and
    the earlier-entered voices trail CS1, CS2, ... at home level 0, with ``breaths`` staggering the
    countersubjects. ``None`` if a line does not seat in its voice (an unviable consort draw). At a four-part
    weave's fourth step the first-entered voice has no line left: it is the FREE part, supported from its own
    ``last`` pitch (``weave_free``)."""
    out: list[Placed] = []
    pairs: list[tuple[WeaveLine, int]] = [(cx.lines[i], entries[k - i].lead_voice)
                                          for i in range(min(k + 1, len(cx.lines)))]
    if not all(can_seat(cx=cx, line=line, voice=voice, level=0) for line, voice in pairs):
        return None
    # A step whose parts all seat by home is seated as one choice (weave_expo_seat, toccata_implement.md S4j).
    joint: dict[int, int] = (joint_seats(cx=cx, lines=pairs, level=0, last=last)
                             if joint_applies(cx=cx, voices=[v for _l, v in pairs]) else {})
    for line, voice in pairs:
        where: int = joint[voice] if joint else seat(cx=cx, line=line, voice=voice, level=0, prev=last.get(voice))
        head, tail = breaths.get(voice, (0, 0))
        out += realize_line(line=line, key=cx.key, seat_octave=where, level=0, voice=voice, pace=cx.pace_for(voice, line.name),
                            onset=onset, role=line.name, prov=f"exp.b{entries[k].bar}/v{voice}",
                            drop_head=head, drop_tail=tail)
    for i in range(len(cx.lines), k + 1):
        voice = entries[k - i].lead_voice
        out += free_support(cx=cx, block=out, voice=voice, onset=onset, span=cx.lines[0].total,
                            prev=last.get(voice), prov=f"exp.b{entries[k].bar}/v{voice}")
    return out


def exposition_candidates(*, cx: WeaveComplex, entries: list[EntrySpec], k: int, onset: Fraction,
                          used: frozenset, last: dict[int, int]):
    """The candidates for the ``k``-th staggered exposition step (the subject migrating into a new
    voice, the earlier voices trailing the countersubjects) -- the breath variants that dovetail the
    countersubjects, gate-repaired like every other block. Empty if no line seats (an unviable
    consort draw the caller refuses)."""
    trailing: list[int] = [entries[k - i].lead_voice for i in range(1, min(k + 1, len(cx.lines)))]
    stepped = [(breaths, _exp_step(cx, entries, k, onset, breaths, last))
               for breaths in _exp_breaths(trailing, clashing_heads(cx.lines))]
    # The step's SEAT, part by part (line i in the part the subject entered k-i steps ago, FREE elsewhere): carried in
    # the coordinate so a later statement's novelty reads the exposition's seats too (toccata_implement.md S4dd).
    order: list[int] = [FREE] * len(cx.parts.order)
    for i in range(min(k + 1, len(cx.lines))):
        order[entries[k - i].lead_voice] = i
    for breaths, block in fewest_collisions_first(cx, [s for s in stepped if s[1] is not None]):   # W-9
        yield block, ("exp", k, tuple(sorted(breaths.items())), tuple(order))
