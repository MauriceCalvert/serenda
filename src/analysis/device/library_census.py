# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; a draft's values are grid cells (its SpinContext.unit each)

"""THE LIBRARY COMPOSER'S CENSUS, one sweep unit at a time (subject_quality_first.md P6 verification item 2 and
addendum A11): the pure measuring half of tools/subject_library_census.py (A010: the tool is the argv shell and
the worker pool, analysis.device.library_census_report the aggregation).

`unit_records` composes one of compose_batch's own units exactly as the sweep does -- the sweep brief
(subject_dcp_brief.build_search_brief: its archetype, rhythm source and metre), the frame length's head-rhythm
policy, COMPLEX_SUBJECTS_PER_UNIT calls on `unit_calls`' classes and streams -- through the composer's own attempt
loop (subject_library_compose.library_attempts), and returns one record per call: every draft's refusals, and for
the admitted draft the measures the census reports. Nothing here draws or decides; it reads the composer's
drafts and Bach's tables (the spin table's k, hold odds and SEQ steps), and parses each line with Bach's own
spin parser (analysis.device.spin_parse, at the subject's own head length) so its operations and broken chords are
read the way Bach's were.
"""
from fractions import Fraction

from analysis.device.spin_parse import OTHER, parse
from analysis.device.spin_parse_figures import chord_of
from common.constants import NOTE_LETTERS, SEQUENCE_STATEMENTS_MAX, SPIN_RESTATEMENT_OPERATIONS
from counterpoint.gesture_legal import legality_faults
from counterpoint.gesture_rhythm import RhythmSource
from counterpoint.line_restrikes import sounding_pitches
from counterpoint.spin_seam import line_degrees, realised
from counterpoint.spin_table import band_of
from counterpoint.spin_restate import seq_steps
from counterpoint.subject_library_compose import LEGALITY, LIBRARY_ATTEMPTS, library_attempts, unit_calls
from counterpoint.subject_library_draft import LibraryDraft
from subject_generator.subject_dcp_brief import build_search_brief, sweep_head_rhythm_policy
from subject_generator.subject_dcp_complex import COMPLEX_SUBJECTS_PER_UNIT
from subject_generator.subject_faults import subject_faults
from theory.leading_tone_duty import leading_notes
from theory.metre import bar_length
from theory.metre_beats import subdivision_length

_SEQ, _SEQ_NEW = "seq", "seq_new"
_SKIP: int = 2          # a diatonic third: a broken chord moves by skips
Record = dict[str, object]


def _arp_like(positions: list[int], h: int, head_class_arp: bool) -> float:
    """The share of the notes after the head that Bach's parser reads as a broken chord: ARP segments, and the
    head's restatements when the head is itself a broken chord (the addendum's arp_like measure)."""
    segments = parse(positions, h)
    arp: int = sum(s.last - s.first + 1 for s in segments if s.kind == "arp" or (
        head_class_arp and s.kind in SPIN_RESTATEMENT_OPERATIONS))
    return arp / (len(positions) - h)


def _parsed(positions: list[int], h: int) -> tuple[list[str], float, float]:
    """Bach's parser on the line: its operation chain, and the broken-chord share with and without the close."""
    head: list[int] = positions[:h]
    arp_head: bool = all(abs(b - a) >= _SKIP for a, b in zip(head, head[1:])) and chord_of(head) is not None
    chain: list[str] = [s.kind for s in parse(positions, h) if s.kind != OTHER]
    return chain, _arp_like(positions, h, arp_head), _arp_like(positions[:-2], h, arp_head)


def _seq(draft: LibraryDraft) -> list[tuple[int, int, dict[int, int]]]:
    """Each SEQ of the chain as (h, its drawn step, the drawable steps with Bach's counts at its seam)."""
    return [(draft.ctx.h, draft.levels[operation.start], seq_steps(incoming=draft.levels[operation.start - 1], ctx=draft.ctx))
            for operation in draft.operations if operation.kind == _SEQ]


def _metre(draft: LibraryDraft, bars: int) -> tuple[list[tuple[bool, bool]], bool | None]:
    """Each note of a subdivision or longer as (in the head, off the subdivision grid), and whether the bar-2
    downbeat is struck (None in a 1-bar frame)."""
    onsets: list[Fraction] = [sum(draft.cells[:i]) * draft.ctx.unit for i in range(len(draft.cells))]
    grid: Fraction = subdivision_length(metre=draft.ctx.metre)
    long_notes = [(i < draft.ctx.h, onset % grid != 0) for i, (onset, cells) in enumerate(zip(onsets, draft.cells))
                  if cells * draft.ctx.unit >= grid]
    return long_notes, (bar_length(draft.ctx.metre) in onsets) if bars > 1 else None


def _seams(draft: LibraryDraft) -> tuple[list[int], list[int]]:
    """The interval into every seam (operations, the lead, the final) and into every RESTART (a restatement's entry,
    a SEQ_NEW's second block), in levels."""
    into: list[int] = [0, *(b - a for a, b in zip(draft.levels, draft.levels[1:]))]   # the interval into each note
    starts: list[int] = [operation.start for operation in draft.operations] + [draft.chain_end, draft.chain_end + 1]
    restarts: list[int] = [v.start for v in draft.operations if v.kind in SPIN_RESTATEMENT_OPERATIONS] + [
        v.start + v.notes // SEQUENCE_STATEMENTS_MAX for v in draft.operations if v.kind == _SEQ_NEW]
    return [into[i] for i in starts], [into[i] for i in restarts]


def _legality(draft: LibraryDraft) -> list[str]:
    """Which single-line checks a draft refused for `legality` broke (gesture_legal's named faults)."""
    degrees: tuple[int, ...] = tuple(line_degrees(levels=draft.levels, opening_degree=draft.ctx.opening_degree))
    return list(legality_faults(degrees, draft.levels, tuple(c * draft.ctx.unit for c in draft.cells),
                                key=draft.ctx.home_key, metre=draft.ctx.metre))


def _measures(draft: LibraryDraft, bars: int) -> Record:
    """What the census reports of one admitted draft."""
    ctx, levels = draft.ctx, draft.levels
    midi, alteration = realised(levels=levels, ctx=ctx)
    degrees: list[int] = line_degrees(levels=levels, opening_degree=ctx.opening_degree)
    pitches = sounding_pitches(levels, alteration)
    starts: set[int] = {operation.start for operation in draft.operations} | {draft.chain_end, draft.chain_end + 1}
    positions: list[int] = [NOTE_LETTERS.index(ctx.home_key[0]) + ctx.opening_degree - 1 + level for level in levels]
    chain, arp_close, arp_open = _parsed(positions, ctx.h)
    band: str = band_of(sum(draft.cells[ctx.h:]) * ctx.unit)
    seams, restarts = _seams(draft)
    long_notes, bar2 = _metre(draft, bars)
    return {"h": ctx.h, "levels": levels, "cells": draft.cells, "band": band, "k": draft.k,
            "kinds": [operation.kind for operation in draft.operations], "parsed": chain, "arp": (arp_close, arp_open),
            "restrike_sites": ["head" if i < ctx.h else "seam" if i in starts else "operation"
                               for i in range(1, len(pitches)) if pitches[i] == pitches[i - 1]],
            "faults": list(subject_faults(pitch_levels=levels, alteration=alteration)), "seq": _seq(draft),
            "hold": draft.hold is not None, "hold_odds": dict(ctx.table.hold[band]),
            "ambitus": max(midi) - min(midi), "into_final": levels[-1] - levels[-2], "final": degrees[-1],
            "ends_first": midi[-1] == midi[0],
            "ends_leading": leading_notes(degrees=degrees, levels=levels, key=ctx.home_key)[-1],
            "long_notes": long_notes, "bar2_struck": bar2, "seams": seams, "restarts": restarts,
            "at_pitch": sum(1 for v in draft.operations if v.kind in SPIN_RESTATEMENT_OPERATIONS and levels[v.start] == 0)}


def unit_records(*, bars: int, mode: str, opening_degree: int, seed: int, metre: tuple[int, int],
                 harmonic_rhythm: str) -> list[Record]:
    """One record per composer call of the sweep unit (mode, opening_degree, seed) at *bars* bars."""
    brief = build_search_brief(mode=mode, seed=seed, length_bars=bars, metre=metre,
                               harmonic_rhythm=harmonic_rhythm, opening_degree=opening_degree)
    rhythm = RhythmSource(name=brief.subject_rhythm_source, metre=tuple(brief.metre))
    records: list[Record] = []
    for i, (cls, rng) in enumerate(unit_calls(n=COMPLEX_SUBJECTS_PER_UNIT, archetype=brief.archetype,
                                              home_key=brief.home_key, opening_degree=opening_degree, seed=seed)):
        record: Record = {"bars": bars, "key": brief.home_key, "opening": opening_degree, "seed": seed, "i": i,
                          "cls": cls, "causes": [], "legality": [], "drafts": 0, "admitted": False}
        for draft, faults in library_attempts(
                cls=cls, metre=tuple(brief.metre), n_bars=bars, home_key=brief.home_key,
                opening_degree=opening_degree, rng=rng, rhythm=rhythm,
                head_rhythm_policy=sweep_head_rhythm_policy(length_bars=bars), attempts=LIBRARY_ATTEMPTS):
            record["drafts"] += not isinstance(draft, str)
            record["causes"] += [draft] if isinstance(draft, str) else list(faults)
            record["legality"] += _legality(draft) if not isinstance(draft, str) and LEGALITY in faults else []
            if not isinstance(draft, str) and not faults:
                record.update(admitted=True, **_measures(draft, bars))
                break
        records.append(record)
    return records
