"""What the HANDS reserve for the runner while a support's inner parts are planned (docs/Tier3_Design/toccata.md S6f.1,
S6h.3; toccata_implement.md S4n, S4n.1): the runner is planned after the inner parts (`realizer.support_beats_search`),
so the inner parts' search holds a stand-in for it at every strike. Split out of `planner.support_inner_search` at the
M008 gate.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_sweep import CHORD_TONE_INTERVALS as _TRIAD
from planner.support_inner import InnerRequest

_PITCH_CLASSES: int = 12
_DISTINCT_HEADS: int = 3        # a runner head differs from the two before it (`realizer.support_beats.candidates`)
_TONE_SEARCH: int = 24          # two octaves above the runner's floor hold every triad tone three heads can need

Line = list[tuple[Fraction, Fraction, int]]


def reserve(r: InnerRequest, heads: list[tuple[int, ...]]) -> Line:
    """What the hands must hold with the support at each strike, for the runner above it: ONE note, the runner sounding
    one at a time (toccata_implement.md S4n), at the highest of its floor (the alto + `runner_gap`, S6f.1), its ROOM
    where the request names it (the row's median gap, toccata.md S6h.3) and the triad tone its HEADS need (S4n.1:
    `_heads_reach`) -- so its hand spans from what it holds to the top of a run (everything below lies inside that
    span) and counts the runner once, never twice."""
    if not (r.runner_gap or r.runner_room or r.runner_heads):
        return []
    return [(s.onset, s.duration,
             max(max(hh) + r.runner_gap, max(hh) + r.runner_room, _heads_reach(r, k=k, alto=max(hh))))
            for k, (s, hh) in enumerate(zip(r.strikes, heads))]


def _heads_reach(r: InnerRequest, *, k: int, alto: int) -> int:
    """The triad tone the runner's heads over strike *k* must reach: each head differs from the head before it and the
    one before that (`realizer.support_beats`), so a strike of h heads needs min(h, 3) triad tones of its chord at or
    above the runner's floor -- the highest of them (S4n.1: Gm/1005's approach left two, G4 and B-flat4, for four)."""
    floor: int = alto + r.runner_gap
    need: int = min(r.runner_heads[k], _DISTINCT_HEADS) if r.runner_heads else 0
    if not need:
        return floor
    slot = r.slots[k]
    tones: list[int] = [p for p in range(floor, floor + _TONE_SEARCH)
                        if p % _PITCH_CLASSES in slot.chord_pcs  # lawcheck: L028 pc
                        and (p - slot.root_pc) % _PITCH_CLASSES in _TRIAD]  # lawcheck: L028 interval above the root
    assert len(tones) >= need, (
        f"support {r.witness}: strike {k}'s chord {sorted(slot.chord_pcs)} has fewer than {need} triad tones")
    return tones[need - 1]
