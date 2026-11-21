"""Place certified continuations within prize development."""

from dataclasses import replace
from fractions import Fraction
from itertools import product
from random import Random

from common.domain import GeneratedSubjectPair, HarmonicGrid, Note, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_excursion import Excursion, stamp_statement_warrants
from composition_model.manual_prize_rules import PrizeBlock
from counterpoint.certify import derived_notes, pair_for_lines, second_entry_notes, triple_profiles
from counterpoint.stretto_tail import StatedLine, companion_line, lead_line, subject_line
from realizer.line_steps import hand_range
from subject_generator.subject_checker_voices import (
    CHECKER_CS_REGISTER, CHECKER_LEAD_REGISTER, build_voice_events,
)
from theory.grid_harmony import slot_at
from theory.harmony_degrees import melodic_inversion
from theory.stack_seat import octave_shifts_in_compass
from tracer import Tracer

_SALT = 459708
_BAR = Fraction(1)


def _events(line: StatedLine, *, key: str, offset: Fraction, upper: bool) -> list[Note]:
    register = CHECKER_LEAD_REGISTER if upper else CHECKER_CS_REGISTER
    events = build_voice_events(list(line.degrees), list(line.pitch_levels), list(line.durations),
                                offset, key, register, list(line.alteration) if line.alteration is not None else None)
    return [Note(pitch=e.midi, onset=e.onset, duration=e.end - e.onset, voice=int(not upper),
                 degree=e.degree, local_key=key) for e in events]


def _stretto(pair: GeneratedSubjectPair, *, mirror: bool, rng: Random) -> tuple[list[Note], Fraction]:
    offsets = pair.inversion_stretto_offsets if mirror else pair.stretto_offsets
    assert offsets, f"{pair.source_stem}: missing certified {'mirror' if mirror else 'direct'} stretto"
    delay, _, _ = rng.choice(offsets)
    subject = subject_line(pair)
    leader = lead_line(subject=subject, companion=companion_line(pair), delay=delay)
    follower = subject
    if mirror:
        degrees, levels = melodic_inversion(degrees=list(subject.degrees), pitch_levels=list(subject.pitch_levels),
                                             opening_degree=subject.degrees[0])
        follower = StatedLine(tuple(degrees), subject.durations, tuple(levels), None)
    return (_events(leader, key=pair.home_key, offset=Fraction(0), upper=True)
            + _events(follower, key=pair.home_key, offset=delay, upper=False)), delay


def _manual_duet(
    *, notes: list[Note], start: Fraction, bars: int, scale: int,
    parts: SectionParts, scoring: Scoring, swap: bool,
) -> dict[int, Line]:
    assignments = (parts.inner[-1], parts.lead) if swap else (parts.lead, parts.inner[-1])
    options = tuple(product(*(octave_shifts_in_compass(
        pitches=[n.pitch for n in notes if n.voice == voice], compass=hand_range(scoring=scoring, voice=part))
        for voice, part in enumerate(assignments))))
    assert options, f"prize section at bar {start + 1}: certified duet cannot fit onto the two manuals"
    shifts = min(options, key=lambda shifts: (abs(shifts[0] - shifts[1]), sum(map(abs, shifts)), shifts))
    end = start + bars * _BAR
    out: dict[int, Line] = {}
    for voice, part in enumerate(assignments):
        line = tuple(sorted((start + n.onset * scale, n.duration * scale, n.pitch + shifts[voice])
                            for n in notes if n.voice == voice))
        assert line[-1][0] + line[-1][1] <= end, "prize device exceeds its scheduled bars"
        # Continue the last pitch alone through the post-overlap space, leaving the certified overlap intact.
        at, dur, pitch = line[-1]
        if voice == 0 and at + dur < end:
            line = line[:-1] + ((at, end - at, pitch),)
        out[part] = line
    return out


def plan_prize_blocks(
    *, blocks: tuple[PrizeBlock, ...], start: Fraction, pair: GeneratedSubjectPair, grid: HarmonicGrid,
    parts: SectionParts, scoring: Scoring, seed: int, tracer: Tracer,
) -> tuple[dict[Fraction, Excursion], HarmonicGrid]:
    rng = Random(seed + _SALT + int(start))
    sections: dict[Fraction, Excursion] = {}
    profiles = triple_profiles(pair)
    for block in blocks:
        swap = rng.choice((False, True))
        for repeat in range(block.statements):
            slot = slot_at(grid=grid, onset=start)
            framed = replace(pair, home_key=slot.local_key)
            timing = ""
            clock = block.bars
            if block.device == "exchange":
                assert block.pair is not None and block.interval is not None
                shifts = profiles[block.pair].shift_by_distance
                assert block.interval in shifts, f"{pair.source_stem}: {block.name} is not certified"
                cast = pair_for_lines(framed, *block.pair)
                notes = derived_notes(pair=cast, shift=shifts[block.interval])
            elif block.device == "answer":
                assert pair.answer_clean, f"{pair.source_stem}: missing certified answer"
                notes = second_entry_notes(framed)
            else:
                notes, delay = _stretto(framed, mirror=block.device == "mirror_stretto", rng=rng)
                timing = f", delay {delay}"
                clock = 1
            voices = _manual_duet(notes=notes, start=start, bars=block.bars, scale=clock,
                                  parts=parts, scoring=scoring, swap=swap != bool(repeat % 2))
            sections[start] = Excursion(block.bars, voices)
            tracer.trace_decision(f"L2s Organ prize {block.name}: bar {start + 1}, statement {repeat + 1}, {slot.local_key}{timing}")
            start += block.bars * _BAR
    return sections, stamp_statement_warrants(grid=grid, excursions=sections)
