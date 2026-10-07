"""The walk's SEARCH (design_fortspinnung.md S8.13.16): the BACKJUMP's prefix check refuses a run prefix the walk
cannot pass, against the prefix's reachable set, and a refused prefix is never extended or landed (F1); a half bar is judged WITH ITS ARRIVAL so the end of the walk-so-far is
never read as the end of the line (F2); the laws run lazily in rank order (F3). Every rule ships a fixture it must
reject."""
from fractions import Fraction
from itertools import islice

from tests.weave_walk_fixture import KEY, note, walk_context, walk_frame
from weave import weave_walk_half
from weave.weave_note import Placed, to_notes
from weave.weave_run_place import heard
from weave.weave_run_rank import RunMemory
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_half import half_options
from weave.weave_walk_laws import hard_ok
from weave.weave_walk_plans import prefix_dead, prefix_key, upper_plans
from weave.weave_walk_reach import reachable
from weave.weave_walk_seat import POSITIONS, BassNote, seats
from weave.weave_walk_step import checked

F = Fraction
Q = F(1, 8)
EP = F(2)               # the fixture episode's first half bar (i: A C E), then [5/2, 3) VI (F A C)
_A2: int = 14           # A2's diatonic position in A minor (E3, the bass's last note before the episode, is 18)


def _run(voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, role="CS1", prov="",
                  local_key=KEY)


def _bass_before(pitch: int) -> list:
    """The fixture's context with the foundation's last note before the episode at *pitch*."""
    return [n if n.voice != 2 or n.onset >= EP else note(2, pitch, n.onset, n.duration) for n in walk_context()]


# --- F1: the backjump ------------------------------------------------------------------------------------------------

# A run whose lower part sits on A3 then C4 (any root or third of the compass may seat the walk: spacing is a
# preference since S8.13.17).
_LOW_RUN: list[Placed] = [_run(0, 69, EP, F(1)), _run(1, 57, EP, F(1, 2)), _run(1, 60, EP + F(1, 2), F(1, 2))]


def check_the_prefix_check_refuses_a_run_the_walk_cannot_start_under() -> None:
    """The HARD join (N4): from E5 every seat of the compass (C4 and below) lies beyond an octave."""
    fr = walk_frame(notes=_bass_before(76))
    assert prefix_dead(fr, list(_LOW_RUN), 0, SearchBudget(nodes=600))


def check_the_prefix_check_admits_the_same_run_where_the_walk_can_start() -> None:
    fr = walk_frame()                                # the bass ends on E3: C3 a third, A2 a fifth below
    assert not prefix_dead(fr, list(_LOW_RUN), 0, SearchBudget(nodes=600))


def check_the_prefix_reachable_set_opens_every_seat_on_the_next_bars_line() -> None:
    fr = walk_frame()
    reach = reachable(fr, heard(fr, _LOW_RUN), through=0)
    assert max(reach) == 2 and reach[2] == {pos for _m, pos in seats(fr, 2)}
    assert reach[1], "a seat of the prefix's last half bar reaches the open line"


def check_a_refused_prefix_is_never_extended_or_landed() -> None:
    fr = walk_frame()
    plans = list(islice(upper_plans(fr, RunMemory(), set()), 3))
    assert plans, "the fixture episode has upper plans"
    first_bar: tuple = prefix_key(plans[0][1][0].placed)
    rest = list(islice(upper_plans(fr, RunMemory(), {first_bar}), 200))
    assert rest, "other first-bar runs remain"
    assert all(prefix_key(runs[0].placed) != first_bar for _u, runs, _s in rest)


def check_a_prefix_refused_mid_enumeration_stops_its_landings() -> None:
    fr = walk_frame()
    refused: set[tuple] = set()
    plans = upper_plans(fr, RunMemory(), refused)
    _u, runs, _s = next(plans)
    refused.add(prefix_key(runs[0].placed))
    assert all(prefix_key(r[0].placed) != prefix_key(runs[0].placed) for _u2, r, _s2 in islice(plans, 200))


# --- F2: a half bar judged with its arrival --------------------------------------------------------------------------

# Part 1 holds C4 over the first half bar; the walk's last quaver B3 forms a second under it.
_HELD: list = to_notes([_run(0, 76, EP, F(1, 2)), _run(1, 60, EP, F(1, 2))], KEY)
_HALF: list[BassNote] = [BassNote(7, 45, EP, Q), BassNote(11, 52, EP + Q, Q), BassNote(14, 57, EP + 2 * Q, Q),
                         BassNote(15, 59, EP + 3 * Q, Q)]


def check_a_half_bar_read_without_its_arrival_ends_the_line_on_its_second() -> None:
    """The phantom F2 cures: with nothing after B3, the checker reads its second under C4 as never resolved -- a cost
    (a warning off a cadence, S8.13.18), never a refusal."""
    cost = checked(walk_frame(), [], _HALF, [], _HELD)
    assert cost is not None and cost > 0


def check_a_half_bar_read_with_its_stepping_arrival_resolves_its_second() -> None:
    assert checked(walk_frame(), [], _HALF, [], _HELD, arrival=[BassNote(14, 57, EP + F(1, 2), Q)]) == 0


def check_a_half_bar_whose_arrival_leaps_away_from_its_second_pays_for_it() -> None:
    cost = checked(walk_frame(), [], _HALF, [], _HELD, arrival=[BassNote(10, 53, EP + F(1, 2), Q)])
    assert cost is not None and cost > 0


def check_the_last_half_bars_parallel_into_the_next_span_is_never_masked_by_the_hole() -> None:
    """G#2 before the last half bar under G#4 bridges, across the unwalked hole, to the next span's A2 under A4: as
    context that phantom octave would carry the real one's key (parallel_perfect at bar 5, parts 0 and 2) and mask
    it. The last half bar's G#3 -> A2 under G#4 -> A4 is a real parallel octave and must be charged."""
    fr = walk_frame()
    uppers = to_notes([_run(0, 68, F(3), F(1)), _run(1, 64, F(3), F(1))], KEY)
    hist = [BassNote(0, 44, F(13, 4), F(1, 4))]
    into = [BassNote(0, 47, F(7, 2), Q), BassNote(0, 52, F(29, 8), Q), BassNote(0, 59, F(15, 4), Q),
            BassNote(0, 56, F(31, 8), Q)]
    octaves = checked(fr, hist, into, [], uppers, spell=False)
    assert octaves is not None and octaves > 0
    assert checked(fr, hist, into[:3] + [BassNote(0, 57, F(31, 8), Q)], [], uppers, spell=False) == 0


# --- F3: the laws in rank order --------------------------------------------------------------------------------------

def check_half_options_yields_lawful_candidates_in_rank_order_and_lazily(monkeypatch) -> None:
    fr = walk_frame()
    uppers = to_notes([_run(0, 76, EP, F(1)), _run(1, 64, EP, F(1))], KEY)
    calls: list[int] = []

    def counted(*args, **kwargs) -> bool:
        calls.append(1)
        return hard_ok(*args, **kwargs)

    monkeypatch.setattr(weave_walk_half, "hard_ok", counted)
    every_seat: dict[int, set[int]] = {1: set(range(POSITIONS))}
    every = list(half_options(fr, 0, [], _A2, uppers, None, every_seat, 45))
    assert every, "the fixture's first half bar has lawful continuations from A2"
    assert [k for k, *_rest in every] == sorted(k for k, *_rest in every)
    total: int = len(calls)
    calls.clear()
    next(half_options(fr, 0, [], _A2, uppers, None, every_seat, 45))
    assert len(calls) < total, "the first candidate drawn must not run the laws on every candidate"
