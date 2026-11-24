"""Certify a stamped final's outer-voice register before committing its octaves."""
from dataclasses import replace
from itertools import product
from pathlib import Path

from cadence.cadence_renderer import render_cadence
from cadence.final_seat import line_seat_shifts
from checker.fault_cost import hard
from checker.pair_scope import PairScope, formation_scope
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_proximity import KIND as MASKED_RESOLUTION
from common.constants import CADENCE_SLOT_FINAL, PIECE_CADENCE_SPAN_PREFIX
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import CadenceSpec, Note, Scoring
from theory.metre import bar_length


def _errors(notes: list[Note], *, metre: tuple[int, int], span: PieceSpan,
            compasses: dict[int, tuple[int, int]], pairs: PairScope) -> list[PieceFault]:
    return hard(check_piece(notes=notes, metre=metre, spans=[span], voice_ranges=compasses, pairs=pairs))


def _seats(notes: list[Note], compasses: dict[int, tuple[int, int]]) -> list[tuple[int, int]]:
    """Whole-octave shifts in clausula order, preferring to keep the planned bass root."""
    upper, bass = compasses
    options = product(*(line_seat_shifts(
        line=tuple((n.onset, n.duration, n.pitch) for n in notes if n.voice == voice),
        delta_pc=0, compass=compasses[voice]) for voice in (upper, bass)))
    return sorted(options, key=lambda shifts: (
        shifts[1] != 0, sum(abs(shift) for shift in shifts), shifts))


def seat_final_template(*, spec: CadenceSpec, metre: tuple[int, int], templates_path: Path,
                        scoring: Scoring) -> CadenceSpec:
    """Choose a clean in-compass seat when a stamped final masks a resolution.

    The grounded bass can rise above its target band before it lands. Read the
    rendered suspension and bass together using the cadence-scoped piece checker.
    Moving each line by whole octaves preserves its contour, spelling and rhythm.
    """
    if spec.slot != CADENCE_SLOT_FINAL or spec.retrieved is not None:
        return spec
    upper, bass = spec.octaves
    compasses = {v: (scoring.assignments[v].sounding_low, scoring.assignments[v].sounding_high)
                 for v in (upper, bass)}
    length = bar_length(metre=metre)
    span = PieceSpan(name=PIECE_CADENCE_SPAN_PREFIX, start=(spec.bar - spec.bars) * length, end=spec.bar * length)
    pairs = formation_scope(scoring.formation)
    notes = render_cadence(spec=spec, metre=metre, templates_path=templates_path, scoring=scoring)
    faults = _errors(notes, metre=metre, span=span, compasses=compasses, pairs=pairs)
    masked = next((fault for fault in faults if fault.kind == MASKED_RESOLUTION), None)
    if masked is None:
        return spec
    for shifts in _seats(notes, compasses):
        if not any(shifts):
            continue
        octaves = {v: [o + shift // PIECE_OCTAVE_SEMITONES for o in spec.octaves[v]]  # lawcheck: L028 semitone shift in whole octaves
                   for v, shift in zip((upper, bass), shifts)}
        candidate = replace(spec, octaves=octaves)
        sounded = render_cadence(spec=candidate, metre=metre, templates_path=templates_path, scoring=scoring)
        if max(n.pitch for n in sounded if n.voice == bass) >= min(n.pitch for n in sounded if n.voice == upper):
            continue
        if not _errors(sounded, metre=metre, span=span, compasses=compasses, pairs=pairs):
            return candidate
    assert False, (
        f"final cadence {spec.template!r} in {spec.local_key} at bar {spec.bar}: no clean octave seating "
        f"in the outer-voice compasses {compasses}. The planned seat masks a resolution: {masked.detail}"
    )
