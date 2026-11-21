"""Seat certified organ statements within manual and pedal compasses."""

from dataclasses import replace
from itertools import product
from random import Random

from common.domain import GeneratedSubjectPair, Note, Scoring
from common.section_parts import SectionParts
from counterpoint.certify import triple_alterations, triple_lines
from counterpoint.statement_seat import statement_seat_is_clean
from theory.stack_seat import octave_shifts_in_compass, seat_triple

SUBJECT, CS1, CS2 = range(3)


def seat_excursion(
    *, pair: GeneratedSubjectPair, key: str, triple: bool, rng: Random,
    parts: SectionParts, scoring: Scoring,
) -> tuple[list[Note], tuple[int, ...]]:
    lines, alterations = triple_lines(pair), triple_alterations(pair)
    order = (SUBJECT, CS1, CS2) if triple else (SUBJECT, CS1)
    upper, lower, pedal = (scoring.assignments[p] for p in (parts.lead, parts.inner[-1], parts.foundation))
    manual_range = (max(upper.sounding_low, lower.sounding_low), min(upper.sounding_high, lower.sounding_high))
    pedal_range = (pedal.sounding_low, pedal.sounding_high)
    ranges = {voice: pedal_range if line == CS1 else manual_range for voice, line in enumerate(order)}
    notes = seat_triple(lines=lines, order=order, key=key, metre=pair.metre, alterations=alterations)
    if not triple and all(ranges[n.voice][0] <= n.pitch <= ranges[n.voice][1] for n in notes):
        return notes, order
    options: list[tuple[tuple[bool, int, int], list[Note]]] = []
    pitches = {voice: [n.pitch for n in notes if n.voice == voice] for voice in ranges}
    legal_octaves = (octave_shifts_in_compass(pitches=pitches[voice], compass=compass)
                     for voice, compass in ranges.items())
    for shifts in product(*legal_octaves):
        seated = [replace(n, pitch=n.pitch + shifts[n.voice]) for n in notes]
        if not statement_seat_is_clean(notes=seated, metre=pair.metre, voice_ranges=ranges):
            continue
        pedals_low = max(pitches[CS1]) + shifts[CS1] <= min(pitches[SUBJECT]) + shifts[SUBJECT]
        motion = sum(abs(shift) for shift in shifts)
        top = max(n.pitch for n in seated if n.voice == SUBJECT)
        options.append(((not pedals_low, motion, -top), seated))
    assert options, f"{pair.source_stem} in {key}: no certified organ seating with CS1 in {pedal_range}"
    best = min(rank for rank, _ in options)
    finalists = [seated for rank, seated in options if rank == best]
    return (rng.choice(finalists) if len(finalists) > 1 else finalists[0]), order
