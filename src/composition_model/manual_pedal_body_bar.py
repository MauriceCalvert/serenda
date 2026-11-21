"""Realize an authored organ body event or its accompanied continuation."""

from fractions import Fraction

from common.domain import GestureCell, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_body_development import supported_body_run, supported_extent
from composition_model.manual_handoff import handoff_bar
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation
from composition_model.manual_pedal_accompaniment import accompanied_bar
from composition_model.manual_pedal_form import RunProfile
from composition_model.manual_prize_rules import prize_dominant_values


def plan_body_bar(
    *, grid: HarmonicGrid, parts: SectionParts, scoring: Scoring, index: int, onset: Fraction, slot: HarmonicSlot,
    following: HarmonicSlot | None, route: str, entries: tuple[BodyEntry, ...], cell: GestureCell,
    companion_cell: GestureCell, degree: int, leading: list[tuple[Fraction, Fraction, int]] | None,
    chordal: bool, profile: RunProfile, cursor: int,
) -> tuple[dict[int, Line], int]:
    count = supported_extent(entries=entries, index=index)
    if count:
        key_end = next((s.start for s in grid.slots
                        if s.start > onset and s.local_key != slot.local_key), None)
        if key_end is not None:
            count = min(count, int(key_end - onset))
    if count:
        voices = supported_body_run(
            grid=grid, onset=onset, bars=count, companions=entries[index].companions,
            parts=parts, scoring=scoring, lead_from=leading[-1][2] if leading else None,
            dominant_values=prize_dominant_values() if entries[index].operation is EntryOperation.DOMINANT_RUN else ())
        return voices, index + count
    material = companion_cell if index < len(entries) and entries[index].material == "countersubject" else cell
    arrival = handoff_bar(name=route, entries=entries, index=index, slot=slot, cell=material,
                          degree=degree, parts=parts, scoring=scoring, following=following)
    voices = arrival if arrival is not None else accompanied_bar(
        onset=onset, index=index, slot=slot, parts=parts, cell=cell, scoring=scoring,
        chordal=chordal, run_profile=profile)
    return voices, cursor
