"""Cross-span seam continuity (recipe_driven_realizer.md S7.4.3).

`SpanCarry` carries a VM span's CLOSING notes (by role) to the next VM span, so the next span's
OPENING can be vetoed against them via the shared parallel authority (find_pair_parallels, L017) --
a parallel spanning a span boundary is caught at construction, not repaired (D008). Phase 1 renders
a single VM span (the gather) whose neighbours are legacy (the spin body) / the cadence engine, so
the carry is empty there and the whole-body piece_checker pass is the backstop; the interface is
threaded now so multi-VM-span genres (Phase 3) inherit the seam veto.
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.piece_checker_parallels import find_pair_parallels
from common.constants import PARALLEL_SEAM_TAIL_NOTES
from common.domain import Note

# How many boundary notes each side to test across the seam. Hoisted to common.constants
# (L017: ONE seam authority) once the legacy spun families grew their own seam carry --
# two seam vetoes measuring the boundary differently would be two authorities.
_SEAM_TAIL: int = PARALLEL_SEAM_TAIL_NOTES


@dataclass(frozen=True)
class SpanCarry:
    runner: tuple[Note, ...]        # the prior VM span's closing runner notes (by ROLE)
    holder: tuple[Note, ...]        # the prior VM span's closing holder notes


def empty_carry() -> SpanCarry:
    """The seam carry before the first VM span (or after a legacy span) -- no prior notes."""
    return SpanCarry(runner=(), holder=())


def next_carry(*, notes: list[Note], runner_voice: int, holder_voice: int) -> SpanCarry:
    """This span's closing notes by role, for the next VM span's seam veto."""
    runner = tuple(n for n in notes if n.voice == runner_voice)[-_SEAM_TAIL:]
    holder = tuple(n for n in notes if n.voice == holder_voice)[-_SEAM_TAIL:]
    return SpanCarry(runner=runner, holder=holder)


def seam_faults(
    *, notes: list[Note], carry: SpanCarry, runner_voice: int, holder_voice: int,
) -> list:
    """This span's opening vs the prior span's close, via find_pair_parallels. Empty carry -> []."""
    if not carry.runner and not carry.holder:
        return []
    open_runner = [n for n in notes if n.voice == runner_voice][:_SEAM_TAIL]
    open_holder = [n for n in notes if n.voice == holder_voice][:_SEAM_TAIL]
    return find_pair_parallels(
        list(carry.runner) + open_runner, list(carry.holder) + open_holder,
        runner_voice, holder_voice,
    )
