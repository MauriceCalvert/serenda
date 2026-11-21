"""Schedule two genuine harmonic slots in a compressed organ reply."""

from dataclasses import replace
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from common.domain_chordal import ChordalStrike
from composition_model.manual_entry_operation import EntryOperation
from composition_model.manual_handoff_rules import OpeningArrival
from composition_model.manual_pedal_opening import chord_stack
from theory.grid_harmony import slot_at
from tracer import Tracer


def reply_grid(*, grid: HarmonicGrid, first_bar: int, handoff: OpeningArrival, tracer: Tracer) -> HarmonicGrid:
    starts = {Fraction(first_bar - 1 + i) for i, event in enumerate(handoff.body)
              if event.operation is EntryOperation.COMPRESSED_REPLY}
    if not starts:
        return grid
    slots: list[HarmonicSlot] = []
    for slot in grid.slots:
        if slot.start not in starts:
            slots.append(slot)
            continue
        following = next(candidate for candidate in grid.slots
                         if candidate.start >= slot.end and candidate.root_pc != slot.root_pc)
        seam = (slot.start + slot.end) / 2
        slots.extend((replace(slot, end=seam), replace(following, start=seam, end=slot.end)))
        tracer.trace_decision(f"L2h Compressed organ reply: {slot.numeral} at {slot.start}, {following.numeral} at {seam}")
    return HarmonicGrid(slots=tuple(slots))


def manual_bar_slots(*, grid: HarmonicGrid, onset: Fraction) -> tuple[HarmonicSlot, HarmonicSlot | None]:
    slot = slot_at(grid=grid, onset=onset)
    end = onset + 1
    return slot, slot_at(grid=grid, onset=slot.end) if slot.end < end else None


def manual_strike(slot: HarmonicSlot) -> ChordalStrike:
    return ChordalStrike(onset=slot.start, duration=slot.end - slot.start,
                         bass=chord_stack(slot, 2)[0], opens_slot=True)
