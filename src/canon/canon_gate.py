"""The canon's AT-SOURCE counterpoint gate (D010: guards detect, generators prevent).

A dux seat is ILLEGAL when it would raise a hard fault the piece checker raises --
an unprepared strong-beat dissonance (R015) or a parallel perfect (D013) -- and the
rule here is read off the checker's own authorities (PIECE_CONSONANT_SEMITONE_CLASSES,
PIECE_VERTICAL_MIN_DURATION, `is_strong_beat_onset`, `find_pair_parallels`), so a
canon passes the gate for the same reason it passes the checker, not because a
parallel re-implementation happened to agree (L017 single source of truth).

Clashes the checker does NOT error on -- a brief rub as the comes runs past a held
dux note off the beat -- are not forbidden, they are COUNTED, and the line builder
prefers the seat that carries fewest. Forbidding them outright was tried first and
made the canon infeasible: a crotchet in one voice can meet three semiquavers in
the other, and demanding consonance with all three leaves the motive no seat at all.
"""

from fractions import Fraction

from checker.piece_checker_parallels import find_pair_parallels
from common.constants import (
    PIECE_CONSONANT_SEMITONE_CLASSES,
    PIECE_VERTICAL_MIN_DURATION,
)
from common.domain import Note
from theory.metre import is_strong_beat_onset

# How many already-placed dux notes the parallel walk looks back over. D013 is a
# rule about CONSECUTIVE verticals, so one predecessor would do; two keeps the
# window honest when the comes attacks between two dux notes.
_PARALLEL_LOOKBACK: int = 2


def sounding_within(*, notes: list[Note], start: Fraction, end: Fraction) -> list[Note]:
    """The notes of *notes* sounding anywhere inside the half-open span."""
    return [n for n in notes if n.onset < end and n.onset + n.duration > start]


def soft_counts(
    *, candidate: list[Note], fixed: list[Note], metre: tuple[int, int],
) -> tuple[int, int]:
    """`(soft_clashes, unisons)` a candidate makes against every FIXED note it sounds with -- the
    two soft counts the cost weighs (spec section 9). `_clashes` below is the shipped soft counter,
    here generalised from the one comes voice to all fixed voices. A UNISON is not a clash (the
    unison is consonant), so it is counted separately: two independent voices collapsing to one
    pitch is the #0325 fault the checker names `voice_unison` and demotes to a warning, which is
    exactly the "steer but do not gate" a cost term is for."""
    soft: int = 0
    unisons: int = 0
    for note in candidate:
        soft += _clashes(candidate=note, comes=fixed, metre=metre)[1]
        end: Fraction = note.onset + note.duration
        unisons += sum(
            1 for other in sounding_within(notes=fixed, start=note.onset, end=end)
            if other.pitch == note.pitch and other.voice != note.voice
        )
    return soft, unisons


def _clashes(
    *, candidate: Note, comes: list[Note], metre: tuple[int, int],
) -> tuple[int, int]:
    """(hard, soft) dissonant verticals against the comes: those the checker errors
    on, and every one including the passing rubs it forgives."""
    end: Fraction = candidate.onset + candidate.duration
    hard: int = 0
    soft: int = 0
    for other in sounding_within(notes=comes, start=candidate.onset, end=end):
        if abs(candidate.pitch - other.pitch) % 12 in PIECE_CONSONANT_SEMITONE_CLASSES:
            continue
        soft += 1
        weighty: bool = (
            min(candidate.duration, other.duration) >= PIECE_VERTICAL_MIN_DURATION
        )
        instant: Fraction = max(candidate.onset, other.onset)
        if weighty and is_strong_beat_onset(onset=instant, metre=metre):
            hard += 1
    return hard, soft


def seat_penalty(
    *, candidate: Note, dux: list[Note], comes: list[Note], metre: tuple[int, int],
) -> int | None:
    """None when the seat is illegal (a hard fault); else its soft-clash count, which
    the line builder minimises when choosing between legal seats."""
    hard, soft = _clashes(candidate=candidate, comes=comes, metre=metre)
    if hard:
        return None
    tail: list[Note] = dux[-_PARALLEL_LOOKBACK:] + [candidate]
    window: list[Note] = sounding_within(
        notes=comes, start=tail[0].onset, end=candidate.onset + candidate.duration,
    )
    if find_pair_parallels(a_notes=tail, b_notes=window):
        return None
    return soft
