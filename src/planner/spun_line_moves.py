"""What one MOVE and the CLOSE cost in the second voice's solve (stage M1w, the design C's S2.3, S3, C3's S3, S5.3):
a transition between two onsets (BR's role rules hard; `d013`, the move terms and the adjacent class member costs), a
fill note's pending-NCT flag, and the close into the part's next planned note (`planner.spun_line_skeleton` reads
them). D013 is the `d013` term since the weighted sum (out of the rut, 2026-10-07), across a known seam too."""
from __future__ import annotations

from collections.abc import Callable

from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.spun_line_facts import LEVEL_SKELETON
from planner.spun_line_profile import LineProfile
from planner.spun_line_memo import class_member
from planner.spun_line_solve_types import Problem, State
from planner.spun_line_tiers import BARE_FOURTH, leap_cost, move_cost, resolve, reversal, sign
from planner.spun_line_weights import W


def transition(problem: Problem, i: int, pp: int, q: int,
               refused: Callable[[int, int, int], bool]) -> tuple[int, bool] | None:
    """The move from *pp* at onset i-1 to *q* at onset *i*: None where the breath refuses it, else its move cost (a
    parallel perfect against the runner its `d013` term) and whether it completes an adjacent class member."""
    if refused(i, pp, q):
        return None
    facts = problem.facts
    mp, mq = problem.midis[i - 1][pp], problem.midis[i][q]
    pair = facts.d013[i]
    parallel: bool = pair is not None and is_parallel_perfect_pair(mp, pair[0], mq, pair[1])
    was, now = facts.attack[i - 1], facts.attack[i]
    dissonant: bool = was is not None and now is not None and parallel_dissonance(mp, was, mq, now)
    member: bool = any(class_member(a1=mp, b1=r1, a2=mq, b2=r2, on_beat=beat) for r1, r2, beat in facts.grid[i])
    return (move_cost(facts=facts, i=i, prev_pos=pp, pos=q, prev_midi=mp, midi=mq, profile=problem.profile)
            + int(parallel) * W["d013"] + int(dissonant) * W["pdiss"], member)


# The second / seventh classes a PARALLEL dissonance holds (`pdiss`).
_SECOND_SEVENTH: frozenset[int] = frozenset({1, 2, 10, 11})


def parallel_dissonance(a1: int, b1: int, a2: int, b2: int) -> bool:
    """`pdiss`: *a1* -> *a2* against *b1* -> *b2*, the same second / seventh class both times, both moving."""
    if a1 == a2 or b1 == b2:
        return False
    first, second = (b1 - a1) % PIECE_OCTAVE_SEMITONES, (b2 - a2) % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 interval class
    return first == second and first in _SECOND_SEVENTH


def fill_flag(problem: Problem, i: int, q: int, move: int) -> tuple[int, int]:
    """(the new NCT flag, the fill charge) of a weak note *q* at onset *i* reached by *move*."""
    facts = problem.facts
    onset = facts.onsets[i]
    midi: int = problem.midis[i][q]
    if facts.level[i] == LEVEL_SKELETON or midi % PIECE_OCTAVE_SEMITONES in onset.window.chord.chord_pcs:  # lawcheck: L028 midi -> pitch class
        return 0, 0
    if abs(move) == 1 and abs(onset.fig_midi - midi) % PIECE_OCTAVE_SEMITONES != BARE_FOURTH:  # lawcheck: L028 interval class
        return sign(move) * (2 if facts.lone[i] else 1), 0
    return 0, W["sits"] + (W["shape"] if facts.lone[i] else 0)


# A melodic augmented fourth / diminished fifth: the hand-over join's tritone (M1w.1).
_TRITONE: int = 6


def entry_charge(*, lead_in: int | None, midi: int, profile: LineProfile) -> int:
    """M1w.1, the hand-over join (faults.md W7): a span's FIRST note charged against its part's last planned note
    before the span (`spun_line_ahead.lead_in`) on `tritone` (the peer's) and `leap` (`leap_cost`, a hand-over) --
    a successor solved first at a carrier swap otherwise never reads the part's own last runner note."""
    if lead_in is None:
        return 0
    dist: int = round(abs(midi - lead_in) * DIATONIC_DEGREE_COUNT / PIECE_OCTAVE_SEMITONES)
    tritone: bool = profile.tritone_seam and abs(midi - lead_in) % PIECE_OCTAVE_SEMITONES == _TRITONE  # lawcheck: L028 interval class
    return int(tritone) * W["tritone"] + leap_cost(steps=dist, profile=profile, hand_over=True)


def close_cost(problem: Problem, state: State, seam_at: tuple[int, ...]) -> int:
    """The close's charge on a last state (C3 S3: never forced): the melodic terms into the known next note, and at a
    known seam its `d013` and its class members."""
    pp, direction, flag, seam_memo, _memo, _rock = state
    close = problem.close
    if close.term is None:
        return resolve(flag=flag, move=0)
    mp: int = problem.midis[-1][pp]
    term: int = close.term
    if close.freed:
        cost: int = resolve(flag=flag, move=0)
    else:
        dist: int = round(abs(term - mp) * DIATONIC_DEGREE_COUNT / PIECE_OCTAVE_SEMITONES)
        nd: int = sign(term - mp)
        cost = (int(term == mp) * W["repeat"] + leap_cost(steps=dist, profile=problem.profile, hand_over=close.hand_over)
                + dist * W["step"]
                + int(problem.profile.tritone_seam and abs(term - mp) % PIECE_OCTAVE_SEMITONES == _TRITONE) * W["tritone"]  # lawcheck: L028 interval class
                + reversal(direction=direction, move=nd, steps=dist, profile=problem.profile)
                + resolve(flag=flag, move=nd if dist == 1 and term != mp else 0))
    seam = close.seam
    if seam is None or seam.other_next is None:
        return cost
    parallel: bool = seam.runner_before is not None and is_parallel_perfect_pair(mp, seam.runner_before, term,
                                                                                 seam.other_next)
    held: dict[int, int] = dict(zip(seam_at, seam_memo))
    member: bool = any(class_member(a1=problem.midis[j][held[j]], b1=r1, a2=term, b2=seam.other_next, on_beat=beat)
                       for j, r1, beat in seam.grid)
    return cost + int(member) * W["class"] + int(parallel) * W["d013"]
