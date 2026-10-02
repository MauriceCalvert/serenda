"""Which slots of an episode's chord-outlining CARRIER owe their root, read from the plan.

The episode carries its planned root-statement rule (`EpisodeSpec.root_pin`, operator ruling
2026-09-28: the foundation stands on the root of every home chord on a strong beat). The rule is
resolved per slot by the executor's ONE root-pin resolve (`realizer.spun_request.window_root_pin`,
L017) -- the same function the spun families read -- so which chord a pin binds, and on which beat,
has one home and is never re-derived here. This module only asks it for the carrier's slots.

A supporting voice owes nothing from here: the support cell is re-rooted on every slot and opens
each on its root by construction (`counterpoint.arpeggiate`), so only the carrier can miss it.

The pin binds only the slot's OPENING (operator ruling 2026-10-02): a carrier line that meets a
pinned slot after its start -- a one-beat rep entering on beat 2 -- owes nothing there, and its
joint is anchored like any unpinned one (`arpeggio_anchor.slot_shift`).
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
    """An "owes its root" test for the carrier sounding in *voice*, asked with the onset at which the
    carrier's line MEETS a slot, or None when the plan pins no root on that voice (no rule, or the
    rule's voice is the other one). A line meeting a slot after its start owes nothing there."""
    if rule is None or rule.voice != voice:
        return None

    def owed(entry: Fraction) -> bool:
        slot = slot_at(grid=grid, onset=entry)
        if entry != slot.start:
            return False
        bar_start: Fraction = (bar_and_beat(onset=slot.start, metre=metre)[0] - 1) * bar_length(metre)
        return window_root_pin(
            rule=rule, slot=slot, second_voice=voice, win_start=slot.start, bar_start=bar_start,
            metre=metre) is not None

    return owed
