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

**`soft_counts` is the canon solve's hot loop** (canon_breathing P3b, measured in the debugger),
because the solver asks it once per candidate and the lazy candidate ordering cannot spare it: a
candidate is skipped only when its BOUND already exceeds the winner's true cost, and the bound's
ceiling is `w_arch * _DUX_ARCH_SPAN + w_fidelity` = 1.85 against a clash weight of 1.0 -- so at any
node whose cheapest candidate carries two or more clashes the bound prunes nothing and the whole
domain is measured. Dense material is exactly that case. `octave_accompanied` used to be exactly that case too, because
it declared no `max_fast_run` at all and the absent value was 0 = OFF; every preset now declares one
(L031, and `SolverWeights` refuses to default it), so the draw filter and `breathes` narrow all seven.

Three things made the measurement costlier than the question requires, and all three are answered
below WITHOUT changing a count: the fixed notes are indexed once per span instead of re-scanned per
candidate note (`VerticalWindow`), the clash and unison walks share that one narrowing instead of
taking it twice over the whole list, and notes are read through the `Vertical` protocol so the
solver measures its minted `Placed` notes directly rather than building a `Note` for each.
"""

from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from typing import Protocol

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


class Vertical(Protocol):
    """What this gate reads of a note: the four fields a vertical is judged on.

    `common.domain.Note` and `weave.weave_note.Placed` both satisfy it structurally, which is what
    lets the solver measure its freshly minted `Placed` notes rather than convert each candidate to
    `Note` first -- an allocation per image note per candidate per node, for two fields (`degree`,
    `local_key`) that nothing here reads."""

    pitch: int
    onset: Fraction
    duration: Fraction
    voice: int


def sounding_within(*, notes: list[Vertical], start: Fraction, end: Fraction) -> list[Vertical]:
    """The notes of *notes* sounding anywhere inside the half-open span."""
    return [n for n in notes if n.onset < end and n.onset + n.duration > start]


@dataclass(frozen=True)
class VerticalWindow:
    """Fixed notes INDEXED for repeated overlap queries: ordered by onset, beside the longest
    duration among them.

    The question is the one `sounding_within` answers and the answer is the same set; only the
    search is narrowed. A note overlaps `[start, end)` iff it opens before `end` and closes after
    `start`. Ordering by onset makes the first bound a bisect. The second is not monotonic in onset
    -- a long note can open far earlier and still be sounding -- but no note opening at or before
    `start - longest` can reach `start`, so that is an EXACT lower bracket rather than a heuristic,
    and the notes between the two brackets are filtered exactly as before."""

    notes: tuple[Vertical, ...]
    onsets: tuple[Fraction, ...]
    longest: Fraction


def vertical_window(notes: list[Vertical]) -> VerticalWindow:
    """`notes` indexed for `sounding_in_window`. Built ONCE per span, queried per candidate note."""
    ordered: tuple[Vertical, ...] = tuple(sorted(notes, key=lambda n: n.onset))
    return VerticalWindow(
        notes=ordered, onsets=tuple(n.onset for n in ordered),
        longest=max((n.duration for n in ordered), default=Fraction(0)))


def sounding_in_window(
    *, window: VerticalWindow, start: Fraction, end: Fraction,
) -> list[Vertical]:
    """The window's notes sounding anywhere inside `[start, end)` -- `sounding_within`'s answer,
    reached by bisect instead of by a walk of the whole list."""
    hi: int = bisect_left(window.onsets, end)
    lo: int = bisect_left(window.onsets, start - window.longest)
    return [n for n in window.notes[lo:hi] if n.onset + n.duration > start]


def soft_counts(
    *, candidate: list[Vertical], window: VerticalWindow, metre: tuple[int, int],
) -> tuple[int, int]:
    """`(soft_clashes, unisons)` a candidate makes against every FIXED note it sounds with -- the
    two soft counts the cost weighs (spec section 9). `_clashes` below is the shipped soft counter,
    here generalised from the one comes voice to all fixed voices. A UNISON is not a clash (the
    unison is consonant), so it is counted separately: two independent voices collapsing to one
    pitch is the #0325 fault the checker names `voice_unison` and demotes to a warning, which is
    exactly the "steer but do not gate" a cost term is for.

    Both counts read the SAME notes -- those sounding across this candidate note -- so the span is
    narrowed once and walked by both, where it used to be taken twice over the whole fixed list."""
    soft: int = 0
    unisons: int = 0
    for note in candidate:
        others: list[Vertical] = sounding_in_window(
            window=window, start=note.onset, end=note.onset + note.duration)
        soft += _clashes(candidate=note, others=others, metre=metre)[1]
        unisons += sum(
            1 for other in others
            if other.pitch == note.pitch and other.voice != note.voice
        )
    return soft, unisons


def _clashes(
    *, candidate: Vertical, others: list[Vertical], metre: tuple[int, int],
) -> tuple[int, int]:
    """(hard, soft) dissonant verticals against the comes: those the checker errors
    on, and every one including the passing rubs it forgives.

    `others` are the notes ALREADY narrowed to those sounding across `candidate`: the caller owns
    that narrowing because it has the cheaper way to find it (`soft_counts` a bisect over its
    indexed window, `seat_penalty` the plain scan) and because both of `soft_counts`' two counts
    read the same one."""
    hard: int = 0
    soft: int = 0
    for other in others:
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
    end: Fraction = candidate.onset + candidate.duration
    hard, soft = _clashes(
        candidate=candidate, metre=metre,
        others=sounding_within(notes=comes, start=candidate.onset, end=end))
    if hard:
        return None
    tail: list[Note] = dux[-_PARALLEL_LOOKBACK:] + [candidate]
    window: list[Note] = sounding_within(notes=comes, start=tail[0].onset, end=end)
    if find_pair_parallels(a_notes=tail, b_notes=window):
        return None
    return soft
