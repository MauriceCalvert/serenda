"""Which slots of an episode's chord-outlining CARRIER owe their root, read from the plan.

The episode carries its planned root-statement rule (`EpisodeSpec.root_pin`, operator ruling
2026-09-28: the register bass stands on the root of every home chord on a strong beat). The rule is
resolved per slot by the executor's ONE root-pin resolve (`realizer.spun_request.window_root_pin`,
L017) -- the same function the spun families read -- so which chord a pin binds, and on which beat,
has one home and is never re-derived here. This module only asks it for the carrier's slots.

A supporting voice owes nothing from here: the support cell is re-rooted on every slot and opens
each on its root by construction (`counterpoint.arpeggiate`), so only the carrier can miss it.
"""
from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from common.domain import HarmonicGrid, RootPinRule
from realizer.spun_request import window_root_pin
from theory.grid_harmony import slot_at
from theory.metre import bar_and_beat, bar_length


def carrier_root_owed(
    *, rule: RootPinRule | None, grid: HarmonicGrid, voice: int, metre: tuple[int, int],
) -> Callable[[Fraction], bool] | None:
    """A slot-start -> "owes its root" test for the carrier sounding in *voice*, or None when the
    plan pins no root on that voice (no rule, or the rule's voice is the other one)."""
    if rule is None or rule.voice != voice:
        return None

    def owed(slot_start: Fraction) -> bool:
        slot = slot_at(grid=grid, onset=slot_start)
        bar_start: Fraction = (bar_and_beat(onset=slot.start, metre=metre)[0] - 1) * bar_length(metre)
        return window_root_pin(
            rule=rule, slot=slot, second_voice=voice, win_start=slot.start, bar_start=bar_start,
            metre=metre) is not None

    return owed
